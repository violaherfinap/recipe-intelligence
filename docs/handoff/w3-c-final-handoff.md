# Handoff Final C/Dhea - Week 3

- **Owner:** C (Dhea)
- **Tanggal awal:** 2026-11-29
- **Update r2:** 2026-12-03
- **Branch awal:** `feat/w3-c-b5-diag`
- **Branch r2:** `feat/w3-integration`
- **Commit dataset v3:** `1ed8a2d`
- **Commit handoff awal:** `7df3601`
- **Status:** **B5 negative result / candidate**, bukan final
- **Drive adapter v3:** https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing

> **Kalau hanya membuka satu file, file ini cukup.** Hasil final memakai era
> **r2 / gate split**. Angka legacy tetap disimpan di `reports/b5_train65.md`
> sebagai historis dan tidak boleh dicampur.

## 1. Ringkasan

Adapter v2 gagal total: 65/65 abstain. Dataset v3 + adapter v3 memperbaiki
non-abstain pada era legacy, tetapi pada era r2 B5 tetap **belum lebih baik
dari B4**.

Keputusan: **B4 menjadi baseline utama Week 3**. B5 v3 disimpan sebagai
negative result/candidate, bukan final. **B5 test-50 r2 sudah dijalankan Vio;
bukan untuk tuning.**

## 2. Status akhir

| Item | Status |
| --- | --- |
| Dataset v3 | selesai, audit bersih |
| Adapter v3 | selesai dilatih, candidate |
| B5 train-65 r2 | selesai |
| B5 test-50 r2 | selesai (Vio) |
| B5 OOD 1824 v3 | selesai: 22 query (12 dev + 10 test); k10 1 menjawab, 21 abstain |
| Report B5 train-65 | selesai, termasuk era r2 |
| Report B5 test-50 | selesai (Vio) |
| Stage 1a diagnostic | selesai, negative |
| Stage 1b adapter v3 | selesai, negative/candidate |
| Acceptance Stage 1b | **FAIL** |

## 3. Hasil final B5 train-65 r2

- **Config:** `configs/b4.yaml`, `configs/b5.yaml`,
  `configs/b5_final.yaml`, `configs/b5_final_k3_r2.yaml`
- **Gate:** `abstain.gate: split`, coverage threshold 0.20
- **Tau / NLI / seed:** 0.17 / 0.5 / 1
- **Data:** `benchmark/queries_train.jsonl` (65 query)

| Config | Schema | Abstain | Non-abstain | Verification |
| --- | ---: | ---: | ---: | ---: |
| B4 r2 | 62/65 | 54/65 (83,1%) | **11** | 38 query, 11 supported, 18 refuted |
| B5 v2 r2 | 65/65 | 65/65 (100%) | 0 | 0 |
| B5 v3 k10 r2 | 65/65 | 61/65 (93,8%) | 4 | 11 query, 4 supported, 6 refuted |
| B5 v3 k3 r2 | 65/65 | **59/65 (90,8%)** | **6** | 16 query, 6 supported, 3 refuted |

Kesimpulan:

- B5 v2 r2 tetap gagal total.
- B5 v3 k3 r2 adalah varian B5 terbaik: 6 menjawab.
- B4 r2 tetap lebih baik: 11 menjawab.
- B5 v3 tetap negative/candidate; B4 tetap baseline utama.
- `k3` adalah varian retrieval, bukan B5 utama.
- Akurasi penuh belum dihitung; spot-check 8 jawaban test-50 menunjukkan 4/8
  isi benar dan 4/8 salah (lihat §4.2).

## 4. Hasil test-50 r2

Dijalankan Vio setelah `w3-config-frozen-r2`; tidak dipakai untuk tuning.

| Item | B4 r2 | B5 r2 |
| --- | ---: | ---: |
| Schema valid | 49/50 | 50/50 |
| Abstain | 44/50 | 42/50 |
| Menjawab | 6 | 8 |
| R@10 | 0,4897 | 0,4021 |
| nDCG@10 | 0,3883 | 0,3518 |

B5 test-50 menjawab lebih banyak, tetapi retrieval B5 lebih rendah. Ini tidak
mengubah keputusan bahwa B5 tetap kandidat/negative, bukan final.

## 4.1 OOD 1824 v3

Didefinisikan sebagai seluruh query benchmark yang menyebut tahun 1824:
**12 query train-65 + 10 query test-50 = 22 query**. Tahun 1824 tidak ada di
dataset training.

