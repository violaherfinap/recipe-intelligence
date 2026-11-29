# Handoff Gap W3-C - Lengkap, Detail, dan Runtut

- **Owner:** C (Dhea)
- **Tanggal:** 2026-11-29
- **Branch kerja:** `feat/w3-c-lora-b5`
- **Commit B5 code:** `6d75cdc`
- **Adapter:** `w3-c-adapter/adapter`
- **Adapter SHA-256:** `392fe5f5fd1b9b11676fc06fd5318757edaf887275c0745397660f1bf469b58e`
- **Dataset SHA-256:** `20deed873ddc10a734709590ccdbf3be84b78ff78d6e516c7e11aa143534f827`
- **Drive adapter:** https://drive.google.com/drive/folders/1BT67FGjPQKgVeCwYP-S1JJeWEkBG3917?usp=sharing

## 1. Ringkasan eksekutif

Adapter v2 selesai dan schema valid, tetapi B5 belum layak disebut final.
Sanity 10 query masih 10/10 abstain. B4 control tanpa adapter juga 9/10
abstain, dan B4 test-50 abstain 39/50 (78%). Jadi masalah utama bukan hanya
LoRA: retrieval, verifier, prompt, dan distribusi pertanyaan juga bermasalah.

Dokumen ini mencatat semua gap, bukti, dampak, owner, urutan perbaikan,
branch sumber, tujuan push, dan acceptance. Dokumen ini bukan pengganti
`reports/b5_train65.md` atau `reports/b5_test50.md`; ini handoff koordinasi.

## 2. Status artefak

| Artefak | Lokal | Integration | Drive | Status |
| --- | --- | --- | --- | --- |
| Dataset v2 | ada | - | - | aman |
| Adapter v2 | ada | - | ada | candidate |
| B4 train-65 artifacts | ada (nested) | tidak | ada | hash cocok |
| B4 test-50 artifacts | ada (nested) | tidak | ada | hash cocok |
| B4 test-50 report | tidak | ada | - | partial |
| B4 train-65 report | tidak | tidak | - | di branch Anin |
| `verifier_audit.md` | tidak | tidak | - | di branch Anin |
| B5 config | ada | - | - | draft, stale |
| B5 train-65 artifacts | tidak | - | - | belum |
| B5 test-50 artifacts | tidak | - | - | belum |
| B5 reports | tidak | - | - | belum |
| `verifier_fix_train65.md` | tidak | - | - | belum |

### Hash B4 yang sudah diverifikasi

- B4 test-50 `results.jsonl`: `f07b2adb1699da25411b86ff6521c3a4f717242d969028259f747a084d4bf5b6`
- B4 test-50 `summary.json`: `528ac34010935c01a77dc21543f410155159d31665d494144600a54a4298cf90`
- B4 train-65 `results.jsonl`: `8db0f7dc3132dacceb1ee7dbdaf429e92a06e329617e60024d49cb99d28a299c`
- B4 train-65 `summary.json`: `07bfe0fa9a455f842b673f31a7eaeecf552082a9eb4acceb3e6f1e8012e64fee`

## 3. Gap register

### 3.1 Dataset dan training

| ID | Gap | Bukti | Dampak | Owner | Status |
| --- | --- | --- | --- | --- | --- |
| G-01 | Adapter v2 masih candidate | Sanity 10/10 abstain | Belum bisa disebut final | Dhea | Open |
| G-02 | Dataset v2 tidak mewakili tipe pertanyaan benchmark | Hanya 5 jenis; benchmark how long/how many/which two/temporal | Model default abstain | Dhea | Open |
| G-03 | Template/jawaban masih formulaic | 4 template per jenis, answer pola tetap | Generalisasi terbatas | Dhea | Partial |
| G-04 | v3 dataset belum dibuat | Tidak ada `train/v3` | Belum ada perbaikan task mismatch | Dhea | Open |
| G-05 | 1824 OOD belum dievaluasi penuh | B5 OOD full belum jalan | OOD belum terukur | Dhea | Open |
| G-06 | B5 train-65 full belum jalan | Tidak ada `artifacts/runs/b5-train65-v2` | Acceptance B5 belum | Dhea | Open |
| G-07 | B5 test-50 belum jalan | Tidak ada `artifacts/runs/b5-test50-s1` | Angka final belum ada | Dhea | Open |
| G-08 | `reports/b5_train65.md` belum ada | File tidak ditemukan | Report B5 belum | Dhea | Open |
| G-09 | `reports/b5_test50.md` belum ada | File tidak ditemukan | Report final belum | Dhea | Open |
| G-10 | 3 seed B5 belum ada | Tidak ada hasil 3 seed | Variance belum | Vio/Dhea | Open |
| G-11 | `configs/b5.yaml` masih draft | Belum ada `premise_context`, `sufficiency: true`, tau 0.17, citation/temporal | B5 tidak sama dengan frozen B4 | Dhea | Open |
| G-12 | B5 code belum ada di base frozen/integration | Frozen hanya B4; B5 code di branch C | Vio belum bisa B5 test-50 | Dhea/Lois | Open |
| G-13 | Branch B5 test-50 belum dibuat | `feat/w3-c-b5-test50` belum ada | Test-50 B5 belum bisa mulai | Dhea | Open |
| G-14 | v1 memorization sudah diperbaiki di v2 | ID echo hilang, template holdout | Tidak lagi gap utama | Dhea | Done |
| G-15 | 1 epoch / r=16 bukan penyebab utama | v2 eval loss bagus di template holdout | Jangan naikkan epoch/r | Dhea | Info |

