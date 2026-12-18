# Protokol evaluasi Week 4 closeout

- **Tanggal:** 2026-12-12
- **Status:** dokumen pengunci untuk blok B/C/D
- **Acuan:** ketentuan proyek Week 4 (dokumen rencana/spek dihapus saat cleanup)
- **Prinsip:** test-50 adalah angka final; 115 adalah evaluasi komposisi/dev.

## 1. Split dan status evaluasi

| Set | Isi | Status |
| --- | --- | --- |
| Test-50 | `benchmark/queries_test.jsonl` (50 query) + `benchmark/qrels.jsonl` | **Primary final / held-out** |
| Train-65 | `benchmark/queries_train.jsonl` (65 query) | dev/kalibrasi, bukan angka final |
| 115 | `benchmark/queries.jsonl` = 65 train + 50 test | **Komposisi/dev**, bukan held-out |

- 115 terdiri dari **65 train + 50 test**; gold doc train 54, test 50, overlap 0.
- B5 dilatih dari dokumen split train. Karena itu, angka B5 pada 115 **bukan held-out**.
- Tabel final utama adalah `reports/final_test50.md`.
- `reports/final_7x115.md` hanya boleh disebut sebagai evaluasi komposisi/dev.

## 2. Larangan tuning

- Test-50 tidak boleh dipakai untuk memilih config, prompt, threshold, seed, tool, atau parameter apa pun.
- Tidak boleh memasukkan test-50 ke training, few-shot, atau contoh prompt.
- Perubahan config setelah angka test-50 keluar memerlukan freeze baru dan tidak boleh menimpa angka lama.

## 3. Metrik wajib

Setiap angka wajib menyertakan `n`. Metrik utama wajib menyertakan mean, std, dan 95% CI bootstrap (1.000 resample).

| Metrik | Definisi |
| --- | --- |
| schema valid rate | respons yang lolos schema / n |
| abstain rate | respons dengan `abstain=true` / n |
| answered | respons yang tidak abstain |
| verification | supported/refuted/dropped/abstained dari verifier |
| evidence recall@k | proporsi query yang gold evidence-nya muncul di top-k |
| citation precision | sitasi valid / total sitasi |
| citation recall | gold evidence yang disitasi / total gold evidence |
| temporal accuracy | jawaban temporal yang benar / query temporal |
| stale evidence rate | bukti temporal yang tahunnya tidak sesuai / total bukti temporal |
| answer correctness | rubric 0/1/2 pada sampel blind review |
| hallucination rate | (contradicted + unsupported) / total klaim yang diaudit |
| latency | p50, p95, mean dalam ms/detik |

## 4. Rubric correctness 0/1/2

| Skor | Definisi |
| ---: | --- |
| 0 | Salah, tidak menjawab pertanyaan, atau klaim inti tidak didukung bukti |
| 1 | Sebagian benar: inti jawaban benar tetapi tidak lengkap, ambigu, atau ada klaim tambahan yang salah |
| 2 | Benar dan lengkap: menjawab pertanyaan, didukung bukti, tidak ada klaim inti yang salah |

- Evidence support dinilai 0/1: 1 jika bukti yang ditunjuk benar-benar mendukung jawaban, 0 jika tidak.
- Blind review: identitas config disembunyikan saat penilaian.

## 5. Timeout API

- Default API `/ask`: **120 detik** sesuai spesifikasi.
- UI mengirim `timeout_s=360` secara eksplisit karena p95 B6 sekitar 320 detik.
- Multi-hop B6 dapat membutuhkan hingga **600 detik**; override harus dicatat di request log.
- Timeout bukan alasan untuk mengubah hasil test-50; query yang timeout dicatat sebagai kegagalan/abstain.

## 6. Deviasi yang disetujui

1. **7×115 adalah komposisi/dev**, bukan held-out; tabel final tetap test-50.
2. **A7 2k vs 6k test-50** sudah dijalankan B (`reports/a7_test50.md`): 2k overrun 50/50, 6k 0/50; keputusan tetap 6k.
3. **Fairness final** sudah dijalankan C pada B4 r2 + B5 `b5_final` batch B2 (`reports/fairness_audit.md`); angka pra-r2 tidak dipakai lagi.
4. **B5 adalah kandidat/negative result**; B4 tetap baseline utama.
5. **Model 0.5B, satu model, CPU-only**; hasil tidak otomatis berlaku untuk model lain.
6. **Laporan akhir `docs/laporan.md` dikecualikan** dari closeout ini.
7. **Variance 3 seed** hanya pada subset 20 query (bukan test-50 penuh); std subset tidak diekstrapolasi ke test-50 (`reports/variance_final.md`).

## 7. Reproducibility

- Semua run memakai seed yang dicatat di manifest.
- `make eval CONFIG=<config> SPLIT=<split> SEED=<seed>` menjalankan satu config.
- Manifest wajib memuat: `run_id`, `split`, `seed`, `git_commit`, `command`, `created_at`, `corpus_hash`, `index_hash`, `prompt_hash`, `adapter_hash`, hash config, serta hash results/summary/trace.
- Artefak run, adapter, dan log tetap lokal/gitignored.

## 8. Aturan pelaporan

- Jangan menyebut 115 sebagai “final” tanpa kualifikasi komposisi.
- Jangan mengklaim fairness final dari artefak B4 pra-r2.
- Jangan mengklaim “grounded”, “agentic”, “reliable”, “fine-tuned”, “safe”, atau “real-time” tanpa definisi di `docs/claim_definitions.md`.
- Setiap klaim utama harus bisa dilacak ke artefak + hash + perintah reproduksi.
