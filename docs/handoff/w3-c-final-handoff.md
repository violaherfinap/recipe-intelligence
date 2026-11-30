# Handoff Final C/Dhea - Week 3

- **Owner:** C (Dhea)
- **Tanggal:** 2026-11-29
- **Branch:** `feat/w3-c-b5-diag`
- **Commit dataset v3:** `1ed8a2d`
- **Commit handoff awal:** `7df3601`
- **Status:** **B5 negative result / candidate**, bukan final
- **Drive adapter v3:** https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing

> **Kalau hanya membuka satu file, file ini cukup.** Detail tambahan ada di
> bagian 14, tetapi keputusan, hasil, artefak, dan langkah berikutnya sudah
> lengkap di sini.

## 1. Ringkasan

Adapter v2 gagal total: 65/65 abstain. Dataset v3 + adapter v3 memperbaiki
non-abstain, tetapi **belum lebih baik dari B4**.

Keputusan: **B4 menjadi baseline utama Week 3**. B5 v3 disimpan sebagai
negative result/candidate, bukan final. **Test-50 belum dijalankan.**

## 2. Status akhir

| Item | Status |
| --- | --- |
| Dataset v3 | selesai, audit bersih |
| Adapter v3 | selesai dilatih, candidate |
| B5 train-65 v3 | selesai |
| B5 OOD 1824 v3 | belum |
| B5 test-50 | belum, ditahan |
| Report B5 train-65 | selesai |
| Report B5 test-50 | belum |
| Stage 1a diagnostic | selesai, negative |
| Stage 1b adapter v3 | selesai, negative/candidate |
| Acceptance Stage 1b | **FAIL** |

## 3. Yang sudah dikerjakan

### Stage 1a

- `b5_rule` dan `b5_rule_nosuff`: **65/65 abstain**.
- Adapter v2 selalu menghasilkan `no_recipe` / `out_of_period`.
- Planner dan sufficiency bukan penyebab utama.
- Report: `reports/b5_diagnostic_stage1a.md`.

### Stage 1b

- Dataset v3: 700 contoh, 9 kind, 6 template per kind.
- Adapter v3 dilatih dari dataset v3.
- B5 train-65 dijalankan untuk k10, k3, dan rule planner.
- Hasil terbaik v3 tetap belum mengalahkan B4.
- Report: `reports/b5_train65.md`.

## 4. Hasil B5 train-65

| Config | Schema | Abstain | Non-abstain | Verification |
| --- | ---: | ---: | ---: | ---: |
| B4 baseline | 61/65 | 48/65 (73,8%) | 17 | 38 query, 17 supported |
| B5 v3 k10 | 65/65 | 57/65 (87,7%) | 8 | 13 query, 9 supported |
| B5 v3 k3 | 65/65 | **53/65 (81,5%)** | **12** | 19 query, 15 supported |
| B5 v3 rule k10 | 65/65 | 59/65 (90,8%) | 6 | 13 query, 6 supported |

B4 test-50 yang sudah ada: **39/50 abstain**. Tidak ada B5 test-50.

## 5. Mengapa B5 v3 belum dipakai

- q003 `out_of_period`, planner `"q"`.
- q010 salah.
- q021 salah.
- q043 hilang saat k3.
- Planner masih bisa menghasilkan `"q"`.
- Adapter salah memilih passage untuk duration/quantity.
- `final_k: 3` hanya menurunkan abstain, bukan memperbaiki kebenaran jawaban.

## 6. Keputusan

1. **B4 baseline utama.**
2. **B5 v3 = negative result / candidate.**
3. **Jangan freeze B5 final.**
4. **Jangan test-50.**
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

## 9. Config kandidat

| File | SHA-256 | Catatan |
| --- | --- | --- |
| `configs/b5_final.yaml` | `369b5c2ab320a476b190a0ec734dff0f84bf4b06b27490a31d1ed90f1369d2ff` | v3, k10 |
| `configs/b5_final_k3.yaml` | `3b41a50a8678b12250a916db2eedc3d1920f5159f122d3e2aba3fd0f60d667af` | v3, k3, varian terbaik |
| `configs/b5_final_rule.yaml` | `5358349a7e8414358ae355858413fdc484606cefd2efad40d4e42b11c62788be` | v3, rule planner |

`b5_final_k3` adalah varian v3 terbaik, tetapi **tetap bukan final**.
Jangan freeze config ini tanpa keputusan Lois.

> **Koreksi Stage 3 (2026-11-30):** hash `configs/b5_final.yaml` berubah menjadi
> `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47`
> karena gate split + coverage 0,20. Hash `369b5c2a...` di atas adalah era
> Stage 1/legacy. Adapter v3 sudah diverifikasi Lois (14/14 manifest OK).

## 10. Artefak

| Artefak | Path | Status |
| --- | --- | --- |
| Dataset v3 | `train/dataset_v3.jsonl` | ada |
| Hash dataset v3 | `train/dataset_v3.sha256` | ada |
| Audit dataset v3 | `train/dataset_v3_audit.json` | ada |
| Adapter v3 | `train/adapter_v3/` | lokal, gitignored |
| Log v3 | `train/logs_v3/` | lokal, gitignored |
| Package v3 | `w3-c-adapter-v3/` | lokal + Drive |
| B5 v3 k10 | `artifacts/runs/b5-v3-train65/` | lokal |
| B5 v3 k3 | `artifacts/runs/b5-v3-k3-train65/` | lokal |
| B5 v3 rule | `artifacts/runs/b5-v3-rule-train65/` | lokal |
| Report B5 | `reports/b5_train65.md` | ada |
| Diagnostic 1a | `reports/b5_diagnostic_stage1a.md` | ada |

## 11. Next per orang

### Anin (B) - Stage 2

- Mulai Stage 2: verifier fix + sufficiency.
- Branch: `feat/w3-b-stage2-anin` dari `a129e30` + cherry-pick `780a110`.
- Unit test q099/q062.
- B4 train-65 verifier-only.
- Jangan test-50.

### Lois (A) - Stage 3

- Baca file ini sampai selesai.
- Putuskan: **B4 baseline** atau **B5 v3 candidate**.
- Jangan freeze B5 final jika v3 ditolak.
- Kalau B4 dipilih, siapkan config final B4 dan tag.
- Jangan test-50 sebelum keputusan.
- Tag final hanya di `feat/w3-integration`.

### Vio (D) - Stage 4

- A3/A4/A6 dan B4/B5 test-50 hanya setelah freeze.
- 3 seed subset.
- Jangan test-50 sebelum config final.
- Kalau B5 v3 tidak dipakai, jalankan B4 sebagai baseline utama.
- Merge/tag final hanya di `feat/w3-integration` dengan approval Lois.

## 12. Open decisions

1. B4 baseline final atau B5 v3 candidate?
2. Perlu v3.1 retrain atau tidak?
3. Kapan test-50 dijalankan?
4. Apakah B5 v3 tetap dikirim ke Vio sebagai candidate?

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

- Jangan test-50.
- Jangan commit adapter/logs.
- Jangan klaim B5 v3 final.
- Jangan memakai test-50 untuk memilih config.
- Jangan retrain tanpa keputusan tim.
- Jangan merge branch pribadi ke `dev`/`main`.
- Jangan pakai adapter jika hash tidak cocok.
