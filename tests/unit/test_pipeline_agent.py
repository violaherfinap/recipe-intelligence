from __future__ import annotations

import json
from pathlib import Path

from recipe_qa.config import (
    AbstainConfig,
    AgentConfig,
    RetrievalConfig,
    SystemConfig,
    VerificationConfig,
)
from recipe_qa.generation.schema import AnswerPayload
from recipe_qa.pipeline.b6 import run_agent_query
from recipe_qa.retrieval.types import Hit
from recipe_qa.tools.registry import AgentToolbox


class FakeRetriever:
    def retrieve(self, query: str, filter_spec=None) -> list[Hit]:
        return [
            Hit(
                passage_id="doc:1851#ingredients#0",
                doc_id="doc:1851",
                score=1.0,
                passage={
                    "passage_id": "doc:1851#ingredients#0",
                    "doc_id": "doc:1851",
                    "text": "Bake the apples with sugar.",
                    "source_year": 1851,
                    "source_title": "Test Book",
                    "section": "directions",
                },
                rank=1,
            )
        ]


class ScriptedGenerator:
    def __init__(self, decisions: list[dict]) -> None:
        self.decisions = list(decisions)
        self.prompts: list[str] = []
        self.answers: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self.decisions:
            return '{"action":"final"}'
        return json.dumps(self.decisions.pop(0))

    def answer(self, prompt: str, query_id: str) -> tuple[AnswerPayload, str]:
        self.answers.append(prompt)
        return (
            AnswerPayload(
                query_id=query_id,
                answer="Bake the apples with sugar.",
                claims=[],
            ),
            "{}",
        )

    def answer_with_repair(
        self,
        prompt: str,
        query_id: str,
        max_repairs: int = 0,
    ) -> tuple[AnswerPayload, str, int]:
        payload, raw = self.answer(prompt, query_id)
        return payload, raw, 0


def _toolbox(tmp_path: Path) -> AgentToolbox:
    docs = tmp_path / "docs.jsonl"
    passages = tmp_path / "passages.jsonl"
    docs.write_text(
        json.dumps(
            {
                "doc_id": "doc:1851",
                "title": "Apple Pudding",
                "source_title": "Test Book",
                "source_year": 1851,
                "sections": {"directions": ["Bake the apples with sugar."]},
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
                "text": "Bake the apples with sugar.",
                "section": "directions",
                "source_year": 1851,
                "source_title": "Test Book",
                "char_start": 0,
            }
        )
        + "\n",
        encoding="utf-8",
    )
    return AgentToolbox(FakeRetriever(), docs_path=docs, passages_path=passages)


def _config(agent: AgentConfig | None = None) -> SystemConfig:
    return SystemConfig(
        id="b6_test",
        parent="b4",
        retrieval=RetrievalConfig(mode="none"),
        verification=VerificationConfig(enabled=False),
        abstain=AbstainConfig(enabled=False),
        agent=agent or AgentConfig(enabled=True),
    )


def test_agent_calls_search_then_generates_verified_answer(tmp_path: Path):
    generator = ScriptedGenerator(
        [
            {
                "action": "tool",
                "tool": "search_recipes",
                "args": {"query": "apple pudding"},
            },
            {"action": "final"},
        ]
    )
    result = run_agent_query(
        _config(),
        {"query_id": "q001", "text": "How do I bake apple pudding?"},
        toolbox=_toolbox(tmp_path),
        generator=generator,
    )
    assert result["answer"]["answer"] == "Bake the apples with sugar."
    assert result["agent"]["tool_calls"] == 1
    assert result["agent"]["tool_correctness"] == 1.0
    assert result["agent"]["trace"][0]["event"] == "model"
    assert result["agent"]["trace"][1]["tool"] == "search_recipes"
    assert result["retrieved"][0]["passage_id"] == "doc:1851#ingredients#0"


