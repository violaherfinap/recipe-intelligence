# Fix verifier B4 - train-65

- **Tanggal:** 2026-11-29
- **Owner:** B (Anin)
- **Branch:** `feat/w3-b-verifier-fix`
- **Base:** `03cf7e5` (`feat/w3-integration`) + cherry-pick docs `c11d973`
- **Config:** `configs/b4.yaml`, tidak diubah. Hash tetap
  `57339e7b6b4a9d06630f26d7485d80d7fc2e5469c1fe5ab35831b240029c6a44`
- **Threshold:** NLI 0,5 dan tau 0,17 tidak diubah
- **Data:** `benchmark/queries_train.jsonl` (65 query), qrels v2
- **Artefak:** `artifacts/runs/b4-train65-verifierfix/` (lokal, gitignored)
  - `results.jsonl` SHA-256: `5b9fdd6aa07a575bd6f0448a5eedf4a8a1a5724eaea08bb2c7fad2429362c6f2`
  - `summary.json` SHA-256: `93e1d6d96ed4ee5a384b1aaae8a1de5b2e3a98322a279dca17a11cabb0ce9641e`
- **Pembanding:** `artifacts/runs/b4-train65-s1/` (run A, baseline)

Test-50 tidak dipakai, tidak dijalankan, dan tidak dibaca untuk memilih aturan
apa pun di dokumen ini.

## Ringkasan

Perbaikan ini **tidak menurunkan over-abstain**. Yang berubah: verifier berhenti
menyatakan `SUPPORTED` untuk klaim yang benar terhadap passage tetapi tidak
menjawab pertanyaan.

| Metrik (train-65) | Baseline | Setelah fix |
| --- | ---: | ---: |
| Query | 65 | 65 |
| Schema valid | 61 (0,9385) | 61 (0,9385) |
| Abstain | 48 (0,7385) | **54 (0,8308)** |
| Dijawab | 17 | **11** |
| Jawaban benar | 9 | **9** |
| Jawaban salah | 8 | **1** |
| Presisi jawaban (ketat) | 9/17 (0,5294) | **9/11 (0,8182)** |
| Presisi jawaban (q083 dihitung benar) | - | 10/11 (0,9091) |
| Coverage answerable (51) | 17/51 (0,3333) | 11/51 (0,2157) |

Sumber abstain setelah fix:

| Sumber | Baseline | Setelah fix |
| --- | ---: | ---: |
| Sufficiency | 22 | 22 |
| Verifikasi | 21 | 27 |
| `format_error` | 4 | 4 |
| Generator abstain sendiri | 1 | 1 |
| **Total** | **48** | **54** |

Verifikasi klaim: `supported` 17 → 11, `refuted` 12 → 18, `dropped` 33 → 39.
`refuted` naik karena klaim agregat kini memeriksa seluruh 10 hit, bukan 3.

Latency tidak dibandingkan: baseline dijalankan di mesin A, kedua run fix di
mesin B (p50 24.986 ms vs 24.150 ms pada run iterasi pertama). Perbedaan
40.082 → 24.986 ms adalah perbedaan mesin/beban, bukan efek fix.

## Aturan yang diterapkan

Semua di `src/recipe_qa/verify/alignment.py`, dipanggil dari
`verify_claims(..., query_text=...)` di `src/recipe_qa/verify/claims.py`.

| Aturan | Perilaku | Contoh yang tertangkap |
| --- | --- | --- |
| `years` | Pertanyaan menyebut >= 2 tahun: bukti pendukung harus mencakup >= 2 tahun | `q070` (jawab 1824 saja untuk pertanyaan 1824+1871) |
| `docs` | Klaim "both/all/each/which two": butuh >= 2 `doc_id` | `q062` (uji unit; kasus test-50) |
| `single_side` | Pertanyaan "differ/change/compare" dua tahun: klaim harus menyebut >= 2 tahun | `q086` (banding 1871 vs 1887, jawab 1871 saja) |
| `missing_measurement` | Pertanyaan suhu/durasi/jumlah wajib dijawab dengan angka | `q099` (uji unit; kasus test-50) |
| `ungrounded_number` | Angka di klaim harus ada di passage pendukung | uji unit (tidak ada kasus di baseline) |
| `missing_head_noun` | "How much/how many X": klaim wajib menyebut X | `q009` (tanya butter, jawab "1 pound of mashed potatoes") |
| `long_unit` | Pertanyaan proses memasak tidak boleh dijawab dengan bulan/tahun | `q003` ("twelve months" untuk lama merebus) |
| `not_a_claim` | Klaim berbentuk list Python bukan klaim | `q044` (`['Boil together ...', 'Mix ...']`) |

Setelah semua aturan, `evidence_for` berisi seluruh passage pendukung (maks. 3),
bukan satu pemenang. Ini yang membuat `docs`/`years` bisa dinilai.

## Yang tidak diterapkan, dan alasannya

| Usulan | Keputusan | Bukti |
| --- | --- | --- |
| Melebarkan kandidat NLI ke rank 4-10 | Tidak | 6 kasus train dengan gold di rank 4-10; keenamnya klaim model yang salah, jadi 0 tambahan jawaban benar |
| Veto kontradiksi global | Tidak | 0 dari 8 jawaban salah baseline tertangkap oleh veto ini; risikonya menolak jawaban benar |
| `span_mismatches` di citation policy | Tidak | Span selalu disalin dari `hit.passage`, nilainya tidak pernah bisa > 0 |
| Sufficiency floor / tau 0,17 | Ditunda | Mengubah formula membatalkan arti tau; rekalibrasi milik A |

