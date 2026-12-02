# Week 3 Stage 4 - Handoff ke Vio

- **Tanggal:** 2026-11-30
- **Owner handoff:** A (Lois)
- **Owner stage:** D (Vio)
- **Stage:** 4 dari one-pass `Dhea -> Anin -> Lois -> Vio`
- **Branch:** `feat/w3-d-stage4-vio`
- **Base resmi:** tag `w3-config-frozen-r2` (`bd9f76e`)
- **Integration HEAD saat handoff:** `0609689`
- **Status:** Stage 4 selesai di branch `feat/w3-d-stage4-vio`; menunggu
  approval Lois sebelum merge/tag.
- **Tag final:** `w3-test-s1` dan `w3-gate3`, hanya di `feat/w3-integration`,
  setelah approval Lois.

## 1. Prinsip

- Jangan mulai dari `w3-config-frozen` lama, `w3-base-a3`, atau branch pribadi.
- Base Vio adalah tag `w3-config-frozen-r2`; commit dokumentasi setelah tag
  diambil dengan merge `origin/feat/w3-integration`.
- Jangan tuning parameter dari test-50.
- Test-50 hanya sekali per config final.
- Jangan commit adapter/logs; adapter v3 lewat Drive + SHA-256.
- Jangan mengubah `configs/b4.yaml`, `configs/b5.yaml`, atau
  `configs/b5_final.yaml` yang sudah dibekukan.
- Untuk ablation A3/A4/A6, buat config turunan baru dan catat path + hash.
  Jangan menimpa config B4/B5.

## 2. Ambil base dan verifikasi

```powershell
git fetch origin --tags

git rev-parse --short "w3-config-frozen-r2^{}"
# harus: bd9f76e

git switch -c feat/w3-d-stage4-vio w3-config-frozen-r2
git merge --ff-only origin/feat/w3-integration

git log -1 --oneline
# harus sama dengan HEAD feat/w3-integration saat itu (handoff: 0609689)

git status --short
# harus bersih
```

Kalau `git merge --ff-only` gagal, **stop** dan tanya Lois.

Verifikasi hash config:

```powershell
Get-FileHash configs/b4.yaml -Algorithm SHA256
Get-FileHash configs/b5.yaml -Algorithm SHA256
Get-FileHash configs/b5_final.yaml -Algorithm SHA256
```

| File | SHA-256 |
| --- | --- |
| `configs/b4.yaml` | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` |
| `configs/b5.yaml` | `704b2f21e81b40d8876e2c9cf2cc5e6c7e49ed703d9d5e03b37839e21973f725` |
| `configs/b5_final.yaml` | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` |

Jalankan:

```powershell
uv run pytest -q
uv run ruff check .
```

## 3. Adapter v3

- Drive:
  https://drive.google.com/drive/folders/1gNoqoRGDzvVmva9AVWvC6sXZybrGxCwl?usp=sharing
- Adapter SHA-256:
  `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`
- Dataset v3 SHA-256:
  `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- Lois sudah memverifikasi package lokal: 14/14 entri `SHA256SUMS.txt` cocok.
- Vio tetap wajib mengunduh ulang dari Drive dan memverifikasi hash.
- Letakkan adapter di `train/adapter_v3/` (gitignored). Jangan commit.
- Kalau hash berbeda: **stop, jangan jalankan B5, lapor Lois.**

```powershell
Get-Content SHA256SUMS.txt
Get-FileHash adapter\adapter_model.safetensors -Algorithm SHA256
Get-FileHash dataset_v3.jsonl -Algorithm SHA256
```

## 4. Run test-50

Gunakan out-dir dengan suffix `-vio` agar tidak menimpa artefak era lama di
mesin yang sama. Di clone bersih, path standar juga boleh; catat path final.

### 4.1 B4 test-50 resmi

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1-vio
```

Run ini adalah run resmi Stage 4. Run Lois (`b4-test50-s1-r2`) adalah bukti
Stage 3, bukan pengganti run Vio.

### 4.2 B5 test-50

```powershell
uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-test50-s1-vio
```

- B5 adalah kandidat/negative result; jangan klaim final.
- B5 train-65 Dhea memakai gate legacy; test-50 ini memakai gate split.
  Catat era mismatch sebagai known limitation.
- Jangan memakai `b5_final_k3`, `b5_final_rule`, `b5_rule*`, atau `b5_v3`.

### 4.3 A3 verifier off/on + repair

Aturan: A3 final harus **B4 verifier off vs on**, bukan B3 vs B4.

