# Rencana Closeout Week 4 — Sequential A → B → C → D

- **Tanggal:** 2026-12-12 (diperbarui 2026-12-18)
- **Status:** A, B, C, dan D selesai; closeout D sudah merged via PR #7 (`545dd2f`), tag `w4-done`, dan `dev` dipromosikan ke `main`.
- **Branch acuan:** `dev` (`31fbffd`, setelah PR #2/#3/#5); closeout C di
  `feat/w4-c2-closeout`; tag `w4-c-done` @ `1a6b55f`.
- **Scope:** seluruh pekerjaan yang belum selesai di Week 4
- **Dikecualikan:** laporan akhir `docs/laporan.md` dan slide/presentasi final
- **Prinsip:** satu orang aktif pada satu waktu; setiap blok punya gate handoff; tidak ada tuning di test-50; config B4/B5/B6 beku.

## Status eksekusi

| Blok | Status | Bukti |
| --- | --- | --- |
| A | **selesai** | PR #3 (`464787d`); protokol, ADR, compliance, reproducibility |
| B | **selesai** | PR #5 (`31fbffd`); metrik, 7×50, A7 test-50, audit pass 1 (`docs/handoff/w4-b2.md`) |
| C | **selesai** | `feat/w4-c2-closeout`; variance, fairness final, serving gaps (`docs/handoff/w4-c2.md`) |
| D | **selesai** | `reports/hallucination_audit.md`, `reports/blind_output_review.md`, `docs/handoff/w4-d.md`; pass 2, blind review, demo, closeout |

---

## 0. Keputusan yang mengikat plan ini

1. **Test-50 adalah angka final.** `benchmark/queries_test.jsonl` (50 query) menjadi tabel utama.
2. **7×115 adalah evaluasi komposisi/dev**, bukan held-out. `queries.jsonl` berisi 65 train + 50 test; B5 dilatih dari dokumen split train, jadi angka 115 tidak boleh dipakai untuk klaim final B5.
3. **Fairness final wajib memakai B4 r2 dan B5 resmi**, bukan artefak B4 pra-r2.
4. **A7 final harus punya perbandingan 2k vs 6k di test-50**, bukan hanya dev.
5. **Config B4/B5/B6 tidak boleh diubah.** Perubahan hanya boleh pada config seed/A7 yang memangvarian eksperimen, dan itu harus dicatat.
6. **Security tetap opt-in**; default B0–B6 dan angka lama tidak boleh berubah.
7. **Laporan akhir dikecualikan.** Report hasil eksperimen tetap diperbarui karena bagian dari validitas data, bukan laporan akhir.

---

## 1. Definition of Done minggu ini

- [ ] PR `feat/w4-c-serving` → `dev` dibuat dan di-merge.
- [ ] `dev` memuat `1a6b55f` + commit dokumentasi closeout.
- [ ] Tag `w4-c-done` diperbaiki ke `1a6b55f` dan di-push.
- [ ] `reports/final_test50.md` menjadi tabel final utama.
- [ ] `reports/final_7x115.md` diberi label komposisi/dev + peringatan 65 train.
- [ ] 7 config × 50 test query punya artefak lokal + hash + metrik otomatis.
- [ ] A7 2k vs 6k di test-50 selesai dan keputusan final tercatat.
- [ ] 3 seed × 20 query untuk **B0–B6** selesai, variance dilaporkan.
- [ ] Fairness dijalankan ulang pada B4 r2 + B5 resmi.
- [ ] Hallucination audit 120 klaim (2 anotator, κ, NLI P/R) selesai.
- [ ] Blind output review 30 item/config selesai.
- [ ] `docs/claim_definitions.md`, `docs/compliance_matrix.md`, ADR-003–007/009/010 ada.
- [ ] Serving: `/runs/{run_id}`, structured JSONL log, `/health` lengkap, timeout default sesuai spec.
- [ ] `docs/contribution_matrix.md` memuat W4 A/C/D.
- [ ] `docs/handoff/w4-d.md` ada.
- [ ] Full `pytest` + `ruff` lulus.
- [ ] Demo live UI → API + screenshot terbaru.
- [ ] Laporan akhir **tidak** dibuat (sesuai instruksi).

---

## 2. Urutan eksekusi dan beban

Urutan mutlak: **A selesai → B mulai → B selesai → C mulai → C selesai → D mulai → D selesai.**

| Hari | Blok | Owner | Fokus | Gate keluar |
|---|---|---|---|---|
| 1 | A | A | GitHub, artefak, protokol, dokumen wajib, repro | `dev` sudah berisi C; protokol test-50 terkunci |
| 2–3 | B | B | Metrik, final test-50, A7 test-50 | 7×50 + A7 artifacts + metrik otomatis |
| 3–4 | B | B | Sampel + anotasi pass 1 hallucination | 120 klaim pass 1 + file blind siap |
| 4–5 | C | C | 3 seed semua config, fairness, serving | variance + fairness final + API spec |
| 6–7 | D | D | Audit pass 2, blind review, demo, closeout | semua DoD kecuali laporan |

Beban tidak harus rata. **B dan C adalah critical path**; A dan D lebih ringan.

| Owner | Estimasi | Catatan |
|---|---:|---|
| A | 10–12 jam | Banyak dokumentasi dan verifikasi; sebagian bisa dikerjakan cepat |
| B | 20–26 jam | Termasuk run malam 7×50 dan A7 100 run |
| C | 18–22 jam | Termasuk run malam 3 seed × 7 config |
| D | **selesai** | `reports/hallucination_audit.md`, `reports/blind_output_review.md`, `docs/handoff/w4-d.md`; pass 2, blind review, demo, closeout |

---

## 3. Blok A — Integrasi GitHub, artefak, protokol, dan dokumen wajib

### A0. GitHub: merge C ke `dev`

**Tujuan:** `dev` menjadi branch terbaru; PR tercatat; tag benar.

**Fakta yang sudah diverifikasi:**
- `origin/dev` adalah ancestor dari `origin/feat/w4-c-serving`.
- Tidak ada commit di `dev` yang tidak ada di C.
- 63 commit di C belum masuk `dev`.
- Merge bisa fast-forward, tidak ada konflik.
- `main` masih tertinggal 27 commit dari `dev`.
- Branch default repo adalah `main`, bukan `dev`.

**Langkah:**

```powershell
git fetch --all --prune
git checkout feat/w4-c-serving
git pull --ff-only origin feat/w4-c-serving
git status --short   # harus bersih

# Perbaiki tag agar menunjuk kode final
git tag -f w4-c-done 1a6b55f
git push origin refs/tags/w4-c-done --force

# Buat PR ke dev
gh pr create `
  --base dev `
  --head feat/w4-c-serving `
  --title "W4 C: serving API/UI, final run, OOD, dan B5 quality audit" `
  --body "Ringkasan: API/UI/fallback, B6 test-50, final 7x115, OOD 1824, B5 answer quality. Tests: 334 passed, ruff clean. Catatan: 7x115 adalah evaluasi komposisi (65 train + 50 test), bukan held-out. Fairness final belum; lihat docs/handoff/w4-c.md."

# Merge (pilih merge commit, jangan squash 63 commit)
gh pr merge <PR_NUMBER> --merge
```

**Setelah merge:**

```powershell
git checkout dev
git pull --ff-only origin dev
git log -1 --oneline
```

**Update terakhir di `dev`:**

Buat commit dokumentasi kecil di `dev`:

- `PROJECT_OVERVIEW.md`: tandai blok C selesai, blok D tersisa.
- `docs/handoff_log.md`: catat merge C → dev dan tanggal.
- `README.md`: samakan status “final test-50 utama / 115 komposisi”.

```powershell
git add PROJECT_OVERVIEW.md docs/handoff_log.md README.md
git commit -m "docs(w4): close out C and record dev integration"
git push origin dev
```

**Opsional, butuh izin tambahan:** PR `dev` → `main`. Ini penting karena default branch repo adalah `main`; tanpa ini, dosen yang membuka halaman repo tetap melihat W1.

**Acceptance A0:**
- `git log origin/dev -1` menunjukkan commit C + docs closeout.
- PR C → dev berstatus MERGED.
- `git rev-parse w4-c-done` = `1a6b55f`.
- Tidak ada file artifact/adapter/log yang ikut ter-commit.

---

### A1. Restore dan verifikasi artefak

**Tujuan:** memastikan input fairness dan reproducibility tersedia.

Cek keberadaan:

- `artifacts/runs/b4-test50-s1-r2/results.jsonl`
- `artifacts/runs/b5-test50-s1-vio/results.jsonl`
- `train/adapter_v3/`
- `data/processed/docs.jsonl`
- `indexes/manifest.json`
- `benchmark/queries_test.jsonl`, `benchmark/qrels.jsonl`

Jika tidak ada:

1. Minta dari Drive/anggota yang menyimpan.
2. Verifikasi SHA-256 terhadap report resmi.
3. Jika tetap tidak ada, catat blocker; B akan menghasilkan artefak B4/B5 baru lewat rerun test-50 (B2), dan fairness memakai hasil baru itu.

**Output:** `artifacts/runs/README_artifacts.md` (lokal) berisi sumber, tanggal, hash, dan status.

**Acceptance A1:** semua hash cocok; adapter bisa dimuat; tidak ada artefak yang di-commit.

---

### A2. Kunci protokol evaluasi dan relabel report

**Tujuan:** menghilangkan ambiguitas “115 final”.

Buat `docs/eval_protocol_w4.md`:

- Test-50 = primary final; 115 = komposisi/dev.
- 115 terdiri dari 65 train + 50 test; gold doc train 54, test 50, overlap 0.
- B5 dilatih dari dokumen train; angka 115 bukan held-out untuk B5.
- Larangan tuning test-50.
- Definisi metrik dan rubric correctness 0/1/2.
- Kebijakan timeout API.
- Daftar deviasi yang disetujui.

Update:

- `reports/final_test50.md`: header “Primary final test-50”; tambahkan catatan bahwa 115 bukan pembanding setara.
- `reports/final_7x115.md`: header “Composition/dev evaluation”; tambahkan peringatan 65 train + B5 exposure; hapus klaim “evaluasi akhir” tanpa kualifikasi.

**Acceptance A2:** tidak ada dokumen yang menyebut 115 sebagai final tanpa peringatan; test-50 disebut primary.

---

### A3. Dokumen wajib dan ADR

Buat:

- `docs/claim_definitions.md` — definisi _grounded_, _agentic_, _reliable_, _fine-tuned_, _safe_, _real-time_ sesuai §23.1.
- `docs/compliance_matrix.md` — tabel spec → artefak → cara verifikasi.
- `docs/adr/003-base-model-0.5b.md`
- `docs/adr/004-lora-vs-qlora.md`
- `docs/adr/005-no-gguf-quantization.md`
- `docs/adr/006-nli-verifier.md`
- `docs/adr/007-numpy-vs-faiss.md`
- `docs/adr/009-sampling-3-seed.md`
- `docs/adr/010-redteam-index-isolation.md`

Format ADR: Context / Decision / Consequences / Alternatives.

**Acceptance A3:** semua file ada; compliance matrix memetakan setiap baris DoD; tidak ada klaim tanpa definisi.

---

### A4. Reproducibility: manifest dan `make eval`

**Tujuan:** memenuhi §17.2 dan perintah standar.

Ubah `tools/run_config.py`:

- Tambah `--seed` untuk override `config.model.seed` tanpa mengedit config.
- Catat seed aktual di `summary.json`.

Ubah `tools/final_run.py`:

- Teruskan `--seed` ke `run_config.py`.
- Manifest memuat: `run_id`, `split`, `seed`, `git_commit`, `command`, `created_at`, `corpus_hash`, `index_hash`, `prompt_hash`, `adapter_hash`, config hash per config, results/summary/trace hash.

Tambah `Makefile`:

```make
eval:
	$(PYTHON) tools/run_config.py --config configs/$(CONFIG).yaml \
	  --queries benchmark/queries_$(SPLIT).jsonl \
	  --seed $(SEED) \
	  --out-dir artifacts/runs/$(CONFIG)-$(SPLIT)-s$(SEED)
```

**Acceptance A4:** `make eval CONFIG=b4 SPLIT=test SEED=1` jalan; manifest lengkap; hash bisa diverifikasi.

---

### A5. Overview, handoff, dan serah terima ke B

- Update `PROJECT_OVERVIEW.md` sampai C.
- Update `docs/handoff_log.md`.
- Tulis `docs/handoff/w4-a-closeout.md` berisi status GitHub, artefak, protokol, dan blocker.
- Gate ke B: A0–A4 selesai; jika ada blocker artefak, tulis instruksi fallback untuk B.

---

## 4. Blok B — Metrik, final test-50, A7, dan anotasi pass 1

### B1. Library metrik lengkap

**Tujuan:** final test-50 punya metrik sesuai §15.1–15.2, bukan hanya schema/abstain.

Implementasi:

- `src/recipe_qa/eval/metrics/answer.py` — correctness 0/1/2 dari rubric.
- `src/recipe_qa/eval/metrics/evidence.py` — evidence recall@k.
- `src/recipe_qa/eval/metrics/citations.py` — citation precision/recall.
- `src/recipe_qa/eval/metrics/temporal.py` — temporal accuracy, stale evidence rate.
- `src/recipe_qa/eval/metrics/stats.py` — mean, std, 95% CI bootstrap 1.000 resample.
- Integrasi ke `tools/run_config.py`/`final_run.py` summary per config, per slice, overall.

Catatan:

- Correctness 0/1/2 membutuhkan human score; B menyiapkan `answer_scores_template.jsonl` dan scorer. D akan mengisi 30 item/config pada blind review; scorer menghitung mean + CI.
- Metrik otomatis (evidence/citation/temporal) dihitung langsung dari hasil + qrels.
- Jangan memakai test-50 untuk memilih parameter.

**Acceptance B1:** unit test metrik lulus; summary memuat n, mean, std, CI; tidak ada metrik yang dilaporkan tanpa n.

---

### B2. Final test-50 untuk 7 config

Jalankan:

```powershell
$env:OMP_NUM_THREADS='8'
uv run python tools/final_run.py `
  --queries benchmark/queries_test.jsonl `
  --out artifacts/runs/final-test50 `
  --seed 1
```

Config: `b0`, `b1`, `b2`, `b3`, `b4`, `b5_final`, `b6_redteam`.

Output:

- `artifacts/runs/final-test50/<config>/results.jsonl`
- `summary.json`
- `trace.jsonl` untuk B6
- `manifest.json`

Hitung metrik otomatis; tulis `reports/final_test50.md` sebagai tabel utama (schema, abstain, answered, verification, evidence recall, citation P/R, temporal, latency, n, CI).

**Acceptance B2:** 7×50 selesai; hash tercatat; tidak ada config yang diubah; `q041` dan format error lain dicatat.

**Estimasi:** 6–10 jam; jalankan malam.

---

### B3. A7 2k vs 6k di test-50

Jalankan:

```powershell
uv run python tools/run_config.py --config configs/a7_ctx2k.yaml `
  --queries benchmark/queries_test.jsonl --seed 1 `
  --out-dir artifacts/runs/a7-test50-2k

uv run python tools/run_config.py --config configs/a7_ctx6k.yaml `
  --queries benchmark/queries_test.jsonl --seed 1 `
  --out-dir artifacts/runs/a7-test50-6k
```

Catat:

- end-task success / schema
- budget overrun
- mean/max token
- p50/p95 latency
- keputusan final 2k vs 6k

Tulis `reports/a7_test50.md`; update `reports/a7_final.md`.

**Acceptance B3:** 100 run selesai; keputusan punya bukti test-50; deviasi lama ditutup.

**Estimasi:** 4–8 jam; jalankan malam.

---

### B4. Hallucination audit — sampel + pass 1

**Tujuan:** memenuhi §15.3 (120 klaim stratified, 2 anotator).

Langkah:

1. Ambil klaim dari hasil final-test50 B0–B6.
2. Stratifikasi per config, slice, dan verdict (SUPPORTED/REFUTED/NEI) agar tidak hanya easy.
3. Sampling 120 klaim; simpan `artifacts/audit/hallucination_sample.jsonl`.
4. Buat file blind `artifacts/audit/hallucination_blind.jsonl` tanpa label/config.
5. B mengisi pass 1: `supported` / `contradicted` / `unsupported` + catatan.
6. Simpan label B di `artifacts/audit/hallucination_pass1_b.jsonl`; jangan berikan ke D.

**Acceptance B4:** 120 klaim stratified; pass 1 selesai; file blind siap; tidak ada label yang bocor ke D.

**Estimasi:** 3–5 jam.

---

### B5. Handoff ke C

Tulis `docs/handoff/w4-b2.md`:

- lokasi artefak final-test50,
- hash,
- metrik yang sudah otomatis vs menunggu human score,
- lokasi file audit blind,
- catatan deviasi.

Gate: C tidak mulai sebelum B2 dan B3 selesai; B4 boleh selesai lebih lambat asalkan file blind sudah ada sebelum D mulai.

---

## 5. Blok C — 3 seed, fairness final, dan serving sesuai spec

### C1. 3 seed subset untuk B0–B6

**Tujuan:** memenuhi DoD “3 seed subset untuk setiap config”.

- Gunakan subset 20 query yang sama dengan W3 (5 terendah per slice) agar comparable.
- Simpan daftar query di `benchmark/subset20_variance.txt` (committed) dan file query di `benchmark/subset20_variance.jsonl` (committed).
- Jalankan 7 config × seed 1/2/3 × 20 query = 420 run:

```powershell
foreach ($cfg in @('b0','b1','b2','b3','b4','b5_final','b6_redteam')) {
  foreach ($seed in @(1,2,3)) {
    uv run python tools/run_config.py `
      --config "configs/$cfg.yaml" `
      --queries benchmark/subset20_variance.jsonl `
      --seed $seed `
      --out-dir "artifacts/runs/variance/$cfg-s$seed"
  }
}
```

- Hitung mean, std, range per config; tulis `reports/variance_final.md`.
- Cek determinisme: seed 1 subset harus sama dengan potongan test-50 penuh untuk 20 query yang sama.

**Acceptance C1:** 7 config × 3 seed selesai; variance dilaporkan; tidak ada test-50 tuning.

**Estimasi:** 8–12 jam; jalankan malam.

---

### C2. Fairness final

Gunakan hasil B2 (B4/B5 test-50 baru):

```powershell
uv run python tools/fairness_audit.py `
  --run b4=artifacts/runs/final-test50/b4/results.jsonl `
  --run b5=artifacts/runs/final-test50/b5_final/results.jsonl `
  --queries benchmark/queries_test.jsonl `
  --docs data/processed/docs.jsonl `
  --out reports/fairness_audit.md
```

Update `reports/fairness_audit.md` dan `.json`:

- hapus warning “B4 pra-r2”,
- catat n answered, HHI sitasi vs korpus, JS, two-sided rate,
- paritas per slice dan per source_year,
- batasan two-sided n kecil.

**Acceptance C2:** fairness memakai B4 r2/B5 resmi; tidak ada klaim final dari artefak lama.

---

### C3. Serving gaps sesuai §17.1 dan §18

Implementasi:

1. **`GET /runs/{run_id}`**
   - Baca manifest + summary dari `artifacts/runs/` dengan allowlist.
   - Tolak path traversal; 404 jika tidak ada.
   - Return `{manifest, summary}`.

2. **Structured JSONL request log**
   - `logs/serving.jsonl` (gitignored).
   - Field: `request_id`, `timestamp`, `config_id`, `query_id`, `question_sha256` (bukan teks mentah), `as_of`, `filters`, `latency_ms`, `schema_valid`, `abstain_reason`, `fallback`, `error`, `served_by`.
   - Tulis aman untuk concurrent append; jangan log PII.

3. **`/health`**
   - Tambah `model_loaded`, `index_loaded` (status lazy service).
   - Tetap kembalikan `status`, `configs`, `default_config`.

4. **`/ask`**
   - Dukung alias `query`/`config` di samping `question`/`config_id`.
   - Tambah `scope` opsional.
   - Default `timeout_s` 120 detik sesuai spec; UI secara eksplisit mengirim 360 detik; dokumentasikan B6 multi-hop butuh hingga 600 detik.

5. **Tests**
   - `/runs/{run_id}` sukses + 404 + path traversal ditolak.
   - Log JSONL tertulis dan tidak memuat pertanyaan mentah.
   - `/health` field baru.
   - Timeout default 120; override 360/600.
   - Alias payload.

**Acceptance C3:** endpoint dan log sesuai spec; tests lulus; UI tetap jalan.

**Estimasi:** 1 hari.

---

### C4. README dan reproducibility

- Update `README.md`: test-50 primary, 115 komposisi, endpoint baru, logging, `make eval`.
- Update `reports/README.md` dengan report baru.
- Pastikan perintah fresh-clone bisa dijalankan.
- Jangan commit `logs/`, `artifacts/`, adapter.

**Acceptance C4:** README tidak lagi menyebut 115 sebagai final tanpa peringatan; perintah API/UI/eval benar.

---

### C5. Handoff ke D

Tulis `docs/handoff/w4-c2.md`:

- lokasi hasil final-test50, variance, fairness,
- daftar endpoint/log baru,
- hash,
- sisa pekerjaan D.

Gate: D tidak mulai sebelum C1–C3 selesai.

---

## 6. Blok D — Audit pass 2, blind review, demo, dan closeout

### D1. Hallucination audit pass 2 + κ + NLI

- D membaca `hallucination_blind.jsonl` tanpa melihat label B.
- D memberi label `supported` / `contradicted` / `unsupported`.
- Hitung Cohen’s κ (atau Fleiss jika >2) antara B dan D.
- Adjudikasi perbedaan memakai guideline; catat `adjudication.jsonl`.
- Bandingkan label manusia dengan verdict NLI untuk B4–B6: precision, recall, F1.
- Hitung hallucination rate = (contradicted + unsupported) / total diaudit.
- Tulis `reports/hallucination_audit.md`.

**Acceptance D1:** 120 klaim, 2 anotator, κ, disagreement log, adjudikasi, NLI P/R, batasan.

**Estimasi:** 5–7 jam.

---

### D2. Blind output review 30 item/config

- Ambil 30 item per config (7 config = 210 item) dari final-test50.
- Sembunyikan identitas config.
- Rubric: correctness 0/1/2; evidence support 0/1.
- D menilai; hitung mean + CI per config.
- Tulis `reports/blind_output_review.md`.
- Masukkan skor correctness ke scorer B1; update tabel `reports/final_test50.md`.

**Acceptance D2:** 30/config selesai; correctness mean + CI; config tetap blind saat penilaian.

**Estimasi:** 6–8 jam.

---

### D3. Contribution matrix

Update `docs/contribution_matrix.md`:

- W4 A (Vio): B6 + A5.
- W4 B (Anin): red-team, A7, fairness.
- W4 C (Dhea): serving, UI, final run.
- W4 D (Lois): variance, audit, report, demo — tetapi untuk plan ini tulis “audit, blind review, demo, closeout (laporan dikecualikan)”.
- Isi actual hours, scope, status.

**Acceptance D3:** semua blok W4 punya baris; tidak ada anggota tanpa pertanggungjawaban.

---

### D4. Demo live dan screenshot

- Jalankan API `:8000` dan UI `:8501`.
- Uji minimal:
  - `q008` tanpa filter,
  - `q028` dengan Tahun 1887,
  - `q035` dengan Tahun 1896.
- Verifikasi panel Detail menulis “via API”.
- Verifikasi `GET /runs/{run_id}` mengembalikan manifest.
- Verifikasi `logs/serving.jsonl` berisi request.
- Perbarui screenshot di `docs/screenshots/`.

**Acceptance D4:** demo hidup; log/trace ada; screenshot baru; tidak ada mock.

---

### D5. Closeout dan handoff

- `uv run pytest -q`
- `uv run ruff check src tests tools redteam app`
- Verifikasi ulang hash artefak.
- Cek config B4/B5/B6 tidak berubah.
- Tulis `docs/handoff/w4-d.md`.
- Update `docs/handoff_log.md`.
- Tag `w4-done` dibuat di `545dd2f` (merge PR #7).
- Jangan membuat `docs/laporan.md`.

**Acceptance D5:** semua DoD di §1 terpenuhi kecuali laporan; handoff lengkap; working tree bersih.

---

## 7. GitHub runbook (ringkas, untuk dieksekusi)

```powershell
# 0. Sinkron
git fetch --all --prune

# 1. Tag final C
git checkout feat/w4-c-serving
git pull --ff-only origin feat/w4-c-serving
git tag -f w4-c-done 1a6b55f
git push origin refs/tags/w4-c-done --force

# 2. PR C -> dev
gh pr create --base dev --head feat/w4-c-serving `
  --title "W4 C: serving API/UI, final run, OOD, dan B5 quality audit" `
  --body "API/UI/fallback, B6 test-50, final 7x115 (komposisi 65 train + 50 test), OOD 1824, B5 quality. 334 tests, ruff clean. Fairness final menyusul di closeout D."

# 3. Merge
gh pr merge <PR_NUMBER> --merge

# 4. Update dev
git checkout dev
git pull --ff-only origin dev
# edit PROJECT_OVERVIEW.md, docs/handoff_log.md, README.md
git add PROJECT_OVERVIEW.md docs/handoff_log.md README.md
git commit -m "docs(w4): close out C and record dev integration"
git push origin dev

# 5. Opsional (butuh izin): promosikan dev -> main
# gh pr create --base main --head dev --title "Promote W4 C to main" ...
# gh pr merge <PR_NUMBER> --merge
```

**Catatan:** branch default repo adalah `main`. Jika tujuan adalah “dosen membuka GitHub dan melihat pekerjaan terbaru”, langkah 5 perlu, bukan opsional. Plan ini menandainya butuh izin tambahan karena instruksi awal hanya menyebut `dev`.

---

## 8. Risiko dan fallback

| Risiko | Dampak | Fallback |
|---|---|---|
| Artefak B4 r2 / B5 resmi tidak ditemukan | Fairness tidak bisa final | B2 menghasilkan B4/B5 test-50 baru; fairness pakai itu |
| A7 100 run terlalu lama | B3 molor | Jalankan overnight; jangan turunkan ke dev karena deviasi lama harus ditutup |
| 3 seed B6 sangat mahal | C1 molor | Tetap 20 query; jalankan B6 lebih dulu, config lain menyusul |
| 120 klaim audit terlalu berat | D1 molor | 120 wajib; bagi pass 1 (B) dan pass 2 (D); jangan kurangi stratifikasi |
| Blind review 210 item terlalu berat | D2 molor | 30/config wajib; jika benar-benar mepet, catat deviasi dan jangan klaim full DoD |
| `main` tidak dipromosikan | Repo default masih W1 | Ajukan izin PR dev → main |
| Timeout 120 membuat B6 gagal | Demo macet | UI mengirim 360; API default 120 sesuai spec; dokumentasikan override |
| Konflik merge | `dev` tidak bersih | Sudah diverifikasi fast-forward; jika berubah, merge manual dan jalankan tests |

---

## 9. Guardrail yang tidak boleh dilanggar

- Jangan mengubah `configs/b4.yaml`, `configs/b5_final.yaml`, `configs/b6.yaml`, `configs/b6_redteam.yaml`.
- Jangan memilih parameter dari test-50.
- Jangan memasukkan test-50 ke training/few-shot.
- Jangan commit adapter, `artifacts/`, `logs/`, `redteam/index/`, `redteam/results/`.
- Jangan klaim “final” untuk 115 tanpa kualifikasi komposisi.
- Jangan klaim fairness final dari artefak pra-r2.
- Jangan membuat `docs/laporan.md` (dikecualikan).
- Semua angka wajib punya n; metrik utama wajib mean/std/CI.

---

## 10. File yang akan lahir/diubah

### Baru

- `docs/eval_protocol_w4.md`
- `docs/claim_definitions.md`
- `docs/compliance_matrix.md`
- `docs/adr/003-base-model-0.5b.md` … `010-redteam-index-isolation.md`
- `docs/handoff/w4-a-closeout.md`
- `docs/handoff/w4-b2.md`
- `docs/handoff/w4-c2.md`
- `docs/handoff/w4-d.md`
- `reports/a7_test50.md`
- `reports/variance_final.md`
- `reports/hallucination_audit.md`
- `reports/blind_output_review.md`
- `benchmark/subset20_variance.txt`
- `benchmark/subset20_variance.jsonl`
- `tests/unit/test_metrics_*.py`
- `tests/unit/test_serving_runs.py`
- `tests/unit/test_serving_logging.py`

### Diubah

- `PROJECT_OVERVIEW.md`
- `README.md`
- `reports/README.md`
- `reports/final_test50.md`
- `reports/final_7x115.md`
- `reports/a7_final.md`
- `reports/fairness_audit.md` / `.json`
- `docs/contribution_matrix.md`
- `docs/handoff_log.md`
- `tools/run_config.py`
- `tools/final_run.py`
- `Makefile`
- `app/api.py`
- `app/service.py`
- `.gitignore` (tambah `logs/`)

### Gitignored / lokal

- `artifacts/runs/final-test50/*`
- `artifacts/runs/variance/*`
- `artifacts/runs/a7-test50-*`
- `artifacts/audit/*`
- `logs/serving.jsonl`
- adapter dan index

---

## 11. Open decisions yang perlu diputuskan saat eksekusi

1. **Promosikan `dev` → `main`?** Default branch repo adalah `main`; tanpa ini, pekerjaan terbaru tidak terlihat di halaman utama. **Selesai:** dipromosikan 18 Desember 2026 setelah closeout D.
2. **Timeout default API:** 120 detik (spec) vs 360 detik (kebutuhan B6). Rekomendasi: API default 120, UI eksplisit 360, dokumentasikan.
3. **Correctness rubric:** 0/1/2 dengan definisi ketat; D mengisi 30/config.
4. **Adjudikasi hallucination:** D sebagai adjudikator tunggal dengan guideline, atau A sebagai pihak ketiga setelah D (melanggar urutan sequential). Rekomendasi: D adjudikasi dengan guideline, catat semua konflik.
5. **Apakah `reports/final_test50.md` ditulis ulang total atau ditambah tabel metrik baru?** Rekomendasi: pertahankan tabel lama sebagai historical, tambah tabel final baru di atas.

---

## 12. Gate handoff (ringkas)

### Gate A → B

- [ ] PR C → dev merged.
- [ ] `dev` head memuat C + docs.
- [ ] Tag `w4-c-done` = `1a6b55f`.
- [ ] Protokol test-50 vs 115 terkunci.
- [ ] Dokumen wajib/ADR ada.
- [ ] `make eval` dan manifest hash siap.
- [ ] Artefak/blocker tercatat.

### Gate B → C

- [ ] 7×50 final test-50 selesai + hash.
- [ ] Metrik otomatis + CI tersedia.
- [ ] A7 2k vs 6k test-50 selesai.
- [ ] File blind hallucination 120 klaim siap.
- [ ] Handoff `w4-b2.md`.

### Gate C → D

- [ ] 3 seed × B0–B6 selesai + variance.
- [ ] Fairness B4 r2/B5 resmi selesai.
- [ ] `/runs/{run_id}`, JSONL log, `/health`, timeout selesai + tests.
- [ ] README/repro diperbarui.
- [ ] Handoff `w4-c2.md`.

### Gate D selesai

- [ ] Hallucination pass 2 + κ + NLI P/R.
- [ ] Blind review 30/config + correctness.
- [ ] Contribution matrix W4 lengkap.
- [ ] Demo live + screenshot.
- [ ] pytest + ruff lulus.
- [ ] Handoff `w4-d.md`.
- [ ] Laporan akhir tidak dibuat.

---

## 13. Satu kalimat ringkas

**Urutannya: A merapikan GitHub dan mengunci protokol → B menghasilkan angka test-50 + metrik + A7 + sampel audit → C menjalankan variance + fairness + memperbaiki serving → D menyelesaikan audit, blind review, demo, dan closeout. B dan C adalah jalur kritis; beban A/D lebih ringan.**