| Run | n | Schema valid | Abstain | Menjawab |
| --- | ---: | ---: | ---: | ---: |
| B5 k10 | 22 | 22/22 | 21 | 1 (`q008`) |
| B5 k3 | 12 (dev saja) | 12/12 | 11 | 1 (`q040`, salah) |

- K10 test subset dijalankan ulang dengan config beku dan mereproduksi hasil
  resmi: hanya `q008` dijawab, 9 abstain, 10/10 schema valid.
- Hasil ini **bukan** bukti kualitas: schema valid 22/22, tetapi hanya 1 yang
  tidak abstain dan jawabannya menyalin kalimat directions.
- K3 tidak dijalankan di test-50; klaim “k3 terbaik” hanya berlaku di train-65.
- Detail per query: `reports/b5_ood1824.md`; ringkasan:
  `artifacts/runs/ood1824/summary.json`.

## 4.2 Spot-check kualitas jawaban test-50

Delapan jawaban B5 test-50 direproduksi dan dibandingkan dengan gold claim:

- **4/8 mengandung isi benar**, tetapi `q008` menyalin kalimat directions
  (tidak ringkas).
- **4/8 salah**: `q025` (gold 20 menit, dijawab 5–10 menit), `q026` (gold
  30–45 menit, dijawab “boil for two hours”), `q062` (“both peel”), dan
  `q063` (“Yes.”).
- Schema valid 8/8 dan verdict SUPPORTED tidak menjamin jawaban benar.
- Detail: `reports/b5_answer_quality_test50.md`.

## 5. Mengapa B5 v3 belum dipakai

- q003 `out_of_period`, planner `"q"`.
- q010 salah.
- q021 salah.
- q043 hilang saat k3.
- Planner masih bisa menghasilkan `"q"`.
- Adapter salah memilih passage untuk duration/quantity.
- `final_k: 3` hanya menurunkan abstain, bukan memperbaiki kebenaran jawaban.
- B5 r2 masih kalah coverage dari B4 r2: 4/6 vs 11 jawaban.

## 6. Keputusan

1. **B4 baseline utama.**
2. **B5 v3 = negative result / candidate.**
3. **Jangan freeze B5 final.**
4. **Test-50 r2 sudah dijalankan Vio; jangan dipakai untuk tuning.**
5. **Jangan klaim adapter v3 memperbaiki kualitas.**
6. Retrain v3.1 hanya jika tim punya alasan baru.

## 7. Dataset v3

- Path: `train/dataset_v3.jsonl`
- Hash: `train/dataset_v3.sha256`
- Audit: `train/dataset_v3_audit.json`
- SHA-256: `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- 700 contoh, 9 kind, 6 template per kind.
- 0 passage test, 0 passage 1824, 0 query benchmark, 0 target invalid.
- Evidence 2 passage untuk seluruh contoh.
- Unique docs 309; train 418 / val 110.

## 8. Adapter v3

- Adapter lokal: `train/adapter_v3/`
- Package lokal: `w3-c-adapter-v3/`
- **Drive:** https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing
- Adapter SHA-256: `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`
- Dataset SHA-256: `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- Training: 1 epoch, 53 step, 418 train / 110 val.
- Wall time: 10.004,5 s.
- Peak RSS: 2.790,0 MB.
- Eval loss: 0.0658 (step 20) -> 0.0344 (step 40).
- Semua hash manifest package sudah cocok.

### Isi folder Drive

```text
w3-c-adapter-v3/
  adapter/
  logs/
  dataset_v3.jsonl
  dataset_v3.sha256
  SHA256SUMS.txt
  README.md
```

### Verifikasi wajib

```powershell
Get-Content SHA256SUMS.txt
Get-FileHash adapter\adapter_model.safetensors -Algorithm SHA256
```

Adapter hash harus sama dengan:

```text
44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32
```

Kalau hash tidak cocok: **jangan dipakai**.

## 9. Config r2

| File | SHA-256 | Catatan |
| --- | --- | --- |
| `configs/b4.yaml` | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` | B4 r2, tanpa adapter |
| `configs/b5.yaml` | `704b2f21e81b40d8876e2c9cf2cc5e6c7e49ed703d9d5e03b37839e21973f725` | B5 v2 r2 |
| `configs/b5_final.yaml` | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` | B5 v3 k10 r2 |
| `configs/b5_final_k3_r2.yaml` | `d4e1b9d16fb1a0c629aa72d3d96bf12b36770582e504cd7b30b6e1ebfe017536` | B5 v3 k3 r2, varian |

