# Hallucination Audit - Pass 2, Agreement, Adjudikasi, dan NLI

- **Tanggal:** 2026-12-16
- **Owner:** D (Lois)
- **Status:** D1 selesai; pass 2 memakai label AI-assisted dari sesi sebelumnya (bukan anotasi manusia independen) dan dicatat sebagai deviasi metode.
- **Definisi klaim:** `docs/claim_definitions.md`; input pass 1 dari B (file blind dan label lokal).

## 1. Sampel dan input

- Pool aktual final-test50: 116 klaim (b2 50, b3 43, b4 6, b5 8, b6 9; b0/b1 tidak punya klaim).
- Karena pool < 120, dipakai fallback yang disepakati: atomisasi sub-claim seluruh batch (audit-only) menghasilkan 142 atom.
- Sampel 120 atom distratifikasi `config x slice x verdict NLI post-hoc`, seed 42, sampler commit `3fd3e81` (dirty=False).
- File blind `hallucination_blind.jsonl`: 120 item, ID opaque `h001`-`h120`, tanpa config/slice/verdict.

| File | Peran | SHA-256 |
| --- | --- | --- |
| `artifacts/audit/hallucination_blind.jsonl` | input blind (committed) | `e344aef774674d7d7c1d5317f6b8a6f501c35bc6cd5060677b3499f69d170a89` |
| `artifacts/audit/hallucination_pass1_b.jsonl` | label pass 1 B (final, 120) | `dea7d20472b2ad1e411203d5e327cf9375333dcbbb4968db3f314d72b20b2e9c` |
| `artifacts/audit/hallucination_pass2_d.jsonl` | label pass 2 D (120) | `c5c0c581ce32a4af0515933f92ec87d497ff38bfa031242ee0c0c5572b544b3c` |
| `artifacts/audit/hallucination_nli_d.jsonl` | verdict NLI post-hoc (120) | `95d76d4abb4b8b311ec9b1c220a508c61785d4decb04620fcfe6e69d7919db1f` |
| `artifacts/audit/hallucination_kappa_d.json` | κ + confusion + distribusi final | `f244d1309ca6c12bc03f4dc6ad4bbd36097c42f6c1c26f61cef9839f828d439e` |
| `artifacts/audit/hallucination_adjudication_d.jsonl` | adjudikasi 4 konflik | `1357c319338b8939ff4302d2869c9741ab3e8762b9fddd3def226e24eeebb9a5` |
| `artifacts/audit/hallucination_nli_comparison_final_d.json` | NLI vs label final adjudikasi | `77715805c7d733032e51d9ac1649dfa298f897cdc2d0d071097bbd1dad8b89c2` |

## 2. Label pass 1 B dan pass 2 D

Rubrik yang dipakai adalah _attribution-aware claim-evidence_: klaim harus didukung bukti untuk resep/tahun/entitas yang dimaksud pertanyaan; salah resep/tahun, overclaim, dan klaim rusak masuk `unsupported`, sedangkan `contradicted` hanya untuk konflik eksplisit.

| Anotator | supported | contradicted | unsupported | n |
| --- | ---: | ---: | ---: | ---: |
| B pass 1 (final) | 30 | 1 | 89 | 120 |
| D pass 2 | 32 | 1 | 87 | 120 |
| Final adjudikasi | 33 | 1 | 86 | 120 |

**Deviasi metode (eksplisit):** pass 2 D tidak diisi melalui review manual independen oleh Lois. Label pass 2 dihasilkan AI-assisted dari sesi sebelumnya (`make_pass2.py` atas 120 item blind), lalu dikunci tanpa review manual ulang. Ini bukan anotasi manusia independen sepenuhnya; angka agreement di bawah harus dibaca dengan keterbatasan tersebut.

## 3. Agreement B vs D dan adjudikasi

- Agreement mentah B vs D: **116/120** (96,67%).
- **Cohen's κ 3-kelas (supported/contradicted/unsupported): 0,9157** (observed 0,9667; expected 0,6044).
- Cohen's κ biner (supported vs selainnya): 0,9130.

Confusion matrix (baris = B, kolom = D):

