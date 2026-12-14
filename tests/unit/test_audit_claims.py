from __future__ import annotations

from pathlib import Path

from tools.audit_claims import (
    _allocate,
    _blind_record,
    atomize,
    collect_atoms,
    normalize_claim,
    sample,
)


def _write_results(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    import json

    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def test_atomize_splits_and_filters_fragments() -> None:
    text = "1. Mix the flour and salt. 2. Add one pint of milk; bake for an hour."
    atoms = atomize(text)
    assert "Mix the flour" in atoms or "Mix the flour and salt" in atoms
    assert any("one pint of milk" in atom for atom in atoms)
    assert any("bake for an hour" in atom for atom in atoms)
    assert all(len(atom.split()) >= 3 for atom in atoms)


def test_normalize_claim_flattens_literal_list() -> None:
    text = "['The first recipe uses peaches.', 'The second recipe also uses peaches.']"
    assert normalize_claim(text) == (
        "The first recipe uses peaches. The second recipe also uses peaches."
    )


def test_collect_atoms_builds_stable_ids(tmp_path: Path) -> None:
    results = tmp_path / "b2" / "results.jsonl"
    _write_results(
        results,
        [
            {
                "query_id": "q1",
                "slice": "easy",
                "question": "q1?",
                "answer": {
                    "claims": [
                        {
                            "claim_id": "c1",
                            "claim": "One pint of salt. One teaspoonful of saltpetre.",
                            "verdict": "SUPPORTED",
                            "evidence_for": [
                                {"passage_id": "p1", "span": "one pint of salt"}
                            ],
                        }
                    ]
                },
            }
        ],
    )
    queries = {"q1": {"query_id": "q1", "text": "q1?", "slice": "easy"}}
    first = collect_atoms(tmp_path, ("b2",), queries)
    second = collect_atoms(tmp_path, ("b2",), queries)
    assert [atom["atom_id"] for atom in first] == [atom["atom_id"] for atom in second]
    assert len(first) == 2
    assert first[0]["premise"] == "one pint of salt"


def test_allocate_covers_strata_and_respects_capacity() -> None:
    strata = {
        ("b2", "easy", "SUPPORTED"): [{"id": 1}, {"id": 2}, {"id": 3}],
        ("b3", "temporal", "REFUTED"): [{"id": 4}],
        ("b4", "multi-hop", "NEI"): [{"id": 5}, {"id": 6}],
    }
    quotas = _allocate(strata, 5)
    assert sum(quotas.values()) == 5
    assert all(1 <= quotas[key] <= len(strata[key]) for key in strata)


def test_sample_is_deterministic_and_blind_hides_labels() -> None:
    atoms = []
    for index in range(20):
        atoms.append(
            {
                "atom_id": f"a{index:02d}",
                "config": "b2" if index % 2 else "b3",
                "slice": "easy",
                "query_id": f"q{index % 4}",
                "question": "q?",
                "claim": f"claim number {index}",
                "original_verdict": "SUPPORTED",
                "nli": {"verdict": "SUPPORTED" if index % 3 else "REFUTED"},
                "evidence": [
                    {"doc_id": "d1", "source_year": 1800, "source_title": "T", "span": "s"}
                ],
            }
        )
    first, quotas = sample(atoms, 10, seed=7)
    second, _ = sample(atoms, 10, seed=7)
    assert [atom["audit_id"] for atom in first] == [atom["audit_id"] for atom in second]
    assert len(first) == 10
    assert sum(quotas.values()) == 10
    blind = _blind_record(first[0])
    assert set(blind) == {"audit_id", "query_id", "question", "claim", "evidence"}
    assert "config" not in blind
    assert "verdict" not in blind
    assert "slice" not in blind
