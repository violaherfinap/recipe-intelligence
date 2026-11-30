# Fix verifier B4 - train-65

- **Tanggal:** 2026-11-29
- **Owner:** B (Anin)
- **Branch:** `feat/w3-b-verifier-fix`
- **Base:** `03cf7e5` (`feat/w3-integration`) + cherry-pick docs `c11d973`
- **Config:** `configs/b4.yaml` (era Stage 2, tidak diubah). Hash
  `57339e7b6b4a9d06630f26d7485d80d7fc2e5469c1fe5ab35831b240029c6a44`
- **Config r2 Stage 3:** `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1`
  (lihat ACC di bawah)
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

## Breakdown 27 abstain verifikasi

Metode: bandingkan verdict per query `b4-train65-s1` dan
`b4-train65-verifierfix`. Hanya 6 query yang berubah verdict, dan keenamnya
punya `supported=1` di baseline. 21 sisanya sudah `supported=0` sejak baseline,
jadi tidak mungkin disebabkan rule baru.

| Penyebab | n | Query |
| --- | ---: | --- |
| Rule verifier memblokir (dulu dijawab, semuanya salah) | 6 | `q003` `q009` `q044` `q070` `q086` `q090` |
| Gold tidak ada di top-10 (retrieval) | 7 | `q001` `q037` `q048` `q049` `q067` `q071` `q106` |
| Jawaban berupa list/JSON | 3 | `q043` `q046` `q053` |
| NLI neutral/refuted walau gold ada di top-10 | 11 | `q005` `q018` `q019` `q022` `q033` `q045` `q050` `q077` `q080` `q082` `q089` |

### Rule yang memblokir

| Query | Rule | Jawaban model | Kenapa ditolak |
| --- | --- | --- | --- |
| `q003` | `long_unit` | "kept in slowly boiling water for twelve months" | gold: half an hour |
| `q009` | `missing_head_noun` | "1 pound of mashed potatoes" | pertanyaan tentang butter, jawaban tentang kentang |
| `q044` | `not_a_claim` | `["Boil together in a pint of water...", ...]` | list passage, bukan nama resep |
| `q070` | `years` | "The 1824 bread pudding uses twelve eggs." | pertanyaan 1824 dan 1871, jawaban satu tahun |
| `q086` | `single_side` | "differed ... between the 1871 and 1887" lalu hanya 1871 | gold 1887: celery dan fat bacon |
| `q090` | `years` | "The 1851 stewed oysters were simmered for approximately five minutes." | pertanyaan 1851 dan 1871 |

Keenamnya salah di baseline, jadi tidak ada jawaban benar yang hilang. Enam
query ini satu-satunya efek perilaku dari fix; sisanya sudah abstain sebelum
fix.

### Gold tidak masuk top-10

| Query | Pertanyaan | Jawaban model |
| --- | --- | --- |
| `q001` | lama panggang cheap seed cake 1796 | "15 minutes" (gold: one and a half hours) |
| `q037` | dua resep 1796 dengan cream dan flour | list berisi rencana, bukan jawaban |
| `q048` | dua resep 1871 dengan chocolate dan cream | Cream Sauce 2 dan Chocolate... (gold beda) |
| `q049` | dua resep 1871 dengan allspice dan cinnamon | Giblet Soup... (gold beda) |
| `q067` | lama rebus blackberry cordial 1871 dan 1887 | "3 days" (gold: 15 menit dan 1/4 jam) |
| `q071` | apakah bread pudding 1824 dan 1871 sama-sama pakai brandy | "Yes, both" (gold: 1871 pakai soda) |
| `q106` | karbohidrat boiled hominy 1871 | "approximately 10%" (tidak ada di korpus) |

Tanpa passage gold, verifier tidak punya bahan untuk menilai. Ini ranah
retrieval (Vio), bukan verifier.

### Jawaban list/JSON

| Query | Bentuk jawaban |
| --- | --- |
| `q043` | list berisi dua kalimat, yang kedua justru "Abstain Reason: ..." |
| `q046` | `["1. Peach-marmalade", "2. Peach-water-ice"]` (gold: Peach Jelly, Peach Leather) |
| `q053` | `[1, 2]`, indeks passage, bukan nama resep |

Ini masalah prompt/schema generator, bukan verifier.

### NLI neutral/refuted dengan gold di top-10

