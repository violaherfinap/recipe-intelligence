# Week 3 Stage 3 - Lois handoff ke Vio

- **Tanggal:** 2026-11-30
- **Owner:** A (Lois)
- **Stage:** 3 dari one-pass `Dhea -> Anin -> Lois -> Vio`
- **Branch:** `feat/w3-integration`
- **Base commit:** `03cf7e5`; merge Dhea `9a9b372` + Anin `18d4b1e`
  (`d45f90e`, `ba1de23`)
- **Commit config:** `bd9f76e`
- **Tag base untuk Vio:** **`w3-config-frozen-r2`**
- **Status:** Stage 3 selesai; B4 train-65 r2 dan B4 test-50 r2 sudah dijalankan;
  adapter v3 sudah diverifikasi Lois (14/14 manifest OK).

## 1. Ringkasan

Stage 3 menggabungkan pekerjaan Dhea (B5 candidate, adapter v3) dan Anin
(verifier Stage 2), lalu membekukan config r2 dengan gate sufficiency `split`.
B4 tetap baseline utama; B5 tetap kandidat dan **bukan** klaim final.

Perubahan perilaku dari era `w3-config-frozen` hanya:

- `abstain.gate: split`
- `abstain.coverage_threshold: 0.20`

Tau tetap 0,17, NLI threshold tetap 0,5, dan `retry.min_sufficiency` tetap 0,35.
Alignment retry ke 0,17 tetap ditunda.

## 2. Yang dikerjakan

1. Merge `origin/feat/w3-c-b5-diag` (`9a9b372`) dan
   `origin/feat/w3-b-stage2-anin` (`18d4b1e`) ke `feat/w3-integration`.
   Keduanya tanpa konflik.
2. Memperbaiki hash dataset v3 yang gagal karena CRLF: `.gitattributes`
   mengunci `train/dataset_v3.jsonl`, `.sha256`, dan `_audit.json` ke LF.
   Dataset v3 kembali ke SHA-256
   `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`.
3. Menambahkan gate split ke `configs/b4.yaml`, `configs/b5.yaml`, dan
   `configs/b5_final.yaml`; memperbarui `tests/unit/test_config_equality.py`.
4. Menjalankan `pytest`, `ruff`, dan validator benchmark; semuanya lulus.
5. Menjalankan B4 train-65 r2 dan B4 test-50 r2 sekali setelah freeze.
6. Memperbarui `reports/b4_train65.md`, `reports/b4_test50.md`,
   `reports/README.md`, `docs/handoff/w3.md`, dan `docs/handoff_log.md`.

## 3. Config freeze

- Commit: `bd9f76e`
- Tag: `w3-config-frozen-r2` (annotated, sudah di-push)

| Config | SHA-256 |
| --- | --- |
| `configs/b4.yaml` | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` |
| `configs/b5.yaml` | `704b2f21e81b40d8876e2c9cf2cc5e6c7e49ed703d9d5e03b37839e21973f725` |
| `configs/b5_final.yaml` | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` |

Test-50 r2 memakai `configs/b4.yaml` dengan hash di atas. Jangan mengubah config
setelah titik ini tanpa tag baru.

### 3.1 ACC Lois

- **Tau:** tetap 0,17 (tidak ada perubahan).
- **Gate:** `abstain.gate: split` + `coverage_threshold: 0.20` diterima.
- **Alasan:** BA 0,8662 vs 0,8305; hanya `q101` berubah; TP answerable tetap 41/51.
- **Retry:** `retry.min_sufficiency` tetap 0,35; alignment ke 0,17 ditunda.
- **Bukti:** `reports/verifier_fix_train65.md`; hasil r2 di
  `reports/b4_train65.md` dan `reports/b4_test50.md`.

## 4. Bukti B4 train-65 r2

Artefak: `artifacts/runs/b4-train65-s1-r2/` (lokal, gitignored).