### 3.2 Evaluasi B4/B5

| ID | Gap | Bukti | Dampak | Owner | Status |
| --- | --- | --- | --- | --- | --- |
| G-16 | B4 over-abstain | test-50 39/50 (78%); train-65 48/65 (73,8%) | B5 juga rawan over-abstain | Pipeline | Open |
| G-17 | B4 train-65 report belum di integration | Ada di branch Anin `c11d973`, integration `03cf7e5` tidak punya | Report B4 tidak lengkap | Lois/Anin | Open |
| G-18 | B4 test-50 report lokal tidak ada | Ada di integration, lokal tidak | Risiko salah rujuk | Dhea | Partial |
| G-19 | Belum ada perbandingan per-query B4 vs B5 | B5 full belum | CI bootstrap/false refusal B5 belum | Dhea | Open |
| G-20 | Sanity hanya 10 query | B5 v2 sanity n=10; B4 control n=10 | Belum cukup untuk klaim | Dhea | Partial |
| G-21 | B4 control memakai config pra-freeze | `configs/b4.yaml` lokal saat run | Bukan angka final B4 | Dhea/Lois | Info |
| G-22 | B4 test-50 memakai config frozen | `configs/b4.yaml` frozen | Baseline final B4 ada | Lois | Done |

### 3.3 Pipeline

| ID | Gap | Bukti | Dampak | Owner | Status |
| --- | --- | --- | --- | --- | --- |
| G-23 | Retrieval miss q001/q005 | Gold tidak ada di top 10 | Model tidak punya evidence | Vio | Open |
| G-24 | Verifier over-abstain/false confident | 20/39 abstain dari verifikasi; q099 false confident | Kualitas tidak valid | Anin | Open |
| G-25 | Sufficiency punya coverage floor | `score >= 0.4*coverage`; tau 0.17 | Query coverage >=0.425 tidak bisa abstain | Anin/Lois | Open |
| G-26 | Klaim agregat lolos 1 passage | q062 "both" hanya didukung passage 1851 | Temporal salah | Anin | Open |
| G-27 | Citation gate tidak efektif | `unknown_passages=0`; `span_mismatches` tidak dipakai | Sitasi tidak terverifikasi | Anin | Open |
| G-28 | Klaim tidak dicek relevan ke pertanyaan | q099 klaim memanggang, bukan atribut ditanya | False confident | Anin | Open |
| G-29 | q099 false confident | 3 klaim SUPPORTED di no-evidence | Jawaban salah | Anin | Open |
| G-30 | q062 temporal salah | "both peel" padahal 1871 tidak | Temporal slice tidak valid | Anin | Open |
| G-31 | Fix verifier belum diterapkan | `verifier_audit.md` hanya usulan | Perilaku belum berubah | Anin | Open |
| G-32 | Belum ada re-freeze tag baru | Belum ada `w3-config-frozen-r2` | Fix tidak bisa dipakai test-50 | Lois | Open |
| G-33 | Belum ada rerun B4/B5 setelah fix | Belum ada run baru | Angka final belum | Lois/Dhea | Open |

### 3.4 Integrasi dan proses

| ID | Gap | Bukti | Dampak | Owner | Status |
| --- | --- | --- | --- | --- | --- |
| G-34 | Branch Anin docs-only belum merge | `c11d973` diverged, ahead 1 behind 6 | Report tidak masuk integration | Lois | Open |
| G-35 | Base test-50 ambigu | `w3-config-frozen` vs integration `03cf7e5` | Risiko pakai base salah | Lois | Open |
| G-36 | Belum ada tag immutable untuk base B5 | Belum ada tag B5/test base | Branch bisa berubah | Lois | Open |
| G-37 | Branch Vio belum terlihat di remote | Tidak ada `feat/w3-d-*` di origin | A3/A6 progress tidak terlihat | Vio | Open |
| G-38 | A3/A4/A6 test-50 report belum ada | File tidak ditemukan | Gate 3 belum | Vio | Open |
| G-39 | Tag `w3-test-s1`/`w3-gate3` belum ada | `git tag` kosong | Gate 3 belum | Lois | Open |
| G-40 | Belum ada PR B5 ke integration | Branch C belum di-PR | Merge final belum | Dhea | Open |
| G-41 | Handoff lokal stale | Masih bilang tag frozen belum ada | Informasi menyesatkan | Dhea | Open |
| G-42 | Handoff ambigu audit vs fix | Anin hanya diminta audit | Ekspektasi fix tidak tertulis | Dhea | Open |
| G-43 | Belum ada keputusan fix vs known limitation | Belum ada ACC | Test-50 belum bisa diputuskan | Tim | Open |
| G-44 | B4 artifacts nested | Path `.../b4-test50-s1/...` | Risiko path salah | Dhea | Low |

