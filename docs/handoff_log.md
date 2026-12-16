# Handoff log

> Three lines per block: what is done, what is not done, what the next owner
> must do. Keep this file short; details live in the linked artefacts.

## Week 1 — Block A (Orang A / Vio) — 2026-11-14

- **Selesai:** 5,605 resep di-parse ke `docs.jsonl`; 5,600 dokumen kanonik menjadi 11,266 passage section-aware (350 token, overlap 40); split 70/15/15 seed 42 (train 3,921 / dev 838 / test 846); manifest + SHA-256; index BM25 (title + stopwords, lihat ADR-011) dan dense 384d; smoke 10 query di `docs/w1-a-smoke.json`; 22 unit test lulus; ruff bersih.
- **Belum:** konfirmasi dosen untuk Use Case C (ADR-002); keputusan tim soal akses file besar ke B/C/D; verifikasi apakah index harus dipisah per split (Q3).
- **Berikutnya untuk B:** baca `data/processed/passages.jsonl`, `data/processed/source_register.csv`, dan `data/processed/split.json`; tulis 115 query tanpa memakai passage `test` untuk few-shot/training.

**Commit kode:** `0940e32` — tag `w1-a-ok` menunjuk ke commit evidence terakhir di branch ini.

**Status lengkap:** `docs/handoff/w1-a.md`.

**Artefak:** `data/processed/docs.jsonl` (5,605 baris),
`data/processed/passages.jsonl` (11,266 baris),
`data/processed/source_register.csv` (5,605 baris),
`data/processed/split.json`, `data/processed/manifest.json`,
`data/processed/manifest.sha256`, `data/processed/dedup_log.jsonl` (5 entri),
`indexes/bm25/`, `indexes/dense.npy` (11,266 x 384),
`indexes/dense_meta.parquet`, `indexes/manifest.json`,
`docs/w1-a-smoke.json`, `docs/w1-a-smoke.md`.

**Catatan dedup:** 5 near-duplicate dalam buku yang sama dicatat dan
dikeluarkan dari index; `docs.jsonl` tetap 5,605 baris. Duplikat antar-buku
dipertahankan. Lihat `docs/adr/001-corpus.md` dan `docs/adr/008-chunking.md`.

**Catatan akses:** file besar tidak di-commit. B harus memakai mesin yang sama,
shared drive, atau rebuild. Langkah lengkapnya ada di `docs/handoff/w1-a.md`
bagian **Rebuild di laptop lain**.

## Week 1 — Block B (Orang B) — 2026-11-14

- **Selesai:** benchmark v1 freeze — 115 query (35 easy / 25 multi-hop / 30 temporal / 25 no-evidence), guideline anotasi, tool anotasi blind + pool builder + validator, gold candidate test-only, verifikasi no-evidence 25/25, hash query di `benchmark/queries.sha256`; rebuild korpus/index identik dengan hash A; 33 unit test lulus; ruff bersih.
- **Belum:** pool v1 + qrels pass 1 + metrics library (C); qrels pass 2, κ, adjudikasi, dan `benchmark/manifest.sha256` (D); konfirmasi Q1 (approval dosen) dan Q8 (gate 5.605 vs 5.600).
- **Berikutnya untuk C:** baca `benchmark/guidelines.md`; bangun pool test-only dengan `tools/build_pool.py`; anotasi relevance pass 1 ke `benchmark/qrels_c.jsonl`; jangan mengubah query dan jangan membuka `pool_v1_meta.jsonl`.

**Commit kode:** `6fde121` di branch `feat/w1-b-benchmark` (belum di-merge ke `dev`).

**Status lengkap:** `docs/handoff/w1-b.md`.

**Artefak:** `benchmark/queries.jsonl`, `gold_candidates.jsonl`, `no_evidence_check.csv`, `guidelines.md`, `queries.sha256`, `tools/annotate.py`, `tools/build_pool.py`, `tools/validate_benchmark.py`, `src/recipe_qa/benchmark/`, `tests/unit/test_annotate.py`, `tests/unit/test_benchmark_schema.py`.

## Week 1 — Block C (Orang C) — 2026-11-14

- **Selesai:** pool test-only 1.789 kandidat; qrels relevance pass 1 final 1.789 baris (1.608×0 / 12×1 / 169×2) untuk 115 query; review q009–q115 1.666 baris dengan 3 override; 25 query no-evidence semuanya 0; metrics library (Recall@k, nDCG@k, MRR@k, macro-F1, citation precision/recall, unsupported claim rate); batch verdict tool (`dump`/`fill`/`review`); verdict C pass 1 145/145 klaim (144 SUPPORTED, 0 REFUTED, 1 NOT_ENOUGH_EVIDENCE); actual 11,47 jam; 75 unit test lulus; ruff bersih.
- **Belum:** q048 pool gap (`chocolate-charlotte-russe` tidak ada di pool, hanya satu label 2; q048 c2 = NOT_ENOUGH_EVIDENCE); verdict D pass 2.
- **Berikutnya untuk D:** relevance pass 2 blind ke `benchmark/qrels_d.jsonl` tanpa membuka `qrels_c.jsonl`/`qrels_c_reviewed.jsonl`/`benchmark/work/w1-c-audit-2026-11-14/`; verdict C sudah selesai, lanjut verdict pass 2 blind dengan `tools/review_verdicts.py` (`dump`/`fill`/`review`, `--annotator D`); hitung κ dan adjudikasi.

**Commit kode:** `79dd9fb` di branch `feat/w1-c-qrels-metrics`.

**Status lengkap:** `docs/handoff/w1-c.md`.

**Artefak final:** `benchmark/qrels_c.jsonl` (1.789 baris), `benchmark/qrels_c.sha256`, `benchmark/verdict_qrels_c.jsonl` (145 klaim), `tools/review_preannotation.py`, `tools/finalize_qrels.py`, `tools/review_verdicts.py`, `src/recipe_qa/benchmark/review.py`, `src/recipe_qa/benchmark/finalize.py`, `src/recipe_qa/benchmark/verdict_review.py`, `src/recipe_qa/eval/metrics/`, `tests/unit/test_review.py`, `test_finalize.py`, `test_verdict_review.py`, `test_metrics_retrieval.py`, `test_metrics_claims.py`.

**Arsip lokal (tidak di-commit):** `benchmark/work/w1-c-audit-2026-11-14/` berisi draft LLM, reviewed, backup manual, prompt/answer verdict, pool, dan `SHA256SUMS.txt`.

## Week 1 — Block D (Orang D) — 2026-11-18

- **Selesai:** relevance pass 2 1.789 baris; verdict pass 2 145/145 klaim; κ relevance 0.9607 dan verdict 0.4983; 13 konflik relevance + 1 konflik verdict diadjudikasi; annotation log 14 baris; benchmark frozen (`benchmark/qrels.jsonl`, `benchmark/verdict_qrels.jsonl`, `benchmark/test_docs.txt`, `benchmark/manifest.sha256`); `validate_benchmark.py --strict` valid; 100 test lulus; ruff bersih.
- **Belum:** merge D ke `dev`; actual hours tidak dilacak; q048 tetap partial multi-hop (hanya satu relevance-2); pass 2 D AI-assisted, bukan human inter-annotator murni.
- **Berikutnya:** review commit D, merge ke `dev`, lalu pakai benchmark frozen untuk Week 2; pertimbangkan human re-annotation jika rubrik membutuhkan human κ, dan backfill q048 jika B/C setuju.
- **Catatan:** relevance dan verdict D disusun dengan bantuan AI; lihat deviasi di `reports/week1.md`.

