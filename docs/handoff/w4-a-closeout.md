# Week 4 Blok A closeout - GitHub, artefak, protokol, dan reproducibility

- **Tanggal:** 2026-12-13
- **Owner:** A (Vio)
- **Branch:** `feat/w4-a-closeout` @ `7a45986`; merged ke `dev` (`464787d`)
- **Status:** A0-A5 selesai; blocker B5 sudah digantikan rerun B2 dengan adapter v3.
- **Handoff berikutnya:** B (Anin) - gate A->B sudah dilalui secara fungsional.

## 1. Status GitHub

- PR #2 `feat/w4-c-serving` -> `dev` sudah **MERGED** (`a65a923`).
- Commit dokumentasi closeout C ada di `dev` (`b9d7d6a`).
- `dev` setelah merge A: `464787d` (`Merge PR #3: W4 A closeout`).
- Commit closeout A: `fe952b2` + `7a45986` di `feat/w4-a-closeout`; PR #3 sudah **MERGED**.
- Tag `w4-c-done` = `1a6b55f`; sudah diverifikasi di remote dan sudah di-fetch lokal.
- `main` dipromosikan dari `dev` pada 18 Desember 2026 setelah closeout D (sebelumnya tertinggal sejak Week 1; lihat riwayat PR #7).

## 2. Artefak

| Artefak | Status | SHA-256 |
| --- | --- | --- |
| `artifacts/runs/b4-test50-s1-r2/results.jsonl` | ada | `d1864151197ee56f826e81436145e72410f298801e3708763ee6a67009760dd9` |
| `artifacts/runs/b4-test50-s1-r2/summary.json` | ada | `438527a33c7c5cfad3f9814446e250d5c27c9e08e8629db71df908909aea4e98` |
| `artifacts/runs/final-test50/b5_final/results.jsonl` | ada (rerun B2) | `b44f97fd399d4c60e1e1a98fb6eef3323720a5e073d7da13e68c09999000a449` |
| `artifacts/runs/final-test50/b5_final/summary.json` | ada (rerun B2) | `130860955496813d8bafe7cc2cfed1ea891fd1247f1568e0688fe5c018e556d6` |
| `train/adapter_v3/adapter_model.safetensors` | ada (dipulihkan) | `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32` |
| `data/processed/docs.jsonl` | ada | `32e485b41fffba635dbd935754ca5d6c38accf18db4ee6c15dac586053c2d13b` |
| `benchmark/queries_test.jsonl` | ada | `08f4e3fad575163681708655d4660978a9abb66255b764deed60b46d42b2757c` |
| `benchmark/qrels.jsonl` | ada | `8ed07e8ebcbefdea332a6a1555b320d0d8c6553f6bffd978cd22894338171926` |

B5 resmi lama tidak tersedia. B2 menjalankan ulang B5 dengan adapter v3 dan
menghasilkan hash baru di atas; target lama `a3555be...`/`83418c...` tidak
dipakai lagi. Adapter v3 dipulihkan dari package lokal
`w3-c-adapter-v3-20261130T015116Z-1-001`; seluruh 14/14 entri
`SHA256SUMS.txt` cocok. Detail lokal ada di `artifacts/runs/README_artifacts.md`.

## 3. Protokol dan dokumen

| Dokumen | Isi |
| --- | --- |
| `docs/eval_protocol_w4.md` | Test-50 primary, 115 komposisi, larangan tuning, metrik, rubric 0/1/2, timeout, deviasi |
| `docs/claim_definitions.md` | Definisi grounded/agentic/reliable/fine-tuned/safe/real-time |
| `docs/compliance_matrix.md` | Pemetaan spek -> artefak -> verifikasi -> status |
| `docs/adr/003-base-model-0.5b.md` | Base model 0.5B dan konsekuensi kualitas |
| `docs/adr/004-lora-vs-qlora.md` | LoRA fp32, bukan QLoRA |
| `docs/adr/005-no-gguf-quantization.md` | Tanpa GGUF/kuantisasi |
| `docs/adr/006-nli-verifier.md` | NLI sebagai verifier independen |
| `docs/adr/007-numpy-vs-faiss.md` | numpy exact search |
| `docs/adr/009-sampling-3-seed.md` | Sampling + 3 seed |
| `docs/adr/010-redteam-index-isolation.md` | Isolasi index red-team |

`reports/final_test50.md` dan `reports/final_7x115.md` sudah memakai label
primary/komposisi; tidak ada perubahan angka.

## 4. Reproducibility

- `tools/run_config.py`: tambah `--seed`; seed aktual dan `seed_source` dicatat di `summary.json`.
- `tools/final_run.py`: meneruskan `--seed`; manifest memuat `run_id`, `split`, `seed`, `git_commit`, `command`, `created_at`, `corpus_hash`, `index_hash`, `prompt_hash`, `adapter_hash`, hash config, dan hash results/summary/trace.
- `Makefile`: tambah target `eval`; `LIMIT` opsional untuk smoke.
- Smoke yang sudah dijalankan:
  - `tools/final_run.py --configs b0 --queries benchmark/queries_test.jsonl --limit 1 --no-generate --seed 2 --out artifacts/runs/a4-final-smoke`
  - Hasil: `summary.json` mencatat `seed=2`; manifest memuat hash dan command.
- Catatan: `make` tidak terpasang di environment lokal ini; perintah ekuivalen `run_config.py`/`final_run.py` sudah divalidasi.

## 5. Blocker, fallback, dan status

1. **B5 test-50 resmi tidak tersedia -> sudah diatasi.** B2 menjalankan ulang
   B5 dengan `configs/b5_final.yaml` dan adapter v3; fairness harus memakai
   hasil `artifacts/runs/final-test50/b5_final/`.
2. **Adapter v3 tersedia dan terverifikasi.** Hash
   `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`.
3. **Fairness final** memakai B4 r2 + B5 rerun B2; bukan artefak pra-r2.
4. **Tidak ada artefak/adapter/log yang di-commit.** Semua tetap lokal/gitignored.

## 6. Gate A -> B

- [x] PR C -> dev merged.
- [x] `dev` memuat C + docs closeout.
- [x] `w4-c-done` = `1a6b55f`.
- [x] Protokol test-50 vs 115 terkunci.
- [x] Dokumen wajib/ADR ada.
- [x] `--seed`, manifest lengkap, dan target `make eval` siap.
- [x] Artefak/blocker tercatat.
- [x] B5 test-50 resmi (digantikan rerun B2 dengan adapter v3).

## 7. Instruksi untuk B

1. Baca `docs/eval_protocol_w4.md` dan `docs/claim_definitions.md`.
2. Gunakan manifest baru untuk B2; jangan mengubah config B4/B5/B6.
3. Jalankan ulang B5 test-50 dengan adapter v3 yang sudah diverifikasi jika artefak resmi tidak ditemukan.
4. B3 memakai test-50 untuk keputusan A7 2k vs 6k dan mencatatnya di `reports/a7_test50.md`.
5. B4 menyiapkan sampel 120 klaim + file blind; jangan beri label B ke D.
