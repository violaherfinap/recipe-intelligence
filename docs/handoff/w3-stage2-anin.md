# Handoff Stage 2 - Anin (B)

- **Stage:** 2 - verifier fix + sufficiency, Stage 3 masuk
- **Owner:** B (Anin)
- **Tanggal:** 2026-11-29
- **Branch:** `feat/w3-b-stage2-anin`
- **Commit kode:** `b465471` (gate + tes); commit report/handoff menyusul di branch yang sama
- **Base:** `a129e30` (Stage 1a Dhea) + cherry-pick `03cf7e5..780a110`
- **Push:** `origin feat/w3-b-stage2-anin`
- **Test-50:** **tidak dijalankan dan tidak dibaca.**

## 1. Ringkasan

Stage 2 menyelesaikan tiga hal di atas fix verifier yang sudah ada:

1. Gate sufficiency dipisah menjadi opsi `legacy`/`split`; default tetap
   `legacy` sehingga perilaku beku B4 tidak berubah.
2. Dua pola kegagalan acceptance (`q099`, `q062`) dikunci dengan unit test
   sintetis yang hanya bisa gagal karena rule, bukan karena NLI.
3. Usulan tau + gate split untuk ACC A, diukur di **full trace** 65/65 query.

`configs/b4.yaml` tidak diubah: `gate: legacy`, tau 0,17, NLI 0,5. Tidak ada
angka test-50 di branch ini.

## 2. Hasil

### 2.1 B4 train-65 verifier-only (`gate: legacy`)

Run `artifacts/runs/b4-train65-stage2-verifier/`, 65 query train, seed 1,
`gate: legacy`, tau 0,17:

| Item | Era `03cf7e5` | Stage 2 verifier-only |
| --- | ---: | ---: |
| Schema valid | 61/65 | 61/65 |
| Abstain | 48/65 (73,85%) | **54/65 (83,08%)** |
| Dijawab | 17 | 11 |
| Klaim SUPPORTED | 17 | 11 |
| Klaim dropped | 33 | 39 |
| Query abstain karena verifikasi | 21 | 27 |

6 query berubah dari dijawab menjadi abstain: `q003`, `q009`, `q044`, `q070`,
`q086`, `q090`. Tidak ada yang berubah dari abstain menjadi dijawab. Presisi
ketat 9/17 → 9/11. Detail per slice dan sumber abstain ada di
[`reports/b4_train65.md`](../../reports/b4_train65.md) era verifier-only Stage 2.

### 2.2 Usulan gate sufficiency (butuh ACC A)

Diukur pada `artifacts/runs/b4-train65-verifierfix/results.jsonl` (full trace,
65/65 query punya skor sufficiency):

| Kandidat | Balanced accuracy | Extra abstain |
| --- | ---: | ---: |
| `gate: legacy`, tau 0,17 (sekarang) | 0,8305 | - |
| `gate: split`, tau 0,17, `coverage_threshold: 0.20` | **0,8662** | `q101` |
| tau lain (0,16 / 0,15 / 0,13 ...) | turun | - |

- Tau tidak diusulkan berubah: 0,17 tetap terbaik, plateau 0,17-0,18.
- Gate split hanya mengubah satu query: `q101` (no-evidence, `score` 0,3536,
  `coverage` 0,000). TP answerable tetap 41/51.
- `retry.min_sufficiency` (0,35) masih di atas tau (0,17): 42/65 query memicu
  retry, 29 di antaranya answerable. Menyelaraskan ke 0,17 memangkas retry
  menjadi 22/65. Perlu run terpisah + ACC.
- Detail angka: [`reports/verifier_fix_train65.md`](../../reports/verifier_fix_train65.md)
  bagian "Usulan gate sufficiency (Stage 2)".

**Status: usulan, belum diaktifkan.** Config tetap `gate: legacy`.

## 3. File yang diubah