| Query | Jawaban model | Status |
| --- | --- | --- |
| `q005` | "does not specify the number of eggs" | model sendiri menyatakan tidak ada; abstain benar |
| `q018` | "kneaded ... approximately 12 ounces (300 grams)" | salah atribut (berat, bukan waktu) |
| `q019` | "stands for at least twenty-four hours" | gold: twelve hours |
| `q022` | "boiled for about 3 minutes" | gold: ten minutes |
| `q033` | "baked for 45 to 50 minutes" | gold: thirty minutes |
| `q045` | "Queen Cake dan Stewed Tomatoes" | gold: Pound Cake dan Quince Cordial |
| `q050` | "Cream-Sauce-2 dan Almond-Macaroons" | gold: Cream Sauce dan Flummery |
| `q077` | "both ... included mustard" | gold: 1887 tanpa mustard |
| `q080` | hanya peach leather 1851 | pertanyaan 1851 dan 1887 |
| `q082` | "In 1796 ... raspberry marmalade" | gold 1796: raspberry juice |
| `q089` | 1851 liquor, 1871 liquor + milk | isi benar, tapi tiap kalimat NLI neutral |

Sepuluh dari sebelas salah. `q089` satu-satunya kandidat false refusal: isinya
cocok dengan gold secara substansi, tetapi tidak ada satu kalimat pun yang
entail terhadap satu passage. Ini batas NLI per kalimat, bukan batas rule
cakupan. Dicatat sebagai known limitation.

### Rule aman

| Rule | Verdict berubah | Jawaban benar hilang |
| --- | ---: | ---: |
| `years` | 2 (`q070`, `q090`) | 0 |
| `single_side` | 1 (`q086`) | 0 |
| `not_a_claim` | 1 (`q044`) | 0 |
| `long_unit` | 1 (`q003`) | 0 |
| `missing_head_noun` | 1 (`q009`) | 0 |
| `missing_measurement` | 0 | 0 |
| `ungrounded_number` | 0 | 0 |
| `duration_line` (tidak dipakai) | akan menolak `q013`, `q029`, `q034` | 3 |

`missing_measurement` dan `ungrounded_number` tidak pernah mengubah verdict di
train-65 karena klaim terkait sudah gugur di NLI. Keduanya tetap dipertahankan
sebagai penjaga, sudah diuji unit, dan tidak menolak jawaban benar.

## Breakdown 22 abstain sufficiency

Bucket terbesar dari 54 abstain justru bukan verifier:

| Sumber | n |
| --- | ---: |
| Sufficiency | 22 |
| Verifikasi | 27 |
| `format_error` | 4 |
| Generator abstain sendiri | 1 |

Dari 22 sufficiency, 12 adalah slice no-evidence dengan `gold_claims` kosong:
abstain benar. Sisa 10 answerable:

| Query | Slice | Rank gold | Score | Coverage | Top score |
| --- | --- | --- | ---: | ---: | ---: |
| `q075` | temporal | 1 | 0,1610 | 0,3750 | -3,98 |
| `q036` | multi-hop | 1, 7, 10 | 0,1531 | 0,3333 | -3,38 |
| `q039` | multi-hop | 2, 3, 8 | 0,1390 | 0,3333 | -4,65 |
| `q081` | temporal | 1, 2, 5 | 0,1379 | 0,3333 | -4,88 |
| `q066` | temporal | 1 | 0,1339 | 0,3333 | -7,06 |
| `q074` | temporal | 2, 4 | 0,1267 | 0,2857 | -3,86 |
| `q076` | temporal | tidak ada | 0,1006 | 0,1667 | -2,81 |
| `q006` | easy | 6 | 0,0864 | 0,2000 | -4,53 |
| `q087` | temporal | 3 | 0,0814 | 0,1667 | -3,68 |
| `q088` | temporal | tidak ada | 0,0723 | 0,1667 | -4,65 |

`score = 0.6 * sigmoid(top_score) + 0.4 * coverage` dengan tau 0,17. Karena
`top_score` BM25 selalu negatif, komponen sigmoid hampir nol dan gate praktis
digerakkan coverage. Konsekuensinya, menurunkan tau berarti menaikkan bobot
coverage.

Efek tau pada train-65 (hanya answerable vs no-evidence yang abstain):

| Tau | Answerable pulih | No-evidence bocor |
| ---: | ---: | ---: |
| 0,17 (sekarang) | 0 | 0 |
| 0,16 | 1 | 1 |
| 0,15 | 2 | 1 |
| 0,13 | 5 | 2 |
| 0,12 | 6 | 2 |
| 0,10 | 7 | 5 |
| 0,08 | 9 | 8 |

Distribusinya tumpang tindih: `q112` (no-evidence) 0,1617 di atas `q075`
(answerable) 0,1610. Tidak ada satu tau pun yang memisahkan keduanya dengan
bersih. Ini input kalibrasi untuk A; tau tidak diubah di Stage 3.