## 4. Branch, sumber commit, dan tujuan push

### 4.1 Sumber kebenaran

| Sumber | Isi | Dipakai untuk |
| --- | --- | --- |
| `03cf7e5` | integration: frozen + docs + B4 test-50 report | base fix Anin |
| `a6b7a26` / `w3-config-frozen` | frozen lama | referensi; jangan final setelah r2 |
| `c11d973` | Anin docs: `b4_train65.md` + `verifier_audit.md` | cherry-pick ke fix Anin |
| `6d75cdc` | B5 code + dataset + config draft | cherry-pick ke branch B5 |
| `w3-config-frozen-r2` | tag baru setelah fix Anin | base final Dhea/Vio |
| `w3-b5-base` | opsional: r2 + B5 code | base B5 Vio |

### 4.2 Matrix branch

| Orang | Base | Ambil dari | Branch baru | Push ke | Merge ke |
| --- | --- | --- | --- | --- | --- |
| Anin | `03cf7e5` | `c11d973` | `feat/w3-b-verifier-fix` | origin branch | `feat/w3-integration` oleh Lois |
| Lois | `feat/w3-integration` | `feat/w3-b-verifier-fix` | tetap integration | origin integration + tag `w3-config-frozen-r2` | - |
| Dhea | `w3-config-frozen-r2` | `6d75cdc` | `feat/w3-c-b5-test50` | origin branch | integration oleh Lois |
| Vio | `w3-config-frozen-r2` / `w3-b5-base` | B5 code dari Dhea (jika perlu) | `feat/w3-d-ablation-test` | origin branch | integration oleh Lois |
| Lois final | integration | Dhea B5 branch + Vio reports | tetap integration | origin + tag `w3-test-s1`/`w3-gate3` | - |

### 4.3 Yang tidak boleh diambil

- Jangan ambil `feat/w3-c-lora-b5` langsung ke Vio.
- Jangan ambil `feat/w3-b-b4-train65` ke Dhea/Vio; itu docs-only.
- Jangan pakai `w3-config-frozen` lama setelah `w3-config-frozen-r2` ada.
- Jangan pakai output `b4_calib` sebagai angka B4 final.
- Jangan ambil dataset/training Dhea untuk inference Vio; cukup B5 code + config.
- Jangan push adapter/logs ke Git.

## 5. Rencana per orang

### 5.1 Lois (A)

> **Jangan merge fix Anin atau re-freeze sekarang.** Ikuti §7.2: Anin diagnosis
> dulu -> matrix train-65 -> pilih varian -> baru merge/tag.

**Tugas:**

1. Merge docs Anin `c11d973` ke integration (kalau tidak ikut fix branch).
2. Review fix Anin, tetapi **jangan merge dulu**; tunggu matrix.
3. Buat `feat/w3-exp-overabstain` dari `03cf7e5`.
4. Setelah varian dipilih: jalankan `pytest` + `ruff`.
5. Setelah varian dipilih: merge/cherry-pick commit terpilih ke integration.
6. Buat tag `w3-config-frozen-r2`.
7. Rerun B4 test-50 sekali.
8. Update `reports/b4_test50.md`.
9. Umumkan tag lama superseded.
10. Review + merge B5 code/report Dhea.
11. Review + merge report Vio.
12. Buat tag `w3-test-s1`, lalu `w3-gate3`.

**Command inti:**

```powershell
git fetch origin --tags
git switch feat/w3-integration

# Setelah varian dipilih di Fase 2:
git cherry-pick <commit-terpilih-1> <commit-terpilih-2>
uv run pytest -q
uv run ruff check .
git tag -a w3-config-frozen-r2 -m "Varian terpilih + frozen B4 config"
git push origin feat/w3-integration w3-config-frozen-r2
```

