# Week 4 Closeout Blok D - Audit Pass 2, Blind Review, Demo, dan Closeout

- **Tanggal:** 2026-12-16
- **Owner:** D (Lois)
- **Branch:** `feat/w4-d-closeout` (basis `origin/dev` `b595c5a` / tag `w4-c2-done`)
- **Status:** D1-D5 selesai di working tree; commit/push belum dilakukan pada sesi ini. Laporan akhir dan slide dikecualikan.
- **Input dari B:** `hallucination_blind.jsonl`, `answer_scores_template.jsonl`, `final-test50.zip`, `hallucination_pass1_b.jsonl`, `hallucination_review_b_corrected.csv` (disimpan di folder lokal `dari B`, lalu disalin ke `artifacts/audit/` untuk yang relevan).

## 1. Gate C -> D dan artefak B yang dipakai

Gate C -> D sudah terbuka; tidak ada artefak tambahan yang dibutuhkan dari C. Artefak B yang dipakai dan hash-nya:

| Artefak | SHA-256 |
| --- | --- |
| `artifacts/runs/final-test50/manifest.json` | `0817e0e7a46eab5a91c22a9791e9d39a0ace4451539470dec931aa3f34ea3481` |
| `artifacts/audit/hallucination_blind.jsonl` | `e344aef774674d7d7c1d5317f6b8a6f501c35bc6cd5060677b3499f69d170a89` |
| `artifacts/audit/hallucination_pass1_b.jsonl` | `dea7d20472b2ad1e411203d5e327cf9375333dcbbb4968db3f314d72b20b2e9c` |
| `artifacts/audit/hallucination_review_b_corrected.csv` | `29341ba728e615ec943c79d4f4ad07b1b9d4f5142dd1d53be367de6feb5ff66c` |
| `artifacts/audit/answer_scores_template.jsonl` | `82dd33e590508b215884538bb47ab4eb4e49a676870811e8bce5298c2c5290d6` |
| `artifacts/audit/answer_scores_key.jsonl` | `f227788b19bd80b7b1b9ffc2249cf4663c486d40832e0ef00bfd2f9d82d11bf1` |

`final-test50.zip` diekstrak ke `artifacts/runs/final-test50/` setelah skor blind dikunci; seluruh 16 hash hasilnya cocok dengan handoff B. Key diregenerasi dari manifest resmi setelah skor dikunci dan hash-nya cocok dengan key B (`f227788b…`).

## 2. D1 - Hallucination audit pass 2 + κ + NLI

Laporan: `reports/hallucination_audit.md`.

- Pass 2 D memakai 120 label yang sudah dibuat sesi sebelumnya (`hallucination_pass2_d.jsonl`): 32 supported / 1 contradicted / 87 unsupported. **Pass 2 bersifat AI-assisted**, tanpa review manual ulang Lois; dicatat sebagai deviasi metode.
- Pass 1 B final: 30 supported / 1 contradicted / 89 unsupported.
- Agreement B–D: **116/120 (96,67%)**; **Cohen's κ 3-kelas = 0,9157** (observed 0,9667; expected 0,6044; κ biner supported vs rest = 0,9130).
- 4 konflik diadjudikasi D dengan rubrik attribution-aware + passage lengkap:
  - `h029` → supported (potatoes pada Chicken-in-Baskets 1896)
  - `h077` → supported (span blind terpotong; passage lengkap to-roast-beef-2)
  - `h095` → supported (span blind terpotong; passage lengkap beefsteak-rolls)
  - `h103` → supported (passage lengkap beefsteak-rolls; half-hour bukan hanya roast-beef-pie)
- Distribusi final: **33 supported / 1 contradicted / 86 unsupported**; **hallucination rate final = 87/120 = 72,5%**.
- NLI (`cross-encoder/nli-deberta-v3-base`, threshold 0,5) vs label final: agreement 91/120 (75,83%); distribusi NLI 26/10/84.
  - supported positive: P 0,7308 / R 0,5758 / F1 0,6441
  - hallucinated positive: P 0,8511 / R 0,9195 / F1 0,8840
- Artefak lokal D1: `hallucination_kappa_d.json` (`f244d130…`), `hallucination_adjudication_d.jsonl` (`1357c319…`), `hallucination_final_d.jsonl` (`96184351…`), `hallucination_nli_comparison_final_d.json` (`77715805…`).

## 3. D2 - Blind output review 30 item/config

Laporan: `reports/blind_output_review.md`; tabel correctness di `reports/final_test50.md` sudah diisi.

- Template 210 item (30/config, `config_id=null`) diisi tanpa membuka key/results per config; skor ditulis ke `answer_scores_filled.jsonl` lalu dikunci (hash `5b285980…`).
- Setelah kunci, key dipakai lewat `tools/answer_scores.py score` → `answer_scores.json` (`c7db52fd…`).
- **Penilaian bersifat AI-assisted oleh D** (rubric + gold claim + evidence); tidak ada double scoring/penilai manusia independen. Dicatat sebagai batasan.
- Hasil correctness (mean [95% CI], n=30/config; abstain kosong = 0):
  - b0 0,1000 [0,0000, 0,2667]; b1 0,1333 [0,0000, 0,3333]; b2 0,2000 [0,0333, 0,4000]
  - b3 0,4000 [0,1333, 0,7000]; b4 0,1333 [0,0000, 0,3333]; b5_final 0,2000 [0,0000, 0,4000]
  - b6_redteam 0,2333 [0,0333, 0,4667]