| File | Perubahan |
| --- | --- |
| `src/recipe_qa/config.py` | `AbstainConfig.gate: legacy\|split`, `coverage_threshold` (default 0,4; hanya dipakai `split`) |
| `src/recipe_qa/verify/sufficiency.py` | `should_abstain(..., gate=, coverage_threshold=)`; `legacy` identik dengan perilaku lama |
| `src/recipe_qa/pipeline/common.py` | meneruskan gate ke `should_abstain`, mencatat `gate` + `coverage_threshold` di `sufficiency` metadata |
| `tests/unit/test_verify_sufficiency.py` | 3 tes gate (legacy, split, gate tidak dikenal) |
| `tests/unit/test_stage2_acceptance.py` | pola `q099` + `q062` (baru) |
| `reports/b4_train65.md` | satu file semua era + bagian verifier-only Stage 2 |
| `reports/verifier_fix_train65.md` | bagian usulan tau + gate split + interaksi `retry.min_sufficiency` |
| `reports/README.md` | deskripsi dua report di atas |
| `docs/handoff/w3-stage2-anin.md` | file ini |

Catatan: `docs/handoff_log.md` sengaja tidak disentuh supaya merge dengan
`feat/w3-c-b5-diag` (yang juga menambah entri di ekor file) tidak konflik.

## 4. Command yang dijalankan

```powershell
uv run pytest -q
uv run ruff check .

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-stage2-verifier

uv run python tools/calibrate_sufficiency.py `
  --results artifacts/runs/b4-train65-verifierfix/results.jsonl `
  --qrels benchmark/qrels.jsonl `
  --out artifacts/runs/tau-stage2-verifierfix.json
```

Gate split sweep dihitung dari `results.jsonl` run yang sama (skrip inline di
handoff ini tidak disimpan; rumusnya `score < 0,17 OR coverage < cov_thr`).

## 5. Artefak + SHA-256

Semua artefak run **lokal dan gitignored**; hash dicatat supaya bisa diverifikasi
ulang setelah copy/Drive.

| Artefak | Path | SHA-256 |
| --- | --- | --- |
| Results Stage 2 | `artifacts/runs/b4-train65-stage2-verifier/results.jsonl` | `9c0f076331e3a80775412bfdc6e031e35b0280718e1eb266cde9dff3519420d8` |
| Summary Stage 2 | `artifacts/runs/b4-train65-stage2-verifier/summary.json` | `2d43453ac60774a4ca742322064c09721d2d975c34de68c076bc6e0632aa1e97` |
| Results full trace | `artifacts/runs/b4-train65-verifierfix/results.jsonl` | mengikuti era verifier-fix (lihat `reports/verifier_fix_train65.md`) |
| Kalibrasi tau | `artifacts/runs/tau-stage2-verifierfix.json` | lokal, hasil `tools/calibrate_sufficiency.py` |

`configs/b4.yaml` SHA-256 tetap
`57339e7b6b4a9d06630f26d7485d80d7fc2e5469c1fe5ab35831b240029c6a44`
(tidak diubah di branch ini).

## 6. Known issues

1. Gate split belum diaktifkan; `coverage_threshold: 0,4` default hanya
   placeholder dan tidak dipakai selama `gate: legacy`.
2. Sweep gate split memakai satu titik data no-evidence (`q101`); jangan
   mengklaim perbaikan generalisasi sebelum test-50 r2.
3. NLI netral per kalimat masih penyebab abstain terbesar (11 kasus) dan tidak
   disentuh di Stage 2.
4. `retry.min_sufficiency` belum diselaraskan dengan tau; usulan ada di report.
5. `q010` (angka dari langkah salah) dan `q089` (NLI netral) masih terbuka,
   di luar scope verifier Stage 2.

## 7. Checklist untuk Lois (Stage 3)

- [ ] Review diff `feat/w3-b-stage2-anin` terhadap `a129e30`; pastikan tidak
      ada perubahan `configs/b4.yaml`, threshold NLI, atau tau.
- [ ] ACC atau tolak `abstain.gate: split` + `coverage_threshold: 0.20`.
      Kalau di-ACC: ubah `configs/b4.yaml` di Stage 3, catat hash baru.
- [ ] ACC atau tolak usulan menyelaraskan `retry.min_sufficiency` ke tau.
- [ ] Merge `feat/w3-b-stage2-anin` ke `feat/w3-integration`.
- [ ] Jalankan ulang B4 train-65 dengan config final r2 (angka era r2 masuk
      `reports/b4_train65.md`).
- [ ] Freeze `w3-config-frozen-r2`, lalu B4 test-50 sekali.
- [ ] Verifikasi `q062`/`q099` yang sebenarnya di test-50 r2 (bukan di Stage 2).
