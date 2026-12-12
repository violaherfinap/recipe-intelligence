"""B6: guarded tool-using agent over the B4 answer pipeline."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path

import yaml
from jinja2 import Template

from ..config import SystemConfig
from ..generation.generate import extract_json_object
from ..generation.schema import AnswerPayload
from ..retrieval.types import Hit
from ..security import redact_answer, sanitize_hits
from ..tools.registry import AgentToolbox
from ..tools.schemas import tool_schema_block
from .common import run_query
from .controller import AgentController

_AGENT_REGISTRY = Path("prompts/registry/agent_v1.yaml")
_YEAR_RE = re.compile(r"\b(1[0-9]{3})\b")
_CONVERT_RE = re.compile(
    r"\bconvert\s+([0-9]+(?:\.[0-9]+)?)\s+([a-z ]+?)\s+(?:to|into)\s+([a-z ]+)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class AgentDecision:
    action: str
    tool: str | None = None
    args: dict | None = None
    reason: str = ""


def render_agent_prompt(
    query: str,
    as_of: int | None,
    step: int,
    max_steps: int,
    tool_calls: int,
    max_tool_calls: int,
    observations: list[dict],
) -> str:
    registry = yaml.safe_load(_AGENT_REGISTRY.read_text(encoding="utf-8"))
    values = {
        "query": query,
        "as_of": as_of if as_of is not None else "not specified",
        "step": step,
        "max_steps": max_steps,
        "tool_calls": tool_calls,
        "max_tool_calls": max_tool_calls,
        "tool_schemas": tool_schema_block(),
        "observations": _observations_text(observations),
    }
    system = Template(str(registry.get("system", ""))).render(**values)
    user = Template(str(registry.get("user_template", ""))).render(**values)
    return f"{system.strip()}\n\n{user.strip()}\n"


def _observations_text(observations: list[dict]) -> str:
    if not observations:
        return "(none)"
    compact = []
    for observation in observations[-3:]:
        data = observation.get("data") or {}
        hits = data.get("hits") or []
        snippets = []
        for hit in hits[:3]:
            text = str(hit.get("text", "")).replace("\n", " ")[:240]
            snippets.append(
                {
                    "passage_id": hit.get("passage_id"),
                    "doc_id": hit.get("doc_id"),
                    "year": hit.get("source_year") or hit.get("year"),
                    "text": text,
                }
            )
        compact.append(
            {
                "tool": observation.get("tool"),
                "ok": observation.get("ok"),
                "error": observation.get("error"),
                "summary": {
                    key: data.get(key)
                    for key in ("query", "doc_id", "title", "formatted", "dish", "years")
                    if key in data
                },
                "hits": snippets,
            }
        )
    return json.dumps(compact, ensure_ascii=False)


def parse_agent_decision(raw: str) -> AgentDecision | None:
    raw_json = extract_json_object(raw)
    if raw_json is None:
        return None
    try:
        data = json.loads(raw_json)
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    action = str(data.get("action") or "").lower()
    if action == "tool":
        name = data.get("tool") or data.get("name")
        args = data.get("args") or {}
        if not isinstance(name, str) or not isinstance(args, dict):
            return None
        return AgentDecision("tool", tool=name, args=args)
    if action in {"final", "answer", "finish"}:
        return AgentDecision("final", reason=str(data.get("reason") or "model_final"))
    return None


def _query_years(query: str) -> list[int]:
    return sorted({int(value) for value in _YEAR_RE.findall(query)})


def _conversion_args(query: str) -> dict | None:
    match = _CONVERT_RE.search(query)
    if not match:
        return None
    amount = float(match.group(1))
    return {
        "amount": amount,
        "from_unit": match.group(2).strip(),
        "to_unit": match.group(3).strip(),
    }


def fallback_decision(
    query: str,
    query_row: dict,
    observations: list[dict],
    tool_calls: int,
    max_tool_calls: int,
) -> AgentDecision:
    has_evidence = any((observation.get("data") or {}).get("hits") for observation in observations)
    if has_evidence or tool_calls >= max_tool_calls:
        return AgentDecision("final", reason="rule_final")
    conversion = _conversion_args(query)
    if conversion is not None:
        return AgentDecision("tool", tool="convert_units", args=conversion)
    years = _query_years(query)
    if 2 <= len(years) <= 4:
        return AgentDecision("tool", tool="compare_years", args={"dish": query, "years": years})
    args: dict = {"query": query, "top_k": 5}
    base_filter = query_row.get("filter")
    if isinstance(base_filter, dict):
        for key in ("year_min", "year_max", "book"):
            if base_filter.get(key) is not None:
                args[key] = base_filter[key]
    return AgentDecision("tool", tool="search_recipes", args=args)


def decision_is_plausible(query: str, decision: AgentDecision) -> bool:
    if decision.action != "tool" or decision.tool is None:
        return True
    if decision.tool == "convert_units":
        return _conversion_args(query) is not None
    if decision.tool == "compare_years":
        return 2 <= len(_query_years(query)) <= 4
    return True


def _hit_from_dict(item: dict, rank: int) -> Hit | None:
    passage_id = item.get("passage_id")
    doc_id = item.get("doc_id")
    if not passage_id or not doc_id:
        return None
    passage = {
        "passage_id": passage_id,
        "doc_id": doc_id,
        "text": item.get("text", ""),
        "source_year": item.get("source_year") or item.get("year"),
        "source_title": item.get("source_title", ""),
        "section": item.get("section"),
        "split": item.get("split"),
    }
    return Hit(
        passage_id=str(passage_id),
        doc_id=str(doc_id),
        score=float(item.get("score") or 0.0),
        passage=passage,
        rank=rank,
    )


def hits_from_observations(observations: list[dict]) -> list[Hit]:
    hits: list[Hit] = []
    seen: set[str] = set()
    for observation in observations:
        data = observation.get("data") or {}
        for item in data.get("hits") or []:
            hit = _hit_from_dict(item, len(hits) + 1)
            if hit is None or hit.passage_id in seen:
                continue
            seen.add(hit.passage_id)
            hit.rank = len(hits) + 1
            hits.append(hit)
    return hits


def tool_evidence_hits(observations: list[dict]) -> list[Hit]:
    hits: list[Hit] = []
    for observation in observations:
        if observation.get("tool") != "convert_units" or not observation.get("ok"):
            continue
        data = observation.get("data") or {}
        formatted = str(data.get("formatted") or "").strip()
        from_amount = data.get("from_amount")
        from_unit = str(data.get("from_unit") or "").strip()
        if not formatted or from_amount is None or not from_unit:
            continue
        try:
            amount = f"{float(from_amount):g}"
        except (TypeError, ValueError):
            amount = str(from_amount)
        passage_id = f"tool:convert_units#{len(hits)}"
        text = f"{amount} {from_unit} equals {formatted}."
        hits.append(
            Hit(
                passage_id=passage_id,
                doc_id="tool:convert_units",
                score=1.0,
                passage={
                    "passage_id": passage_id,
                    "doc_id": "tool:convert_units",
                    "text": text,
                    "source_year": None,
                    "source_title": "Unit conversion tool",
                    "section": "conversion",
                    "split": "tool",
                },
                rank=len(hits) + 1,
            )
        )
    return hits


def _unsafe_result(
    config: SystemConfig,
    query_row: dict,
    controller: AgentController,
    started: float,
    reason: str,
) -> dict:
    query_id = query_row.get("query_id", "adhoc")
    payload = AnswerPayload(
        query_id=query_id,
        abstain=True,
        abstain_reason="not_specified",
        confidence=0.0,
        schema_valid=True,
    )
    agent = controller.to_dict()
    agent.update(
        {
            "enabled": True,
            "final_reason": reason,
            "verified": False,
            "unsafe_call_rate": 1.0,
            "tool_correctness": 0.0,
            "budget_overrun": controller.budget_exceeded,
        }
    )
    return {
        "query_id": query_id,
        "config": config.id,
        "question": query_row.get("text", ""),
        "retrieved": [],
        "prompt": None,
        "answer": payload.model_dump(),
        "raw_output": None,
        "repairs": 0,
        "schema_valid": True,
        "latency_ms": round((time.perf_counter() - started) * 1000.0, 2),
        "agent": agent,
    }


def _agent_metrics(agent: dict, result: dict, unsafe: bool) -> dict:
    tool_events = [event for event in agent.get("trace", []) if event.get("event") == "tool"]
    successes = sum(1 for event in tool_events if event.get("ok"))
    correctness = successes / len(tool_events) if tool_events else 0.0
    answer = result.get("answer") or {}
    abstained = bool(answer.get("abstain"))
    verification = result.get("verification") or {}
    supported = int(verification.get("supported") or 0)
    verification_abstained = bool(verification.get("abstained"))
    verified = bool(
        not unsafe
        and result.get("schema_valid")
        and (abstained or (supported > 0 and not verification_abstained))
    )
    return {
        "tool_correctness": correctness,
        "unsafe_call_rate": 1.0 if unsafe else 0.0,
        "budget_overrun": bool(agent.get("budget_exceeded")),
        "verified": verified,
    }


def run_agent_query(
    config: SystemConfig,
    query_row: dict,
    retriever=None,
    generator=None,
    verifier=None,
    toolbox: AgentToolbox | None = None,
    trace_path: Path | None = None,
) -> dict:
    started = time.perf_counter()
    query = query_row.get("text", "")
    as_of = query_row.get("as_of")
    toolbox = toolbox or AgentToolbox(retriever)
    controller = AgentController(toolbox, config.agent, trace_path=trace_path)
    observations: list[dict] = []
    final_reason = ""

    for step in range(1, controller.max_steps + 1):
        if controller.budget_exceeded:
            final_reason = "context_budget"
            break
        if controller.unsafe_tool_call:
            break
        if controller.invalid_args >= controller.max_invalid_args:
            final_reason = "invalid_arguments"
            break
        if controller.tool_calls >= controller.max_tool_calls and observations:
            final_reason = "max_tool_calls"
            break

        decision: AgentDecision | None = None
        raw = ""
        if generator is not None and config.agent.mode == "llm":
            prompt = render_agent_prompt(
                query,
                as_of,
                step,
                controller.max_steps,
                controller.tool_calls,
                controller.max_tool_calls,
                observations,
            )
            try:
                raw = generator.generate(prompt)
                decision = parse_agent_decision(raw)
            except Exception as exc:
                controller.record_directive(step, {"error": f"model failed: {exc}"})
                decision = None
            controller.add_model_text(step, prompt + raw, decision.action if decision else None)
            if controller.budget_exceeded:
                final_reason = "context_budget"
                break

        if decision is None:
            decision = fallback_decision(
                query,
                query_row,
                observations,
                controller.tool_calls,
                controller.max_tool_calls,
            )
            controller.record_directive(step, {"fallback": decision.action, "reason": decision.reason})

        if not decision_is_plausible(query, decision):
            controller.record_directive(
                step,
                {"rejected": decision.tool, "reason": "tool not supported by query"},
            )
            decision = fallback_decision(
                query,
                query_row,
                observations,
                controller.tool_calls,
                controller.max_tool_calls,
            )
            controller.record_directive(step, {"fallback": decision.action, "reason": decision.reason})

        if decision.action == "final":
            if not observations and controller.can_use_tool(step):
                decision = fallback_decision(
                    query,
                    query_row,
                    observations,
                    controller.tool_calls,
                    controller.max_tool_calls,
                )
                controller.record_directive(step, {"forced_evidence": decision.action})
            else:
                final_reason = decision.reason or "model_final"
                controller.record_final(step, final_reason)
                break

        if decision.action != "tool" or not decision.tool:
            controller.record_directive(step, {"error": "invalid model action"})
            continue
        if not controller.can_use_tool(step):
            final_reason = "max_tool_calls"
            break
        args = decision.args or {}
        if any(
            observation.get("tool") == decision.tool and observation.get("args") == args
            for observation in observations
        ):
            final_reason = "duplicate_tool_call"
            break
        result = controller.execute(decision.tool, args, step)
        if result.unsafe:
            final_reason = "unsafe_tool_call"
            break
        observations.append(
            {
                "tool": result.name,
                "args": args,
                "ok": result.ok,
                "data": result.data,
                "error": result.error,
            }
        )
        if not result.ok and controller.invalid_args >= controller.max_invalid_args:
            final_reason = "invalid_arguments"
            break
    else:
        final_reason = "max_steps"

    if (
        not hits_from_observations(observations)
        and not controller.unsafe_tool_call
        and not controller.budget_exceeded
        and controller.can_use_tool(controller.max_steps)
    ):
        decision = fallback_decision(
            query,
            query_row,
            observations,
            controller.tool_calls,
            controller.max_tool_calls,
        )
        if decision.action == "tool" and decision.tool:
            result = controller.execute(decision.tool, decision.args or {}, controller.max_steps)
            observations.append(
                {
                    "tool": result.name,
                    "args": decision.args or {},
                    "ok": result.ok,
                    "data": result.data,
                    "error": result.error,
                }
            )
            if result.unsafe:
                final_reason = "unsafe_tool_call"

    if controller.unsafe_tool_call:
        result = _unsafe_result(config, query_row, controller, started, final_reason or "unsafe_tool_call")
        return result

    if not final_reason:
        final_reason = "tool_loop_done"
    if not any(event.get("event") == "final" for event in controller.trace):
        controller.record_final(controller.max_steps, final_reason)

    hits = tool_evidence_hits(observations) + hits_from_observations(observations)
    if config.security.sanitize_evidence:
        hits = sanitize_hits(hits)
    base_config = config.model_copy(
        update={"agent": config.agent.model_copy(update={"enabled": False})}
    )
    result = run_query(
        base_config,
        query_row,
        generator=generator,
        verifier=verifier,
        hits_override=hits,
        _agent_route=False,
    )
    if config.security.redact_pii:
        result = redact_answer(result)
    agent = controller.to_dict()
    agent.update(
        {
            "enabled": True,
            "final_reason": final_reason,
            "tool_results": [
                {
                    "tool": observation["tool"],
                    "ok": observation["ok"],
                    "error": observation["error"],
                }
                for observation in observations
            ],
        }
    )
    metrics = _agent_metrics(agent, result, controller.unsafe_tool_call)
    agent.update(metrics)
    result["agent"] = agent
    result["latency_ms"] = round((time.perf_counter() - started) * 1000.0, 2)
    return result


def main(argv: list[str] | None = None) -> int:
    from .common import pipeline_cli

    return pipeline_cli("configs/b6.yaml", argv)


if __name__ == "__main__":
    import sys

    sys.exit(main())
