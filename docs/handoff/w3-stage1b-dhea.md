# Handoff Stage 1b - Dhea

- **Tanggal:** 2026-11-29
- **Update r2:** 2026-12-03
- **Stage:** 1b (riset dataset/adapter v3)
- **Owner:** C (Dhea)
- **Branch awal:** `feat/w3-c-b5-diag`
- **Branch r2:** `feat/w3-integration`
- **Commit dataset v3:** `1ed8a2d`
- **Commit handoff awal:** `7df3601`
- **Status:** **NEGATIVE RESULT / candidate**, bukan final
- **Handoff 1a:** `docs/handoff/w3-stage1a-dhea.md`

## Yang dikerjakan

- Dataset v3: 700 contoh, 9 kind, 6 template per kind
- Adapter v3: `train/adapter_v3`
- Package adapter v3: `w3-c-adapter-v3/`
- Config:
  - `configs/b5_final.yaml` (v3, k10)
  - `configs/b5_final_k3.yaml` (v3, k3 legacy)
  - `configs/b5_final_k3_r2.yaml` (v3, k3 r2)
  - `configs/b5_final_rule.yaml` (v3, rule planner)
- B5 train-65 untuk varian legacy dan r2
- Report: `reports/b5_train65.md`

## Dataset v3

- SHA-256: `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- 700 contoh:
  - ingredients 140
  - directions 140
  - metadata 80
  - duration 80
  - quantity 60
  - multi_hop 60
  - temporal 60
  - no_recipe 40
  - out_of_period 40
- 0 passage test, 0 passage 1824, 0 query benchmark
- evidence 2 passage untuk seluruh contoh

## Adapter v3

- Path: `train/adapter_v3/`
- SHA-256 adapter: `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`
- Package: `w3-c-adapter-v3/`
- **Drive adapter v3:** https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing
- **Isi folder Drive:** `adapter/`, `logs/`, `dataset_v3.jsonl`, `dataset_v3.sha256`, `SHA256SUMS.txt`, `README.md`
- Training:
  - 1 epoch, 53 step
  - 418 train / 110 val
  - wall 10.004,5 s
  - peak RSS 2.790,0 MB
  - eval loss 0.0658 -> 0.0344

Verifikasi sebelum dipakai:

```powershell
Get-Content SHA256SUMS.txt
Get-FileHash adapter\adapter_model.safetensors -Algorithm SHA256
```

Adapter hash harus sama dengan `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`.
Jangan pakai adapter kalau hash tidak cocok.

## Hasil B5 train-65

| Config | Abstain | Non-abstain |
| --- | ---: | ---: |
| B4 baseline | 48/65 | 17 |
| v3 k10 | 57/65 | 8 |
| v3 k3 | 53/65 | 12 |
| v3 rule k10 | 59/65 | 6 |

Kesimpulan: **v3 belum lebih baik dari B4**. `k3` hanya menurunkan abstain,
bukan memperbaiki kebenaran jawaban.

## Update r2 Stage 3

Angka legacy di atas tidak boleh dicampur dengan era r2.

| Config | Schema | Abstain | Non-abstain | Verifikasi |
| --- | ---: | ---: | ---: | --- |
| B4 r2 | 62/65 | 54/65 | **11** | 38 query, 11 supported, 18 refuted |
| B5 v2 r2 | 65/65 | 65/65 | 0 | 0 |
| B5 v3 k10 r2 | 65/65 | 61/65 | 4 | 11 query, 4 supported, 6 refuted |
| B5 v3 k3 r2 | 65/65 | **59/65** | **6** | 16 query, 6 supported, 3 refuted |

Kesimpulan r2:

- B5 v2 r2 tetap gagal total.
- B5 v3 k3 r2 varian B5 terbaik: 6 menjawab.
- B4 r2 tetap lebih baik: 11 menjawab.
- B5 v3 tetap **negative/candidate**; B4 tetap baseline utama.
- `k3` adalah varian retrieval, bukan B5 utama.

Detail dan artefak r2 ada di `reports/b5_train65.md` dan
`docs/handoff/w3-c-final-handoff.md`.

## OOD 1824 v3

- Definisi: 12 query train-65 + 10 query test-50 = 22 query yang menyebut 1824.
- B5 k10: schema 22/22, abstain 21, menjawab 1 (`q008`).
- B5 k3: 12 query dev, schema 12/12, abstain 11, menjawab 1 (`q040`, salah).
- K3 tidak dijalankan di test-50.
- Detail: `reports/b5_ood1824.md`.

## Spot-check kualitas test-50

- 8 jawaban B5 dibandingkan dengan gold: 4/8 mengandung isi benar (1 tidak
  ringkas), 4/8 salah (`q025`, `q026`, `q062`, `q063`).
- `q025`/`q026` salah karena retrieval (`q025` gold rank 7; `q026` gold miss
  top 10); `q062`/`q063` residual temporal/yes-no.
- Schema valid 8/8 bukan ukuran kualitas.
- Detail: `reports/b5_answer_quality_test50.md`.

## Acceptance Stage 1b

- [x] Dataset v3 dibuat + audit
- [x] Adapter v3 dilatih + hash
- [x] Package adapter v3 dibuat
- [x] B5 train-65 dijalankan
- [ ] q003 benar
- [ ] q021 benar
- [ ] kualitas lebih baik dari B4
- [ ] siap final

**Status acceptance: FAIL.**

## Known issues

- q003 `out_of_period`, planner `"q"`
- q010 salah
- q021 salah
- q043 hilang saat k3
- planner masih bisa menghasilkan `"q"`
- adapter masih salah memilih passage untuk duration/quantity

## Handoff ke Lois

- Pakai **B4 sebagai baseline utama**.
- B5 v3 disimpan sebagai **negative result / candidate**.
- Jangan freeze B5 sebagai final.
- Test-50 r2 sudah dijalankan Vio; jangan dipakai untuk tuning.
- Kalau tim tetap mau B5, putuskan apakah:
  1. pakai B4,
  2. retrain v3.1,
  3. dokumentasikan known limitation.

## Checklist owner berikutnya

- [ ] baca `reports/b5_train65.md`
- [ ] cek hash adapter + config
- [ ] putuskan B4 baseline vs B5 v3 candidate
- [ ] gunakan test-50 r2 hanya sebagai evaluasi, bukan tuning
- [ ] catat keputusan di handoff Lois
