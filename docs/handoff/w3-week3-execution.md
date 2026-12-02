# Handoff Eksekusi Week 3 - One-Pass 4 Orang

- **Owner dokumen:** C (Dhea)
- **Tanggal:** 2026-11-29
- **Tujuan:** menyelesaikan seluruh deliverable Week 3 dengan kualitas yang bisa dipertanggungjawabkan
- **Prinsip:** setiap orang bekerja **sekali**, lalu handoff sekali. Tidak ada yang kembali ke stage sebelumnya.
- **Urutan:** `Dhea -> Anin -> Lois -> Vio`
- **Deadline:** tidak dipakai; fokus pada penyelesaian dan kualitas

## 1. Definisi selesai

Week 3 selesai jika:

- B4 test-50 ada
- B5 train-65/OOD/test-50 ada
- A3/A4/A6 test-50 ada
- 3 seed subset B4/B5 ada
- `reports/b4_train65.md`, `reports/b4_test50.md` ada
- `reports/b5_train65.md`, `reports/b5_test50.md` ada
- `reports/a3_test50.md`, `reports/a4_test50.md`, `reports/a6_test50.md` ada
- `reports/verifier_fix_train65.md` ada
- Semua artefak punya hash
- Tag `w3-config-frozen-r2`, `w3-test-s1`, `w3-gate3` ada
- Gap yang tidak bisa ditutup ditulis jujur sebagai known limitation

## 2. Posisi saat ini

Status terbaru 2026-12-02 (setelah Stage 4/Gate 3):

- Branch aktif: `feat/w3-integration` (`fe9ccd6`)
- Tag `w3-config-frozen-r2`: `bd9f76e`
- B4 train-65 r2: schema 62/65, abstain 54/65
- B4 test-50 r2: schema 49/50, abstain 44/50
- Adapter v3: diverifikasi Lois 2026-11-30 (14/14 manifest OK); Vio re-verify
- B5 test-50, A3/A4/A6, 3 seed: selesai (Stage 4); B5 tetap negative result
- Tag `w3-test-s1`/`w3-gate3`: ada, menunjuk `fe9ccd6`
- Approval Stage 4: Lois, 2026-12-02

### Snapshot 2026-11-29 (historis)

- Branch aktif saat itu: `feat/w3-c-b5-diag`
- B5 prep: **65/65 abstain**
- `configs/b5_rule.yaml`: ada, tetapi run ter-abort
- `configs/b5_rule_nosuff.yaml`: belum dibuat
- Anin: `feat/w3-b-verifier-fix` (`780a110`), belum merge
- Vio: branch D belum terlihat di remote
- Lois: integration `03cf7e5`, belum ada `w3-config-frozen-r2`
- Test-50: belum
- Tag `w3-test-s1`/`w3-gate3`: belum

### Koreksi fakta (snapshot 2026-11-29)

- `feat/w3-c-b5-diag` **belum ada di origin** saat snapshot. Stage 1 sudah
  membuat dan push branch ini.
- `configs/b5_rule.yaml`, `b5_rule_nosuff.yaml`, `b5_v3.yaml`, dan
  `train/dataset_v3*` belum ada di remote saat snapshot. Stage 1 sudah
  membuat dan push.
- Jangan klaim q001/q005 sama-sama retrieval miss. q001 miss; q005 ada di
  rank 8/10. Stage 1 wajib audit gold rank, bukan berasumsi.

## 3. Prinsip one-pass

- Setiap stage harus selesai, tested, dan punya report sebelum handoff.
- Jika stage gagal, perbaiki **di dalam stage itu** atau tulis negative result.
- Tidak ada yang mengembalikan pekerjaan ke stage sebelumnya.
- Handoff hanya sekali per orang.
- Tanpa file handoff stage, stage berikutnya tidak boleh mulai.
- **Branch ter-push + handoff tertulis = stage berikutnya lanjut**, walaupun
  acceptance gagal. Kegagalan ditulis sebagai negative result/known limitation,
  bukan menghentikan tiga orang berikutnya.
