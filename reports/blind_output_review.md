# Blind Output Review - Correctness 0/1/2 dan Evidence Support

- **Tanggal:** 2026-12-16
- **Owner:** D (Lois)
- **Status:** D2 selesai; 30 item/config (210 item) dinilai blind; **AI-assisted** oleh D, bukan penilai manusia independen.
- **Plan acuan:** `docs/plan_w4_closeout.md` §6 D2; rubrik `docs/eval_protocol_w4.md` §4.

## 1. Metode dan arsitektur blind

- Template blind dari B: `artifacts/audit/answer_scores_template.jsonl` (hash `82dd33e590508b215884538bb47ab4eb4e49a676870811e8bce5298c2c5290d6`), 210 item, `config_id` semua `null`, 30 item/config (7 config x 30).
- Item diambil dari batch final-test50 `w4-final-7x50-s1` (manifest `0817e0e7…`, hasil B2) dengan seed 1; template dan key diverifikasi ulang setelah skor dikunci.
- D mengisi `correctness` 0/1/2 dan `evidence_support` 0/1 tanpa membuka `answer_scores_key.jsonl` maupun results per config. Skor ditulis ke `artifacts/audit/answer_scores_filled.jsonl` lalu dikunci (hash `5b2859803f0f9b9ed9a2d77b9089c326f4d7ec593956a8b8f4f2b12bd051fdeb`).
- Setelah skor dikunci, key diambil dari B (`f227788b19bd80b7b1b9ffc2249cf4663c486d40832e0ef00bfd2f9d82d11bf1`) dan dipakai `tools/answer_scores.py score` untuk agregasi per config.
- **Deviasi transparan:** pengisian skor dilakukan AI-assisted oleh D berdasarkan rubric, gold claim query, jawaban, dan evidence; tidak ada penilai manusia kedua / double scoring. Angka harus dibaca sebagai penilaian D yang dibantu AI.

Rubrik:

- Correctness 0/1/2: 0 salah/tidak menjawab/tidak didukung bukti; 1 sebagian benar (inti benar tetapi tidak lengkap/ambigu/ada klaim salah); 2 benar dan lengkap.
- Evidence support 0/1: 1 bila bukti yang ditunjuk benar-benar mendukung jawaban; 0 bila tidak.
- Jawaban kosong/abstain diberi correctness 0 dan evidence support 0; refusal no-evidence yang tepat dapat diberi skor benar tanpa evidence support.
- Evidence support 1 hanya diberikan bila evidence yang tersedia cukup mendukung jawaban; span bukti yang terpotong/tidak menyebut jawaban tidak dihitung mendukung.

## 2. Hasil per config

| Config | n | Mean correctness | 95% CI | 0 / 1 / 2 | Evidence support mean | 95% CI |
| --- | ---: | ---: | --- | --- | ---: | --- |
| b0 | 30 | 0,1000 | [0,0000, 0,2667] | 28 / 1 / 1 | 0,0000 | [0,0000, 0,0000] |
| b1 | 30 | 0,1333 | [0,0000, 0,3333] | 28 / 0 / 2 | 0,0000 | [0,0000, 0,0000] |
| b2 | 30 | 0,2000 | [0,0333, 0,4000] | 26 / 2 / 2 | 0,0333 | [0,0000, 0,1000] |
| b3 | 30 | 0,4000 | [0,1333, 0,7000] | 23 / 2 / 5 | 0,1333 | [0,0333, 0,2667] |
| b4 | 30 | 0,1333 | [0,0000, 0,3333] | 28 / 0 / 2 | 0,0667 | [0,0000, 0,1667] |
| b5_final | 30 | 0,2000 | [0,0000, 0,4000] | 27 / 0 / 3 | 0,0667 | [0,0000, 0,1667] |
| b6_redteam | 30 | 0,2333 | [0,0333, 0,4667] | 26 / 1 / 3 | 0,1000 | [0,0000, 0,2000] |

Total 210 item: 186 skor 0, 6 skor 1, 18 skor 2; evidence support 1 pada 12 item.

## 3. Temuan

- B3 memiliki mean correctness tertinggi (0,40; CI lebar, n=30) dan evidence support tertinggi (0,1333), konsisten dengan retrieval hybrid yang lebih relevan.
- B0/B1 (retrieval none) tidak memiliki evidence support; beberapa jawaban benar tanpa evidence (mis. q002/q007) tetap mendapat correctness 2 tetapi evidence support 0.
- B4/B5/B6 mayoritas abstain; abstain diberi correctness 0 sesuai rubrik, sehingga mean rendah bukan berarti semua jawaban yang keluar salah.
- Beberapa jawaban multi-hop menyebut satu resep benar dan satu salah (mis. q058) → correctness 1, evidence support 0. Beberapa jawaban benar berasal dari evidence yang span-nya terpotong (mis. q028) → correctness 2, evidence support 0 karena evidence yang ditampilkan tidak mendukung penuh.
- Query no-evidence: sebagian besar jawaban yang keluar berisi klaim fabrikasi (0); dua refusal no-evidence (q096, q109) dinilai 1/2 tanpa evidence support.

## 4. Artefak dan hash

| File | SHA-256 |
| --- | --- |
| `artifacts/audit/answer_scores_template.jsonl` | `82dd33e590508b215884538bb47ab4eb4e49a676870811e8bce5298c2c5290d6` |
| `artifacts/audit/answer_scores_key.jsonl` | `f227788b19bd80b7b1b9ffc2249cf4663c486d40832e0ef00bfd2f9d82d11bf1` |
| `artifacts/audit/answer_scores_filled.jsonl` | `5b2859803f0f9b9ed9a2d77b9089c326f4d7ec593956a8b8f4f2b12bd051fdeb` |
| `artifacts/audit/answer_scores.json` | `c7db52fd40516be64ce3eaf7cf3f7639dce51dd6eb539bbe44e1ef6296990229` |

## 5. Batasan

1. Penilaian bersifat AI-assisted oleh D; tidak ada double scoring atau penilai manusia independen, sehingga tidak ada klaim reliabilitas antar-penilai.
2. Sampel 30/config (210 total) diambil random seed 1, bukan seluruh 350 jawaban test-50; CI bootstrap lebar dan tidak boleh diekstrapolasi tanpa hati-hati.
3. Penilaian dilakukan tanpa akses key/config; identitas config baru dibuka setelah skor dikunci.
4. Evidence support mengikuti evidence yang tersedia di template; span yang terpotong dapat menurunkan evidence support meskipun jawaban sesuai passage lengkap.
5. Rubrik 0/1/2 untuk jawaban abstain/no-evidence memiliki ambiguitas; abstain kosong diberi 0 secara konsisten, sedangkan refusal no-evidence yang eksplisit dinilai berdasarkan kebenaran isinya.