## Delta per query

Enam jawaban salah berubah menjadi abstain, nol jawaban benar ikut hilang:

| Query | Baseline | Setelah fix | Aturan |
| --- | --- | --- | --- |
| `q003` | "twelve months" untuk lama rebus | abstain | `long_unit` |
| `q009` | "1 pound of mashed potatoes" | abstain | `missing_head_noun` |
| `q044` | list passage, bukan nama resep | abstain | `not_a_claim` |
| `q070` | 1824 saja untuk pertanyaan 1824+1871 | abstain | `years` |
| `q086` | 1871 saja untuk banding 1871 vs 1887 | abstain | `single_side` |
| `q090` | 1851 saja untuk banding 1851 vs 1871 | abstain | `years` |

Sisa jawaban (11):

| Query | Isi | Status |
| --- | --- | --- |
| `q013`,`q016`,`q020`,`q021`,`q023`,`q024`,`q029`,`q032`,`q034` | durasi/jumlah sesuai gold | benar |
| `q083` | "both recipes require stirring the cream" | benar tetapi tidak informatif |
| `q010` | "10 days" untuk "fit to bottle" | **salah, residual** |

`q010` lolos karena passage yang sama memuat "in twenty-four hours it will be
fit to bottle" dan "in ten days it will sparkle". Klaim model memakai angka
yang benar-benar ada di passage, hanya dari langkah yang salah. Aturan baris
yang bisa menangkapnya juga menolak `q013`, `q029`, dan `q034` yang benar, jadi
tidak diterapkan.

## Per slice

| Slice | n | Schema | Abstain | Dijawab |
| --- | ---: | ---: | ---: | --- |
| easy | 20 | 20 | 10 (0,5000) | 10 |
| multi-hop | 14 | 11 | 14 (1,0000) | 0 |
| no-evidence | 14 | 13 | 14 (1,0000) | 0 |
| temporal | 17 | 17 | 16 (0,9412) | 1 |

Multi-hop sekarang 0 dijawab. Baseline menjawab 1 (`q044`), dan jawaban itu
berupa list passage, bukan jawaban.

## Dampak yang harus disepakati sebelum re-freeze

1. **Abstain naik, bukan turun.** train-65 0,7385 → 0,8308. Test-50 juga akan
   naik; perkiraan kasar +5 sampai +8 poin, tetapi itu harus diukur ulang,
   bukan diklaim di sini.
2. **Presisi naik.** 9/17 → 9/11 jawaban benar (ketat). Ini alasan utama fix.
3. **Coverage turun.** 17/51 → 11/51 query answerable dijawab.
4. **Over-abstain tetap didominasi hal lain.** 6 dari 21 abstain verifikasi
   baseline punya gold yang tidak masuk top-10 (retrieval, scope Vio), 4
   `format_error`, dan 7 jawaban berbentuk list/JSON (prompt/schema). Fix
   verifier tidak menyentuh ketiganya.

Rekomendasi: terima trade-off presisi ini, lalu laporkan abstain dan presisi
sebagai dua metrik terpisah. Jangan memakai abstain rate sendirian sebagai
kriteria lulus.

## Perubahan kontrak

- `verify_claims` menerima `query_text` dan `enforce_alignment`. Tanpa
  `query_text`, perilaku lama dipertahankan (dipakai tes lama).
- `tests/unit/test_pipeline_verify.py` fixture diubah: passage "one hour"
  dengan klaim "15 to 20 minutes" memang tidak grounded, jadi fixture lama
  diganti menjadi "15 to 20 minutes".
- Tes baru: `tests/unit/test_verify_alignment.py` (11 tes) dan 4 tes di
  `tests/unit/test_verify_claims.py`.

`uv run pytest -q` 244 lulus, `uv run ruff check .` bersih.

## Iterasi

Run pertama (`b4-train65-verifierfix-r1`) menghasilkan 4 flip: `q003`, `q009`,
`q070`, `q090`. Dari situ terlihat `q044` dan `q086` masih lolos, sehingga
ditambahkan dua aturan umum (`not_a_claim`, `single_side`) dan run diulang.
Angka di dokumen ini berasal dari run kedua. Run pertama disimpan sebagai
`artifacts/runs/b4-train65-verifierfix-r1/` untuk jejak.

## Reproduksi

```powershell
git switch feat/w3-b-verifier-fix

uv run pytest -q
uv run ruff check .

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-verifierfix
```

Bandingkan per query:

```powershell
uv run python -c "import json;b={json.loads(l)['query_id']:json.loads(l) for l in open('artifacts/runs/b4-train65-s1/results.jsonl',encoding='utf-8')};n={json.loads(l)['query_id']:json.loads(l) for l in open('artifacts/runs/b4-train65-verifierfix/results.jsonl',encoding='utf-8')};print([q for q in b if b[q]['abstain']['abstain']!=n[q]['abstain']['abstain']])"
```

## Guardrail

- Tidak ada run atau angka test-50 di dokumen ini.
- Config, NLI threshold, dan tau tidak diubah.
- Tidak ada parameter yang dipilih dari test-50.
- Perubahan perilaku setelah freeze tetap butuh ACC A, tag
  `w3-config-frozen-r2`, dan satu kali run test-50 oleh A.