| Item | Verifier-only Stage 2 | r2 Stage 3 |
| --- | ---: | ---: |
| Query | 65 | 65 |
| Schema valid | 61 (0,9385) | **62 (0,9538)** |
| Abstain | 54 (0,8308) | 54 (0,8308) |
| Klaim SUPPORTED | 11 | 11 |
| Klaim REFUTED | 18 | 18 |
| Klaim dropped | 39 | 39 |
| Abstain verifikasi | 27 | 27 |

Perubahan: `q101` berpindah dari `format_error` menjadi abstain sufficiency
dengan alasan `not_specified` (coverage 0,000). Tidak ada perubahan status
abstain dibanding verifier-only; schema valid naik satu.

Hash artefak:

- `results.jsonl`: `18d2e0b1bd2552a4e5e309242f1c6e5b3493a4b71d4439674d63c43f6ba52382`
- `summary.json`: `2ad0a6076160850ec77500c6b5909bea8291b1fc51ff4da3d5e655b3a567f3a1`

## 5. Bukti B4 test-50 r2

Artefak: `artifacts/runs/b4-test50-s1-r2/` (lokal, gitignored).

| Item | `w3-config-frozen` | r2 Stage 3 |
| --- | ---: | ---: |
| Query | 50 | 50 |
| Schema valid | 49 (0,9800) | 49 (0,9800) |
| Abstain | 39 (0,7800) | **44 (0,8800)** |
| Klaim SUPPORTED | 14 | 6 |
| Klaim REFUTED | 9 | 14 |
| Klaim dropped | 24 | 32 |
| Abstain verifikasi | 20 | 25 |

Lima query berubah dari dijawab menjadi abstain, semuanya lewat verifikasi:

| Query | Slice | Alasan |
| --- | --- | --- |
| `q051` | multi-hop | Jawaban lama hanya citation, bukan jawaban |
| `q059` | multi-hop | Jawaban lama fragmen dengan tanda kutip rusak |
| `q062` | temporal | Jawaban lama "both peel" salah; resep 1871 tidak mengupas |
| `q085` | temporal | Jawaban lama hanya 1851, bukan perbandingan 1851 vs 1871 |
| `q099` | no-evidence | 4 klaim lama (3 SUPPORTED) sekarang semuanya dropped |

`q062` dan `q099` adalah target Stage 3.4 dan sudah diperbaiki. Tidak ada query
yang berubah dari abstain menjadi dijawab.

Proxy false refusal (`relevance >= 1`): 29/39 -> 33/39 (0,7436 -> 0,8462).
Kenaikan ini berasal dari lima flip di atas; empat answerable menurut qrels,
tetapi jawaban lamanya tidak lengkap/rusak. Jangan menafsirkan proxy ini sebagai
refusal yang merugikan tanpa membaca `reports/b4_test50.md`.

Hash artefak:

- `results.jsonl`: `d1864151197ee56f826e81436145e72410f298801e3708763ee6a67009760dd9`
- `summary.json`: `438527a33c7c5cfad3f9814446e250d5c27c9e08e8629db71df908909aea4e98`

## 6. Status B5

- B5 tetap **kandidat + negative result**; B4 tetap baseline utama.
- `configs/b5_final.yaml` memakai adapter v3 dan sudah mendapat gate split r2.
- Adapter v3 SHA-256:
  `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`.
- Drive:
  https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing
- Lois memverifikasi package adapter v3 pada 2026-11-30:
  `adapter_model.safetensors` = `44a1e6b9...` dan seluruh 14 entri
  `SHA256SUMS.txt` cocok. Package lokal `w3-c-adapter-v3-...` di-gitignore.
- `train/adapter_v3` tidak ada di repo. Vio tetap wajib mengunduh dari Drive
  dan memverifikasi ulang hash sebelum menjalankan B5.
- B5 train-65 Dhea memakai gate legacy; B5 test-50 r2 memakai gate split.
  Ini era mismatch dan harus dicatat sebagai known limitation.
