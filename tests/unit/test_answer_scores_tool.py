from __future__ import annotations

import json
from pathlib import Path

from tools.answer_scores import blind_items, score_sheet, write_jsonl, write_template


def _write_run(root: Path, config: str, rows: list[dict]) -> Path:
    out = root / config
    out.mkdir(parents=True)
    with (out / "results.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    return out


def test_blind_items_hide_config_and_score_per_config(tmp_path: Path) -> None:
    b2 = _write_run(
        tmp_path,
        "b2",
        [
            {"query_id": "q1", "question": "q1?", "answer": {"answer": "a1"}, "retrieved": []},
            {"query_id": "q2", "question": "q2?", "answer": {"answer": "a2"}, "retrieved": []},
        ],
    )
    b4 = _write_run(
        tmp_path,
        "b4",
        [
            {"query_id": "q3", "question": "q3?", "answer": {"answer": "a3"}, "retrieved": []},
        ],
    )
    manifest = {"configs": {"b2": {"out_dir": str(b2)}, "b4": {"out_dir": str(b4)}}}
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    items, key = blind_items(manifest_path, per_config=0, seed=1)
    assert len(items) == 3
    assert all("config_id" not in item for item in items)
    assert {row["sample_id"] for row in key} == {item["sample_id"] for item in items}

    template_path = tmp_path / "template.jsonl"
    key_path = tmp_path / "key.jsonl"
    scores_path = tmp_path / "scores.jsonl"
    write_template(items, template_path)
    write_jsonl(key_path, key)
    by_config = {row["sample_id"]: row["config_id"] for row in key}
    scores = [
        {
            "sample_id": sample_id,
            "correctness": 2 if config == "b2" else 1,
            "evidence_support": 1,
        }
        for sample_id, config in by_config.items()
    ]
    write_jsonl(scores_path, scores)

    report = score_sheet(template_path, scores_path, key_path)
    assert report["n_scored"] == 3
    assert report["correctness"]["b2"]["mean"] == 2.0
    assert report["correctness"]["b4"]["mean"] == 1.0
    assert report["evidence_support"]["b2"]["mean"] == 1.0