- Deadline 30 Nov **tidak dipakai** di handoff ini; fokus pada penyelesaian
  dan kualitas.

## 4. Format handoff wajib

Setiap stage wajib membuat file:

```text
docs/handoff/w3-stage1a-dhea.md
docs/handoff/w3-stage1b-dhea.md
docs/handoff/w3-stage2-anin.md
docs/handoff/w3-stage3-lois.md
docs/handoff/w3-stage4-vio.md
```

Isi wajib:

- stage, owner, tanggal
- branch, commit hash, base commit
- file yang diubah
- command yang dijalankan
- hasil/metrik
- path artefak + SHA-256
- known issues
- checklist untuk owner berikutnya

## 5. Branch dan sumber

| Stage | Owner | Ambil dari | Branch | Push/merge |
| --- | --- | --- | --- | --- |
| 1a | Dhea | `03cf7e5` + `6d75cdc` | `feat/w3-c-b5-diag` | push origin |
| 1b | Dhea | lanjut branch 1a | `feat/w3-c-b5-diag` | push origin |
| 2 | Anin | Dhea 1a + `780a110` | `feat/w3-b-stage2-anin` | push origin |
| 3 | Lois | Dhea 1a/1b + Anin final | `feat/w3-integration` | push + tag `w3-config-frozen-r2` |
| 4 | Vio | `w3-config-frozen-r2` | `feat/w3-d-stage4-vio` | push branch, merge ke integration, tag `w3-test-s1`/`w3-gate3` di integration |

Aturan:

- Jangan ambil branch pribadi orang lain di luar handoff stage.
- Jangan merge ke `dev`/`main`.
- Jangan commit adapter/logs. Adapter v3 di-upload ke Drive + SHA-256.
- Jangan test-50 sebelum `w3-config-frozen-r2`.
- Tag final **hanya di `feat/w3-integration`**, bukan di branch pribadi Vio.
  Vio melakukan merge report + tag di integration dengan approval Lois.
- Stage 4 wajib memakai **`configs/b5_final.yaml`** yang path + hash-nya
  dicatat di handoff Stage 3. Jangan memakai `b5_rule*` atau `b5_v3` sebagai
  config test-50.
- B4 train-65 harus diukur ulang di r2, atau report diberi label era
  `03cf7e5`. Jangan mencampur angka train-65 lama dengan test-50 r2.
- Tau: Stage 2 mengusulkan + mengirim diff; Stage 3 Lois memberi ACC dan
  mencatat hash `configs/b4.yaml` baru.
- Jangan memilih tau dari run yang ter-censor verifikasi; ukur di verifier-off
  atau full trace.
- Cek `retry.min_sufficiency` vs tau baru sebelum menurunkan tau.

---

## Stage 1 - Dhea

**Branch:** `feat/w3-c-b5-diag`  
**Base:** `03cf7e5` + B5 code `6d75cdc`  
**Push:** `origin feat/w3-c-b5-diag`

Stage 1 dipecah menjadi **1a deterministik** dan **1b riset**. Anin mulai setelah
1a, tidak menunggu 1b.

### 1a - Handoff deterministik ke Anin

#### 1a.1 Selesaikan diagnostic B5

1. Rerun `b5_rule` yang ter-abort:

```powershell
uv run python tools/run_config.py --config configs/b5_rule.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-train65-rule
```

2. Buat `configs/b5_rule_nosuff.yaml` dari `b5_rule.yaml`, ubah:

```yaml
abstain:
  sufficiency: false
```

3. Jalankan:

```powershell
uv run python tools/run_config.py --config configs/b5_rule_nosuff.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-train65-rule-nosuff
```

4. Simpulkan: planner issue, sufficiency issue, atau adapter issue.

#### 1a.2 Pisahkan planner dari adapter