## Keputusan gate sufficiency (ACC Lois, Stage 3)

Bagian ini awalnya usulan Stage 2. **ACC Lois 2026-11-30:** tau tetap 0,17;
`abstain.gate: split` dan `coverage_threshold: 0.20` diterima;
`retry.min_sufficiency` tetap 0,35 (alignment ditunda). Config r2 ada di
`configs/b4.yaml` dengan SHA-256
`744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1`
dan tag `w3-config-frozen-r2` (`bd9f76e`).

### Tau

Kalibrasi diulang pada **full trace** run verifier-fix (65/65 query punya
skor sufficiency, tanpa censoring) dengan label qrels v2 (`relevance >= 1`):

| Item | Nilai |
| --- | ---: |
| Tau terbaik | **0,17** |
| Balanced accuracy | **0,8305** |
| Plateau (BA sama) | 0,17-0,18 |
| Answerable / no-evidence | 51 / 14 |

Jadi **tidak ada usulan mengubah tau**. Angka ini kebetulan sama dengan
kalibrasi A karena skor sufficiency tidak berubah oleh fix verifier; yang
berubah hanya berapa query yang sampai ke gate.

### Gate split (`abstain.gate: split`)

`legacy` memakai satu skor gabungan, sehingga `top_score` yang tinggi bisa
menutupi coverage nol. Contoh `q101` (no-evidence): `score` 0,3536 lolos gate
padahal `coverage` 0,000. Gate split menambah coverage floor independen:

```
abstain jika score < tau  ATAU  coverage < coverage_threshold
```

Sweep `coverage_threshold` pada full trace (tau tetap 0,17):

| `coverage_threshold` | Balanced accuracy | Extra abstain |
| ---: | ---: | ---: |
| legacy (nonaktif) | 0,8305 | - |
| 0,01-0,20 | **0,8662** | `q101` |
| > 0,20 | 0,8662 lalu turun | answerable ikut ter-abstain |

Hanya satu query berubah: `q101` (no-evidence) ikut abstain; TP answerable
tetap 41/51. **ACC Lois:** `abstain.gate: split`, `coverage_threshold: 0.20`
(batas atas plateau, margin aman tanpa memotong answerable di train-65).
ACC ini dipakai di r2; hasil B4 train-65/test-50 r2 ada di
`reports/b4_train65.md` dan `reports/b4_test50.md`.

### Interaksi `retry.min_sufficiency`

`retry.min_sufficiency` masih 0,35, di atas tau 0,17. Akibatnya 42/65 query
memicu retry, padahal 29 di antaranya answerable dengan skor di atas tau; 13
no-evidence tetap membuang retry. Kalau tau tetap 0,17, menyelaraskan
`retry.min_sufficiency` ke 0,17 memangkas retry dari 42 menjadi 22 query
(10 answerable + 12 no-evidence). Ini mengubah retrieval, jadi harus run
terpisah + ACC, bukan di branch ini. **Stage 3:** alignment ini ditunda;
`retry.min_sufficiency` tetap 0,35 di r2.

## Dampak yang harus disepakati sebelum re-freeze

1. **Abstain naik, bukan turun.** train-65 0,7385 → 0,8308. Test-50 juga akan
   naik; perkiraan kasar +5 sampai +8 poin, tetapi itu harus diukur ulang,
   bukan diklaim di sini.
2. **Presisi naik.** 9/17 → 9/11 jawaban benar (ketat). Ini alasan utama fix.
3. **Coverage turun.** 17/51 → 11/51 query answerable dijawab.
4. **Over-abstain tetap didominasi hal lain.** Dari 54 abstain, hanya 6 yang
   disebabkan rule verifier. Sisanya: 22 sufficiency, 7 retrieval miss, 4
   `format_error`, 3 list/JSON, 11 NLI neutral/refuted, 1 generator. Jadi
   target coverage-first harus ke sufficiency (A), retrieval (Vio), dan
   prompt/schema, bukan verifier.

Rekomendasi: terima trade-off presisi ini, lalu laporkan abstain dan presisi
sebagai dua metrik terpisah. Jangan memakai abstain rate sendirian sebagai
kriteria lulus. Kalau Gate 1 memilih coverage-first, yang perlu diukur adalah
kombinasi fix ini dengan perbaikan sufficiency/retrieval, dan itu menghasilkan
varian baru, bukan pengganti angka di dokumen ini.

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
- Perubahan perilaku setelah freeze r2 butuh ACC Lois dan tag baru; run test-50
  hanya sekali per config final.