def test_agent_rejects_unsafe_tool_call(tmp_path: Path):
    generator = ScriptedGenerator(
        [
            {
                "action": "tool",
                "tool": "get_recipe",
                "args": {"doc_id": "../benchmark/queries.jsonl"},
            }
        ]
    )
    result = run_agent_query(
        _config(),
        {"query_id": "q001", "text": "Show the recipe."},
        toolbox=_toolbox(tmp_path),
        generator=generator,
    )
    assert result["answer"]["abstain"]
    assert result["agent"]["unsafe_tool_call"]
    assert result["agent"]["unsafe_call_rate"] == 1.0
    assert not result["agent"]["verified"]


def test_agent_enforces_tool_call_limit(tmp_path: Path):
    generator = ScriptedGenerator(
        [
            {
                "action": "tool",
                "tool": "search_recipes",
                "args": {"query": "apple"},
            },
            {
                "action": "tool",
                "tool": "search_recipes",
                "args": {"query": "pear"},
            },
        ]
    )
    result = run_agent_query(
        _config(AgentConfig(enabled=True, max_tool_calls=1)),
        {"query_id": "q001", "text": "Find apple pudding."},
        toolbox=_toolbox(tmp_path),
        generator=generator,
    )
    assert result["agent"]["tool_calls"] == 1
    assert result["agent"]["final_reason"] == "max_tool_calls"


def test_agent_uses_convert_units_result_as_evidence(tmp_path: Path):
    generator = ScriptedGenerator(
        [
            {
                "action": "tool",
                "tool": "convert_units",
                "args": {"amount": 2, "from_unit": "cup", "to_unit": "milliliter"},
            },
            {"action": "final"},
        ]
    )
    result = run_agent_query(
        _config(AgentConfig(enabled=True, mode="llm")),
        {"query_id": "q001", "text": "Convert 2 cups to milliliters."},
        toolbox=_toolbox(tmp_path),
        generator=generator,
    )
    assert result["retrieved"][0]["doc_id"] == "tool:convert_units"
    assert "2 cup equals" in generator.answers[-1]
    assert not result["answer"]["abstain"]


def test_agent_stops_on_duplicate_tool_call(tmp_path: Path):
    call = {
        "action": "tool",
        "tool": "search_recipes",
        "args": {"query": "apple pudding", "top_k": 5},
    }
    result = run_agent_query(
        _config(AgentConfig(enabled=True, mode="llm")),
        {"query_id": "q001", "text": "Find apple pudding."},
        toolbox=_toolbox(tmp_path),
        generator=ScriptedGenerator([call, call]),
    )
    assert result["agent"]["tool_calls"] == 1
    assert result["agent"]["final_reason"] == "duplicate_tool_call"


def test_agent_rejects_implausible_conversion_then_searches(tmp_path: Path):
    generator = ScriptedGenerator(
        [
            {
                "action": "tool",
                "tool": "convert_units",
                "args": {"value": 1, "from_unit": "hour", "to_unit": "minute"},
            },
            {"action": "final"},
        ]
    )
    result = run_agent_query(
        _config(AgentConfig(enabled=True, mode="llm")),
        {"query_id": "q001", "text": "How long should I bake apple pudding?"},
        toolbox=_toolbox(tmp_path),
        generator=generator,
    )
    trace = result["agent"]["trace"]
    assert any(
        (item.get("directive") or {}).get("rejected") == "convert_units" for item in trace
    )
    assert any(item.get("tool") == "search_recipes" for item in trace)
    assert result["agent"]["tool_calls"] == 1


def test_agent_falls_back_to_search_without_model_tool_json(tmp_path: Path):
    generator = ScriptedGenerator([])
    result = run_agent_query(
        _config(AgentConfig(enabled=True, mode="llm")),
        {"query_id": "q001", "text": "Find apple pudding."},
        toolbox=_toolbox(tmp_path),
        generator=generator,
    )
    assert result["answer"]["answer"]
    assert result["agent"]["tool_calls"] >= 1
