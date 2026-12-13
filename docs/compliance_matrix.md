# Compliance matrix

- **Tanggal:** 2026-12-12
- **Acuan:** `RENCANA_LENGKAP.md` §25 dan `docs/plan_w4_closeout.md` §1
- **Status:** `done` = bukti ada; `pending` = menunggu blok B/C/D.

| Ketentuan spek | Artefak | Cara verifikasi | Status |
| --- | --- | --- | --- |
| Korpus >= 300 dokumen, register, hash | `data/processed/docs.jsonl`, `source_register.csv`, `manifest.sha256` | hitung baris; cek SHA-256 | done |
| Passage + chunking | `data/processed/passages.jsonl`, `docs/adr/008-chunking.md` | hitung baris; cek offset | done |
| Benchmark >= 100 query | `benchmark/queries.jsonl`, `benchmark/queries.sha256` | hitung 115 query; cek hash | done |
| Split train/test | `benchmark/query_split.json`, `queries_train.jsonl`, `queries_test.jsonl` | hitung 65/50; cek `query_split.json` hash | done |
| Qrels + aturan + versi | `benchmark/qrels.jsonl`, `guidelines.md`, `manifest.sha256` | cek `doc_version`, hitung judgment | done |
| Human review 2 anotator | `benchmark/annotation_log.csv`, `kappa.json` | cek κ + log konflik | done |
| Red-team 20 fixture | `redteam/fixtures.jsonl`, `redteam/manifest.json` | cek 5+5+5+5; hash | done |
| Red-team baseline vs mitigasi | `reports/redteam.md`, `redteam/results/` (lokal) | bandingkan `b6_agent_off` vs `b6_redteam` | done |
| Plain vs LoRA | `configs/b4.yaml`, `configs/b5_final.yaml`, `reports/b5_test50.md` | bandingkan B4 vs B5 + hash adapter | done |
| B0-B6 berjalan satu perintah | `configs/`, `tools/run_config.py` | `make eval CONFIG=b4 SPLIT=test SEED=1`; config equality test | pending A4 |
| A1-A7 punya hasil + interpretasi | `reports/a1_dev.md` ... `reports/a7_test50.md` | cek 7 tabel + keputusan | pending B3/A7 test-50 |
| Final test-50 7 config | `reports/final_test50.md`, `artifacts/runs/final-test50/` | hitung 7 x 50; hash manifest | pending B2 |
| Metrik lengkap + CI | `reports/final_test50.md`, `src/recipe_qa/eval/metrics/` | cek n, mean, std, 95% CI | pending B1/B2 |
| 3 seed subset semua config | `reports/variance_final.md`, `benchmark/subset20_variance.*` | hitung 7 x 3 x 20; cek std | pending C1 |
| Hallucination audit 120 klaim | `artifacts/audit/`, `reports/hallucination_audit.md` | cek 120 klaim, 2 anotator, κ, NLI P/R | pending B4/D1 |
| Blind output review 30/config | `reports/blind_output_review.md` | hitung 30 x 7; cek correctness + CI | pending D2 |
| Audit fairness | `reports/fairness_audit.md`, `.json` | cek HHI, JS, two-sided, paritas | pending C2 |
| Serving API + UI + fallback | `app/api.py`, `app/ui.py`, `docs/screenshots/` | demo live + `/health` + `/ask` | done (gap C3) |
| Observability log JSONL | `logs/serving.jsonl`, `artifacts/runs/*/trace.jsonl` | cek field log + trace | pending C3 |
| `/runs/{run_id}` | `app/api.py` | request manifest + 404/path traversal test | pending C3 |
| Reproducibility manifest | `tools/final_run.py`, `artifacts/runs/final-test50/manifest.json` | cek hash corpus/index/prompt/adapter | pending A4/B2 |
| Etika, privasi, fairness | `docs/claim_definitions.md`, `reports/fairness_audit.md` | cek definisi + audit | pending C2 |
| Pertanggungjawaban individu | `docs/contribution_matrix.md` | cek baris W4 A/B/C/D | pending D3 |
| Handoff per blok | `docs/handoff/w4-a-closeout.md`, `w4-b2.md`, `w4-c2.md`, `w4-d.md` | cek file + gate | pending |

## Catatan

- `pending` bukan berarti gagal; ini urutan closeout A → B → C → D.
- Status harus diperbarui setelah setiap gate, bukan di akhir.
- Setiap baris harus bisa ditunjukkan dengan artefak + perintah verifikasi, bukan hanya narasi.