- planner memakai rule planner atau base model tanpa adapter
- hilangkan subquery rusak seperti `"How long"` dan `"q"`
- file utama:
  - `src/recipe_qa/pipeline/common.py`
  - `src/recipe_qa/pipeline/planner.py`
- tambah test yang memastikan planner tidak memakai adapter

#### 1a.3 Retrieval dan prompt

- audit gold rank, jangan berasumsi:
  - q001 miss
  - q005 ada di rank 8/10
- pakai hasil 1a.1 sendiri untuk menentukan kasus list/JSON/format;
  angka B4 hanya referensi, bukan target B5
- perbaiki jawaban list/JSON
- perbaiki `format_error`
- file utama:
  - `src/recipe_qa/retrieval/`
  - `src/recipe_qa/generation/`
  - `prompts/registry/structured_v1.yaml`

#### 1a.4 `configs/b5_final.yaml` v2

- buat `configs/b5_final.yaml`
- **masih memakai adapter v2**: `model.adapter: train/adapter`
- catat path + SHA-256
- test config equality

#### 1a.5 B5 train-65/OOD v2

```powershell
uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-final-train65-v2
```

Ekstrak OOD 1824 dari `results.jsonl`.

#### Acceptance 1a

- schema valid 65/65
- tidak 65/65 abstain
- q003 dan q021 dijawab benar
- q010 boleh abstain
- planner tidak rusak
- tests + ruff bersih
- `reports/b5_train65.md` draft ada
- `configs/b5_final.yaml` + SHA-256 dicatat
- `docs/handoff/w3-stage1a-dhea.md` ada
- branch `feat/w3-c-b5-diag` di-push ke origin

**Handoff 1a ke Anin:** branch + commit + report + hasil diagnostic + known issues.

### 1b - Riset adapter v3, tidak memblokir Anin

**Batas file 1b:**

- boleh: `src/recipe_qa/training/`, `train/`, satu field `model.adapter` di `configs/b5_final.yaml`
- tidak boleh: `src/recipe_qa/pipeline/`, `src/recipe_qa/verify/`,
  `src/recipe_qa/generation/`, `prompts/`, `configs/b4.yaml`
- kalau butuh perubahan kode di luar training, pindahkan ke 1a

#### 1b.1 Dataset v3

Buat dataset v3 dari passage `split=train`:

- multi-passage evidence, bukan satu passage
- tipe pertanyaan: how long, how many, which two, temporal
- 6-8 template per jenis
- tetap `split=train`
- tanpa 1824
- tanpa query/gold test
- output:
  - `train/dataset_v3.jsonl`
  - `train/dataset_v3.sha256`
  - `train/dataset_v3_audit.json`

#### 1b.2 Adapter v3

- config: `train/lora_config_v3.yaml`
- output: `train/adapter_v3`
- jangan menimpa `train/adapter`
- adapter **tidak masuk Git**:
  - buat `w3-c-adapter-v3/`
  - upload ke Drive
  - catat link + manifest SHA-256
- manifest hash:

```powershell
Get-ChildItem w3-c-adapter-v3 -Recurse -File |
  Sort-Object FullName |
  Get-FileHash -Algorithm SHA256
```

#### 1b.3 Kalau berhasil

- tukar `model.adapter` di `configs/b5_final.yaml` ke `train/adapter_v3`
- update SHA-256 `b5_final.yaml`
- B5 train-65/OOD v3
- handoff 1b ke Lois **sebelum freeze Stage 3**
- Lois ACC + catat hash adapter dan config baru
- kalau 1b datang setelah 3.1, merge 1b **sebelum 3.3** dan ulangi
  `pytest` + `ruff`

#### 1b.4 Kalau gagal

- `configs/b5_final.yaml` tetap adapter v2
- tulis adapter v3 gagal sebagai known limitation
- handoff 1b tetap diberikan ke Lois

#### Acceptance 1b

