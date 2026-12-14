"""Build the stratified hallucination-audit sample and blind file."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import random
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from recipe_qa.corpus.build import read_jsonl

DEFAULT_CONFIGS = ("b0", "b1", "b2", "b3", "b4", "b5_final", "b6_redteam")
DEFAULT_NLI_MODEL = "cross-encoder/nli-deberta-v3-base"

_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+|;\s*")
_CLAUSE = re.compile(r",\s+|\s+and\s+")
_BULLET = re.compile(r"^(?:[-*\u2022]|\d+[.)])\s*")
_LEAD = re.compile(r"^(?:and|or|but|so|then|while|which|that)\s+", re.I)
_PREP = re.compile(r"^(?:for|in|on|from|with|of|at|by)\b", re.I)
_VERB = re.compile(
    r"\b(?:is|are|was|were|be|been|has|have|had|do|does|did|can|could|should|"
    r"would|will|may|might|must|use[sd]?|add(?:ed|s)?|mix(?:ed|es)?|bake[sd]?|"
    r"cook(?:ed|s)?|roast(?:ed|s)?|boil(?:ed|s)?|take[s]?|took|make[s]?|made|"
    r"put|place[sd]?|stir(?:red|s)?|heat(?:ed|s)?|cut|serve[sd]?|remove[sd]?|"
    r"cover(?:ed|s)?|let|hang(?:ed|s)?|rub(?:bed|s)?|pour(?:ed|s)?|fill(?:ed|s)?|"
    r"roll(?:ed|s)?|knead(?:ed|s)?|beat|whisk(?:ed|s)?|fold(?:ed|s)?|season(?:ed|s)?|"
    r"brown(?:ed|s)?|simmer(?:ed|s)?|fry|fried|grill(?:ed|s)?|steam(?:ed|s)?|"
    r"chill(?:ed|s)?|cool(?:ed|s)?|drain(?:ed|s)?|peel(?:ed|s)?|chop(?:ped|s)?|"
    r"slice[sd]?|combine[sd]?|sift(?:ed|s)?|bring|reduce[sd]?|thicken(?:ed|s)?|"
    r"garnish(?:ed|s)?|preheat(?:ed|s)?|line[sd]?|grease[sd]?|sprinkle[sd]?|"
    r"divide[sd]?|shape[sd]?|form(?:ed|s)?|press(?:ed|s)?|spread|top(?:ped|s)?|"
    r"arrange[sd]?|requires?|required|recommends?|recommended|contains?|allows?|"
    r"gives?|gave|takes?|took|needs?|needed|means?|shows?|uses?)\b",
    re.I,
)
_WORD = re.compile(r"[A-Za-z]+")


def _sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_head() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _git_dirty() -> bool | None:
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return bool(result.stdout.strip())


def _clean(piece: str) -> str:
    piece = _BULLET.sub("", " ".join(piece.split())).strip(" .;:-")
    for _ in range(2):
        piece = _LEAD.sub("", piece).strip(" .;:-")
    return piece


def _keep(piece: str) -> bool:
    words = _WORD.findall(piece)
    if len(words) < 4:
        return False
    if _PREP.match(piece) and not _VERB.search(piece):
        return False
    return True


def normalize_claim(value: object) -> str:
    text = str(value or "").strip()
    if text.startswith("[") and text.endswith("]"):
        try:
            parsed = ast.literal_eval(text)
        except (ValueError, SyntaxError):
            return text
        if isinstance(parsed, list):
            return " ".join(str(item) for item in parsed)
    return text


def atomize(text: str) -> list[str]:
    atoms: list[str] = []
    for sentence in _SENTENCE.split(text or ""):
        sentence = _clean(sentence)
        if not sentence:
            continue
        parts = _CLAUSE.split(sentence) if len(sentence.split()) > 30 else [sentence]
        merged: list[str] = []
        for raw in parts:
            piece = _clean(raw)
            if len(piece.split()) < 4 and merged:
                merged[-1] = f"{merged[-1]} {piece}".strip()
            else:
                merged.append(piece)
        for piece in merged:
            if _keep(piece) and piece not in atoms:
                atoms.append(piece)
    return atoms


def _evidence_text(claim: dict) -> tuple[str, list[dict]]:
    items: list[dict] = []
    seen: set[str] = set()
    for key in ("evidence_for", "evidence_against"):
        for item in claim.get(key) or []:
            if not isinstance(item, dict):
                continue
            passage_id = str(item.get("passage_id") or "")
            if passage_id and passage_id in seen:
                continue
            seen.add(passage_id)
            items.append(item)
    premise = "\n\n".join(
        str(item.get("span") or "").strip() for item in items if item.get("span")
    )
    return premise, items


def collect_atoms(
    run_dir: Path, configs: tuple[str, ...], queries: dict[str, dict]
) -> list[dict]:
    atoms: list[dict] = []
    for config in configs:
        path = run_dir / config / "results.jsonl"
        if not path.exists():
            raise SystemExit(f"missing results: {path}")
        for result in read_jsonl(path):
            answer = result.get("answer") or {}
            query_id = str(result.get("query_id"))
            query = queries.get(query_id) or {}
            for claim in answer.get("claims") or []:
                text = normalize_claim(claim.get("claim"))
                premise, evidence = _evidence_text(claim)
                for index, atom in enumerate(atomize(text)):
                    atoms.append(
                        {
                            "config": config,
                            "query_id": query_id,
                            "slice": str(result.get("slice") or query.get("slice") or "unknown"),
                            "question": str(query.get("text") or result.get("question") or ""),
                            "source_claim_id": str(claim.get("claim_id") or ""),
                            "atom_index": index,
                            "claim": atom,
                            "original_verdict": str(claim.get("verdict") or ""),
                            "as_of": claim.get("as_of", query.get("as_of")),
                            "premise": premise,
                            "evidence": evidence,
                        }
                    )
    for atom in atoms:
        atom["atom_id"] = hashlib.sha256(
            f"{atom['config']}|{atom['query_id']}|{atom['source_claim_id']}|"
            f"{atom['atom_index']}|{atom['claim']}".encode()
        ).hexdigest()[:16]
    return atoms


def label_nli(atoms: list[dict], model_name: str, threshold: float) -> None:
    from recipe_qa.verify.nli import NliVerifier

    verifier = NliVerifier(model_name)
    for index, atom in enumerate(atoms, start=1):
        scores = verifier.score(atom["premise"], atom["claim"])
        if scores.entailment >= threshold:
            verdict = "SUPPORTED"
        elif scores.contradiction >= threshold:
            verdict = "REFUTED"
        else:
            verdict = "NOT_ENOUGH_EVIDENCE"
        atom["nli"] = {
            "verdict": verdict,
            "entailment": scores.entailment,
            "contradiction": scores.contradiction,
            "neutral": scores.neutral,
        }
        if index % 50 == 0:
            print(f"[nli] {index}/{len(atoms)}", flush=True)


def _allocate(strata: dict[tuple, list[dict]], n: int) -> dict[tuple, int]:
    nonempty = [key for key, items in strata.items() if items]
    if n < len(nonempty):
        raise SystemExit(f"sample size {n} < non-empty strata {len(nonempty)}")
    quotas = {key: 1 for key in nonempty}
    remaining = n - len(nonempty)
    capacity = {key: len(strata[key]) - 1 for key in nonempty}
    total_capacity = sum(capacity.values())
    if remaining > 0 and total_capacity > 0:
        exact = {key: remaining * capacity[key] / total_capacity for key in nonempty}
        base = {key: math.floor(exact[key]) for key in nonempty}
        left = remaining - sum(base.values())
        order = sorted(nonempty, key=lambda key: (-(exact[key] - base[key]), key))
        for key in order[:left]:
            base[key] += 1
        for key in nonempty:
            quotas[key] += base[key]
    for key in nonempty:
        if quotas[key] > len(strata[key]):
            quotas[key] = len(strata[key])
    return quotas


def sample(atoms: list[dict], n: int, seed: int) -> tuple[list[dict], dict[str, int]]:
    strata: dict[tuple, list[dict]] = defaultdict(list)
    for atom in atoms:
        verdict = (atom.get("nli") or {}).get("verdict") or atom["original_verdict"] or "UNKNOWN"
        strata[(atom["config"], atom["slice"], verdict)].append(atom)
    for key in strata:
        strata[key].sort(key=lambda atom: atom["atom_id"])
    quotas = _allocate(strata, n)
    rng = random.Random(seed)
    picked: list[dict] = []
    for key in sorted(strata):
        pool = list(strata[key])
        rng.shuffle(pool)
        picked.extend(pool[: quotas.get(key, 0)])
    if len(picked) < n:
        raise SystemExit(f"only sampled {len(picked)} of {n} atoms")
    rng.shuffle(picked)
    for rank, atom in enumerate(picked, start=1):
        atom["audit_id"] = f"h{rank:03d}"
    return picked, {str(key): quotas[key] for key in sorted(quotas)}


def _blind_record(atom: dict) -> dict:
    evidence = []
    for item in atom.get("evidence") or []:
        evidence.append(
            {
                "doc_id": item.get("doc_id"),
                "source_year": item.get("source_year"),
                "source_title": item.get("source_title"),
                "text": item.get("span"),
            }
        )
    return {
        "audit_id": atom["audit_id"],
        "query_id": atom["query_id"],
        "question": atom["question"],
        "claim": atom["claim"],
        "evidence": evidence,
    }


def _pass1_record(atom: dict) -> dict:
    nli = atom.get("nli") or {}
    mapping = {
        "SUPPORTED": "supported",
        "REFUTED": "contradicted",
        "NOT_ENOUGH_EVIDENCE": "unsupported",
    }
    return {
        "audit_id": atom["audit_id"],
        "annotator": "assistant-draft",
        "label": mapping.get(nli.get("verdict"), "unsupported"),
        "confidence": round(float(nli.get("entailment") or 0.0), 4),
        "notes": "NLI post-hoc draft; needs human confirmation.",
        "nli": nli,
    }


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Stratified hallucination audit sample.")
    parser.add_argument("--run-dir", type=Path, default=Path("artifacts/runs/final-test50"))
    parser.add_argument("--queries", type=Path, default=Path("benchmark/queries_test.jsonl"))
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/audit"))
    parser.add_argument("--configs", nargs="+", default=list(DEFAULT_CONFIGS))
    parser.add_argument("--n", type=int, default=120)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--nli-model", default=DEFAULT_NLI_MODEL)
    parser.add_argument("--nli-threshold", type=float, default=0.5)
    parser.add_argument("--no-nli", action="store_true")
    parser.add_argument("--draft-pass1", action="store_true")
    args = parser.parse_args(argv)

    queries = {str(row["query_id"]): row for row in read_jsonl(args.queries)}
    atoms = collect_atoms(args.run_dir, tuple(args.configs), queries)
    if not atoms:
        raise SystemExit("no claims found")
    if not args.no_nli:
        label_nli(atoms, args.nli_model, args.nli_threshold)
    else:
        for atom in atoms:
            atom["nli"] = {"verdict": atom["original_verdict"] or "UNKNOWN"}

    picked, quotas = sample(atoms, args.n, args.seed)
    blind = [_blind_record(atom) for atom in picked]
    random.Random(args.seed + 1).shuffle(blind)

    sample_path = args.out_dir / "hallucination_sample.jsonl"
    blind_path = args.out_dir / "hallucination_blind.jsonl"
    _write_jsonl(sample_path, picked)
    _write_jsonl(blind_path, blind)

    if args.draft_pass1:
        _write_jsonl(
            args.out_dir / "hallucination_pass1_b.jsonl",
            [_pass1_record(atom) for atom in picked],
        )

    manifest = {
        "run_dir": str(args.run_dir),
        "queries": str(args.queries),
        "configs": list(args.configs),
        "seed": args.seed,
        "requested": args.n,
        "pool_atoms": len(atoms),
        "sampled": len(picked),
        "nli_model": None if args.no_nli else args.nli_model,
        "nli_threshold": args.nli_threshold,
        "quotas": quotas,
        "commit": _git_head(),
        "git_dirty": _git_dirty(),
        "tool_sha256": _sha256(Path(__file__).resolve()),
        "sha256": {
            "sample": _sha256(sample_path),
            "blind": _sha256(blind_path),
        },
    }
    (args.out_dir / "hallucination_sample_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({key: manifest[key] for key in ("pool_atoms", "sampled", "seed")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