**Commit kode:** `f0a436d` di branch `feat/w1-d-pass2`; sudah di-push ke `origin/feat/w1-d-pass2`.

**Status lengkap:** `reports/week1.md`.

**Artefak final:** `benchmark/qrels_d.jsonl`, `benchmark/verdict_qrels_d.jsonl`, `benchmark/kappa.json`, `benchmark/conflicts.jsonl`, `benchmark/adjudication.jsonl`, `benchmark/annotation_log.csv`, `benchmark/qrels.jsonl`, `benchmark/verdict_qrels.jsonl`, `benchmark/test_docs.txt`, `benchmark/manifest.sha256`, `tools/compute_agreement.py`, `tools/adjudicate.py`, `tools/finalize_benchmark.py`, `tests/unit/test_agreement.py`, `tests/unit/test_adjudication.py`, `tests/unit/test_answer_sheet.py`, `reports/week1.md`.

## Week 1 — Revisi v1.1 (Orang A / Vio) — 2026-11-19

- **Selesai:** adjudikasi ulang 14 konflik oleh A, blind ke keputusan lama — 12 sama, 2 berubah (`q083` x2, `0` → `1`); sensus 183 item non-zero — 181 dipertahankan, 2 dikoreksi; klarifikasi §6 (relevance per passage/per klaim) ditulis di `benchmark/guidelines.md` v1.1; artefak baru `benchmark/adjudication_v1_1.jsonl`, `benchmark/audit_v1_1.jsonl`, `benchmark/audit_v1_1_summary.json`, `benchmark/changes_v1_1.jsonl`, `tools/audit_qrels.py`; manifest di-regenerate; `validate_benchmark.py --strict` valid.
- **Alasan:** D tidak yakin dengan pass 2-nya sendiri. Guideline §13 meminta adjudikasi pihak ketiga, tetapi D yang memutus konflik C vs D, dan 12 dari 13 keputusan jatuh ke label C. κ pool penuh (0.9607) juga menyesatkan karena 1.606 dari 1.789 item bernilai `0`.
- **Belum:** dua item yang berubah belum di-spot-check manusia; pass ketiga penuh (1.789 item) tidak dilakukan; qrels v2 dengan 3 anotator belum dimulai; `benchmark/kappa.json` masih berisi κ C vs D pada pool penuh, belum κ subset 183 item (0.6333).
- **Berikutnya:** B/C/D meninjau klarifikasi §6. Kalau setuju, pakai qrels v1.1 untuk evaluasi Week 2; kalau tidak, kembalikan label satu per satu lewat `benchmark/changes_v1_1.jsonl`. Untuk qrels v2, anotasi dilakukan 3 orang (C, D, A) dengan Fleiss κ + adjudikasi sisa seri.

**Status lengkap:** bagian **v1.1** di `reports/week1.md`.

**Commit:** tag `benchmark-v1.1` (lokal; belum di-push).

**Artefak v1.1:** `benchmark/guidelines.md`, `benchmark/adjudication_v1_1.jsonl`, `benchmark/audit_v1_1.jsonl`, `benchmark/audit_v1_1_summary.json`, `benchmark/changes_v1_1.jsonl`, `benchmark/qrels.jsonl`, `benchmark/manifest.sha256`, `tools/audit_qrels.py`, `reports/week1.md`.

## Week 2 — Block A (Orang A / Vio) — 2026-11-19

- **Selesai:** B2 (dense + fixed chunk + top-5) dan B3 (BM25 + dense + RRF + reranker + filter) berjalan end-to-end sampai JSON answer; A1 tiga index (section 11.266, fixed 5.738, hierarchical 37.754 passage); A2 empat config retrieval; prompt registry B0/B1 + config equality; 120 unit test lulus; ruff bersih. Smoke: B0/B2/B3 schema-valid; A2 10 query hybrid+rerank Recall@10 0.80 vs dense 0.45.
- **Belum:** evaluasi penuh B2/B3/A2 dan Gate 2 (itu B/C/D); reranker q001 perlu diperiksa; B2 belum memakai filter/title; kualitas jawaban generator belum diaudit manusia; config B1 vs B2 berbeda juga di `prompt.few_shot` (deviasi pragmatis, lihat handoff).
- **Berikutnya untuk B:** jalankan smoke B0/B1, evaluasi B2/B3 di dev, evaluasi A2 dengan **qrels v1.1**, lalu isi `reports/b2b3_dev.md` dan `reports/a2_dev.md`. C mengevaluasi A1; D menyiapkan qrels v2 + error taxonomy.

**Branch:** `feat/w2-a-retrieval` (w2-a). **Commit:** `bf77125`. **Status lengkap:** `docs/handoff/w2-a.md`.

**Status merge:** branch ini **belum di-merge** ke `dev`/`main`; B harus pull branch ini atau merge ke `dev` dulu.

**Config equality:** test `tests/unit/test_config_equality.py` mengizinkan `prompt.few_shot` pada B1 vs B2; lihat test sebelum mengubah config.

**Artefak:** `src/recipe_qa/retrieval/`, `src/recipe_qa/pipeline/`, `src/recipe_qa/generation/`, `configs/b0.yaml`–`configs/b3.yaml`, `configs/retrieval_*.yaml`, `prompts/registry/structured_v1.yaml`, `prompts/examples.jsonl`, `indexes/fixed/`, `indexes/hierarchical/`, `data/processed/passages_fixed.jsonl`, `data/processed/passages_hierarchical.jsonl`.

## Week 2 — Block B (Orang B) — 2026-11-19

- **Selesai:** smoke B0/B1 20 query (B0 20/20 schema valid, B1 18/20); A2 penuh 115 query dengan qrels v1.1 (dense 0,3019; BM25 0,3917; hybrid 0,4324; hybrid+rerank+filter 0,7120; rerank tanpa filter 0,4102); evaluasi B2/B3 (B2 passage 0 secara struktural, doc recall 0,2889; B3 passage 0,7120, doc 0,7833); pool v2 2.237 kandidat / 448 baru / median 19 per query; tool `eval_retrieval.py`, `run_config.py`, `build_pool_v2.py`, coverage metrics; guidelines v1.2; laporan A2 dan B2/B3; 127 test lulus, ruff bersih, validator lulus.
- **Belum:** Gate 2 passage-level (B2 butuh qrels fixed); qrels v2 dan anotasi 448 kandidat baru ada di C/D; dev query set terpisah (Q10); keputusan 2 vs 3 anotator (Q12).
- **Berikutnya untuk C:** seed `benchmark/qrels.jsonl` ke `qrels_v2_c.jsonl`, lalu anotasi 448 kandidat baru dari `benchmark/pool_v2.jsonl` dengan `--passages data/processed/passages.jsonl data/processed/passages_fixed.jsonl`; jangan membuka `pool_v2_meta.jsonl`.

**Branch:** `feat/w2-b-eval-pool`. **Status lengkap:** `docs/handoff/w2-b.md`.

**Gate 2:** qrels v2 belum; Recall@10 B3 > B2 lulus di doc-level (0,7833 > 0,2889), passage-level menunggu qrels v2.