- kalau sukses: adapter v3 Drive + manifest SHA, B5 train-65 v3, config hash baru
- kalau gagal: limitation tertulis, config v2 tetap
- `docs/handoff/w3-stage1b-dhea.md` ada
- branch di-push

**Handoff 1b ke Lois:** hasil adapter v3 + hash + keputusan sukses/gagal.

---

## Stage 2 - Anin

**Branch:** `feat/w3-b-stage2-anin`  
**Ambil dari:** branch final Dhea + `780a110`  
**Push:** `origin feat/w3-b-stage2-anin`

Selama menunggu handoff 1a, Anin boleh menyiapkan unit test pola q099/q062
di `feat/w3-b-verifier-fix`. Tidak menyentuh config final atau test-50.

### 2.1 Verifier

- merge/cherry-pick `780a110`
- `verify_claims` per sitasi + kontradiksi veto
- klaim `both/which/all` wajib minimal 2 `doc_id`
- relevansi klaim ke pertanyaan
- **T3 citation gate: accepted no-op untuk Week 3**
  - `span_mismatches` tidak bisa menyala karena span disalin dari source
  - jangan tulis “implement span_mismatches”
  - catat di `verifier_fix_train65.md` sebagai no-op yang diterima
  - perbaikan per-claim citation yang bermakna = run terpisah + ACC
- file utama:
  - `src/recipe_qa/verify/claims.py`
  - `src/recipe_qa/verify/alignment.py`
  - `src/recipe_qa/pipeline/abstain.py`

### 2.2 Sufficiency dan kalibrasi

- pisahkan coverage gate dan score gate sebagai **refactor murni**, atau
  gunakan flag:
  ```yaml
  abstain:
    gate: legacy
  ```
  default `legacy`
- run verifier-only 2.3 wajib memakai `gate: legacy`
- gate split hanya boleh diaktifkan di run terpisah + ACC Lois
- **jangan menimpa kalibrasi A secara diam-diam**
- ukur di verifier-off atau full trace, karena run fix hanya 32/65 yang
  sampai gate sufficiency (sampel ter-censor)
- kirim usulan tau + diff + bukti ke Lois; Lois yang ACC
- cek `retry.min_sufficiency` vs tau baru
- jangan memakai test-50

### 2.3 B4 train-65 verifier-only

Run ini adalah **matched verifier-only**: `abstain.gate: legacy`, tau tetap
0,17, tanpa gate split. Jangan dihapus; ini bukti efek verifier tanpa
perubahan tau/gate.

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-stage2-verifier
```

### 2.4 Report

- `reports/verifier_fix_train65.md` untuk analisis verifier
- `reports/b4_train65.md` satu file untuk semua era:
  - era `03cf7e5`
  - verifier-only Stage 2 (`gate: legacy`, tau 0,17)
  - r2 Stage 3
- jangan buat `b4_train65_verifier.md`
- unit test pola q099 dan q062
- tests + ruff

### Acceptance Stage 2

- unit test pola q099 hijau: klaim atribut suhu tanpa bukti suhu harus abstain
- unit test pola q062 hijau: klaim “both” dengan 2 `doc_id` tetapi hanya 1
  yang punya atribut harus `single_side`/abstain
- **tidak menjalankan/membaca test-50**
- abstain tidak memburuk tanpa alasan
- usulan tau + diff + bukti verifier-off/full trace ada
- tests hijau
- `docs/handoff/w3-stage2-anin.md` ada
- branch di-push

**Handoff ke Lois:** branch + config final + report + usulan tau. Verifikasi
q062/q099 sebenarnya dilakukan Lois di Stage 3.4 B4 test-50.

---

## Stage 3 - Lois

**Branch:** `feat/w3-integration`  
**Ambil dari:** Dhea final + Anin final  
**Push:** `origin feat/w3-integration` + tag `w3-config-frozen-r2`

**Status 2026-11-30:** 3.1–3.5 selesai. ACC gate split/coverage 0.20 tercatat;
adapter v3 sudah diverifikasi Lois (14/14 manifest OK); Vio tetap re-verify.

### 3.1 Merge

```powershell
git fetch origin --tags
git switch feat/w3-integration
git merge --no-ff origin/feat/w3-c-b5-diag
git merge --no-ff origin/feat/w3-b-stage2-anin
uv run pytest -q
uv run ruff check .
```

### 3.2 ACC tau + B4 train-65 r2

- Review usulan tau Anin.
- ACC atau tolak dengan alasan.
- Catat hash `configs/b4.yaml` baru.
- Jalankan B4 train-65 di kode r2 (bukan angka era `03cf7e5`):

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-s1-r2
```

