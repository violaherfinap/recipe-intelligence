# Compliance matrix

- **Tanggal:** 2026-12-16
- **Acuan:** ketentuan proyek Week 4 (dokumen rencana/spek dihapus saat cleanup)
- **Status:** `done` = bukti ada; `pending` = menunggu approval/pekerjaan lanjutan.

| Ketentuan proyek | Artefak | Cara verifikasi | Status |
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
| B0-B6 berjalan satu perintah | `configs/`, `tools/run_config.py`, `Makefile` | `make eval CONFIG=b4 SPLIT=test SEED=1`; config equality test | done (A4) |
| A1-A7 punya hasil + interpretasi | `reports/a1_dev.md` ... `reports/a7_test50.md` | cek 7 tabel + keputusan | done (B3) |
| Final test-50 7 config | `reports/final_test50.md`, `artifacts/runs/final-test50/` | hitung 7 x 50; hash manifest `0817e0e7…` | done (B2) |
| Metrik lengkap + CI | `reports/final_test50.md`, `src/recipe_qa/eval/metrics/` | cek n, mean, std, 95% CI; correctness 30 item/config blind review | done (B2 + D2) |
| 3 seed subset semua config | `reports/variance_final.md`, `benchmark/subset20_variance.*`, `tools/variance_report.py` | 7 x 3 x 20 = 420 run; std dilaporkan; determinisme seed 1 20/20 identik | done (C1) |
| Hallucination audit 120 klaim | `artifacts/audit/`, `reports/hallucination_audit.md` | pass 1 final 30/1/89; pass 2 32/1/87 (AI-assisted); κ B–D 0,9157; 4 adjudikasi; NLI P/R/F1 | done (B + D1) |
| Blind output review 30/config | `reports/blind_output_review.md` | hitung 30 x 7; cek correctness + CI | done (D2) |
| Audit fairness | `reports/fairness_audit.md`, `.json` | HHI, JS, two-sided, paritas B4 r2 vs B5 final | done (C2) |
| Serving API + UI + fallback | `app/api.py`, `app/ui.py`, `docs/screenshots/` | demo live + `/health` + `/ask` | done (C3 + D4) |
| Observability log JSONL | `logs/serving.jsonl`, `artifacts/runs/*/trace.jsonl` | cek field log + trace; pertanyaan = SHA-256 | done (C3) |
| `/runs/{run_id}` | `app/api.py`, `app/service.py` | request manifest/summary + 404/path traversal test | done (C3) |
| Reproducibility manifest | `tools/final_run.py`, `artifacts/runs/final-test50/manifest.json` | cek hash corpus/index/prompt/adapter/queries/qrels | done (A4/B2) |
| Etika, privasi, fairness | `docs/claim_definitions.md`, `reports/fairness_audit.md` | cek definisi + audit | done (C2) |
| Pertanggungjawaban individu | `docs/contribution_matrix.md` | cek baris W4 A/B/C/D | done (D3) |
| Dokumentasi closeout | `reports/`, `docs/contribution_matrix.md`, `docs/README.md` | cek laporan + matriks kontribusi | A/B/C/D done |

## Catatan

- `pending` bukan berarti gagal; ini urutan closeout A → B → C → D.
- Status harus diperbarui setelah setiap gate, bukan di akhir.
- Setiap baris harus bisa ditunjukkan dengan artefak + perintah verifikasi, bukan hanya narasi.