**Artefak:** `reports/a2_dev.md`, `reports/b2b3_dev.md`, `benchmark/pool_v2.jsonl`, `benchmark/pool_v2.sha256`, `benchmark/guidelines.md` v1.2, `tools/eval_retrieval.py`, `tools/run_config.py`, `tools/build_pool_v2.py`, `tools/summarize_runs.py`, `src/recipe_qa/benchmark/pool_v2.py`, `src/recipe_qa/eval/metrics/coverage.py`, `artifacts/runs/` (lokal).

## Week 2 - Block C (Orang C) - 2026-11-22

- **Selesai:** qrels v2 pass 1 - 448/448 kandidat baru direview (LLM preannotation + 100% human review, 5 override), `qrels_v2_c.jsonl` 2.237 baris/115 query (SHA-256 `6523382a21df...`); A1 tiga chunking dengan dense-only - doc recall@10 fixed 0,3889, section 0,3500, hierarchical 0,5778; section passage R@10 0,3019; `reports/a1_dev.md`; 130 test lulus, ruff bersih, validator v1.1 lulus.
- **Belum:** audit provenance verdict C 145 klaim; Q12 (2 vs 3 anotator) belum diputuskan; q048 warning multi-hop 3 relevance-2 dalam 1 dokumen diterima sebagai known pool gap; qrels v2 belum diadjudikasi D.
- **Berikutnya untuk D:** jangan buka `qrels_v2_c.jsonl`/reviewed/draft sebelum pass 2; seed `benchmark/qrels.jsonl` v1.1 ke `qrels_v2_d.jsonl`, anotasi 448 kandidat baru blind, hitung agreement, adjudikasi, freeze qrels v2, lalu rerun A1/B2/B3 dan tutup Gate 2.

**Branch:** `feat/w2-c-qrels-v2-a1`. **Status lengkap:** `docs/handoff/w2-c.md`.

**Artefak:** `benchmark/qrels_v2_c.jsonl` (commit; jangan dibuka D sebelum pass 2), `benchmark/qrels_v2_c.sha256`, `benchmark/work/w2-c/` (lokal), `reports/a1_dev.md`, `configs/a1_*.yaml`, `tools/a1_context_stats.py`, `artifacts/runs/a1_*.json` (lokal), `tools/finalize_qrels_v2.py`, `tools/export_preannotation.py`, `tools/import_preannotation.py`, `src/recipe_qa/benchmark/preannotation.py`, `tests/unit/test_preannotation.py`.

## Week 2 - Block D (Orang D) - 2026-11-24

- **Selesai:** qrels v2 pass 2 - 448/448 kandidat baru; A final 448/448; C/D kappa 0.9629 (6 konflik); Fleiss A/C/D 0.9223; 1 tie q013 diputuskan final 1; verdict C/D kappa 0.4983, q048 final REFUTED; qrels v2 frozen 2.237 baris (label 0=1955, 1=38, 2=244), verdict 145 (SUPPORTED=144, REFUTED=1); manifest dan test_docs di-regenerate; B3 R@10 0.5369 vs B2 0.1515; Gate 2 lulus; error taxonomy final 162 kegagalan/83 query (E1=134, E2=6, E3=14, E5=8; E4=0; E6-E8 NE); spot-check 5 no-evidence; A1 v2 tiga mode; 139 test lulus, ruff bersih, validator strict valid.
- **Belum:** E6-E8 sengaja Not Evaluated; E3/E5 hanya sampel 24 query generation; A1 hierarchical passage-level tidak valid secara struktural; audit provenance verdict C (145 klaim) masih C-owned; branch belum di-push.
- **Berikutnya untuk A:** pakai qrels v2 dan `artifacts/runs/retrieval_b3_v2.json` untuk test B0-B3; jangan tuning pada 115 query test; jangan ubah query/qrels tanpa versi baru.
- **Catatan:** `benchmark/pool_v1.jsonl` hanya 1.789 key; finalisasi wajib memakai `benchmark/pool_v2.jsonl`. Keputusan relevance lama di `benchmark/adjudication.jsonl` tidak dipakai lagi setelah majority A/C/D; keputusan aktif ada di `benchmark/adjudication_v2.jsonl`.

**Branch:** `feat/w2-d-finalize-qrels-v2`. **Commit:** `0497de8` (qrels/tooling) dan `c674d28` (taxonomy/A1 v2); commit dokumentasi adalah HEAD branch.

**Artefak final:** `benchmark/qrels.jsonl` (SHA-256 `8ed07e8e...`), `benchmark/verdict_qrels.jsonl` (SHA-256 `b86d1d39...`), `benchmark/manifest.sha256`, `benchmark/archive/`, `benchmark/kappa_v2.json`, `benchmark/adjudication_v2.jsonl`, `benchmark/no_evidence_spotcheck_v2.csv`, `error_analysis.csv`, `docs/error_taxonomy.md`, `reports/a1_dev.md`, `reports/b2b3_dev.md`, `artifacts/runs/retrieval_b2_v2.json`, `artifacts/runs/retrieval_b3_v2.json` (lokal), `docs/handoff/w2-d.md`.

## Week 3 - P0 Grounding Gate (Orang D) - 2026-11-25

- **Selesai:** prioritas P0 error taxonomy - verifier NLI per klaim (`cross-encoder/nli-deberta-v3-base`, threshold 0.5), claim splitting, repair JSON, kebijakan drop/abstain, metadata verifikasi di pipeline; sufficiency gate diimplementasikan tetapi dimatikan karena belum terkalibrasi; config `a3_verify` (verifier-only) dan `a3_verify_suff` (eksperimen); 161 test lulus, ruff bersih, validator v2 valid.
- **Belum:** kalibrasi NLI/τ di dev (dev set belum ada, Q10); A3 penuh 115 query; sufficiency masih over-abstain (easy 17/35, multi-hop 23/25, temporal 27/30); residual `q071` (entity swap) butuh planner; `keep_refuted=false` membuang klaim REFUTED.
- **Berikutnya untuk A/B:** buat dev query+label, bekukan baseline B0-B3 test seed 1, lalu kalibrasi threshold dan lanjut planner/E1.
- **Bukti sample:** 6/6 no-evidence abstain (baseline 0/6); 24 query generation audit -> 21/22 error diblokir, `q021` benar dipertahankan, `q060` NE jadi abstain `format_error`; latency p50 29,2 s / p95 55,2 s.

**Artefak:** `src/recipe_qa/verify/`, `src/recipe_qa/generation/generate.py`, `src/recipe_qa/pipeline/common.py`, `tools/run_config.py`, `configs/a3_verify.yaml`, `configs/a3_verify_suff.yaml`, `tests/unit/test_verify_*.py`, `tests/unit/test_generation_repair.py`, `tests/unit/test_pipeline_verify.py`, `reports/a3_verify_dev.md`, `docs/handoff/w3-notes.md`, `artifacts/runs/a3_verify_*` (lokal).

## Week 3 - Block A (Orang A) - 2026-11-25

