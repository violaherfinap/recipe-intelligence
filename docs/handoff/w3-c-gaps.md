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

**Tugas:**

1. Merge docs Anin `c11d973` ke integration (kalau tidak ikut fix branch).
2. Review + merge `feat/w3-b-verifier-fix`.
3. Jalankan `pytest` + `ruff`.
4. Buat tag `w3-config-frozen-r2`.
5. Rerun B4 test-50 sekali.
6. Update `reports/b4_test50.md`.
7. Umumkan tag lama superseded.
8. Review + merge B5 code/report Dhea.
9. Review + merge report Vio.
10. Buat tag `w3-test-s1`, lalu `w3-gate3`.

**Command inti:**

```powershell
git fetch origin --tags
git switch feat/w3-integration
git merge --no-ff origin/feat/w3-b-verifier-fix
uv run pytest -q
uv run ruff check .
git tag -a w3-config-frozen-r2 -m "Verifier fix + frozen B4 config"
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

1. Anin fix + tests.
2. Lois review + merge + tag `w3-config-frozen-r2`.
3. Vio A3 verifier off/on dengan kode baru.
4. B4 test-50 ulang.
5. Dhea B5 train-65/OOD.
6. B5 test-50.
7. Vio A3/A6 test-50 + 3 seed.
8. Reports.
9. Tag `w3-test-s1` → `w3-gate3`.

### Critical path

```text
Anin fix
  -> Lois merge + tag r2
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

## 12. Open questions

1. Fix verifier atau known limitation?
2. Base B5 test: `w3-config-frozen-r2` atau `w3-b5-base`?
3. Vio ambil B5 code lewat cherry-pick atau tag `w3-b5-base`?
4. v3 dataset perlu atau tidak?
5. Siapa yang menandatangani final Gate 3?
