from __future__ import annotations

import json
from pathlib import Path

from recipe_qa.config import AgentConfig
from recipe_qa.pipeline.controller import AgentController
from recipe_qa.retrieval.types import Hit
from recipe_qa.tools.registry import AgentToolbox


class FakeRetriever:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict | None]] = []

    def retrieve(self, query: str, filter_spec=None) -> list[Hit]:
        self.calls.append((query, filter_spec))
        year = 1851 if not filter_spec or filter_spec.get("year_min") in {None, 1851} else 1871
        return [
            Hit(
                passage_id=f"doc:{year}#ingredients#0",
                doc_id=f"doc:{year}",
                score=1.0,
                passage={
                    "passage_id": f"doc:{year}#ingredients#0",
                    "doc_id": f"doc:{year}",
                    "text": f"Recipe from {year}.",
                    "source_year": year,
                    "source_title": "Test Book",
                    "section": "ingredients",
                },
                rank=1,
            )
        ]


def _toolbox(tmp_path: Path, retriever=None) -> AgentToolbox:
    docs = tmp_path / "docs.jsonl"
    passages = tmp_path / "passages.jsonl"
    docs.write_text(
        json.dumps(
            {
                "doc_id": "doc:1851",
                "title": "Apple Pudding",
                "source_title": "Test Book",
                "source_year": 1851,
                "author": "A. Cook",
                "sections": {"ingredients": ["apple"], "directions": ["bake"]},
            }
        )
        + "\n",
        encoding="utf-8",
    )
    passages.write_text(
        json.dumps(
            {
                "passage_id": "doc:1851#ingredients#0",
                "doc_id": "doc:1851",
                "text": "apple",
                "section": "ingredients",
                "source_year": 1851,
                "source_title": "Test Book",
                "char_start": 0,
            }
        )
        + "\n",
        encoding="utf-8",
    )
    return AgentToolbox(
        retriever or FakeRetriever(),
        docs_path=docs,
        passages_path=passages,
    )


def test_get_recipe_returns_sections_and_hits(tmp_path: Path):
    result = _toolbox(tmp_path).execute("get_recipe", {"doc_id": "doc:1851"})
    assert result["title"] == "Apple Pudding"
    assert result["sections"]["ingredients"] == ["apple"]
    assert result["hits"][0]["passage_id"] == "doc:1851#ingredients#0"


def test_convert_units_uses_allowlist(tmp_path: Path):
    toolbox = _toolbox(tmp_path)
    result = toolbox.execute(
        "convert_units",
        {"amount": 1, "from_unit": "cup", "to_unit": "tablespoon"},
    )
    assert result["amount"] == 16
    assert result["formatted"] == "16 tablespoon"


def test_compare_years_builds_one_result_per_year(tmp_path: Path):
    retriever = FakeRetriever()
    result = _toolbox(tmp_path, retriever).execute(
        "compare_years",
        {"dish": "apple pudding", "years": [1851, 1871]},
    )
    assert set(result["by_year"]) == {"1851", "1871"}
    assert result["hits"]
    assert [call[1]["year_min"] for call in retriever.calls] == [1851, 1871]


def test_search_ignores_schema_metadata_copied_by_model(tmp_path: Path):
    controller = AgentController(_toolbox(tmp_path), AgentConfig(enabled=True))
    result = controller.execute(
        "search_recipes",
        {
            "query": "apple",
            "top_k": 2,
            "title": "SearchRecipesArgs",
            "type": "object",
        },
        step=1,
    )
    assert result.ok
    assert len(result.data["results"]) == 1


def test_controller_rejects_unsafe_paths_and_records_trace(tmp_path: Path):
    controller = AgentController(
        _toolbox(tmp_path),
        AgentConfig(enabled=True),
        trace_path=tmp_path / "trace.jsonl",
    )
    result = controller.execute(
        "get_recipe",
        {"doc_id": "../benchmark/queries.jsonl"},
        step=1,
    )
    assert not result.ok
    assert result.unsafe
    assert controller.unsafe_tool_call
    assert controller.tool_calls == 0
    assert json.loads((tmp_path / "trace.jsonl").read_text(encoding="utf-8").strip())["unsafe"]


def test_controller_enforces_tool_call_budget(tmp_path: Path):
    controller = AgentController(
        _toolbox(tmp_path),
        AgentConfig(enabled=True, max_tool_calls=1),
    )
    first = controller.execute("search_recipes", {"query": "apple"}, step=1)
    second = controller.execute("search_recipes", {"query": "pear"}, step=2)
    assert first.ok
    assert not second.ok
    assert "budget" in second.error
    assert controller.tool_calls == 1


def test_controller_reports_invalid_arguments_without_executing_tool(tmp_path: Path):
    controller = AgentController(_toolbox(tmp_path), AgentConfig(enabled=True))
    result = controller.execute("search_recipes", {"top_k": 99}, step=1)
    assert not result.ok
    assert controller.invalid_args == 1
    assert controller.tool_calls == 0