- Verifier on: `configs/b4.yaml` (sudah ada).
- Verifier off: buat config turunan dari `configs/b4.yaml`, misalnya
  `configs/a3_b4_verifier_off.yaml`, dengan `verification.enabled: false`.
  Jangan memakai `configs/a3_verify.yaml` sebagai A3 final karena itu B3 +
  verifier (dev), bukan B4.
- Catat path + SHA-256 kedua config.
- Jalankan dua run test-50 dengan query dan evaluasi yang sama.
- Jangan klaim perbaikan verifier tanpa pasangan off/on.
- T3 citation gate = accepted no-op; jangan klaim `span_mismatches` diperbaiki.

### 4.4 A4

- A4 = efek adapter pada B4. Di repo ini `b5_final.yaml` = B4 + adapter v3
  (selisih hanya `model.adapter`).
- Sebelum run, konfirmasi ke Lois apakah A4 memakai `b5_final.yaml` atau config
  turunan A4.
- Jika memakai config yang sama dengan B5, **jangan jalankan test-50 duplikat**;
  gunakan hasil B5 dan tulis di report bahwa A4 dan B5 memakai config identik.
- Catat keputusan dan hash config di `reports/a4_test50.md`.

### 4.5 A6 fixed vs adaptive retrieval

- A6 = fixed vs adaptive retrieval.
- Belum ada config bernama `adaptive` di repo. Konfirmasi definisi final ke Lois
  sebelum run.
- Kandidat: fixed memakai retrieval tetap; adaptive memakai planner/subquery.
  Buat dua config turunan dari B4, catat path + hash, lalu satu run test-50 per
  config.
- Jangan memilih definisi A6 berdasarkan hasil test-50.

### 4.6 3 seed subset

- Pilih subset kecil **sebelum** run dan catat daftar `query_id` di report.
  Jangan memilih query berdasarkan hasil test-50.
- Jalankan B4 dan B5 untuk seed 1/2/3 (buat config turunan dengan
  `model.seed` berbeda; catat hash tiap config).
- Output: `artifacts/runs/b4-seed*-vio`, `artifacts/runs/b5-seed*-vio`.
- Laporkan variance schema/abstain, bukan hanya mean.

## 5. Reports wajib

Buat/isi:

- `reports/b5_test50.md`
- `reports/a3_test50.md`
- `reports/a4_test50.md`
- `reports/a6_test50.md`
- update `reports/README.md`
- `docs/handoff/w3-stage4-vio.md`
- update `docs/handoff_log.md`
- update checklist Gate 3 di `docs/handoff/w3.md`

Setiap report wajib memuat:

- config path + SHA-256;
- query split dan seed;
- schema valid, abstain, verification, latency;
- path artefak + SHA-256 `results.jsonl` dan `summary.json`;
- known issues;
- pernyataan bahwa tidak ada tuning test-50.

## 6. Merge dan tag final

Setelah semua run + report selesai:

```powershell
git fetch origin --tags
git switch feat/w3-integration
git merge --no-ff origin/feat/w3-d-stage4-vio

git tag -a w3-test-s1 -m "Week 3 test-50 seed 1"
git tag -a w3-gate3 -m "Week 3 gate"

git push origin feat/w3-integration w3-test-s1 w3-gate3
```

Syarat:

- Lois sudah menyetujui hasil dan tag.
- Catat di `docs/handoff/w3-stage4-vio.md`: siapa yang menyetujui, kapan, dan
  commit integration yang di-tag.
- Tag hanya di `feat/w3-integration`, bukan di branch pribadi Vio.

### 6.1 Approval dan tag

- **Disetujui oleh:** Lois
- **Tanggal:** 2026-12-02
- **Merge commit integration:** `0cbf2b1` (`Merge branch
  'feat/w3-d-stage4-vio' into feat/w3-integration`)
- **Commit approval:** commit yang memuat bagian ini (child `0cbf2b1`)
- **Tag:** `w3-test-s1` dan `w3-gate3` menunjuk ke commit approval ini di
  `feat/w3-integration`.

## 7. Acceptance Stage 4

- [x] B5 test-50 ada.
- [x] A3/A4/A6 test-50 ada.
- [x] 3 seed subset B4/B5 ada.
- [x] Hash `configs/b5_final.yaml` diverifikasi ulang dan cocok
  (`2ea650ff...`).
- [x] Adapter v3 diverifikasi ulang dan cocok (`44a1e6b9...`).
- [x] `reports/b5_test50.md`, `a3_test50.md`, `a4_test50.md`, `a6_test50.md`
  ada.
- [x] Semua artefak punya SHA-256.
- [x] `docs/handoff/w3-stage4-vio.md` ada.
- [x] Tag `w3-test-s1`/`w3-gate3` ada di `feat/w3-integration` (commit `fe9ccd6`).
- [x] Tidak ada test-50 tuning.