- **Selesai:** baseline B0-B3 test seed 1 lengkap 115 query/config (`reports/b0_b3_test_s1.md`); planner rule + LLM (`planner_v1`) dengan validasi JSON dan fallback rule; retry maks. 2 berbasis `retry.min_sufficiency`; integrasi B4 (`planner -> retrieve -> retry -> sufficiency -> generate -> verify`) dengan metadata `plan`/`retry`; `configs/b4.yaml`, `configs/b4_calib.yaml`; tool kalibrasi τ (`tools/calibrate_sufficiency.py`); 188 test lulus, ruff bersih.
- **Baseline:** B0 schema 107/115 (p50 14,7 s), B1 108/115 (13,9 s), B2 113/115 (20,9 s), B3 103/115 (20,9 s, p95 39,3 s). Artefak di `artifacts/runs/b0-test-s1/`..`b3-test-s1/`.
- **B4 smoke:** `q061` dan `q036` berjalan; plan/retry terisi; keduanya abstain (satu `format_error`). `q021` menghasilkan jawaban valid, 1 klaim SUPPORTED, tidak abstain. Planner LLM 0.5B sering tidak layak; fallback rule-based dipakai. Ini smoke integrasi, bukan evaluasi.
- **Belum:** dev query+label (Q10) sehingga τ/NLI belum dikalibrasi; B4 20 query dev; A3/A4 penuh; B4 test seed 1 (D); kualitas planner LLM dan abstain B4 belum dievaluasi.
- **Status A-only:** langkah 1-5 selesai; langkah 6-8 menunggu dev set frozen dari B/C/D. A tidak menulis query/label dev.
- **Berikutnya untuk B/D:** pakai `reports/b0_b3_test_s1.md` sebagai baseline; siapkan dev set; kalibrasi τ/NLI di dev; jalankan B4 test hanya setelah konfigurasi dibekukan. Jangan tuning di 115 query test.

**Branch:** `feat/w3-p0-grounding` (`9edf55b`) -> `feat/w3-a-planner-b4` (`92d1452`, follow-up `53939a1`). **Status:** belum di-push/merge.

**Artefak:** `src/recipe_qa/pipeline/{planner,retry,b4}.py`, `src/recipe_qa/eval/sufficiency_calibration.py`, `tools/calibrate_sufficiency.py`, `configs/b4.yaml`, `configs/b4_calib.yaml`, `prompts/registry/planner_v1.yaml`, `reports/b0_b3_test_s1.md`, `tests/unit/test_{planner,retry,pipeline_planner_retry,sufficiency_calibration}.py`, `artifacts/runs/b0-test-s1/`..`b4-smoke/` (lokal).

## Week 3 - Master Handoff A/B/C/D - 2026-11-26

- **Dokumen lengkap:** `docs/handoff/w3.md`.
- **Mapping:** A = Lois, B = Anin, C = Dhea, D = Vio.
- **Keputusan:** Lois adjudikasi dev; Dhea mengirim adapter via Google Drive; tugas A tetap dikerjakan Lois.
- **Status:** base `w3-base-a2` siap (instruksi branch ada di handoff); dev set belum ada; tag `w3-dev-frozen` dan `w3-config-frozen` belum dibuat.
- **Urutan:** Lois base -> Anin query dev -> Dhea/Vio label -> Lois adjudikasi/freeze -> Lois tau + Anin NLI -> config freeze -> Vio test/A3/A6 -> Gate 3.
- **Peringatan:** orang keempat (Vio/D) wajib melapor ke grup Lois/Anin/Vio setelah test B4/B5, A3/A4/A6, dan 3 seed selesai; jangan menunggu Gate 3.

## Week 3 - Block B (Orang B) - 2026-11-26

- **Selesai:** split query 65 train / 50 test (cluster-aware, 0 gold-doc overlap; easy 20/15, multi-hop 14/11, temporal 17/13, no-evidence 14/11) di `benchmark/query_split.json` + `queries_train.jsonl` / `queries_test.jsonl`; tool `tools/split_queries.py`; 6 unit test baru (termasuk reproduksibilitas split); 194 test lulus, ruff bersih. Dev 24 query dibatalkan karena requirement baru.
- **Belum:** split belum di-review/di-tag A; baseline B0-B3 masih dihitung pada 115 query; `reports/verifier_calibration.md`, `reports/b4_dev.md`, `verify/citations.py`, `verify/temporal.py`, `pipeline/abstain.py` belum ada.
- **Berikutnya untuk A:** review + tag split, jalankan ulang B0-B3 pada 50 test, revisi `docs/handoff/w3.md` §5; untuk C/D: tidak ada branch label dev, lanjut LoRA/prep.

**Branch:** `feat/w3-b-dev` (dari `w3-base-a2`). **Artefak:** `benchmark/query_split.json`, `benchmark/queries_train.jsonl` (SHA-256 `9d000d51...`), `benchmark/queries_test.jsonl` (SHA-256 `08f4e3fa...`), `tools/split_queries.py`, `src/recipe_qa/benchmark/query_split.py`, `tests/unit/test_query_split.py`, `docs/handoff/w3-b.md`, `benchmark/guidelines.md` v2.1.

## Week 3 - Block A - Revisi split 65/50 - 2026-11-26

- **Keputusan:** dev 24 query dibatalkan. 115 query beku dipecah menjadi 65 train (kalibrasi) dan 50 test (angka final) pada level query, cluster-aware (0 gold-doc overlap, seed 42). Artefak: `benchmark/query_split.json`, `benchmark/queries_train.jsonl` (65), `benchmark/queries_test.jsonl` (50).
- **Dampak A:** baseline B0-B3 115 query menjadi development evaluation; A harus merge split, review + tag `w3-query-split`, rerun baseline di test-50, kalibrasi tau di train-65, lalu config freeze (`w3-config-frozen`) sebelum B4 test-50.
- **Guardrail baru:** kalibrasi hanya train-65; test-50 hanya angka final; passage gold milik 65 query train tetap `split=test` sehingga tidak boleh dipakai sebagai teks training LoRA.
- **Handoff diperbarui:** `docs/handoff/w3.md`, `docs/handoff/w3-notes.md`. Dev set, branch label dev, dan tag `w3-dev-frozen` dihapus dari alur.

## Week 3 - Block A - Calibration dan config freeze - 2026-11-26

- **Selesai:** baseline B0-B3 test-50 (`reports/b0_b3_test50_s1.md`; B0/B1 schema 0,94, B2 1,00, B3 0,86); kalibrasi tau train-65 (`reports/sufficiency_calibration_train65.md`; tau 0,17, balanced accuracy 0,8305); config freeze `configs/b4.yaml` dengan `premise_context: true`, `abstain.sufficiency: true` (tau 0,17), citation/temporal gate aktif; `configs/b4_calib.yaml` dipin ke setting pra-freeze; tag `w3-config-frozen` (commit `a6b7a26`); B4 final test-50 (`reports/b4_test50.md`; schema 49/50, abstain 39/50, p50 43,4 s, p95 82,0 s); 197 test lulus, ruff bersih.
- **Belum:** B5/A4 menunggu adapter C; A3/A6 menunggu D; `reports/b4_train65.md` milik B; false confident verdict `q099` (no-evidence) dan residual temporal `q062` belum diperbaiki.
- **Berikutnya untuk B:** tulis `reports/b4_train65.md` dari run train-65 tanpa run duplikat. **Untuk D:** mulai A3/A6 dari `w3-config-frozen`; test-50 B4 sudah tersedia. **Untuk C:** lanjut LoRA/B5; test-50 B5 setelah adapter siap.

**Branch:** `feat/w3-a-calibration`. **Artefak:** `reports/b0_b3_test50_s1.md`, `reports/sufficiency_calibration_train65.md`, `reports/b4_test50.md`, `configs/b4.yaml`, `configs/b4_calib.yaml`, `tests/unit/test_config_equality.py`, `docs/handoff/w3.md`.

## Week 3 - Catatan post-freeze untuk B/C/D - 2026-11-26