**B4 test-50:**

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1-r2
```

**Acceptance:**

- `w3-config-frozen-r2` ada dan di-push.
- `configs/b4.yaml` hash tetap `57339e7b...` kecuali ada perubahan yang disetujui.
- `reports/b4_test50.md` diperbarui.
- Tidak ada tuning di test-50.
- B5 code/report masuk integration.

### 5.2 Anin (B)

> **Jangan merge fix ini dulu.** Fase 0 adalah diagnosis breakdown abstain.
> Merge/re-freeze hanya setelah tim memilih varian final di train-65.

**Ambil:**

- Base: `03cf7e5`
- Docs: `c11d973`
- Jangan ambil B5 code Dhea.

**Branch:**

```powershell
git fetch origin --tags
git switch -c feat/w3-b-verifier-fix 03cf7e5
git cherry-pick c11d973
```

**Kerjakan:**

0. Pecah 27 abstain verifikasi setelah fix: retrieval miss, list/JSON,
   `format_error`, genuinely unsupported; tandai rule yang aman.
1. `verify_claims` per sitasi + kontradiksi veto.
2. Klaim “both/all/which” wajib minimal 2 `doc_id`.
3. Citation gate pakai `span_mismatches` + `missing_evidence`.
4. Relevansi klaim ke pertanyaan (`q099`).
5. Sufficiency floor: hanya jika disetujui Lois; jika tidak, dokumentasikan.
6. Tests.
7. `reports/verifier_fix_train65.md`.

**Validasi:**

```powershell
uv run pytest -q
uv run ruff check src tests
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-verifierfix
```

**Push:**

```powershell
git push -u origin feat/w3-b-verifier-fix
```

**Acceptance:**

- Tests hijau.
- q099/q062 membaik atau terdokumentasi.
- Tidak memakai test-50.
- Tidak mengubah threshold tanpa Lois.
- Lois bisa merge tanpa konflik besar.

### 5.3 Dhea (C)

**Ambil:**

- Base: `w3-config-frozen-r2`
- B5 code: `6d75cdc`
- Jangan ambil branch Anin.

**Branch:**

```powershell
git fetch origin --tags
git switch -c feat/w3-c-b5-test50 w3-config-frozen-r2
git cherry-pick 6d75cdc
```

**Kerjakan:**

1. Refresh `configs/b5.yaml` dari B4 frozen + adapter:
   - `premise_context: true`
   - `nli_threshold: 0.5`
   - `abstain.sufficiency: true`
   - `sufficiency_threshold: 0.17`
   - citation/temporal gate
   - `model.adapter: train/adapter`
2. Commit config refresh.
3. Test config equality.
4. B5 train-65 + OOD.
5. B5 test-50 sekali.
6. Reports B5 + CI bootstrap + false refusal + train-test gap.
7. Update handoff gap.
8. PR ke integration.

**Push:**

```powershell
git push -u origin feat/w3-c-b5-test50
```

**Acceptance:**

- `configs/b5.yaml` cocok dengan B4 frozen + adapter.
- B5 train-65/OOD/test-50 ada.
- Reports ada.
- Tidak ada test-50 tuning.
- PR ke integration.

### 5.4 Vio (D)

**Ambil:**

- Base: `w3-config-frozen-r2` atau `w3-b5-base`.
- Adapter: Drive.
- B5 code: dari `feat/w3-c-b5-test50` / `w3-b5-base`, bukan `feat/w3-c-lora-b5`.

**Branch:**

```powershell
git fetch origin --tags
git switch -c feat/w3-d-ablation-test w3-config-frozen-r2
```

Jika B5 code belum ada di base, cherry-pick commit B5 code dari Dhea setelah approval Lois. Jangan merge branch pribadi tanpa izin.

**Kerjakan:**

1. A6 fixed vs adaptive retrieval di train-65.
2. A3 verifier off/on + repair di train-65 setelah fix Anin.
3. A3/A6 test-50.
4. B4/B5 test-50 seed 1.
5. 3 seed subset B4/B5.
6. Audit q099/q062.
7. Reports A3/A4/A6.
8. Gate 3 checklist.

**Push:**

```powershell
git push -u origin feat/w3-d-ablation-test
```

**Acceptance:**

- Adapter hash cocok.
- A3/A6 train/test ada.
- B5 test-50 + 3 seed ada.
- Tidak ada test-50 tuning.
- Report masuk integration.

## 6. Urutan dan paralelisasi

### Bisa paralel

- Anin fix verifier.
- Vio A6 retrieval.
- Dhea desain v3 dataset (belum training).
- Lois merge report Anin + review docs.
- Dhea draft B5 config (belum final).

### Harus berurutan

1. Anin diagnosis + tandai rule aman.
2. Vio/Dhea/Lois menyiapkan kandidat.
3. Lois matrix train-65 dan pilih varian.
4. Lois merge varian terpilih + tag `w3-config-frozen-r2`.
5. B4 test-50.
6. Dhea B5 train-65/OOD.
7. B5 test-50.
8. Vio A3/A6 test-50 + 3 seed.
9. Reports.
10. Tag `w3-test-s1` → `w3-gate3`.

### Critical path

```text
Anin diagnosis
  -> matrix train-65
  -> Lois merge terpilih + tag r2
  -> B4 test-50
  -> B5 test-50
  -> reports
  -> Gate 3