- `b5_final_k3.yaml` dan `b5_final_rule.yaml` historis; jangan dipakai untuk
  test-50.

## 7. Instruksi untuk Vio

1. `git fetch origin --tags`.
2. Branch dari `w3-config-frozen-r2`, bukan `w3-config-frozen`, lalu merge
   `origin/feat/w3-integration` untuk mendapatkan laporan/handoff terbaru
   (setelah tag hanya ada commit docs):
   `git switch -c feat/w3-d-ablation-test w3-config-frozen-r2` lalu
   `git merge --ff-only origin/feat/w3-integration`.
3. Jalankan `uv run pytest -q` dan `uv run ruff check .`.
4. Jalankan B4 test-50 resmi dari tag r2; catat commit dan hash config. Run Lois
   adalah bukti Stage 3, bukan pengganti run Vio.
5. Unduh adapter v3, verifikasi ulang SHA-256 (Lois sudah cek 14/14), lalu
   jalankan B5 test-50 dengan `configs/b5_final.yaml`.
6. Lanjutkan A3/A4/A6 dan 3 seed subset.
7. Buat tag `w3-test-s1` dan `w3-gate3` hanya dengan approval Lois.
8. Laporkan commit, path hasil, ringkasan metrik, dan blocker ke grup segera.

Checklist Vio:

- [x] branch dari `w3-config-frozen-r2` + merge integration
- [x] `pytest` dan `ruff`
- [x] verifikasi ulang adapter v3 + hash `b5_final`
- [x] B4 test-50 resmi
- [x] B5 test-50 dengan `b5_final.yaml`
- [x] A3/A4/A6 + 3 seed
- [x] reports + hash
- [x] tag `w3-test-s1`/`w3-gate3` dengan approval Lois

Status: selesai 2026-12-02; tag `w3-test-s1`/`w3-gate3` = `fe9ccd6`;
detail di `docs/handoff/w3-stage4-vio.md`.

```powershell
git fetch origin --tags
git switch -c feat/w3-d-ablation-test w3-config-frozen-r2
git merge --ff-only origin/feat/w3-integration

uv run pytest -q
uv run ruff check .

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1

uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-test50-s1
```

## 8. Guardrail

- Test-50 hanya untuk angka final; jangan memilih parameter dari hasilnya.
- Jangan mengubah tau, NLI threshold, gate, atau config setelah r2 tanpa tag baru.
- Jangan memakai `b5_final_k3`/`b5_final_rule` untuk test-50.
- Jangan mencampur era train-65 (legacy) dan test-50 B5 (split) tanpa label.
- Artefak `artifacts/runs/` gitignored; hasil run Lois tidak ikut Git.
- Jangan merge branch pribadi langsung ke `dev`/`main`.

## 9. Known limitations

- Latensi antar-era tidak stabil karena mesin/beban; fokus pada retry dan
  himpunan jawaban.
- B5 train-65 legacy vs test-50 split adalah era mismatch.
- Proxy false refusal memakai `relevance >= 1`, bukan label verdict klaim.
- Spot-check `q051`/`q059`/`q085` manual, bukan label manusia baru.
- Run test-50 r2 Lois dijalankan sekali; Vio tetap menjalankan run resmi dengan
  config beku yang sama tanpa tuning.

## 10. File yang berubah

- `.gitattributes`
- `configs/b4.yaml`, `configs/b5.yaml`, `configs/b5_final.yaml`
- `tests/unit/test_config_equality.py`
- `reports/b4_train65.md`, `reports/b4_test50.md`, `reports/README.md`
- `docs/handoff/w3.md`, `docs/handoff/w3-stage3-lois.md`,
  `docs/handoff_log.md`

## 11. Verifikasi tag

```powershell
git rev-parse --short "w3-config-frozen-r2^{}"
git log -1 --oneline "w3-config-frozen-r2^{}"
```

Hasil yang diharapkan: commit `bd9f76e`.