- **Selesai:** `docs/handoff/w3.md` §16 dan ringkasan di `docs/handoff/w3-notes.md`; berisi guardrail post-freeze, tugas B/C/D, temuan B4 test-50 (`q099`, `q062`, abstain 78%), dan keputusan terbuka.
- **Belum:** keputusan sumber `reports/b4_train65.md`, hash split di manifest, dan ACC Q13.
- **Berikutnya:** B/C/D fetch tag `w3-config-frozen` dan branch dari situ; jangan memakai `w3-base-a3` sebagai base kode.

## Week 3 - Block A - Sync tag, integration, artefak test-50 - 2026-11-28

- **Selesai:** tag `w3-config-frozen` di-push & terverifikasi (`ca35609` -> commit `a6b7a26`); `configs/b4.yaml` SHA-256 `57339e7b6b4a9d06630f26d7485d80d7fc2e5469c1fe5ab35831b240029c6a44`; `feat/w3-integration` sinkron ke `b8a50e7` (frozen config + `reports/b4_test50.md`); artefak `b4-test50-s1` + `SHA256SUMS.txt` dibagikan via Drive (link di `docs/handoff/w3.md` section 16.0); B4 final train-65 dijalankan (`artifacts/runs/b4-train65-s1/`; 65 query, schema 61/65, abstain 48/65; `results.jsonl` SHA-256 `8db0f7dc3132dacceb1ee7dbdaf429e92a06e329617e60024d49cb99d28a299c`) dan di-upload ke Drive (link di `docs/handoff/w3.md` section 16.0).
- **Belum:** `reports/b4_train65.md` (B); keputusan bug `verify_claims`/`sufficiency` (fix + re-freeze `w3-config-frozen-r2` vs known limitation).
- **Berikutnya:** B tulis `b4_train65.md` dari artefak Drive; B audit q099/q062 dari artefak test-50.

## Week 3 - Block C/Dhea - handoff eksekusi one-pass Week 3 - 2026-11-29

- **Dokumen:** `docs/handoff/w3-week3-execution.md`.
- **Prinsip:** setiap orang kerja sekali, handoff sekali, urutan `Dhea -> Anin -> Lois -> Vio`; test-50 setelah freeze.
- **Isi:** definisi selesai, posisi saat ini, format handoff per stage, branch/ambil/push, detail Stage 1-4, gap coverage, checklist Week 3, guardrail, fallback.
- **Catatan:** Vio menjadi final tag dengan approval Lois karena Lois sudah bekerja di Stage 3; jika tidak disetujui, Lois harus bekerja dua kali.
- **Status:** dokumen lokal; belum commit/push.

## Week 3 - Block C/Dhea - revisi handoff one-pass - 2026-11-29

- **Dokumen:** `docs/handoff/w3-week3-execution.md` direvisi berdasarkan review repo.
- **Perbaikan blocking:** tag final hanya di `feat/w3-integration` (Vio merge/tag dengan approval Lois); test-50 memakai `configs/b5_final.yaml` + hash; B4 train-65 diulang di r2; adapter v3 lewat Drive + SHA, bukan Git.
- **Keputusan:** tau diusulkan Anin dan di-ACC Lois; kalibrasi pakai verifier-off/full trace; cek `retry.min_sufficiency`.
- **Aturan baru:** branch ter-push + handoff tertulis = stage berikutnya lanjut walau acceptance gagal; kegagalan ditulis negative result.
- **Koreksi fakta:** `feat/w3-c-b5-diag` belum di origin; q005 bukan retrieval miss (rank 8/10); config/dataset v3 belum ada.
- **Status:** belum commit/push.

## Week 3 - Block C/Dhea - revisi final handoff one-pass - 2026-11-29

- **Dokumen:** `docs/handoff/w3-week3-execution.md` direvisi final.
- **Stage 1 dipecah:** 1a deterministik (diagnostic, planner split, retrieval/prompt, `b5_final.yaml` adapter v2) -> handoff ke Anin; 1b riset dataset/adapter v3, tidak memblokir Anin, hasilnya di-ACC Lois sebelum freeze.
- **Stage 2 acceptance:** tidak menyentuh test-50; bukti q099/q062 lewat unit test sintetis. Verifikasi q062/q099 sebenarnya dipindah ke Lois Stage 3.4 B4 test-50.
- **Perbaikan kecil:** q010 boleh abstain; hash adapter via manifest; G-45-G-47 didefinisikan; ablasi dihitung config berbeda; `b4_train65.md` tidak ditimpa, run r2 ditambahkan sebagai bagian baru; Vio verifikasi ulang hash `b5_final.yaml`.
- **Tau:** Anin mengusulkan, Lois ACC; B4 train-65 verifier-only Stage 2 tetap disimpan sebagai matched evidence.
- **Status:** belum commit/push.

## Week 3 - Block C/Dhea - revisi final 2 handoff - 2026-11-29

- **1b:** boleh sentuh `src/recipe_qa/training/`, `train/`, satu field `model.adapter`; tidak boleh pipeline/verify/generation/prompts/configs/b4.
- **Verifier-only:** gate split harus refactor murni atau `abstain.gate: legacy`; run 2.3 memakai legacy + tau 0,17.
- **Citation gate:** T3 ditutup sebagai accepted no-op untuk Week 3; perbaikan per-claim citation jadi run terpisah + ACC.
- **B4 train-65:** satu file `b4_train65.md` untuk semua era; `b4_train65_verifier.md` dihapus; `verifier_fix_train65.md` untuk analisis.
- **Tambahan:** 1b merge sebelum 3.3 kalau datang setelah 3.1; Stage 3 adapter hash = adapter yang dipakai `b5_final`; Stage 4 catat approval Lois; definisi selesai tambah `verifier_fix_train65.md`.
- **Status:** belum commit/push.

## Week 3 - Block C/Dhea - Stage 1a hasil - 2026-11-29

- **Branch:** `feat/w3-c-b5-diag`; handoff `docs/handoff/w3-stage1a-dhea.md`; report `reports/b5_diagnostic_stage1a.md`.
- **Run A:** `b5_rule` (rule planner, sufficiency on) -> 65/65 abstain; `not_specified` 26, `no_recipe` 32, `out_of_period` 7; verification 0.
- **Run B:** `b5_rule_nosuff` (rule planner, sufficiency off) -> 65/65 abstain; `no_recipe` 52, `out_of_period` 13; verification 0.
- **Kesimpulan:** planner dan sufficiency bukan penyebab utama; adapter v2 answer generator selalu abstain. Adapter v2 tidak layak untuk `b5_final.yaml`.
- **Next:** Stage 1b dataset v3 + adapter v3 wajib; Anin boleh mulai unit test verifier/B4, B5 menunggu adapter v3; test-50 belum.
- **Status:** config/report/handoff akan di-commit + push.

## Week 3 - Block C/Dhea - dataset v3 dibangun - 2026-11-29

- **Dataset v3:** 700 contoh, 9 kind (ingredients 140, directions 140, metadata 80, duration 80, quantity 60, multi_hop 60, temporal 60, no_recipe 40, out_of_period 40), 6 template per kind.
- **SHA-256:** `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`.
- **Audit:** 0 passage test, 0 passage 1824, 0 query benchmark, 0 target invalid; evidence 2 passage untuk seluruh contoh; unique docs 309.
- **File:** `train/dataset_v3.jsonl`, `train/dataset_v3.sha256`, `train/dataset_v3_audit.json`, `reports/b5_dataset_v3.md`.
- **Builder/test:** `train/build_dataset_v3.py`, `src/recipe_qa/training/dataset_v3.py`, `tests/unit/test_lora_dataset_v3.py`.
- **Validasi:** full pytest lulus, ruff bersih, benchmark valid.
- **Next:** train adapter v3 (`train/lora_config_v3.yaml` -> `train/adapter_v3`), lalu B5 train-65/OOD v3.