- Evidence support mean: b0 0; b1 0; b2 0,0333; b3 0,1333; b4 0,0667; b5_final 0,0667; b6_redteam 0,1000.
- Total 210 item: 186 skor 0, 6 skor 1, 18 skor 2; 12 item evidence support 1.

## 4. D3 - Contribution matrix

`docs/contribution_matrix.md`: baris W4 D diubah menjadi **done** (actual hours tidak dilacak) dan ditambah bagian `Week 4 - Closeout D detail`.

## 5. D4 - Demo live UI -> API + screenshot

- **Catatan environment:** `.venv` awalnya tidak punya `httpx` (UI fallback ke `lokal`). `httpx 0.29.0` dipasang ke `.venv`, UI di-restart; top bar menunjukkan **API** (tidak ada perubahan repo untuk ini; `httpx` sudah dev dependency di `pyproject.toml`).
- API `:8000` dan UI `:8501` live. Tiga query dijalankan lewat chat UI (bukan mock), semuanya `served_by=api`, `schema_valid=true`, tidak abstain:

| Query | Tahun/filter | Jawaban UI | Request ID | Latency |
| --- | --- | --- | --- | ---: |
| q008 — How much rice goes into the 1824 rice bread? | tanpa filter | Six ounces of rice | `2eaa3d7eb38f43bc93d8f1871940376c` | 224013 ms |
| q028 — How long does the 1887 beefsteak roll bake in a brisk oven? | Tahun 1887 (`year_min/max=1887`) | ... baked in a brisk oven for half an hour | `5b83c8c5bdd54b81aceed0820b244af2` | 354251 ms |
| q035 — How long is the macaroni cooked in the 1896 recipe? | Tahun 1896 (`year_min/max=1896`) | The macaroni was cooked for 20 minutes. | `f310707014b848e0b4f309d05193b208` | 147893 ms |

- Panel **Detail** menampilkan `via API` + trace tool/verification; `logs/serving.jsonl` memuat ketiga request (plus request lama/percobaan kalibrasi; request demo final adalah tiga ID di atas).
- `GET /runs/b4` mengembalikan `summary` + `manifest` run `w4-final-7x50-s1`; manifest hash cocok `0817e0e7…`.
- Screenshot baru (2160x1350): `docs/screenshots/ui_answer.png` (q008 + Detail via API), `docs/screenshots/ui_evidence_trace.png` (q035 + Tahun 1896 + Detail/trace via API). Ringkasan log demo: `artifacts/demo/ui_live_demo.json` (lokal).
- Catatan risiko: q028 live mengambil 354 detik, dekat dengan timeout UI 360 detik (API default 120; UI mengirim 360).

## 6. D5 - Verifikasi dan closeout

- `pytest`: **382 passed** (5,64 dtk).
- `ruff check src tests tools redteam app`: **All checks passed**.
- Config beku tidak berubah terhadap `w4-c2-done`: `configs/b4.yaml`, `configs/b5_final.yaml`, `configs/b6_redteam.yaml`, `configs/b6.yaml` (`git diff` kosong); SHA-256 B4 `744ea676…`, B5 final `2ea650ff…`, B6 redteam `a2a5dece…`, B6 `2b13eab7…`.
- `PROJECT_OVERVIEW.md`, `README.md`, `docs/compliance_matrix.md`, `docs/contribution_matrix.md`, `docs/README.md`, `reports/README.md`, `reports/final_test50.md` diperbarui.
- `docs/laporan.md` dan slide **tidak** dibuat (dikecualikan).
- Belum dilakukan: commit/push branch, PR ke `dev`, tag `w4-done` (menunggu approval); working tree berisi perubahan docs/reports/screenshots + artefak lokal gitignored/untracked.

## 7. Deviasi dan batasan

1. Pass 2 D dan blind review D2 bersifat **AI-assisted**, bukan anotasi manusia independen; tidak ada double scoring.
2. Adjudikasi 4 konflik dilakukan D sendiri tanpa pihak ketiga; 3 konflik (`h077`, `h095`, `h103`) terkait span blind terpotong dan diputuskan dengan passage lengkap; `h029` terkait atom `potatoes`.
3. Blind review memakai sampel 30/config (210 item) seed 1, bukan seluruh 350 jawaban test-50; CI lebar.
4. Evidence support dihitung dari evidence yang tersedia di template; span terpotong dapat menurunkan skor evidence support meski jawaban benar.
5. Artefak `final-test50` dan label/worksheet B bersifat lokal (gitignored) dan berasal dari kiriman B; seluruh hash input pokok sudah diverifikasi.
6. `q028` live mendekati batas timeout UI 360 detik.
7. UI/API proses lokal masih berjalan saat pengecekan; restart UI diperlukan setelah `httpx` dipasang ke `.venv`.

## 8. Gate D

- [x] Hallucination pass 2 + κ + adjudikasi + NLI P/R.
- [x] Blind review 30/config + correctness + evidence support + CI.
- [x] Contribution matrix W4 D + detail.
- [x] Demo live UI -> API + `/runs` + logs + screenshot baru.
- [x] `pytest` + `ruff` lulus; config beku tidak berubah.
- [x] Handoff `docs/handoff/w4-d.md`, `docs/handoff_log.md`, compliance/README sync.
- [x] Laporan akhir tidak dibuat.
- [ ] Commit/push branch dan PR ke `dev` / tag `w4-done` (menunggu approval).
