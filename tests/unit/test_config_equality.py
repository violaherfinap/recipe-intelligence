from __future__ import annotations

from pathlib import Path

from recipe_qa.config import flatten_config, load_system_config, load_yaml

ROOT = Path("configs")


def diff_keys(left: dict, right: dict) -> set[str]:
    left_flat = flatten_config(left)
    right_flat = flatten_config(right)
    keys = set(left_flat) | set(right_flat)
    return {
        key
        for key in keys
        if left_flat.get(key) != right_flat.get(key)
        and key not in {"id", "parent"}
    }


def config(name: str) -> dict:
    return load_yaml(ROOT / f"{name}.yaml")


def test_b0_b1_diff_is_prompt_and_abstain():
    assert diff_keys(config("b0"), config("b1")) == {
        "prompt.few_shot",
        "abstain.enabled",
    }


def test_b1_b2_diff_is_retrieval_mode_and_rag_prompt():
    # B2/B3 use a zero-shot RAG prompt: the 0.5B model copies long few-shot
    # examples instead of answering the new question. B1 remains few-shot.
    assert diff_keys(config("b1"), config("b2")) == {
        "retrieval.mode",
        "prompt.few_shot",
    }


def test_b2_b3_diff_is_retrieval_only():
    allowed = {
        "retrieval.chunking",
        "retrieval.mode",
        "retrieval.top_k_bm25",
        "retrieval.fusion",
        "retrieval.rrf_k",
        "retrieval.rerank",
        "retrieval.rerank_top_n",
        "retrieval.final_k",
        "retrieval.filters",
    }
    assert diff_keys(config("b2"), config("b3")) <= allowed
    assert diff_keys(config("b2"), config("b3"))


def test_b3_b4_diff_is_grounding_planner_retry():
    allowed = {
        "verification.enabled",
        "verification.nli_model",
        "verification.nli_threshold",
        "verification.max_repair_rounds",
        "verification.keep_refuted",
        "verification.abstain_on_unsupported",
        "verification.premise_context",
        "abstain.sufficiency",
        "abstain.sufficiency_threshold",
        "abstain.gate",
        "abstain.coverage_threshold",
        "abstain.citations",
        "abstain.temporal",
        "abstain.require_evidence",
        "planner.enabled",
        "planner.mode",
        "planner.max_subqueries",
        "retry.enabled",
        "retry.max_retries",
        "retry.min_sufficiency",
    }
    assert diff_keys(config("b3"), config("b4")) <= allowed
    assert diff_keys(config("b3"), config("b4"))


def test_b4_calib_preserves_pre_freeze_calibration_settings():
    # b4_calib is pinned to the settings used to produce the train-65
    # sufficiency scores: no premise context, old tau, no citation/temporal gate.
    assert diff_keys(config("b4"), config("b4_calib")) == {
        "verification.premise_context",
        "abstain.sufficiency_threshold",
        "abstain.gate",
        "abstain.coverage_threshold",
        "abstain.citations",
        "abstain.temporal",
    }


def test_b4_b5_diff_is_adapter_only():
    assert diff_keys(config("b4"), config("b5")) == {"model.adapter"}


def test_b4_b5_final_diff_is_adapter_only():
    assert diff_keys(config("b4"), config("b5_final")) == {"model.adapter"}


def test_b5_config_loads_adapter_path():
    parsed = load_system_config(ROOT / "b5.yaml")
    assert parsed.model.adapter == "train/adapter"
    assert parsed.parent == "b4"


def test_b5_final_loads_adapter_v3_path():
    parsed = load_system_config(ROOT / "b5_final.yaml")
    assert parsed.model.adapter == "train/adapter_v3"
    assert parsed.parent == "b5"


def test_split_gate_is_scoped_to_b4_b5_and_b5_final():
    for name in ("b4", "b5", "b5_final"):
        parsed = load_system_config(ROOT / f"{name}.yaml")
        assert parsed.abstain.gate == "split"
        assert parsed.abstain.coverage_threshold == 0.2


def test_other_configs_keep_legacy_gate():
    for name in (
        "b0",
        "b1",
        "b2",
        "b3",
        "b4_calib",
        "b4_verify",
        "b5_final_k3",
        "b5_final_rule",
        "b5_rule",
        "b5_rule_nosuff",
    ):
        parsed = load_system_config(ROOT / f"{name}.yaml")
        assert parsed.abstain.gate == "legacy"

def test_b4_b6_diff_is_agent_only():
    assert diff_keys(config("b4"), config("b6")) == {"agent.enabled"}


def test_b6_agent_off_matches_b6_except_agent_flag():
    assert diff_keys(config("b6"), config("b6_agent_off")) == {"agent.enabled"}


def test_b6_loads_agent_limits():
    parsed = load_system_config(ROOT / "b6.yaml")
    assert parsed.parent == "b4"
    assert parsed.agent.enabled
    assert parsed.agent.max_steps == 4
    assert parsed.agent.max_tool_calls == 3
    assert parsed.agent.max_context_tokens == 6000
