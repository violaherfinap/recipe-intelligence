"""Aggregate 3-seed subset variance and check seed-1 determinism.

Reads ``artifacts/runs/variance/<config>-s<seed>/summary.json`` (and
``results.jsonl``) produced by ``tools/run_config.py`` on the pre-registered
20-query subset, then writes:

- ``reports/variance_final.md``
- ``reports/variance_final.json``

The determinism check compares seed 1 against the same 20 queries inside the
final test-50 batch; latency and trace fields are ignored.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from recipe_qa.eval.metrics.stats import summarize

DEFAULT_CONFIGS = ("b0", "b1", "b2", "b3", "b4", "b5_final", "b6_redteam")
SEEDS = (1, 2, 3)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def read_subset_ids(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_run(run_dir: Path) -> dict[str, Any] | None:
    summary_path = run_dir / "summary.json"
    if not summary_path.exists():
        return None
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    overall = summary.get("overall") or {}
    latency = overall.get("latency_ms") or {}
    return {
        "schema_valid": int(overall.get("schema_valid", 0)),
        "schema_valid_rate": float(overall.get("schema_valid_rate", 0.0)),
        "abstain": int(overall.get("abstain", 0)),
        "abstain_rate": float(overall.get("abstain_rate", 0.0)),
        "answered": int(overall.get("n", 0)) - int(overall.get("abstain", 0)),
        "p50_ms": float(latency.get("p50", 0.0)),
        "p95_ms": float(latency.get("p95", 0.0)),
        "n": int(overall.get("n", 0)),
        "seed": summary.get("seed"),
    }


def _range(values: list[float]) -> float:
    if not values:
        return 0.0
    return float(max(values) - min(values))


def summarize_config(seeds: dict[int, dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {"seeds": seeds, "metrics": {}}
    for key in ("schema_valid_rate", "abstain_rate", "answered", "p50_ms", "p95_ms"):
        values = [float(row[key]) for row in seeds.values()]
        out["metrics"][key] = {
            **summarize(values),
            "range": _range(values),
            "min": min(values),
            "max": max(values),
            "values": values,
        }
    return out


def canonical_row(row: dict[str, Any]) -> dict[str, Any]:
    """Fields that must be reproducible for the same seed and query."""

    answer = row.get("answer") or {}
    retrieved = [
        hit.get("passage_id")
        for hit in (row.get("retrieved") or [])
        if isinstance(hit, dict)
    ]
    return {
        "schema_valid": bool(row.get("schema_valid")),
        "answer": answer,
        "retrieved_ids": retrieved,
    }


def determinism_check(
    subset_results: Path,
    full_results: Path,
    subset_ids: list[str],
) -> dict[str, Any]:
    if not subset_results.exists() or not full_results.exists():
        return {"checked": False, "reason": "missing results file"}
    wanted = set(subset_ids)
    subset = {
        str(row.get("query_id")): canonical_row(row)
        for row in read_jsonl(subset_results)
        if str(row.get("query_id")) in wanted
    }
    full = {
        str(row.get("query_id")): canonical_row(row)
        for row in read_jsonl(full_results)
        if str(row.get("query_id")) in wanted
    }
    matched = 0
    mismatched: list[str] = []
    for query_id in subset_ids:
        if query_id not in subset or query_id not in full:
            mismatched.append(query_id)
            continue
        if subset[query_id] == full[query_id]:
            matched += 1
        else:
            mismatched.append(query_id)
    return {
        "checked": True,
        "n": len(subset_ids),
        "matched": matched,
        "mismatched": mismatched,
    }


def build_payload(
    runs_dir: Path,
    *,
    configs: tuple[str, ...] = DEFAULT_CONFIGS,
    seeds: tuple[int, ...] = SEEDS,
    subset_file: Path | None = None,
    final_dir: Path | None = None,
) -> dict[str, Any]:
    subset_ids = read_subset_ids(subset_file) if subset_file else []
    payload: dict[str, Any] = {
        "runs_dir": str(runs_dir),
        "subset_file": str(subset_file) if subset_file else None,
        "subset_size": len(subset_ids),
        "configs": {},
    }
    for config in configs:
        per_seed: dict[int, dict[str, Any]] = {}
        for seed in seeds:
            run = load_run(runs_dir / f"{config}-s{seed}")
            if run is not None:
                per_seed[seed] = run
        entry: dict[str, Any] = {
            "seeds_available": sorted(per_seed),
            "missing_seeds": [seed for seed in seeds if seed not in per_seed],
        }
        if per_seed:
            entry.update(summarize_config(per_seed))
        if final_dir is not None and 1 in per_seed:
            entry["determinism_seed1"] = determinism_check(
                runs_dir / f"{config}-s1" / "results.jsonl",
                final_dir / config / "results.jsonl",
                subset_ids,
            )
        payload["configs"][config] = entry
    return payload


def _fmt(value: float, digits: int = 4) -> str:
    return f"{value:.{digits}f}"


def render_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# Variance 3 Seed - Subset 20 Query",
        "",
        "- **Tanggal:** 2026-12-15",
        "- **Owner:** C (Dhea) - closeout C1",
        "- **Subset:** 20 query pre-registered (5 terendah per slice),",
        "  `benchmark/subset20_variance.txt` / `.jsonl`",
        "- **Seed:** 1, 2, 3 (sampling decoding; retrieval tidak diubah)",
        "- **Sumber:** `artifacts/runs/variance/<config>-s<seed>/`",
        "",
        "## Metrik per config (mean +/- std, range)",
        "",
        "| Config | Seeds | Schema valid rate | Abstain rate | Answered | p50 ms | p95 ms |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for config, entry in payload["configs"].items():
        seeds = ",".join(str(seed) for seed in entry["seeds_available"]) or "-"
        metrics = entry.get("metrics") or {}
        cells = []
        for key, digits in (
            ("schema_valid_rate", 4),
            ("abstain_rate", 4),
            ("answered", 2),
            ("p50_ms", 1),
            ("p95_ms", 1),
        ):
            stat = metrics.get(key)
            if not stat:
                cells.append("-")
            else:
                cells.append(
                    f"{_fmt(stat['mean'], digits)} +/- {_fmt(stat['std'], digits)} "
                    f"[{_fmt(stat['min'], digits)}, {_fmt(stat['max'], digits)}]"
                )
        lines.append(f"| {config} | {seeds} | " + " | ".join(cells) + " |")

    lines.extend(["", "## Nilai per seed", ""])
    for config, entry in payload["configs"].items():
        lines.extend(
            [
                f"### {config}",
                "",
                "| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |",
                "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for seed in entry["seeds_available"]:
            row = entry["seeds"][seed]
            lines.append(
                f"| {seed} | {row['n']} | {row['schema_valid']}/{row['n']} "
                f"| {row['abstain']}/{row['n']} | {row['answered']} "
                f"| {_fmt(row['p50_ms'], 1)} | {_fmt(row['p95_ms'], 1)} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Cek determinisme seed 1 vs final test-50",
            "",
            "Seed 1 subset dibandingkan dengan 20 query yang sama di",
            "`artifacts/runs/final-test50/<config>/results.jsonl`. Field yang",
            "dibandingkan: `schema_valid`, `answer`, dan daftar `passage_id`.",
            "Latency dan trace diabaikan.",
            "",
            "| Config | Status | Cocok | Mismatch |",
            "| --- | --- | ---: | --- |",
        ]
    )
    for config, entry in payload["configs"].items():
        check = entry.get("determinism_seed1")
        if not check:
            lines.append(f"| {config} | - | - | - |")
            continue
        if not check.get("checked"):
            lines.append(f"| {config} | tidak dicek | - | {check.get('reason')} |")
            continue
        mismatches = check.get("mismatched") or []
        status = "identik" if not mismatches else "berbeda"
        mismatch_text = ", ".join(mismatches) if mismatches else "-"
        lines.append(
            f"| {config} | {status} | {check['matched']}/{check['n']} | {mismatch_text} |"
        )

    lines.extend(
        [
            "",
            "## Catatan",
            "",
            "- Variance dihitung dari 3 seed pada subset 20 query; bukan variance",
            "  test-50 penuh. Jangan mengekstrapolasi std subset ke test-50.",
            "- Config B4/B5/B6 tidak diubah; `--seed` hanya override in-memory.",
            "- B5 memakai adapter v3 `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`.",
            "- Output schema/abstain bisa berbeda antar-seed karena sampling",
            "  decoding (`temperature 0.2`, `top_p 0.9`).",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Aggregate variance subset runs.")
    parser.add_argument("--runs-dir", type=Path, default=Path("artifacts/runs/variance"))
    parser.add_argument("--subset-file", type=Path, default=Path("benchmark/subset20_variance.txt"))
    parser.add_argument("--final-dir", type=Path, default=Path("artifacts/runs/final-test50"))
    parser.add_argument("--out", type=Path, default=Path("reports/variance_final.md"))
    parser.add_argument("--json", type=Path, default=Path("reports/variance_final.json"))
    args = parser.parse_args(argv)

    payload = build_payload(
        args.runs_dir,
        subset_file=args.subset_file,
        final_dir=args.final_dir,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render_markdown(payload), encoding="utf-8")
    args.json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value.get("seeds_available") for key, value in payload["configs"].items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
