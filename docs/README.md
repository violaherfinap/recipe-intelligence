# Documentation index

Dokumen di folder ini adalah protokol evaluasi, keputusan desain (ADR), dan
bukti pendukung. Indeks laporan eksperimen ada di
[`../reports/README.md`](../reports/README.md).

## Protokol, keputusan, dan status

| Kebutuhan | Dokumen |
| --- | --- |
| Protokol evaluasi test-50 vs 115 | [`eval_protocol_w4.md`](eval_protocol_w4.md) |
| Definisi klaim | [`claim_definitions.md`](claim_definitions.md) |
| Compliance matrix | [`compliance_matrix.md`](compliance_matrix.md) |
| Pembagian kerja | [`contribution_matrix.md`](contribution_matrix.md) |
| Error taxonomy | [`error_taxonomy.md`](error_taxonomy.md) |
| ADR | [`adr/`](adr/) |

## ADR

| ID | Dokumen |
| --- | --- |
| 001 | [`adr/001-corpus.md`](adr/001-corpus.md) |
| 002 | [`adr/002-use-case-mapping.md`](adr/002-use-case-mapping.md) |
| 003 | [`adr/003-base-model-0.5b.md`](adr/003-base-model-0.5b.md) |
| 004 | [`adr/004-lora-vs-qlora.md`](adr/004-lora-vs-qlora.md) |
| 005 | [`adr/005-no-gguf-quantization.md`](adr/005-no-gguf-quantization.md) |
| 006 | [`adr/006-nli-verifier.md`](adr/006-nli-verifier.md) |
| 007 | [`adr/007-numpy-vs-faiss.md`](adr/007-numpy-vs-faiss.md) |
| 008 | [`adr/008-chunking.md`](adr/008-chunking.md) |
| 009 | [`adr/009-sampling-3-seed.md`](adr/009-sampling-3-seed.md) |
| 010 | [`adr/010-redteam-index-isolation.md`](adr/010-redteam-index-isolation.md) |
| 011 | [`adr/011-bm25-preprocessing.md`](adr/011-bm25-preprocessing.md) |

## Bukti dan laporan

| Kebutuhan | Dokumen |
| --- | --- |
| Indeks laporan | [`../reports/README.md`](../reports/README.md) |
| Final test-50 | [`../reports/final_test50.md`](../reports/final_test50.md) |
| Variance 3 seed | [`../reports/variance_final.md`](../reports/variance_final.md) |
| Audit fairness | [`../reports/fairness_audit.md`](../reports/fairness_audit.md) |
| Audit halusinasi | [`../reports/hallucination_audit.md`](../reports/hallucination_audit.md) |
| Blind output review | [`../reports/blind_output_review.md`](../reports/blind_output_review.md) |
| Red-team | [`../reports/redteam.md`](../reports/redteam.md) |
| A7 (2k vs 6k) | [`../reports/a7_test50.md`](../reports/a7_test50.md) |
| Serving API/UI | [`../reports/serving.md`](../reports/serving.md) |
| Laporan Week 1 | [`../reports/week1.md`](../reports/week1.md) |
| Bukti smoke retrieval A | [`w1-a-smoke.md`](w1-a-smoke.md), [`w1-a-smoke.json`](w1-a-smoke.json) |
| Screenshot UI | [`screenshots/`](screenshots/) |

## Benchmark

- Query: `benchmark/queries.jsonl` + `benchmark/queries.sha256`
- Split query Week 3: `benchmark/query_split.json`, `benchmark/queries_train.jsonl`
  (65), `benchmark/queries_test.jsonl` (50)
- Gold evidence: `benchmark/gold_candidates.jsonl`
- Verifikasi no-evidence: `benchmark/no_evidence_check.csv`
- Spot-check no-evidence v2: `benchmark/no_evidence_spotcheck_v2.csv`
- Qrels relevance pass 1 v2: `benchmark/qrels_v2_c.jsonl` + `benchmark/qrels_v2_c.sha256`
- Qrels relevance pass 2 v2: `benchmark/qrels_v2_d.jsonl` (lokal, gitignored)
- Qrels relevance A v2: `benchmark/qrels_v2_a.jsonl` (lokal, gitignored)
- Verdict pass 1/2: `benchmark/verdict_qrels_c.jsonl`, `benchmark/verdict_qrels_d.jsonl`
- Final qrels: `benchmark/qrels.jsonl` + `benchmark/manifest.sha256`
- Final verdict: `benchmark/verdict_qrels.jsonl`
- Pool v2: `benchmark/pool_v2.jsonl` + `benchmark/pool_v2.sha256`;
  provenance `benchmark/pool_v2_meta.jsonl` (tidak di-commit)
- Agreement/adjudikasi v2: `benchmark/kappa.json`, `benchmark/kappa_v2.json`,
  `benchmark/adjudication_v2.jsonl`
- Log konflik final: `benchmark/conflicts.jsonl`, `benchmark/annotation_log.csv`;
  arsip v1.1 di `benchmark/archive/`

## Tool

| Kebutuhan | Tool |
| --- | --- |
| Anotasi relevance/verdict | `tools/annotate.py` |
| Pool v1 / pool v2 | `tools/build_pool.py`, `tools/build_pool_v2.py` |
| Validasi benchmark | `tools/validate_benchmark.py` |
| Split query train/test | `tools/split_queries.py` |
| Evaluasi retrieval | `tools/eval_retrieval.py` |
| Smoke/batch config | `tools/run_config.py` |
| Tabel ringkas run | `tools/summarize_runs.py` |

## Data dan index

File besar tidak di-commit. Bangun ulang dengan `.\scripts\tasks.ps1 corpus`
dan `.\scripts\tasks.ps1 index`; hash acuan ada di
`data/processed/manifest.sha256`. Index tambahan: `indexes/fixed/` dan
`indexes/hierarchical/` dibangun dengan target `passages-fixed` /
`passages-hierarchical` lalu `index-fixed` / `index-hierarchical`.