```

### Catatan CPU

Secara dependency banyak yang bisa paralel, tetapi di CPU sebaiknya tidak
menjalankan dua inference besar bersamaan. Jalankan bergantian agar latency
dan hasil stabil.

## 7. Keputusan yang dibutuhkan

| Keputusan | Opsi | Konsekuensi |
| --- | --- | --- |
| Fix verifier? | Fix vs known limitation | Fix butuh re-freeze + rerun test-50 |
| Base test-50 | `w3-config-frozen` vs `03cf7e5` vs `r2` | Harus immutable |
| B5 code sharing | Branch C vs integration vs `w3-b5-base` | Vio butuh akses |
| v3 dataset | Buat vs tidak | Perbaikan task mismatch |
| Prioritas | Coverage-first vs precision-first | Menentukan apakah verifier fix dipakai |
| Test-50 protocol | Sekali vs ulang setelah fix | Harus tag baru |

### 7.1 Manfaat dan dampak: fix verifier vs known limitation

| Aspek | Fix verifier | Known limitation |
| --- | --- | --- |
| `q062` temporal | Klaim “both” wajib didukung minimal 2 `doc_id`; kontradiksi jadi veto | Tetap salah: “both peel” dari satu passage |
| `q099` false confident | Klaim dicek relevan ke pertanyaan | Tetap false confident |
| Citation gate | `span_mismatches`/`missing_evidence` dipakai | Gate tetap tidak efektif |
| Kualitas klaim | Lebih bisa dipercaya; false confident berkurang | Kualitas klaim tidak berubah |
| Over-abstain | Bisa berubah, belum tentu turun; harus diukur di train-65 | Kemungkinan besar tetap tinggi (B4 78%) |
| False refusal | Bisa naik/turun; harus diukur | Tidak berubah |
| Waktu | Lebih lama: fix + tests + re-freeze + rerun test-50 | Lebih cepat |
| Freeze/tag | Wajib `w3-config-frozen-r2` | Tidak perlu tag baru |
| B4 test-50 | Wajib rerun sekali | Tidak perlu rerun |
| B5 test-50 | Wajib rerun sekali dengan tag baru | Jalan sekali dengan config lama |
| 3 seed | Harus pakai kode baru | Pakai kode lama |
| Risiko | Bug baru, merge conflict, abstain naik | Kualitas rendah, bug diketahui tetap ada |
| Gate 3 | Artefak lengkap + kualitas lebih kuat | Artefak lengkap, kualitas lemah |
| Report | Bisa klaim perbaikan terukur | Harus jujur menulis known limitation |

**Rekomendasi:**

- Pilih **fix verifier** kalau waktu memungkinkan dan tim butuh kualitas B5 yang bisa dipertanggungjawabkan.
- Pilih **known limitation** kalau deadline mepet dan prioritasnya menyelesaikan artefak Gate 3; report wajib menyebut `q099`, `q062`, dan over-abstain.
- Jangan mencampur: jangan test-50 dengan config lama lalu mengganti hasilnya dengan fix tanpa tag baru.

### 7.2 Urutan perbaikan: Anin diagnosis dulu, bukan merge

Anin tetap pertama, tetapi **bukan untuk langsung merge fix**. Fix verifier yang ada
meningkatkan presisi, tetapi juga meningkatkan abstain:

| Metrik train-65 | Baseline | Setelah fix |
| --- | ---: | ---: |
| Abstain | 48/65 (73,8%) | 54/65 (83,1%) |
| Dijawab | 17 | 11 |
| Jawaban benar | 9 | 9 |
| Jawaban salah | 8 | 1 |
| Presisi | 52,9% | 81,8% |
| Coverage answerable | 17/51 | 11/51 |

Karena tujuan utama saat ini adalah mengurangi over-abstain, merge fix Anin lebih
dulu justru memperburuk coverage. Karena itu urutannya:

| Fase | Owner | Tugas | Output |
| --- | --- | --- | --- |
| 0 | Anin | Pecah 27 abstain verifikasi: retrieval miss, list/JSON, `format_error`, genuinely unsupported; tandai rule yang aman | update `verifier_fix_train65.md` |
| 1 | Vio | A6 retrieval, q001/q005, format/list/JSON, prompt/schema | retrieval/prompt fix |
| 1 | Dhea | B5 branch + config dari frozen, B5 train-65 baseline, desain v3 | B5 baseline + v3 design |
| 1 | Lois | Siapkan experiment matrix, belum freeze | daftar varian |
| 2 | Anin/Lois | Bandingkan varian di train-65: baseline, verifier fix, retrieval fix, prompt fix, kombinasi | config terpilih |
| 3 | Lois | Merge perubahan terpilih, tag `w3-config-frozen-r2`, rerun B4 test-50 | tag + B4 report |
| 4 | Dhea/Vio | B5 test-50 + 3 seed/A3/A6 | hasil test-50 |
| 5 | Lois | Tag `w3-test-s1`, `w3-gate3` | Gate 3 |

Track kerja:

- **Track 1 - Coverage:** Vio (A6 retrieval + prompt/schema/`format_error`) dan
  Dhea (B5 config/branch + desain v3 tanpa training).
- **Track 2 - Precision:** Anin (diagnosis + rule verifier yang aman; jangan
  merge dulu).
- **Track 3 - Kalibrasi/freeze:** Lois (experiment matrix train-65, pilih varian,
  baru re-freeze).

Aturan:

- Jangan merge/re-freeze fix Anin sebelum Fase 0 selesai.
- Jangan test-50 sebelum config final dipilih.
- Test-50 hanya sekali per config final.
- Kalau prioritas berubah menjadi precision-first, urutan alternatif:
  Anin merge -> Lois re-freeze -> B4/B5 test-50.
  Konsekuensinya coverage turun dan abstain naik.

## 8. Guardrail test-50

- Test-50 hanya untuk angka final.
- Jangan memilih parameter dari test-50.
- Jangan test-50 dua kali dengan config berbeda tanpa tag baru.
- Catat commit hash config yang dipakai.
- Jangan memakai passage test/1824 untuk training LoRA.
- Jangan commit adapter/logs.
- Jangan merge branch pribadi ke `dev`/`main`.
- Jangan checkout tag tanpa branch.

## 9. Acceptance / Gate 3

- [ ] `w3-config-frozen-r2` ada (jika fix).
- [ ] B4 test-50 dengan tag baru.
- [ ] B5 train-65/OOD.
- [ ] B5 test-50.
- [ ] A3/A4/A6 test-50.
- [ ] 3 seed B4/B5.
- [ ] Reports lengkap.
- [ ] Semua hash tercatat.
- [ ] Tidak ada test-50 tuning.
- [ ] `w3-test-s1`, `w3-gate3`.

## 10. Risiko

- Test-50 dijalankan dua kali dengan config berbeda.
- Fix verifier malah menaikkan abstain.
- B5 dianggap final padahal masih candidate.
- Report B4 train-65 dan B4 test-50 tercampur.
- Base test-50 memakai branch yang bergerak.
- Vio memakai adapter tanpa verifikasi hash.
- Merge branch pribadi langsung.

## 11. Fallback known limitation

Kalau tim memilih tidak memperbaiki verifier:

- Tidak ada `w3-config-frozen-r2`.
- Anin: merge docs `c11d973` saja; tidak ada fix code.
- Lois: tidak re-freeze; base test-50 tetap `03cf7e5` atau `w3-config-frozen`.
- Dhea/Vio: branch dari `03cf7e5` atau `w3-config-frozen`.
- B5 code tetap dari Dhea; Vio hanya mengambil B5 code dengan approval Lois.
- Test-50 dijalankan sekali.
- Catat `q099`, `q062`, dan over-abstain sebagai known limitation.
- Jangan klaim LoRA memperbaiki kualitas.

## 12. Execution flow

Alur ini yang dipakai, bukan urutan per orang. Anin tetap pertama, tetapi
untuk diagnosis; fix-nya belum di-merge sampai varian dipilih.

```text
Fase 0: branch eksperimen (paralel)
  Anin diagnosis verifier
  Vio retrieval/prompt prep
  Dhea B5 prep
  Lois merge docs + branch eksperimen
        |
        v
