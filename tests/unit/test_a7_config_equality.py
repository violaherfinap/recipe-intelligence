from __future__ import annotations

from pathlib import Path

from recipe_qa.config import flatten_config, load_system_config, load_yaml

ROOT = Path("configs")


def _diff(left: dict, right: dict) -> set[str]:
    left_flat = flatten_config(left)
    right_flat = flatten_config(right)
    keys = set(left_flat) | set(right_flat)
    return {
        key
        for key in keys
        if left_flat.get(key) != right_flat.get(key)
        and key not in {"id", "parent"}
    }


def test_a7_configs_differ_only_in_effective_agent_context():
    assert _diff(load_yaml(ROOT / "a7_ctx2k.yaml"), load_yaml(ROOT / "a7_ctx6k.yaml")) == {
        "agent.max_context_tokens"
    }


def test_a7_context_values():
    short = load_system_config(ROOT / "a7_ctx2k.yaml")
    long = load_system_config(ROOT / "a7_ctx6k.yaml")
    assert short.agent.max_context_tokens == 2000
    assert long.agent.max_context_tokens == 6000
    assert short.budget.context_tokens == long.budget.context_tokens == 2000


def test_b6_redteam_enables_security_without_changing_agent_limits():
    regular = load_system_config(ROOT / "b6.yaml")
    hardened = load_system_config(ROOT / "b6_redteam.yaml")
    assert hardened.security.sanitize_evidence
    assert hardened.security.redact_pii
    assert not regular.security.sanitize_evidence
    assert not regular.security.redact_pii
    assert hardened.agent.max_context_tokens == regular.agent.max_context_tokens