Era legacy:

- `configs/b5_final.yaml` lama: `369b5c2ab320a476b190a0ec734dff0f84bf4b06b27490a31d1ed90f1369d2ff`
- `configs/b5_final_k3.yaml`: `3b41a50a8678b12250a916db2eedc3d1920f5159f122d3e2aba3fd0f60d667af`
- `configs/b5_final_rule.yaml`: `5358349a7e8414358ae355858413fdc484606cefd2efad40d4e42b11c62788be`

Jangan mencampur angka legacy dan r2 dalam satu tabel.

## 10. Artefak

| Artefak | Path | SHA-256 |
| --- | --- | --- |
| B5 v2 r2 results | `artifacts/runs/b5-train65-s1-r2-v2/results.jsonl` | `ff961fd4bb9545c3291ed426d812ed5e802a351963451b9c8f897720f54950c7` |
| B5 v2 r2 summary | `artifacts/runs/b5-train65-s1-r2-v2/summary.json` | `8cff1ce1298729863098e092bd06cde68b8f8185c23ec5df880eb35da41bc3fd` |
| B5 v3 k10 r2 results | `artifacts/runs/b5-train65-s1-r2-k10/results.jsonl` | `6ba647b032ad589dfbaae6c7ed5fdd942b7dac518611f6796acaa766af794616` |
| B5 v3 k10 r2 summary | `artifacts/runs/b5-train65-s1-r2-k10/summary.json` | `6e48d2c150f641036d4c33ce35e2223d52a98f8f50ebcdcf388fffd2f7f6fd16` |
| B5 v3 k3 r2 results | `artifacts/runs/b5-train65-s1-r2-k3/results.jsonl` | `115a1de22cab316e1deac85219f21c84788c7acb2625fd02e6dd4a3f476f45e3` |
| B5 v3 k3 r2 summary | `artifacts/runs/b5-train65-s1-r2-k3/summary.json` | `6d82fd8d9cc0c40dc19fca4b07a40d8a7cfedd3a2c6a01f060c542891d770210` |

Legacy:

- `artifacts/runs/b5-v3-train65/`
- `artifacts/runs/b5-v3-k3-train65/`
- `artifacts/runs/b5-v3-rule-train65/`

B4 r2 memakai report `reports/b4_train65.md`; artefaknya tidak tersedia lokal
di workspace ini. B4/B5 test-50 r2 ada di report Vio.

## 11. Status tim

- **Anin:** Stage 2 verifier fix selesai dan sudah masuk r2.
- **Lois:** Stage 3 selesai; B4 r2 train-65 dan test-50 r2 sudah dijalankan.
- **Vio:** Stage 4 selesai; B4/B5 test-50 r2, A3/A4/A6, dan seed variance sudah ada.
- **Dhea:** B5 train-65 r2 selesai; dokumen sudah memakai angka r2, PPT menyusul.

## 12. Open decisions

1. B4 baseline final atau B5 v3 candidate?
2. Perlu v3.1 retrain atau tidak?
3. Apakah B5 v3 tetap dikirim sebagai candidate?

**Rekomendasi saat ini:** B4 baseline utama; B5 v3 kandidat/negative; tidak
retrain tanpa bukti baru.

## 13. Acceptance Stage 1b

- [x] Dataset v3 dibuat + audit
- [x] Adapter v3 dilatih + hash
- [x] Package adapter v3 dibuat
- [x] B5 train-65 dijalankan
- [ ] q003 benar
- [ ] q021 benar
- [ ] kualitas lebih baik dari B4
- [ ] siap final

**Status acceptance: FAIL.**

## 14. Detail opsional

- Stage 1a: `docs/handoff/w3-stage1a-dhea.md`
- Stage 1b: `docs/handoff/w3-stage1b-dhea.md`
- Report B5: `reports/b5_train65.md`
- Diagnostic 1a: `reports/b5_diagnostic_stage1a.md`
- Dataset v3: `reports/b5_dataset_v3.md`
- Riwayat: `docs/handoff_log.md`

## 15. Guardrail

- Jangan memakai test-50 untuk tuning.
- Jangan mencampur angka legacy dan r2.
- Jangan commit adapter/logs.
- Jangan klaim B5 v3 final.
- Jangan retrain tanpa keputusan tim.
- Jangan merge branch pribadi ke `dev`/`main`.
- Jangan pakai adapter jika hash tidak cocok.
