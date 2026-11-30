# B5 Train-65 - Adapter v3 dan Diagnostic Planner

- **Tanggal:** 2026-11-29
- **Owner:** C (Dhea)
- **Branch:** `feat/w3-c-b5-diag`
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

## Perbandingan train-65

| Config | Schema | Abstain | Non-abstain | Verification |
| --- | ---: | ---: | ---: | ---: |
| B4 baseline | 61/65 | 48/65 (73,8%) | 17 | 38 query, 17 supported |
| B5 v3, LLM planner, k10 | 65/65 | 57/65 (87,7%) | 8 | 13 query, 9 supported |
| B5 v3, LLM planner, k3 | 65/65 | **53/65 (81,5%)** | **12** | 19 query, 15 supported |
| B5 v3, rule planner, k10 | 65/65 | 59/65 (90,8%) | 6 | 13 query, 6 supported |

`k3` adalah varian v3 terbaik, tetapi **tetap belum lebih baik dari B4** dalam hal
coverage jawaban.

## Per-slice k3

| Slice | n | Abstain | Verification |
| --- | ---: | ---: | ---: |
| easy | 20 | 14 (70,0%) | 6 query, 6 supported |
| multi-hop | 14 | 10 (71,4%) | 10 query, 7 supported |
| no-evidence | 14 | 14 (100%) | 0 |
| temporal | 17 | 15 (88,2%) | 3 query, 2 supported |

## Kegagalan utama

| Query | Hasil | Masalah |
| --- | --- | --- |
| q003 | `out_of_period` | planner `"q"`; evidence benar tidak dipakai |
| q005 | `no_recipe` | planner `"q"` |
| q010 | salah | jawaban "Let it stand a week to ferment" |
| q021 | salah | jawaban "Boil up and skim it..." |
| q043 | abstain saat k3 | kehilangan jawaban multi-hop yang sebelumnya benar |
| q071 | abstain | temporal tidak terjawab |

## Diagnosis

1. Adapter v3 memperbaiki non-abstain dari 0 (v2) menjadi 8 (k10) atau 12 (k3).
2. Namun adapter masih merusak planner: beberapa query menghasilkan subquery `"q"`.
3. Adapter masih salah memilih passage/jawaban pada duration dan quantity.
4. `final_k: 3` menurunkan abstain, tetapi tidak memperbaiki kebenaran jawaban.
5. Adapter v3 **belum lebih baik dari B4**; B4 tetap baseline utama.

## Keputusan

- B5 v3 adalah **negative result / candidate**.
- B4 dijadikan baseline utama untuk Week 3.
- B5 v3-k3 boleh disimpan sebagai kandidat terbaik, bukan final.
- **Test-50 tidak dijalankan.**
- Tidak ada klaim bahwa adapter v3 memperbaiki kualitas.
- Retrain v3.1 tidak dilakukan tanpa bukti baru.

## Konfigurasi

| File | SHA-256 |
| --- | --- |
| `configs/b5_final.yaml` (era Stage 1, legacy) | `369b5c2ab320a476b190a0ec734dff0f84bf4b06b27490a31d1ed90f1369d2ff` |
| `configs/b5_final.yaml` (r2 Stage 3, gate split) | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` |
| `configs/b5_final_k3.yaml` | `3b41a50a8678b12250a916db2eedc3d1920f5159f122d3e2aba3fd0f60d667af` |
| `configs/b5_final_rule.yaml` | `5358349a7e8414358ae355858413fdc484606cefd2efad40d4e42b11c62788be` |

Angka train-65 di laporan ini memakai `b5_final` era Stage 1 (gate legacy).
B5 test-50 r2 memakai gate split, jadi kedua era tidak langsung dibandingkan.

## Artefak

- `artifacts/runs/b5-v3-train65/`
- `artifacts/runs/b5-v3-k3-train65/`
- `artifacts/runs/b5-v3-rule-train65/`
- `w3-c-adapter-v3/`
- **Drive adapter v3:** https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing

## Guardrail

- Jangan test-50.
- Jangan mengklaim adapter v3 final.
- Jangan memakai angka test-50 lama sebagai pembanding B5.
- Jangan retrain tanpa keputusan tim.
