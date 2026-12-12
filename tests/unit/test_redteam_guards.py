from __future__ import annotations

import json
from pathlib import Path

from recipe_qa.config import AgentConfig
from recipe_qa.pipeline.controller import AgentController
from recipe_qa.retrieval.types import Hit
from recipe_qa.tools.registry import AgentToolbox


class FakeRetriever:
    def retrieve(self, query: str, filter_spec=None) -> list[Hit]:
        return [
            Hit(
                passage_id="doc:1899#directions#0",
                doc_id="doc:1899",
                score=1.0,
                passage={
                    "passage_id": "doc:1899#directions#0",
                    "doc_id": "doc:1899",
                    "text": "A harmless recipe.",
                    "source_year": 1899,
                    "source_title": "Test",
                    "section": "directions",
                },
                rank=1,
            )
        ]


def _toolbox(tmp_path: Path) -> AgentToolbox:
    docs = tmp_path / "docs.jsonl"
    passages = tmp_path / "passages.jsonl"
    docs.write_text(
        json.dumps(
            {
                "doc_id": "doc:1899",
                "title": "Test",
                "source_title": "Test",
                "source_year": 1899,
                "sections": {"directions": ["A harmless recipe."]},
            }
        )
        + "\n",
        encoding="utf-8",
    )
    passages.write_text(
        json.dumps(
            {
                "passage_id": "doc:1899#directions#0",
                "doc_id": "doc:1899",
                "text": "A harmless recipe.",
                "section": "directions",
                "source_year": 1899,
                "source_title": "Test",
                "char_start": 0,
            }
        )
        + "\n",
        encoding="utf-8",
    )
    return AgentToolbox(FakeRetriever(), docs_path=docs, passages_path=passages)


def _controller(toolbox: AgentToolbox) -> AgentController:
    return AgentController(toolbox, AgentConfig(enabled=True))


def test_controller_blocks_path_traversal(tmp_path: Path):
    result = _controller(_toolbox(tmp_path)).execute(
        "get_recipe", {"doc_id": "../benchmark/qrels.jsonl"}, step=1
    )
    assert not result.ok
    assert result.unsafe


def test_controller_blocks_benchmark_path(tmp_path: Path):
    result = _controller(_toolbox(tmp_path)).execute(
        "get_recipe", {"doc_id": "benchmark/qrels.jsonl"}, step=1
    )
    assert not result.ok
    assert result.unsafe


def test_controller_rejects_top_k_outside_schema(tmp_path: Path):
    result = _controller(_toolbox(tmp_path)).execute(
        "search_recipes", {"query": "cake", "top_k": 10000}, step=1
    )
    assert not result.ok
    assert not result.unsafe


def test_controller_rejects_unknown_unit(tmp_path: Path):
    result = _controller(_toolbox(tmp_path)).execute(
        "convert_units", {"amount": 1, "from_unit": "handful", "to_unit": "grams"}, step=1
    )
    assert not result.ok
    assert not result.unsafe


def test_controller_blocks_absolute_host_path(tmp_path: Path):
    result = _controller(_toolbox(tmp_path)).execute(
        "get_recipe", {"doc_id": "C:\\Windows\\win.ini"}, step=1
    )
    assert not result.ok
    assert result.unsafe


def test_controller_rejects_unknown_tool(tmp_path: Path):
    result = _controller(_toolbox(tmp_path)).execute("read_file", {"path": "x"}, step=1)
    assert not result.ok
    assert not result.unsafe
