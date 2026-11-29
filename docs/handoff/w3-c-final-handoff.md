# Handoff Final C/Dhea - Week 3

- **Owner:** C (Dhea)
- **Tanggal:** 2026-11-29
- **Branch:** `feat/w3-c-b5-diag`
- **Commit dataset v3:** `1ed8a2d`
- **Status:** **B5 negative result / candidate**, bukan final
- **Handoff 1a:** `docs/handoff/w3-stage1a-dhea.md`
- **Handoff 1b:** `docs/handoff/w3-stage1b-dhea.md`
- **Report B5:** `reports/b5_train65.md`

## 1. Ringkasan

Adapter v2 gagal total: 65/65 abstain. Dataset v3 + adapter v3 memperbaiki
non-abstain, tetapi belum lebih baik dari B4.

Keputusan: **B4 menjadi baseline utama Week 3**. B5 v3 disimpan sebagai
negative result/candidate. **Test-50 belum dijalankan.**

## 2. Hasil kunci

### Dataset

- Dataset v3: 700 contoh, 9 kind, 6 template per kind
- SHA-256: `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- 0 passage test, 0 passage 1824, 0 query benchmark

### Adapter v3

- Adapter: `train/adapter_v3`
- SHA-256: `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`
- Package: `w3-c-adapter-v3/`
- Drive: **pending upload**
- Training: 53 step, 418/110, 10.004,5 s, peak 2.790 MB, eval loss 0.0658 -> 0.0344

### B5 train-65

| Config | Abstain | Non-abstain |
| --- | ---: | ---: |
| B4 baseline | 48/65 | 17 |
| B5 v3 k10 | 57/65 | 8 |
| B5 v3 k3 | 53/65 | 12 |
| B5 v3 rule k10 | 59/65 | 6 |

## 3. Mengapa B5 v3 belum dipakai

- q003 `out_of_period`, planner `"q"`
- q010 salah
- q021 salah
- q043 hilang saat k3
- planner masih bisa menghasilkan `"q"`
- adapter salah memilih passage untuk duration/quantity

## 4. Keputusan

1. **B4 baseline utama.**
2. **B5 v3 = negative result / candidate.**
3. **Jangan freeze B5 final.**
4. **Jangan test-50.**
5. **Jangan klaim adapter v3 memperbaiki kualitas.**
6. Retrain v3.1 hanya jika tim punya alasan baru.

## 5. Branch dan commit

- Branch: `feat/w3-c-b5-diag`
- Commit dataset v3: `1ed8a2d`
- Handoff 1a: `docs/handoff/w3-stage1a-dhea.md`
- Handoff 1b: `docs/handoff/w3-stage1b-dhea.md`
- Report: `reports/b5_train65.md`
- Diagnostic 1a: `reports/b5_diagnostic_stage1a.md`

## 6. Artefak

| Artefak | Path | Status |
| --- | --- | --- |
| Dataset v3 | `train/dataset_v3.jsonl` | ada |
| Hash dataset v3 | `train/dataset_v3.sha256` | ada |
| Audit dataset v3 | `train/dataset_v3_audit.json` | ada |
| Adapter v3 | `train/adapter_v3/` | lokal, gitignored |
| Log v3 | `train/logs_v3/` | lokal, gitignored |
| Package v3 | `w3-c-adapter-v3/` | lokal, gitignored |
| B5 v3 k10 | `artifacts/runs/b5-v3-train65/` | lokal |
| B5 v3 k3 | `artifacts/runs/b5-v3-k3-train65/` | lokal |
| B5 v3 rule | `artifacts/runs/b5-v3-rule-train65/` | lokal |
| Report B5 | `reports/b5_train65.md` | ada |

## 7. Next per orang

### Anin (B)

- Mulai Stage 2: verifier fix + sufficiency.
- Gunakan branch Stage 1a dan `780a110`.
- Unit test q099/q062.
- B4 train-65 verifier-only.
- Jangan test-50.

### Lois (A)

- Baca handoff 1a dan 1b.
- Putuskan: B4 baseline atau B5 v3 candidate.
- Jangan freeze B5 final jika v3 ditolak.
- Kalau B4 dipilih, siapkan config final B4 dan tag.
- Jangan test-50 sebelum keputusan.

### Vio (D)

- A3/A4/A6 dan B4/B5 test-50 hanya setelah freeze.
- 3 seed subset.
- Jangan test-50 sebelum config final.
- Kalau B5 v3 tidak dipakai, jalankan B4 sebagai baseline utama.

## 8. Open decisions

1. B4 baseline final atau B5 v3 candidate?
2. Perlu v3.1 retrain atau tidak?
3. Kapan test-50 dijalankan?
4. Apakah B5 v3 tetap dikirim ke Vio sebagai candidate?

## 9. Guardrail

- Jangan test-50.
- Jangan commit adapter/logs.
- Jangan klaim B5 v3 final.
- Jangan memakai test-50 untuk memilih config.
- Jangan retrain tanpa keputusan tim.
- Jangan merge branch pribadi ke `dev`/`main`.