| B \ D | supported | contradicted | unsupported |
| --- | ---: | ---: | ---: |
| supported | 29 | 0 | 1 |
| contradicted | 0 | 1 | 0 |
| unsupported | 3 | 0 | 86 |

Empat konflik (`h029`, `h077`, `h095`, `h103`) diadjudikasi D dengan rubrik attribution-aware dan passage lengkap; detail per item ada di `artifacts/audit/hallucination_adjudication_d.jsonl`.

- `h029`: klaim atom `potatoes` merujuk `Chicken-in-Baskets` 1896; passage memuat mashed potatoes + Creamed Chicken → final `supported`.
- `h077`: span blind terpotong; passage lengkap `to-roast-beef-2` (1851) memuat "Put it evenly into the roaster" dan "baste it with its own fat" → final `supported`.
- `h095`: span blind terpotong; passage lengkap `beefsteak-rolls` (1887) langkah 12 "A half-hour in a brisk oven will bake" → final `supported`.
- `h103`: passage lengkap `beefsteak-rolls` (1887) juga memuat "A half-hour in a brisk oven will bake"; instruksi half-hour bukan hanya milik `roast-beef-pie` → final `supported`.

- **Hallucination rate final:** (contradicted + unsupported) / 120 = **87/120 = 0,7250 (72,5%)**.
- B memakai `hallucination_review_b_corrected.csv` sebagai rujukan koreksi (10 koreksi supported→unsupported; 24 baris ber-notes) untuk audit trace; hash file: `29341ba728e615ec943c79d4f4ad07b1b9d4f5142dd1d53be367de6feb5ff66c`.

## 4. Perbandingan NLI vs label manusia final

Model NLI: `cross-encoder/nli-deberta-v3-base`, threshold 0,5; verdict `SUPPORTED`/`REFUTED`/`NOT_ENOUGH_EVIDENCE` dipetakan ke `supported`/`contradicted`/`unsupported`.

- Agreement NLI vs label final: **91/120 (75,83%)**.
- Distribusi NLI: 26 supported / 10 contradicted / 84 unsupported.

Confusion matrix (baris = label final manusia, kolom = NLI):

| Manusia \ NLI | supported | contradicted | unsupported |
| --- | ---: | ---: | ---: |
| supported | 19 | 1 | 13 |
| contradicted | 0 | 1 | 0 |
| unsupported | 7 | 8 | 71 |

| Task biner | TP | FP | FN | TN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| supported vs rest | 19 | 7 | 14 | 80 | 0,7308 | 0,5758 | 0,6441 |
| hallucinated (contradicted+unsupported) vs supported | 80 | 14 | 7 | 19 | 0,8511 | 0,9195 | 0,8840 |

NLI cenderung menandai terlalu banyak klaim sebagai `supported`/`hallucinated` dengan recall tinggi tetapi presisi lebih rendah. NLI bukan ground truth; verdict NLI juga dipakai untuk stratifikasi sampling sehingga evaluasi ini tidak independen sepenuhnya.

## 5. Batasan

1. Sampel 120 atom adalah sampel terstratifikasi audit, bukan estimasi prevalensi populasi; 72,5% adalah rate sampel audit, bukan rate seluruh jawaban model.
2. Pass 2 D bersifat AI-assisted, bukan anotasi manusia independen; adjudikasi dilakukan D sendiri tanpa pihak ketiga.
3. Beberapa span bukti blind terpotong (~540 karakter) untuk `h077`, `h080`, `h095`; adjudikasi konflik memakai passage lengkap untuk memverifikasi klaim.
4. Atomisasi sub-claim (142 atom dari 116 klaim) adalah deviasi protokol yang disepakati karena pool < 120; beberapa atom berupa fragmen sehingga penilaian supported/unsupported sensitif terhadap konteks.
5. NLI dievaluasi post-hoc dan threshold 0,5 dipilih sebelum perbandingan ini, bukan dituning pada 120 sampel.

## 6. Kesimpulan

D1 memenuhi acceptance: 120 klaim, 2 anotator (B dan D, dengan catatan D AI-assisted), Cohen's κ 0,9157, 4 disagreement tercatat + adjudikasi, hallucination rate final 72,5%, dan NLI precision/recall/F1 dilaporkan beserta batasan.