### 3.3 Freeze

- Pastikan `configs/b5_final.yaml` sudah ada; catat path + SHA-256.
- Pastikan adapter yang dipakai `b5_final.yaml` (v2 atau v3) Drive + SHA-256
  sudah diverifikasi.

```powershell
git tag -a w3-config-frozen-r2 -m "Week 3 final config"
git push origin feat/w3-integration w3-config-frozen-r2
```

### 3.4 B4 test-50

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1-r2
```

Verifikasi di sini, bukan di Stage 2:

- `q062` temporal benar/abstain
- `q099` tidak false confident
- catat hasilnya di `reports/b4_test50.md`

### 3.5 Report

- **jangan timpa** `reports/b4_train65.md`
- tambahkan bagian “run r2” di file yang sama
- pertahankan bagian lama dengan label era `03cf7e5`
- update `reports/b4_test50.md`
- catat hash config B4 baru

### Acceptance Stage 3

- [x] tag `w3-config-frozen-r2` ada (`bd9f76e`)
- [x] ACC tau tercatat + hash `configs/b4.yaml` baru (`744ea676...`)
- [x] B4 train-65 r2 ada
- [x] B4 test-50 baru ada
- [x] `configs/b5_final.yaml` path + SHA-256 tercatat (`2ea650ff...`)
- [x] adapter v3 hash terverifikasi Lois (14/14 manifest OK); Vio re-verify
- [x] tidak ada test-50 tuning
- [x] `docs/handoff/w3-stage3-lois.md` ada

**Handoff ke Vio:** tag r2 + commit + B4 report.

---

## Stage 4 - Vio

**Branch:** `feat/w3-d-stage4-vio`  
**Ambil dari:** `w3-config-frozen-r2`  
**Push:** `origin feat/w3-d-stage4-vio`, lalu merge ke `feat/w3-integration` dan tag final di integration (dengan approval Lois)

### 4.1 B5 test-50

Sebelum run:

- hitung ulang SHA-256 `configs/b5_final.yaml`
- bandingkan dengan hash di handoff Stage 3
- kalau beda, **stop** dan tanya Lois

```powershell
uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-test50-s1
```

### 4.2 A3/A4/A6

- A3 verifier off/on + repair
- A4
- A6 fixed vs adaptive retrieval
- gunakan config A3/A6 yang sudah disiapkan
- **ablasi dihitung sebagai config berbeda**: masing-masing satu run test-50,
  didaftar di handoff Stage 4
- output: `artifacts/runs/a3-*`, `a4-*`, `a6-*`

### 4.3 3 seed

- subset kecil, seed 1/2/3
- B4/B5
- output: `artifacts/runs/b5-seed*`, `b4-seed*`

### 4.4 Reports

- `reports/a3_test50.md`
- `reports/a4_test50.md`
- `reports/a6_test50.md`
- `reports/b5_test50.md`
- hash semua artefak
- catatan runtime: 7 run besar (B5 50, A3 x2, A4, A6 x2, 3 seed)
  realistis 4-6 jam; jangan dijalankan bareng inference lain

### 4.5 Merge integration + tag final

Tag **hanya di `feat/w3-integration`**, bukan di branch pribadi Vio.

```powershell
git fetch origin --tags
git switch feat/w3-integration
git merge --no-ff origin/feat/w3-d-stage4-vio
git tag -a w3-test-s1 -m "Week 3 test-50 seed 1"
git tag -a w3-gate3 -m "Week 3 gate"
git push origin feat/w3-integration w3-test-s1 w3-gate3
```

Catat approval Lois di `docs/handoff/w3-stage4-vio.md`:

- siapa yang menyetujui
- kapan
- commit integration yang di-tag

### Acceptance Stage 4

- B5 test-50 + A3/A4/A6 + 3 seed ada
- hash `configs/b5_final.yaml` diverifikasi ulang dan cocok dengan Stage 3
- reports lengkap
- hash lengkap
- tag `w3-test-s1`/`w3-gate3` ada di `feat/w3-integration`
- Gate 3 checklist selesai
- `docs/handoff/w3-stage4-vio.md` ada

---

## 6. Gap coverage

| Gap | Stage |
| --- | --- |
| G-02-G-05 | Dhea: dataset v3 + OOD |
| G-11-G-13 | Dhea: B5 config/branch |
| G-23 | Dhea: retrieval |
| G-45-G-47 | Dhea: planner split + adapter v3 |
| G-24-G-31 | Anin: verifier/sufficiency/citation |
| G-17, G-32-G-36 | Lois: B4 report + freeze |
| G-06-G-10, G-16-G-19, G-37-G-39 | Vio: B5/A3/A6/3 seed |
| G-41-G-44 | Vio/Lois: handoff + Gate 3 |

Definisi gap baru:

- **G-45** — adapter dipakai untuk planner, menghasilkan subquery rusak.
- **G-46** — adapter answer generator default abstain (`no_recipe`).
- **G-47** — mismatch evidence training (1 passage) vs inference (10 passage).

## 7. Week 3 image checklist

| Blok | Stage |
| --- | --- |
| A: B0-B3, planner, sufficiency, retry, B4 | Dhea/Anin/Lois |
| B: verifier, citation/temporal, abstain, calibration | Anin |
| C: dataset LoRA, training, adapter eval | Dhea |
| D: A3/A4/A6, B4/B5 test-50, 3 seed | Vio |

## 8. Guardrail

- Jangan test-50 sebelum `w3-config-frozen-r2`.
- Test-50 hanya sekali per config final.
- Ablasi (A3 off/on, A6 fixed/adaptive) dihitung sebagai config berbeda;
  masing-masing satu run, didaftar di handoff Stage 4.
- Test-50 wajib memakai `configs/b5_final.yaml`; path + SHA-256 dari Stage 3.
- Jangan tuning parameter dari test-50.
- Jangan balik ke stage sebelumnya.
- Branch ter-push + handoff tertulis = stage berikutnya lanjut, walau
  acceptance gagal; tulis negative result.
- Jangan merge branch pribadi ke `dev`/`main`.
- Jangan commit adapter/logs; adapter v3 lewat Drive + SHA-256.
- Jangan memakai passage test/1824 untuk training LoRA.
- Tag `w3-test-s1`/`w3-gate3` hanya di `feat/w3-integration`, dilakukan Vio
  dengan approval Lois.
- A3 verifier off/on tetap dijalankan sebagai ablation; jangan klaim
  perbaikan per komponen tanpa pasangan ablation.
- T3 citation gate untuk Week 3 = accepted no-op; jangan mengklaim
  `span_mismatches` diperbaiki.
- 1b tidak boleh menyentuh pipeline/verify/generation/prompts.

## 9. Fallback

Jika adapter v3 tetap gagal:

- Stage 1 tetap selesai dengan negative result.
- Anin/Lois lanjut dengan config yang ada.
- Week 3 tetap selesai dengan known limitation.
- Catat q099, q062, over-abstain, dan kegagalan adapter.
- Jangan memaksa retrain berulang tanpa bukti.