Fase 1: matrix train-65 -> pilih varian
        |
        v
Fase 2: Lois merge varian terpilih -> tag w3-config-frozen-r2
        -> B4 test-50 sekali
        |
        v
Fase 3: Dhea/Vio branch final dari r2
        -> Lois merge B5 code -> tag w3-b5-base
        |
        v
Fase 4: B5 test-50 + 3 seed + A3/A6 test-50
        |
        v
Fase 5: reports -> tag w3-test-s1 -> w3-gate3
```

### 12.1 Fase 0 - branch eksperimen (paralel)

| Langkah | Branch | Ambil dari | Aksi | Push |
| --- | --- | --- | --- | --- |
| 0.1 | `feat/w3-b-verifier-fix` | lanjut branch yang ada (`98426d9`) | Anin tambah breakdown 27 abstain; tandai rule aman | origin |
| 0.2 | `feat/w3-d-retrieval-fix` | base `03cf7e5` | Vio A6 retrieval + format/list/JSON + prompt | origin |
| 0.3 | `feat/w3-c-b5-prep` | base `03cf7e5` + cherry-pick `6d75cdc` | Dhea refresh B5 config, B5 train-65 baseline, desain v3 | origin |
| 0.4 | `feat/w3-integration` | docs `c11d973` | Lois merge docs saja | origin |
| 0.5 | `feat/w3-exp-overabstain` | base `03cf7e5` + kandidat commit | Lois siapkan branch eksperimen | origin |

Gate 0: semua branch prep sudah di-push; Anin sudah punya breakdown.

### 12.2 Fase 1 - matrix train-65

Lois cherry-pick kandidat ke `feat/w3-exp-overabstain` dan membandingkan:

1. baseline frozen
2. + verifier fix Anin
3. + retrieval/prompt fix Vio
4. + B5 config Dhea
5. kombinasi terbaik

Metrik: false refusal, coverage answerable, presisi, abstain rate.

Gate 1: satu varian dipilih. Belum test-50.

### 12.3 Fase 2 - freeze dan B4 test-50

1. Lois merge varian terpilih ke `feat/w3-integration`.
2. Tag `w3-config-frozen-r2`.
3. Push integration + tag.
4. Rerun B4 test-50 sekali.
5. Update `reports/b4_test50.md`.

Gate 2: tag `w3-config-frozen-r2` + B4 test-50 baru ada.

### 12.4 Fase 3 - branch final B5

1. Dhea buat `feat/w3-c-b5-test50` dari `w3-config-frozen-r2`,
   cherry-pick B5 code/config dari `feat/w3-c-b5-prep`, push.
2. Vio buat `feat/w3-d-ablation-test` dari `w3-config-frozen-r2`,
   cherry-pick retrieval/prompt fix dari `feat/w3-d-retrieval-fix`, push.
3. Lois merge B5 code Dhea ke integration, tag `w3-b5-base`.
4. Vio boleh branch dari `w3-b5-base` untuk B5 test.

Gate 3: B5 code tersedia di base final; adapter hash verified.

### 12.5 Fase 4 - test-50 dan 3 seed

1. Dhea: B5 test-50 sekali.
2. Vio: B4/B5 test-50 + A3/A6 test-50 + 3 seed.
3. Catat adapter hash, config commit, seed.

Gate 4: results + reports siap.

### 12.6 Fase 5 - reports dan tag

1. Dhea: `reports/b5_train65.md`, `reports/b5_test50.md`.
2. Vio: A3/A4/A6 reports + 3 seed.
3. Lois merge report ke integration.
4. Tag `w3-test-s1`.
5. Tag `w3-gate3`.

### 12.7 Aturan alur

- Anin diagnosis dulu, bukan merge dulu.
- Vio/Dhea paralel setelah diagnosis Anin.
- Lois freeze di akhir, setelah varian dipilih.
- Test-50 sekali per config final.
- Jangan test-50 sebelum `w3-config-frozen-r2`.
- Jangan merge branch pribadi ke `dev`/`main`.

### 12.8 Ringkasan ambil dari branch mana

| Fase | Siapa | Ambil dari | Branch | Push/merge |
| --- | --- | --- | --- | --- |
| 0.1 | Anin | lanjut `feat/w3-b-verifier-fix` (`98426d9`) | tetap branch itu | push origin |
| 0.2 | Vio | base `03cf7e5` | `feat/w3-d-retrieval-fix` | push origin |
| 0.3 | Dhea | base `03cf7e5` + cherry-pick `6d75cdc` | `feat/w3-c-b5-prep` | push origin |
| 0.4 | Lois | docs `c11d973` | `feat/w3-integration` | push origin |
| 0.5 | Lois | base `03cf7e5` + kandidat commit | `feat/w3-exp-overabstain` | push origin |
| 1 | Lois | kandidat dari Anin/Vio/Dhea | `feat/w3-exp-overabstain` | push origin |
| 2 | Lois | commit terpilih dari `feat/w3-exp-overabstain` | `feat/w3-integration` | tag `w3-config-frozen-r2`, push |
| 3 | Dhea | `w3-config-frozen-r2` + commit B5 dari `feat/w3-c-b5-prep` | `feat/w3-c-b5-test50` | push origin |
| 3 | Vio | `w3-config-frozen-r2` + commit retrieval dari `feat/w3-d-retrieval-fix` | `feat/w3-d-ablation-test` | push origin |
| 3 | Lois | B5 code dari `feat/w3-c-b5-test50` | `feat/w3-integration` | tag `w3-b5-base`, push |
| 5 | Lois | report Dhea/Vio | `feat/w3-integration` | tag `w3-test-s1`, `w3-gate3`, push |

## 13. Open questions

1. Fix verifier atau known limitation?
2. Base B5 test: `w3-config-frozen-r2` atau `w3-b5-base`?
3. Vio ambil B5 code lewat cherry-pick atau tag `w3-b5-base`?
4. v3 dataset perlu atau tidak?
5. Siapa yang menandatangani final Gate 3?
6. Prioritas final: coverage-first (kurangi abstain) atau precision-first
   (jawaban lebih sedikit tapi benar)?

## 14. Deadline plan 29-30 Nov

Asumsi:

- 4 laptop paralel; matrix train-65 dijalankan di satu laptop (Lois) agar comparable.
- Hard deadline: **30 Nov 23.59**.
- Default: **coverage-first**; precision-first hanya jika Gate 1 memilih.
- Gap riset (v3 dataset, sufficiency recalibration, multi-hop/temporal penuh)
  **deferred** dan ditulis sebagai limitation.
- Test-50 hanya sekali per config final.

### 14.1 Tabel eksekusi

| Waktu | PIC | Target/aksi | Branch & ambil dari | Push/merge | Gate/output |
| --- | --- | --- | --- | --- | --- |
| 29 Nov 12.00-12.30 | Anin | Siapkan diagnosis 27 abstain | lanjut `feat/w3-b-verifier-fix` (`98426d9`) | push origin | branch siap |
| 29 Nov 12.00-12.30 | Vio | Siapkan retrieval/prompt fix | `feat/w3-d-retrieval-fix` dari `03cf7e5` | push origin | branch siap |
| 29 Nov 12.00-12.30 | Dhea | Siapkan B5 prep | `feat/w3-c-b5-prep` dari `03cf7e5` + cherry-pick `6d75cdc` | push origin | branch siap |
| 29 Nov 12.00-12.30 | Lois | Merge docs + branch eksperimen | docs `c11d973`; `feat/w3-exp-overabstain` dari `03cf7e5` | push origin | branch siap |
| **29 Nov 13.00** | Lois | **Gate 0**: semua branch prep ada; diagnosis Anin siap | - | - | **Gate 0** |
| 29 Nov 13.00-15.00 | Anin | Breakdown abstain: retrieval miss/list/JSON/format/unsupported | `feat/w3-b-verifier-fix` | push diagnosis commit | report update |
| 29 Nov 13.00-15.00 | Vio | A6 retrieval + prompt/format | `feat/w3-d-retrieval-fix` | push kandidat | kandidat fix |
| 29 Nov 13.00-15.00 | Dhea | Refresh `configs/b5.yaml`; B5 train-65 baseline | `feat/w3-c-b5-prep` | push config commit | B5 baseline |
| 29 Nov 15.00-19.00 | Lois | Matrix train-65: baseline, verifier, retrieval, prompt, kombinasi | kandidat dari Anin/Vio/Dhea ke `feat/w3-exp-overabstain` | push exp | hasil varian |
| **29 Nov 19.00** | Lois, Anin | **Gate 1**: pilih coverage-first / precision-first | - | - | **Gate 1** |
| 29 Nov 19.00-20.00 | Lois | Merge varian terpilih; tag r2 | commit terpilih ke `feat/w3-integration` | tag `w3-config-frozen-r2`, push | tag r2 |
| 29 Nov 20.00-21.00 | Lois | B4 test-50 | `configs/b4.yaml` | - | B4 report |
| 29 Nov 20.00-21.00 | Dhea | Branch final B5 | `feat/w3-c-b5-test50` dari r2 + B5 prep commits | push origin | branch final |
| 29 Nov 20.00-21.00 | Vio | Branch final A3/A6/B5 | `feat/w3-d-ablation-test` dari r2 + retrieval commits | push origin | branch final |
| 29 Nov 21.00-22.00 | Lois | Merge B5 code; tag B5 base | `feat/w3-c-b5-test50` ke integration | tag `w3-b5-base`, push | B5 base |
| **29 Nov 22.00-01.00** | Dhea | B5 test-50 | `configs/b5.yaml` | - | B5 results |
| **29 Nov 22.00-01.00** | Vio | A3/A6 test-50 | config A3/A6 + r2 | - | A3/A6 results |
| 30 Nov 01.00-08.00 | - | Overnight/buffer | - | - | buffer |
| **30 Nov 08.00** | Semua | **Gate 4**: cek B5/A3/A6 | - | - | **Gate 4** |
| 30 Nov 08.00-10.00 | Vio | 3 seed subset B4/B5 | branch final + subset query | - | variance |
| 30 Nov 08.00-10.00 | Dhea | OOD 1824 + draft B5 report | hasil B5 train-65 | - | OOD + draft |
| 30 Nov 10.00-13.00 | Dhea, Vio, Anin | Reports B5/A3/A6/3 seed + hash | - | - | draft report |
| 30 Nov 13.00-15.00 | Lois | Merge report; tag test | `feat/w3-integration` | tag `w3-test-s1`, push | tag test |
| **30 Nov 15.00-17.00** | Semua | **Gate 3** checklist | - | - | **Gate 3** |
| 30 Nov 17.00-23.59 | Semua | Buffer, known limitation, finalisasi | - | - | final |

### 14.2 Command inti

```powershell
# Anin
git fetch origin --tags
git switch feat/w3-b-verifier-fix
# edit reports/verifier_fix_train65.md
git add reports/verifier_fix_train65.md
git commit -m "docs(w3-b): breakdown verifier abstain causes"
git push origin feat/w3-b-verifier-fix