## Week 3 - Block C/Dhea - adapter v3 dan B5 negative result - 2026-11-29

- **Training v3:** 53 step, 418/110, 10.004,5 s, peak 2.790 MB, eval loss 0.0658 -> 0.0344; adapter SHA-256 `44a1e6b9...`.
- **B5 v3 k10:** 65/65 schema valid, 57/65 abstain, 8 non-abstain.
- **B5 v3 k3:** 65/65 schema valid, 53/65 abstain, 12 non-abstain; varian v3 terbaik.
- **B5 v3 rule k10:** 59/65 abstain, 6 non-abstain.
- **B4 baseline:** 48/65 abstain, 17 non-abstain; tetap baseline utama.
- **Kegagalan:** q003 out_of_period, q010/q021 salah, q043 hilang saat k3, planner masih `"q"`.
- **Keputusan:** B5 v3 = negative result/candidate; jangan test-50; jangan klaim final; B4 baseline utama.
- **Handoff:** `docs/handoff/w3-stage1a-dhea.md`, `docs/handoff/w3-stage1b-dhea.md`, `docs/handoff/w3-c-final-handoff.md`; report `reports/b5_train65.md`.
- **Package v3:** `w3-c-adapter-v3/`; Drive: https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing.

## Week 3 - Block A/Lois - Stage 3 r2 - 2026-11-30

- **Selesai:** merge Dhea `9a9b372` + Anin `18d4b1e` ke `feat/w3-integration` (tanpa konflik); fix CRLF `train/dataset_v3*` lewat `.gitattributes` (dataset v3 kembali `cb051765...`); `abstain.gate: split` + `abstain.coverage_threshold: 0.20` di `b4.yaml`/`b5.yaml`/`b5_final.yaml`; pytest, ruff, validator benchmark lulus; tag `w3-config-frozen-r2` (commit `bd9f76e`) di-push; B4 train-65 r2 (schema 62/65, abstain 54/65; `q101` schema valid) dan B4 test-50 r2 (schema 49/50, abstain 44/50; 5 flip verifikasi; `q062`/`q099` fixed); laporan dan handoff diperbarui.
- **Belum:** B5 test-50 (butuh adapter v3 dari Drive), A3/A4/A6, 3 seed subset, tag `w3-test-s1`/`w3-gate3` (menunggu Vio + approval Lois).
- **Berikutnya untuk Vio:** branch dari `w3-config-frozen-r2`, jalankan B4/B5 test-50 resmi dengan hash config dan adapter yang dicatat, jangan tuning, lalu lapor ke grup.

**Config hashes:** `b4` `744ea676...`, `b5` `704b2f21...`, `b5_final` `2ea650ff...`. **Artefak:** `b4-train65-s1-r2` (results `18d2e0b1...`), `b4-test50-s1-r2` (results `d1864151...`). **Handoff detail:** `docs/handoff/w3-stage3-lois.md`.

## Week 3 - Block A/Lois - Stage 3 r2 docs sync - 2026-11-30

- **Selesai:** ACC gate split/coverage 0.20 dicatat di `verifier_fix_train65.md`; hash `b5_final` r2 `2ea650ff...` disinkronkan; status/acceptance Stage 3 di execution handoff diperbarui; adapter v3 diverifikasi Lois dari package lokal (14/14 manifest OK; `adapter_model.safetensors` = `44a1e6b9...`); folder package masuk `.gitignore`.
- **Belum:** B5 test-50, A3/A4/A6, 3 seed, tag final (Vio).
- **Berikutnya untuk Vio:** re-verify adapter dari Drive sebelum B5; jangan tuning test-50.

## Week 3 - Block D/Vio - Stage 4 test-50 + ablasi - 2026-11-30

- **Branch:** `feat/w3-d-stage4-vio`, base `w3-config-frozen-r2` (`bd9f76e`), merge integration sampai `5ddb1d9`.
- **Verifikasi:** hash `b4`/`b5`/`b5_final` cocok; adapter v3 14/14 manifest + `44a1e6b9...`; dataset v3 `cb051765...`; pytest 263 lulus, ruff bersih sebelum run.
- **B4 test-50 resmi:** schema 49/50, abstain 44, verifikasi 31 query (6 supported / 14 refuted / 32 dropped / 25 abstain), p50 69.083,8 ms; artefak `b4-test50-s1-vio`.
- **B5 test-50:** schema 50/50, abstain 42, verifikasi 16 query (8/8/12/8), p50 45.473,0 ms; menjawab 8 query; no-evidence 0/11; retrieval lebih rendah dari B4 (R@10 0,4021 vs 0,4897); residual `q062` salah, `q063` "Yes.".
- **A3 off/on:** off schema 47, abstain 21, 3 format error, menjawab `q104` (false no-evidence); on memblokir `q104`/`q062` tetapi coverage turun.
- **A4:** memakai artefak B5 karena `b5_final` = B4 + adapter; tidak ada run duplikat; adapter menaikkan schema/coverage tetapi menurunkan retrieval.
- **A6:** adaptive identik B4; fixed schema 48, abstain 43, R@10 0,5171, p50 25.601,5 ms, tetapi format error `q057`/`q060` dan `q028` meragukan.
- **3 seed subset:** 20 query (5 terendah per slice, dikunci sebelum run); B4 schema [19,20,20], abstain [19,17,17]; B5 schema [20,20,20], abstain [16,16,16]; seed 1 subset identik dengan potongan run penuh (determinisme).
- **Reports:** `b5_test50.md`, `a3_test50.md`, `a4_test50.md`, `a6_test50.md`, `seed_variance_test50.md`; index + Gate 3 checklist + contribution matrix diperbarui.
- **Belum:** approval Lois, merge ke `feat/w3-integration`, tag `w3-test-s1`/`w3-gate3`, push.
- **Blocker:** tidak ada blocker teknis; tag final menunggu approval Lois dan konfirmasi user.
- **Lokal/gitignored:** semua `artifacts/runs/*-vio`, `analysis-test50-vio.json`, subset files, adapter.

## Week 3 - Block C/Dhea - B5 r2 train-65 - 2026-12-03

- **Branch:** `feat/w3-integration`; config r2 memakai `abstain.gate: split`, coverage 0.20, tau 0.17, NLI 0.5, seed 1.
- **B4 r2:** schema 62/65, abstain 54/65, menjawab 11, verifikasi 38 query (11 supported / 18 refuted).
- **B5 v2 r2:** schema 65/65, abstain 65/65, menjawab 0.
- **B5 v3 k10 r2:** schema 65/65, abstain 61/65, menjawab 4, verifikasi 11 query (4 supported / 6 refuted).
- **B5 v3 k3 r2:** schema 65/65, abstain 59/65, menjawab 6, verifikasi 16 query (6 supported / 3 refuted).
- **Keputusan:** B5 tetap negative/candidate; B4 tetap baseline utama; `k3` adalah varian retrieval, bukan B5 utama; akurasi jawaban belum dihitung.
- **Config:** `b4` `744ea676...`; `b5` `704b2f21...`; `b5_final` `2ea650ff...`; `b5_final_k3_r2` `d4e1b9d1...`.
- **Artefak:** `artifacts/runs/b5-train65-s1-r2-{v2,k10,k3}/`; hash results/summary tercatat di `reports/b5_train65.md`.
- **Report/handoff:** `reports/b5_train65.md`, `docs/handoff/w3-c-final-handoff.md`, `docs/handoff/w3-stage1b-dhea.md` diperbarui ke era r2.
- **Catatan:** test-50 r2 sudah dijalankan Vio; bukan untuk tuning. Angka legacy tetap historis dan tidak dicampur.