## 8. Guardrail

- Jangan test-50 sebelum base r2 terverifikasi.
- Jangan tuning parameter dari hasil test-50.
- Jangan memakai passage test/1824 untuk training atau few-shot.
- Jangan commit adapter/logs.
- Jangan merge ke `dev`/`main`.
- Jangan mengubah `benchmark/queries_test.jsonl`, qrels, atau split.
- Jangan menimpa `reports/b4_train65.md`; tambah bagian baru jika perlu.
- Ablation dihitung config berbeda; masing-masing satu run dan didaftar.
- Kalau hash/config/artifact tidak cocok: stop dan tanya Lois.

## 9. Known limitations

- B5 adalah kandidat/negative result; B5 train-65 legacy vs test-50 split.
- B4 test-50 r2 Lois: proxy false refusal 33/39; latensi antar-run tidak stabil.
- A3 citation gate T3 = accepted no-op.
- A4/A6 membutuhkan keputusan config final sebelum run.
- 3 seed subset harus didefinisikan sebelum run.
- Runtime 7 run besar realistis 4-6 jam; jangan dijalankan bersamaan dengan
  inference lain.

## 10. Artefak referensi Stage 3

| Artefak | SHA-256 |
| --- | --- |
| B4 train-65 r2 `results.jsonl` | `18d2e0b1bd2552a4e5e309242f1c6e5b3493a4b71d4439674d63c43f6ba52382` |
| B4 train-65 r2 `summary.json` | `2ad0a6076160850ec77500c6b5909bea8291b1fc51ff4da3d5e655b3a567f3a1` |
| B4 test-50 r2 `results.jsonl` | `d1864151197ee56f826e81436145e72410f298801e3708763ee6a67009760dd9` |
| B4 test-50 r2 `summary.json` | `438527a33c7c5cfad3f9814446e250d5c27c9e08e8629db71df908909aea4e98` |

**Handoff detail Stage 3:** `docs/handoff/w3-stage3-lois.md`.


## 11. Status eksekusi Vio (2026-11-30)

- **Branch:** `feat/w3-d-stage4-vio`; base `w3-config-frozen-r2`
  (`bd9f76e`); HEAD setelah merge integration `5ddb1d9`.
- **Verifikasi ulang:** `b4`/`b5`/`b5_final` hash cocok; adapter v3 14/14
  manifest + `44a1e6b9...`; dataset v3 `cb051765...`.
- **Run selesai:** B4 test-50 resmi, B5 test-50, A3 off/on, A6 fixed/adaptive,
  3 seed subset B4/B5. A4 memakai artefak B5 karena `b5_final` identik dengan
  B4 + adapter; tidak ada run duplikat.
- **Metrik kunci:**
  - B4: schema 49/50, abstain 44, verifikasi 31 query (6/14/32/25),
    p50 69.083,8 ms.
  - B5: schema 50/50, abstain 42, verifikasi 16 query (8/8/12/8),
    p50 45.473,0 ms; no-evidence 0/11; R@10 0,4021; `q062` salah,
    `q063` "Yes.".
  - A3 off: schema 47, abstain 21, `q104` false no-evidence; on memblokir
    `q104`/`q062` tetapi coverage turun.
  - A6 adaptive = B4; fixed schema 48, abstain 43, R@10 0,5171,
    p50 25.601,5 ms, format error `q057`/`q060`, `q028` meragukan.
  - Seed subset: B4 schema [19,20,20], abstain [19,17,17]; B5 schema
    [20,20,20], abstain [16,16,16]; seed 1 identik dengan potongan run penuh.
- **Reports:** `reports/b5_test50.md`, `a3_test50.md`, `a4_test50.md`,
  `a6_test50.md`, `seed_variance_test50.md`; `reports/README.md`,
  `docs/handoff_log.md`, `docs/contribution_matrix.md`, checklist Gate 3
  diperbarui.
- **Acceptance:** B5/A3/A4/A6/seed, hash config/adapter, reports, dan artefak
  hash terpenuhi. Tag `w3-test-s1`/`w3-gate3` dibuat di `feat/w3-integration`
  setelah approval.
- **Approval:** Lois, 2026-12-02; merge commit `0cbf2b1`; tag menunjuk ke commit
  approval ini. Tidak ada blocker.
- **Validasi akhir:** `uv run pytest -q` 263 lulus; `uv run ruff check .`
  bersih.
- **Artefak besar:** semua di `artifacts/runs/*-vio` (lokal, gitignored);
  adapter/log tidak di-commit.
