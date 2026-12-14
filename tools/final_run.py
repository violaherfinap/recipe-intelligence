"""Run the Week 4 final matrix and write a reproducible manifest.

The per-config runner lives in ``tools/run_config.py``. This wrapper runs the
seven frozen configs (B0-B6) over one query file, then records paths, hashes,
and aggregate counts in ``artifacts/runs/final/manifest.json``.

Example (the planned 7 x 115 final run)::

    uv run python tools/final_run.py

A faster smoke run on 50 test queries::

    uv run python tools/final_run.py --queries benchmark/queries_test.jsonl \
        --out artifacts/runs/final50
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from recipe_qa.config import SystemConfig, load_system_config

DEFAULT_CONFIGS = ("b0", "b1", "b2", "b3", "b4", "b5_final", "b6_redteam")
DEFAULT_QUERIES = Path("benchmark/queries.jsonl")
DEFAULT_OUT = Path("artifacts/runs/final")
ROOT = Path(__file__).resolve().parents[1]


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha256_lf(path: Path) -> str:
    """Hash text as LF so Windows and Unix checkout match."""
    return sha256_bytes(path.read_bytes().replace(b"\r\n", b"\n"))


def sha256_paths(paths: list[Path]) -> str | None:
    existing = sorted(path for path in paths if path.is_file())
    if not existing:
        return None
    digest = hashlib.sha256()
    for path in existing:
        digest.update(path.name.encode("utf-8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()


def corpus_hash() -> str | None:
    path = ROOT / "data/processed/docs.jsonl"
    return sha256_file(path) if path.exists() else None


def index_hash() -> str | None:
    index_dir = ROOT / "indexes"
    paths = [index_dir / "dense.npy", index_dir / "dense_meta.parquet"]
    bm25_dir = index_dir / "bm25"
    if bm25_dir.is_dir():
        paths.extend(path for path in bm25_dir.iterdir() if path.is_file())
    return sha256_paths(paths)


def prompt_hash(config: SystemConfig) -> str | None:
    paths = [ROOT / "prompts/registry" / f"{config.prompt.registry_id}.yaml"]
    if config.agent.enabled:
        paths.append(ROOT / "prompts/registry/agent_v1.yaml")
    return sha256_paths(paths)


def adapter_hash(config: SystemConfig) -> str | None:
    if not config.model.adapter:
        return None
    adapter = Path(config.model.adapter)
    if not adapter.is_absolute():
        adapter = ROOT / adapter
    model_file = adapter / "adapter_model.safetensors" if adapter.is_dir() else adapter
    return sha256_file(model_file) if model_file.exists() else None


def git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def git_state() -> dict[str, Any]:
    """Record commit plus tracked worktree dirtiness for reproducibility."""
    try:
        commit = git_commit()
        status = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        diff = subprocess.check_output(
            ["git", "diff", "HEAD"],
            stderr=subprocess.DEVNULL,
        )
        dirty = bool(status)
        return {
            "commit": commit,
            "dirty": dirty,
            "worktree_diff_sha256": sha256_bytes(diff) if dirty else None,
        }
    except (OSError, subprocess.CalledProcessError):
        return {"commit": "unknown", "dirty": None, "worktree_diff_sha256": None}


def run_one(
    config_id: str,
    *,
    config_dir: Path,
    queries: Path,
    qrels: Path,
    out_dir: Path,
    limit: int,
    seed: int,
    no_generate: bool,
    query_ids_file: Path | None,
    skip_existing: bool,
) -> Path:
    target = out_dir / config_id
    if skip_existing and (target / "summary.json").exists():
        print(f"[skip] {config_id}: {target}")
        return target

    command = [
        sys.executable,
        str(ROOT / "tools/run_config.py"),
        "--config",
        str(config_dir / f"{config_id}.yaml"),
        "--queries",
        str(queries),
        "--qrels",
        str(qrels),
        "--out-dir",
        str(target),
        "--seed",
        str(seed),
    ]
    if limit:
        command.extend(["--limit", str(limit)])
    if no_generate:
        command.append("--no-generate")
    if query_ids_file:
        command.extend(["--query-ids-file", str(query_ids_file)])

    print(f"[run] {config_id} -> {target}", flush=True)
    subprocess.run(command, check=True, cwd=ROOT)
    return target


def summarize_config(
    config_id: str,
    *,
    config: SystemConfig,
    config_dir: Path,
    target: Path,
    seed: int,
) -> dict[str, Any]:
    config_path = config_dir / f"{config_id}.yaml"
    summary = json.loads((target / "summary.json").read_text(encoding="utf-8"))
    overall = summary["overall"]
    record: dict[str, Any] = {
        "config": str(config_path),
        "config_sha256_raw": sha256_file(config_path),
        "config_sha256_lf": sha256_lf(config_path),
        "seed": summary.get("seed", seed),
        "seed_source": summary.get("seed_source", "config"),
        "prompt_hash": prompt_hash(config),
        "adapter_hash": adapter_hash(config),
        "out_dir": str(target),
        "results_sha256": sha256_file(target / "results.jsonl"),
        "summary_sha256": sha256_file(target / "summary.json"),
        "queries": overall["n"],
        "schema_valid": overall["schema_valid"],
        "abstain": overall["abstain"],
        "answered": overall["n"] - overall["abstain"],
    }
    trace_path = target / "trace.jsonl"
    if trace_path.exists():
        record["trace_sha256"] = sha256_file(trace_path)
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run all final configs and write a manifest.")
    parser.add_argument("--configs", nargs="*", default=list(DEFAULT_CONFIGS))
    parser.add_argument("--config-dir", type=Path, default=Path("configs"))
    parser.add_argument("--queries", type=Path, default=DEFAULT_QUERIES)
    parser.add_argument("--qrels", type=Path, default=Path("benchmark/qrels.jsonl"))
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--no-generate", action="store_true")
    parser.add_argument("--query-ids-file", type=Path, default=None)
    parser.add_argument("--skip-existing", action="store_true")
    args = parser.parse_args(argv)

    if not args.queries.exists():
        raise SystemExit(f"query file not found: {args.queries}")

    args.out.mkdir(parents=True, exist_ok=True)
    configs: dict[str, Any] = {}
    for config_id in args.configs:
        config_path = args.config_dir / f"{config_id}.yaml"
        if not config_path.exists():
            raise SystemExit(f"config not found: {config_path}")
        config = load_system_config(config_path)  # fail before a long run
        target = run_one(
            config_id,
            config_dir=args.config_dir,
            queries=args.queries,
            qrels=args.qrels,
            out_dir=args.out,
            limit=args.limit,
            seed=args.seed,
            no_generate=args.no_generate,
            query_ids_file=args.query_ids_file,
            skip_existing=args.skip_existing,
        )
        configs[config_id] = summarize_config(
            config_id,
            config=config,
            config_dir=args.config_dir,
            target=target,
            seed=args.seed,
        )

    query_count = next(iter(configs.values()))["queries"] if configs else 0
    actual_seed = next(iter(configs.values())).get("seed", args.seed) if configs else args.seed
    state = git_state()
    manifest = {
        "run_id": f"w4-final-{len(args.configs)}x{query_count}-s{actual_seed}",
        "date": datetime.now(UTC).date().isoformat(),
        "created_at": datetime.now(UTC).isoformat(),
        "command": subprocess.list2cmdline([sys.executable, *sys.argv]),
        "split": str(args.queries),
        "queries": query_count,
        "queries_sha256": sha256_file(args.queries),
        "qrels": str(args.qrels),
        "qrels_sha256": sha256_file(args.qrels) if args.qrels.exists() else None,
        "seed": actual_seed,
        "git_commit": state["commit"],
        "git_dirty": state["dirty"],
        "worktree_diff_sha256": state["worktree_diff_sha256"],
        "corpus_hash": corpus_hash(),
        "index_hash": index_hash(),
        "prompt_hash": {
            config_id: record["prompt_hash"] for config_id, record in configs.items()
        },
        "adapter_hash": {
            config_id: record["adapter_hash"] for config_id, record in configs.items()
        },
        "hash_method": {
            "corpus": "sha256(data/processed/docs.jsonl)",
            "index": "sha256(default dense + bm25 index files)",
            "prompt": "sha256(prompt registry yaml files)",
            "adapter": "sha256(adapter_model.safetensors)",
            "queries": "sha256(query file bytes)",
            "qrels": "sha256(qrels file bytes)",
            "config_raw": "sha256(config file bytes, platform checkout)",
            "config_lf": "sha256(config bytes with CRLF normalized to LF)",
        },
        "configs": configs,
    }
    manifest_path = args.out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    print(f"\nwrote {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