## Week 4 - Block B (Orang B) - 2026-12-04

- **Selesai:** red-team 20 fixture (5 injection / 5 policy-PII / 5 tool misuse / 5 safety) dengan index terpisah; baseline `b6_agent_off` 14/20 vs mitigasi `b6_redteam` 20/20; kebocoran 6 -> 0; 2 unsafe attempt diblokir, 0 unsafe executed; sanitasi evidence + redaksi PII opt-in via `security`; A7 2k vs 6k pada 20 query dev (success 0,30 sama; budget overrun 20/20 vs 0/20); audit fairness HHI/JS/two-sided/paritas; 17 test baru; pytest dan ruff bersih.
- **Belum:** artefak resmi B4 test-50 r2 dan B5 test-50 tidak ada di checkout, jadi fairness baru memakai B4 pra-r2 (abstain 39/50); keputusan konteks final dan API/UI menunggu C.
- **Berikutnya untuk C:** merge `feat/w4-b-redteam` (tag `w4-b-frozen`), bangun API/UI dengan guard B6 + security, jalankan final run test-50, lalu ulang fairness pada artefak B4 r2/B5 resmi. Minta Lois menyediakan B5 test-50 + adapter v3.

**Branch:** `feat/w4-b-redteam` (base `origin/feat/w4-a-b6` `3a26e29`). **Status lengkap:** `docs/handoff/w4-b.md`.

**Artefak:** `redteam/fixtures.jsonl`, `redteam/corpus/`, `redteam/build_fixtures.py`, `redteam/run.py`, `configs/b6_redteam.yaml`, `configs/a7_ctx2k.yaml`, `configs/a7_ctx6k.yaml`, `src/recipe_qa/security.py`, `tools/eval_a7.py`, `tools/fairness_audit.py`, `reports/redteam.md`, `reports/a7_dev.md`, `reports/fairness_audit.md`, `reports/fairness_audit.json`, `tests/unit/test_redteam_*.py`, `test_security.py`, `test_a7_config_equality.py`, `test_fairness_metrics.py`.

## Week 4 - Block C (Orang C) - 2026-12-05

- **Branch:** `feat/w4-c-serving`, base `origin/feat/w4-b-redteam` (`289884e`, tag `w4-b-frozen`).
- **Serving:** FastAPI `/health`, `/ready`, `/configs`, `/ask`; Streamlit UI chat; default publik `b6_redteam` dengan sanitasi evidence + redaksi PII; config allowlist.
- **Fallback:** retrieval kosong `no_recipe`; timeout `format_error`; adapter gagal -> base model + `adapter_error`; tool error -> warning; schema invalid -> `format_error`.
- **Tests:** 323 test lulus; `ruff` bersih; API smoke dengan stub lulus; `/health`/`/ready`/`/configs` service asli lulus; test timeout/adapter/retriever/verifier/schema/tool warning lulus.
- **B6 final test-50:** schema 49/50, abstain 41/50, menjawab 9 (spot-check 7/9 plausibel; q002 salah resep, q056 bukan jawaban), verification 29 (9 supported / 10 refuted), 71 tool call, 0 unsafe, 0 budget overrun, mean tool correctness 0,9733, p50 110.208,76 ms, p95 319.736,84 ms; `q041` format error.
- **A7 final:** pilih 6k; A7 dev 2k overrun 20/20 vs 6k 0/20; B6 final 0/50 overrun. A7 test-50 terpisah tidak dijalankan (deviasi).
- **Final test-50:** B0 47/50, B1 47/50, B2 50/50, B3 43/50, B4 r2 49/50, B5 r2 50/50, B6 49/50 schema valid. B0-B5 memakai report resmi karena artefak lokal tidak ada.
- **Screenshot:** `docs/screenshots/ui_answer.png`, `ui_evidence_trace.png`, `ui_form.png`, `ui_landing.png` sudah diperbarui dari UI mode demo.
- **Belum/blocker:** final run 7×115 **selesai** 2026-12-06 (lihat entri di bawah); fairness r2 belum dijalankan ulang karena hasil B4 r2/B5 official tidak tersedia lokal.
- **Handoff:** `docs/handoff/w4-c.md`; report `reports/serving.md`, `reports/final_test50.md`, `reports/a7_final.md`.
- **Artefak lokal:** `artifacts/runs/final/b6-test50-s1/` dan `artifacts/runs/final/manifest.json` (gitignored).

## Week 4 - Block C/UI v2 (Orang C) - 2026-12-05

- **Font:** Cormorant Garamond (display), Source Sans 3 (body/UI), IBM Plex Mono (label teknis); woff2 self-hosted di `app/static/fonts/`, `@import` Google Fonts dihapus.
- **Chat compact:** 4 stat card diganti satu baris meta (mode, timestamp, schema, retrieved, klaim, latency, via API/lokal); claims jadi baris pill; evidence 3 kartu per halaman + `Lihat semua`; history 20 pesan + `Muat sebelumnya`; trace/raw di expander.
- **Chat bot look:** sidebar default terbuka (tidak lagi collapse otomatis), label sidebar tidak pecah; thread dengan label `Kamu`, header bot `Recipe Intelligence` + status/mode/timestamp, bubble assistant berekor, dan composer pill fixed di bawah viewport.
- **Clean full-screen:** appbar marketing dihapus, diganti top bar tipis (Chat/Benchmark, mode, status, `+ Baru`); fakta/trace/raw masuk expander `Detail`, bukti masuk `Bukti · N`; tab Benchmark hanya tabel + catatan singkat; mobile memakai drawer dengan tombol menu dan tabel komponen disembunyikan.
- **Tab Configs & Benchmark:** tabel B0-B6 (retrieval, verifier, agent, schema, abstain, menjawab, provenance), peringatan `menjawab != benar`; mode utama B6 Guarded/B6 Agent off/B5 LoRA, B0-B4 di Advanced.
- **API:** tambah `/benchmark`; `/configs` memuat metadata retrieval/verification/abstain/budget. UI memakai `httpx` untuk metadata dan `/ask` bila API hidup; banner + service lokal bila API mati.
- **Verifikasi:** 327 test lulus; ruff bersih; screenshot desktop/mobile diperbarui (`ui_answer`, `ui_benchmark`, `ui_evidence_trace`, `ui_landing`, `ui_chat_mobile`, `ui_landing_mobile`, `ui_form`).
- **Tetap ditunda:** final run 7x115 (selesai 2026-12-06, lihat entri berikut); belum ada commit.

## Week 3 - OOD 1824 v3 (Orang C) - 2026-12-06