# Vio
git fetch origin --tags
git switch -c feat/w3-d-retrieval-fix 03cf7e5
# edit retrieval/prompt
git push -u origin feat/w3-d-retrieval-fix

# Dhea
git fetch origin --tags
git switch -c feat/w3-c-b5-prep 03cf7e5
git cherry-pick 6d75cdc
# edit configs/b5.yaml
git add configs/b5.yaml
git commit -m "feat(w3-c): refresh B5 config from frozen B4"
git push -u origin feat/w3-c-b5-prep

# Lois
git fetch origin --tags
git switch feat/w3-integration
git merge --no-ff origin/feat/w3-b-b4-train65
git push origin feat/w3-integration
git switch -c feat/w3-exp-overabstain 03cf7e5
git push -u origin feat/w3-exp-overabstain
```

### 14.3 Gap coverage

| Gap | Status di deadline plan |
| --- | --- |
| G-01, G-06-G-09, G-11-G-13 | Ditutup: B5 config/eval/report/branch |
| G-17-G-19 | Ditutup/partial: B4 report + per-query |
| G-23 | Minimal fix retrieval q001/q005 |
| G-24, G-26-G-31 | Diagnosis + verifier fix; trade-off abstain |
| G-32-G-40 | Ditutup: freeze, branch, A3/A6, tag, PR |
| G-41-G-44 | Ditutup: handoff, keputusan, path |
| G-02-G-04 | **Deferred**: v3 dataset tidak muat 36 jam |
| G-05 | Partial: OOD dari B5 train-65 |
| G-10 | Partial: 3 seed subset |
| G-16 | Partial: over-abstain mungkin belum turun |
| G-25 | **Deferred**: sufficiency recalibration |
| Multi-hop/temporal | **Deferred/limitation** |
| G-14, G-15, G-21, G-22 | Info/done |

### 14.4 Fallback jika Gate 1 gagal

| Waktu | Aksi | PIC |
| --- | --- | --- |
| 29 Nov 19.00 | Umumkan known limitation; tidak ada r2 | Lois |
| 29 Nov 20.00 | Dhea/Vio branch dari `03cf7e5` | Dhea, Vio |
| 29 Nov 22.00 | B5 test-50 + A3/A6 | Dhea, Vio |
| 30 Nov 08.00 | Gate 4 minimal | Semua |
| 30 Nov 12.00 | Report + catat `q099`, `q062`, over-abstain | Dhea, Vio |
| 30 Nov 15.00 | Tag `w3-test-s1`, `w3-gate3` | Lois |
