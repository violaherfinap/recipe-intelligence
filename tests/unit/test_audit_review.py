from __future__ import annotations

from pathlib import Path

import pytest
from tools.audit_review import (
    merge_scores,
    read_scores,
    worksheet_rows,
    write_worksheet,
)

BLIND = [
    {
        "audit_id": "h001",
        "query_id": "q1",
        "question": "q1?",
        "claim": "one pint of salt",
        "evidence": [{"doc_id": "d1", "source_year": 1800, "text": "one pint of salt"}],
    },
    {
        "audit_id": "h002",
        "query_id": "q2",
        "question": "q2?",
        "claim": "bake one hour",
        "evidence": [{"doc_id": "d2", "source_year": 1850, "text": "bake twenty minutes"}],
    },
]


def test_worksheet_hides_labels_and_config() -> None:
    rows = worksheet_rows(BLIND)
    assert [row["audit_id"] for row in rows] == ["h001", "h002"]
    assert rows[0]["label"] == ""
    assert set(rows[0]) == {"audit_id", "question", "claim", "evidence", "label", "notes"}
    assert "config" not in rows[0]
    assert "verdict" not in rows[0]
    assert "one pint of salt" in rows[0]["evidence"]


def test_write_worksheet_uses_excel_friendly_encoding(tmp_path: Path) -> None:
    blind_path = tmp_path / "blind.jsonl"
    blind_path.write_text(
        "".join(__import__("json").dumps(row) + "\n" for row in BLIND), encoding="utf-8"
    )
    out = tmp_path / "review.csv"
    write_worksheet(blind_path, out)
    assert out.read_bytes().startswith(b"\xef\xbb\xbf")
    assert "label" in out.read_text(encoding="utf-8-sig").splitlines()[0]


def test_merge_requires_all_labels(tmp_path: Path) -> None:
    blind_path = tmp_path / "blind.jsonl"
    blind_path.write_text(
        "".join(__import__("json").dumps(row) + "\n" for row in BLIND), encoding="utf-8"
    )
    scores = tmp_path / "scores.csv"
    scores.write_text(
        "audit_id,question,claim,evidence,label,notes\n"
        "h001,q1,one pint of salt,e,supported,ok\n",
        encoding="utf-8",
    )
    with pytest.raises(SystemExit):
        merge_scores(blind_path, scores, tmp_path / "out.jsonl")


def test_merge_maps_aliases_and_writes_annotator(tmp_path: Path) -> None:
    blind_path = tmp_path / "blind.jsonl"
    blind_path.write_text(
        "".join(__import__("json").dumps(row) + "\n" for row in BLIND), encoding="utf-8"
    )
    scores = tmp_path / "scores.csv"
    scores.write_text(
        "audit_id,question,claim,evidence,label,notes\n"
        "h001,q1,one pint of salt,e,SUPPORTED,ok\n"
        "h002,q2,bake one hour,e,refuted,wrong time\n",
        encoding="utf-8",
    )
    out = tmp_path / "out.jsonl"
    rows = merge_scores(blind_path, scores, out)
    assert [row["label"] for row in rows] == ["supported", "contradicted"]
    assert all(row["annotator"] == "b" for row in rows)


def test_read_scores_rejects_duplicates(tmp_path: Path) -> None:
    scores = tmp_path / "scores.csv"
    scores.write_text(
        "audit_id,question,claim,evidence,label,notes\n"
        "h001,q1,c,e,supported,\n"
        "h001,q1,c,e,unsupported,\n",
        encoding="utf-8",
    )
    with pytest.raises(SystemExit):
        read_scores(scores)


def test_merge_rejects_unknown_ids(tmp_path: Path) -> None:
    blind_path = tmp_path / "blind.jsonl"
    blind_path.write_text(
        "".join(__import__("json").dumps(row) + "\n" for row in BLIND), encoding="utf-8"
    )
    scores = tmp_path / "scores.csv"
    scores.write_text(
        "audit_id,question,claim,evidence,label,notes\n"
        "h999,q,c,e,supported,\n",
        encoding="utf-8",
    )
    with pytest.raises(SystemExit):
        merge_scores(blind_path, scores, tmp_path / "out.jsonl")