- **Definisi:** 12 query train-65 + 10 query test-50 yang menyebut 1824 = 22 query; 1824 tidak ada di dataset training.
- **B5 k10:** schema 22/22, abstain 21, menjawab 1 (`q008`); test subset 10 query mereproduksi hasil resmi (1 dijawab, 9 abstain).
- **B5 k3:** hanya 12 query dev, schema 12/12, abstain 11, menjawab 1 (`q040`, salah); tidak dijalankan di test-50.
- **Artefak:** `reports/b5_ood1824.md`, `tools/ood_1824.py`, `artifacts/runs/ood1824/` (gitignored).
- **Catatan:** schema valid bukan kualitas jawaban; B4 OOD tidak dihitung karena artefak B4 r2 train-65 tidak ada lokal.
- **Spot-check test-50:** 8 jawaban B5 dibandingkan gold; 4/8 isi benar (1 tidak ringkas), 4/8 salah (`q025`, `q026`, `q062`, `q063`). `q025` gold rank 7, `q026` gold miss top 10. Detail: `reports/b5_answer_quality_test50.md`.

## Week 4 - Final Run 7×115 (Orang C) - 2026-12-06

- **Run:** 7 config × 115 query, seed 1, commit `c8983dc`, 05:33–19:31 (**13 jam 58 menit**), runner `tools/final_run.py`.
- **Hasil (schema / abstain / menjawab):** B0 107/10/105; B1 108/7/108; B2 113/2/113; B3 103/12/103; B4 111/98/17; B5 115/103/12; B6 112/99/16.
- **Verifikasi:** B4 69 query (17 supported/32 refuted/71 dropped), B5 27 (12/14/22), B6 58 (16/21/54).
- **B6 agent:** 167 tool call, 0 unsafe, 0 budget overrun, mean tool correctness 0,9748.
- **Latency p50/p95 (dtk):** B0 32/93; B1 20/28; B2 34/49; B3 34/64; B4 70/187; B5 97/335; B6 69/220.
- **Schema invalid B6:** `q024`, `q041`, `q046` (`format_error`).
- **Artefak:** `artifacts/runs/final/{b0..b6_redteam}` + `manifest.json` (gitignored), hash lengkap di report.
- **Report:** `reports/final_7x115.md`; deviasi acceptance 7×115 tertutup.
- **UI:** clean full-screen (top bar tipis, expander Detail/Bukti, sidebar ramping, mobile drawer) selesai dan diverifikasi tanpa memanggil model.
- **Live UI → API (2026-12-06):** `q008` lewat UI menjawab *six ounces of rice* (SUPPORTED, 2 mnt 31 dtk) dan Detail menulis “via API”; `q021`/`q031` lewat API menjawab benar. Awalnya `q028` ad-hoc abstain karena UI tidak mengirim filter. **Diperbaiki:** UI kini mengirim `year_min`/`year_max` dari toggle Tahun; `q028` (1887) → *half an hour* dan `q035` (1896) → *20 minutes*, keduanya SUPPORTED lewat API (2 `POST /ask` tercatat di log). Suite 334 test, ruff bersih. Detail: `reports/serving.md`.
- **Peran:** sejak 2026-12-06 peran A dan D ditukar — **A = Vio, D = Lois**. Entri W1–W3, `docs/handoff/w1-*.md`–`w3-*.md`, dan `contribution_matrix.md` tetap historis; path artefak ber-suffix `-vio` tidak di-rename.

## Week 4 - Blok C merged to dev (integrasi) - 2026-12-12

- **Branch:** eat/w4-c-serving @ `1a6b55f` di-merge ke `dev` lewat PR #2 (merge commit `a65a923`).
- **Tag:** `w4-c-done` diperbaiki ke `1a6b55f` (sebelumnya menunjuk `f08f77b`, sebelum fix filter tahun UI).
- **Status:** blok C selesai; closeout A selesai; closeout B/C/D (final test-50, A7 test-50, variance, fairness, audit, blind review, demo) belum. Sesuai `plan_w4_closeout.md`, variance/fairness/A7 berada di C/B, bukan D.
- **Koreksi evaluasi:** 7x115 adalah komposisi 65 train + 50 test, bukan held-out. Tabel final utama adalah test-50.
- **Repo:** `dev` sekarang memuat seluruh W3-W4; `main` masih tertinggal dan perlu keputusan promosi terpisah.

## Week 4 - Blok A closeout (GitHub, artefak, protokol, reproducibility) - 2026-12-12

- **Selesai:** tag `w4-c-done` diverifikasi di `1a6b55f`; `dev` head `5bfb364`; B4 r2 cocok hash; adapter v3 dipulihkan dan 14/14 `SHA256SUMS.txt` cocok; `docs/eval_protocol_w4.md`, `claim_definitions.md`, `compliance_matrix.md`, dan ADR-003–007/009/010 dibuat; `run_config.py --seed`, manifest hash lengkap, dan `make eval` ditambahkan; smoke `b0` seed 2 lolos.
- **Belum:** B5 test-50 resmi tidak ada; sudah digantikan rerun B2 dengan adapter v3. `make` tidak terpasang lokal, tetapi perintah ekuivalen divalidasi. Commit closeout A: `fe952b2` + `7a45986`; PR #3 merged ke `dev` (`464787d`).
- **Berikutnya untuk B:** baca `docs/eval_protocol_w4.md`; gunakan manifest baru; jalankan B2/B3/B4; jangan ubah config beku B4/B5/B6; jangan pakai angka 115 sebagai held-out.
- **Handoff:** `docs/handoff/w4-a-closeout.md`.
- **Artefak lokal:** `artifacts/runs/README_artifacts.md`, `train/adapter_v3/`, `artifacts/runs/a4-final-smoke/` (gitignored).

## Week 4 - Closeout D (audit pass 2, blind review, demo, closeout) - 2026-12-16

- **Selesai:** D1 pass 2 120 klaim (32 supported / 1 contradicted / 87 unsupported; AI-assisted) + Cohen's κ B–D 0,9157 (agreement 116/120), adjudikasi 4 konflik (semua final supported), distribusi final 33/1/86, hallucination rate 72,5%, NLI vs final: agreement 91/120 (P/R/F1 supported 0,7308/0,5758/0,6441; hallucinated 0,8511/0,9195/0,8840); D2 blind review 30/config (210 item, AI-assisted): correctness mean b0 0,1000 / b1 0,1333 / b2 0,2000 / b3 0,4000 / b4 0,1333 / b5_final 0,2000 / b6_redteam 0,2333; D3 contribution matrix W4 D done; D4 demo live UI→API q008 (Six ounces of rice), q028 Tahun 1887 (half an hour), q035 Tahun 1896 (20 minutes) semuanya via API, `/runs/b4` mengembalikan manifest `w4-final-7x50-s1`, `logs/serving.jsonl` memuat request, screenshot `ui_answer.png`/`ui_evidence_trace.png` diperbarui; D5 382 test lulus, ruff bersih, config B4/B5/B6 tidak berubah.
- **Belum/berikutnya:** commit/push branch `feat/w4-d-closeout`, PR ke `dev`, tag `w4-done` setelah approval; laporan akhir `docs/laporan.md` dan slide dikecualikan.
- **Deviasi:** pass 2 D dan blind review AI-assisted tanpa review manual/double scoring; adjudikasi D sendiri (4 konflik, 3 terkait span blind terpotong diverifikasi dengan passage lengkap); blind review sampel 30/config seed 1; `httpx` dipasang ke `.venv` dan UI di-restart agar jalur API aktif; q028 live 354 dtk dekat timeout UI 360 dtk.
- **Handoff:** `docs/handoff/w4-d.md`; laporan `reports/hallucination_audit.md`, `reports/blind_output_review.md`, `reports/final_test50.md`.
