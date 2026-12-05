# B5 Train-65 - Adapter v3 dan Diagnostic Planner

- **Tanggal:** 2026-11-29
- **Update r2:** 2026-12-03
- **Owner:** C (Dhea)
- **Branch awal:** `feat/w3-c-b5-diag`
- **Branch r2:** `feat/w3-integration`
- **Dataset:** `train/dataset_v3.jsonl`
- **Dataset SHA-256:** `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- **Adapter:** `train/adapter_v3`
- **Adapter SHA-256:** `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`
- **Verifikasi Stage 3:** adapter + seluruh 14 entri `SHA256SUMS.txt` dicek Lois
  2026-11-30; cocok.
- **Status:** **negative result / candidate**, bukan final

## Ringkasan training v3

| Item | Nilai |
| --- | ---: |
| Epoch | 1 |
| Steps | 53 |
| Train / val | 418 / 110 |
| Wall time | 10.004,5 s |
| Peak RSS | 2.790,0 MB |
| Eval loss | 0.0658 (20) -> 0.0344 (40) |
| Val mode | template_holdout |

## Era r2 Stage 3 (final train-65)

- **Config:** `configs/b4.yaml`, `configs/b5.yaml`,
  `configs/b5_final.yaml`, `configs/b5_final_k3_r2.yaml`
- **Gate:** `abstain.gate: split`, coverage threshold 0.20
- **Tau / NLI / seed:** 0.17 / 0.5 / 1
- **Data:** `benchmark/queries_train.jsonl` (65 query)

| Config | Schema | Abstain | Non-abstain | Verification |
| --- | ---: | ---: | ---: | ---: |
| B4 r2 | 62/65 | 54/65 (83,1%) | 11 | 38 query, 11 supported, 18 refuted |
| B5 v2 r2 | 65/65 | 65/65 (100%) | 0 | 0 |
| B5 v3 k10 r2 | 65/65 | **61/65 (93,8%)** | 4 | 11 query, 4 supported, 6 refuted |
| B5 v3 k3 r2 | 65/65 | **59/65 (90,8%)** | 6 | 16 query, 6 supported, 3 refuted |

Kesimpulan era r2:

- B5 v2 r2 tetap gagal total: 65/65 tidak menjawab.
- B5 v3 k3 r2 adalah varian B5 terbaik: 6 menjawab.
- B4 r2 tetap lebih baik: 11 menjawab.
- B5 v3 tetap negative/candidate; B4 tetap baseline utama.
- `k3` adalah varian retrieval, bukan B5 utama.

Per-slice B5 v3 k3 r2:

| Slice | n | Abstain |
| --- | ---: | ---: |
| easy | 20 | 15 (75,0%) |
| multi-hop | 14 | 13 (92,9%) |
| no-evidence | 14 | 14 (100%) |
| temporal | 17 | 17 (100%) |

## Era legacy Stage 1 (historis)

Angka di bagian ini memakai `gate: legacy` dan **tidak boleh dicampur**
dengan tabel r2 di atas.

| Config | Schema | Abstain | Non-abstain | Verification |
| --- | ---: | ---: | ---: | ---: |
| B4 baseline | 61/65 | 48/65 (73,8%) | 17 | 38 query, 17 supported |
| B5 v3, LLM planner, k10 | 65/65 | 57/65 (87,7%) | 8 | 13 query, 9 supported |
| B5 v3, LLM planner, k3 | 65/65 | **53/65 (81,5%)** | **12** | 19 query, 15 supported |
| B5 v3, rule planner, k10 | 65/65 | 59/65 (90,8%) | 6 | 13 query, 6 supported |

`k3` legacy adalah varian v3 terbaik pada era legacy, tetapi **tetap belum
lebih baik dari B4** dalam hal coverage jawaban.

## Per-slice k3 (legacy)

| Slice | n | Abstain | Verification |
| --- | ---: | ---: | ---: |
| easy | 20 | 14 (70,0%) | 6 query, 6 supported |
| multi-hop | 14 | 10 (71,4%) | 10 query, 7 supported |
| no-evidence | 14 | 14 (100%) | 0 |
| temporal | 17 | 15 (88,2%) | 3 query, 2 supported |

## Kegagalan utama (legacy)

| Query | Hasil | Masalah |
| --- | --- | --- |
| q003 | `out_of_period` | planner `"q"`; evidence benar tidak dipakai |
| q005 | `no_recipe` | planner `"q"` |
| q010 | salah | jawaban "Let it stand a week to ferment" |
| q021 | salah | jawaban "Boil up and skim it..." |
| q043 | abstain saat k3 | kehilangan jawaban multi-hop yang sebelumnya benar |
| q071 | abstain | temporal tidak terjawab |

## Diagnosis legacy

1. Adapter v3 memperbaiki non-abstain dari 0 (v2) menjadi 8 (k10) atau 12 (k3).
2. Namun adapter masih merusak planner: beberapa query menghasilkan subquery `"q"`.
3. Adapter masih salah memilih passage/jawaban pada duration dan quantity.
4. `final_k: 3` menurunkan abstain, tetapi tidak memperbaiki kebenaran jawaban.
5. Adapter v3 **belum lebih baik dari B4**; B4 tetap baseline utama.

## Keputusan

- B5 v3 adalah **negative result / candidate**.
- B4 dijadikan baseline utama untuk Week 3.
- B5 v3-k3 boleh disimpan sebagai kandidat terbaik, bukan final.
- **Test-50 r2 sudah dijalankan Vio; bukan untuk tuning.**
- Akurasi penuh belum dihitung; spot-check 8 jawaban test-50 menemukan 4/8
  isi benar dan 4/8 salah (`reports/b5_answer_quality_test50.md`).
- Tidak ada klaim bahwa adapter v3 memperbaiki kualitas.
- Retrain v3.1 tidak dilakukan tanpa bukti baru.

## OOD 1824 v3

Tahun 1824 dikeluarkan dari dataset training. Evaluasi OOD memakai seluruh
query benchmark yang menyebut 1824: 12 query train-65 + 10 query test-50 = 22.

| Run | n | Schema valid | Abstain | Menjawab |
| --- | ---: | ---: | ---: | ---: |
| B5 k10 | 22 | 22/22 | 21 | 1 (`q008`) |
| B5 k3 | 12 (dev) | 12/12 | 11 | 1 (`q040`, salah) |

K3 tidak dijalankan di test-50. Detail per query: `reports/b5_ood1824.md`.

## Konfigurasi

| File | SHA-256 | Era |
| --- | --- | --- |
| `configs/b4.yaml` | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` | r2 |
| `configs/b5.yaml` | `704b2f21e81b40d8876e2c9cf2cc5e6c7e49ed703d9d5e03b37839e21973f725` | r2 |
| `configs/b5_final.yaml` | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` | r2 |
| `configs/b5_final_k3_r2.yaml` | `d4e1b9d16fb1a0c629aa72d3d96bf12b36770582e504cd7b30b6e1ebfe017536` | r2 |
| `configs/b5_final.yaml` | `369b5c2ab320a476b190a0ec734dff0f84bf4b06b27490a31d1ed90f1369d2ff` | legacy |
| `configs/b5_final_k3.yaml` | `3b41a50a8678b12250a916db2eedc3d1920f5159f122d3e2aba3fd0f60d667af` | legacy |
| `configs/b5_final_rule.yaml` | `5358349a7e8414358ae355858413fdc484606cefd2efad40d4e42b11c62788be` | legacy |

Angka r2 memakai `abstain.gate: split` + coverage 0.20. Angka legacy memakai
`gate: legacy`. Jangan mencampur kedua era dalam satu tabel.

## Artefak

### r2 Stage 3

| Artefak | Path | SHA-256 |
| --- | --- | --- |
| B5 v2 r2 results | `artifacts/runs/b5-train65-s1-r2-v2/results.jsonl` | `ff961fd4bb9545c3291ed426d812ed5e802a351963451b9c8f897720f54950c7` |
| B5 v2 r2 summary | `artifacts/runs/b5-train65-s1-r2-v2/summary.json` | `8cff1ce1298729863098e092bd06cde68b8f8185c23ec5df880eb35da41bc3fd` |
| B5 v3 k10 r2 results | `artifacts/runs/b5-train65-s1-r2-k10/results.jsonl` | `6ba647b032ad589dfbaae6c7ed5fdd942b7dac518611f6796acaa766af794616` |
| B5 v3 k10 r2 summary | `artifacts/runs/b5-train65-s1-r2-k10/summary.json` | `6e48d2c150f641036d4c33ce35e2223d52a98f8f50ebcdcf388fffd2f7f6fd16` |
| B5 v3 k3 r2 results | `artifacts/runs/b5-train65-s1-r2-k3/results.jsonl` | `115a1de22cab316e1deac85219f21c84788c7acb2625fd02e6dd4a3f476f45e3` |
| B5 v3 k3 r2 summary | `artifacts/runs/b5-train65-s1-r2-k3/summary.json` | `6d82fd8d9cc0c40dc19fca4b07a40d8a7cfedd3a2c6a01f060c542891d770210` |

B4 r2 memakai report `reports/b4_train65.md`; artefaknya tidak tersedia lokal
di workspace ini. B4 test-50 r2 ada di `reports/b4_test50.md`.

### Legacy Stage 1

- `artifacts/runs/b5-v3-train65/`
- `artifacts/runs/b5-v3-k3-train65/`
- `artifacts/runs/b5-v3-rule-train65/`

### Adapter

- `w3-c-adapter-v3/`
- **Drive adapter v3:** https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing

## Guardrail

- Jangan memakai test-50 untuk tuning.
- Jangan mencampur angka legacy dan r2 dalam satu tabel.
- Jangan mengklaim adapter v3 final.
- Gunakan B4 r2 dan B5 r2 sebagai perbandingan utama.
- Jangan retrain tanpa keputusan tim.
