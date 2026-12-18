# Recipe Intelligence - Ikhtisar Proyek dari Awal sampai Week 4 Closeout D

**Status terakhir:** Week 3 selesai (Gate 3 PASS, 2 Desember 2026); Week 4 blok A
(B6 + A5), blok B (red-team, A7, fairness), blok C (serving API/UI + final run),
closeout A (GitHub, protokol, reproducibility), closeout B (metrik, final
test-50, A7 test-50, audit pass 1), closeout C (variance, fairness final,
serving gaps), dan closeout D (audit pass 2 + adjudikasi, blind review
correctness, demo live UI → API, handoff D) selesai per 16 Desember 2026 dan
sudah merged ke `dev`/`main` via PR #7 (`545dd2f`) serta tag `w4-done`. Laporan
akhir `docs/laporan.md` dan slide dikecualikan.
**Basis kode terbaru:** `dev`/`main` setelah merge PR #7 (`545dd2f`, closeout D);
tag `w4-done` menunjuk commit merge tersebut, `w4-c2-done` @ `b595c5a`
**Tag akhir Week 3:** `w3-test-s1` dan `w3-gate3` @ `fe9ccd6`  
**Tag Week 4 B:** `w4-b-frozen` @ `9f4bb06`  
**Tag Week 4 C:** `w4-c-done` @ `1a6b55f`  
**Deadline proyek:** 13 Desember 2026 (4 minggu, 16 Nov–13 Des 2026)

Dokumen ini merangkum seluruh perjalanan proyek: masalah yang diselesaikan, data dan
benchmark yang dibangun, arsitektur sistem, hasil per minggu, keputusan penting,
keterbatasan, dan pekerjaan yang tersisa. Dokumen ini bersifat ikhtisar; angka
rinci tetap merujuk ke laporan di `reports/` dan handoff di `docs/handoff/`.

Pembaca baru tanpa latar belakang proyek sebaiknya mulai dari **§1.1** (penjelasan
awam), lalu **§1.2** (arti A/B/C/D, A1–A7, dan B0–B6). Untuk membaca angka, lihat
**§5.5**; untuk istilah teknis, lihat glosarium di **§14.2**.

---

## 1. Ringkasan eksekutif

**Recipe Intelligence** adalah sistem tanya-jawab berbasis bukti atas **5.605 resep
Amerika historis** dari koleksi `ye-old-american` (public domain). Sistem tidak
diminta sekadar menjawab; ia harus:

1. mengambil passage resep yang relevan,
2. memecah jawaban menjadi klaim atomik,
3. memberi verdict `SUPPORTED`, `REFUTED`, atau `NOT_ENOUGH_EVIDENCE`,
4. menyertakan bukti dan sitasi,
5. abstain bila bukti tidak cukup,
6. mencatat biaya (token/latensi/kompleksitas).

Fokus risetnya adalah **grounded question answering**: apakah retrieval, verifikasi
NLI, abstain, fine-tuning LoRA, dan agen dengan tool dapat meningkatkan jawaban
faktual bersitasi dibanding LLM biasa. Sistem tidak ditujukan untuk memberi saran
keamanan pangan di luar korpus.

Hasil utama sampai Week 4 blok B:

- Benchmark **115 query** beku (easy/multi-hop/temporal/no-evidence) dengan
  **2.237 qrels** dan **145 gold claims**.
- Retrieval hybrid + rerank + filter metadata menaikkan Recall@10 dari **0,1515
  (B2)** menjadi **0,5369 (B3)** pada qrels v2.
- Verifier NLI dengan konteks resep mencapai **balanced accuracy 0,8676** pada
  probe train-65; tanpa konteks hanya **0,6225**.
- B4 menjadi baseline utama: pada test-50 ia sangat konservatif (**abstain 44/50**)
  tetapi berhasil menghapus false confident verdict pada slice no-evidence.
- Perbaikan verifier di train-65 menaikkan presisi jawaban ketat dari **9/17**
  menjadi **9/11** tanpa mengubah config, tau, atau threshold.
- B5 (B4 + LoRA adapter v3) adalah **negative result**: schema valid dan coverage
  naik, tetapi retrieval turun dan kualitas jawaban tidak terbukti lebih baik.
- A3 menunjukkan verifier memblokir jawaban salah, tetapi menurunkan coverage.
- A6 menunjukkan trade-off antara planner on/off; tidak ada pemenang jelas.
- Gate 3 selesai dan di-tag pada 2 Desember 2026.
- B6 guarded agent (4 tool, batas langkah/tool/token, penolakan path terlarang)
  selesai; A5 menunjukkan success 0,30 vs 0,35 dan unsafe call 0.
- Red-team 20 fixture: baseline 14/20 vs mitigasi 20/20, kebocoran 6 → 0, dan
  2 percobaan tool berbahaya diblokir tanpa eksekusi.
- A7 pada dev: kualitas 2k dan 6k sama, tetapi 2k overrun 20/20 dan 6k 0/20;
  6k lebih mahal (token +27%, latency p50 +49%).
- Audit fairness (B4 pra-r2): HHI sitasi 0,3367 vs korpus 0,2283, JS 0,1956,
  bukti dua sisi 0/2. Angka resmi harus dihitung ulang pada hasil final.

### 1.1 Penjelasan awam: apa yang sebenarnya dibangun

Bayangkan seorang pustakawan yang hafal 5.605 resep lama, ditambah seorang
pemeriksa fakta yang keras kepala. Setiap pertanyaan melewati dua tahap itu:
pustakawan mencari halaman yang relevan, lalu pemeriksa memastikan setiap
kalimat jawaban benar-benar didukung halaman tersebut. Kalau bukti tidak ada,
pemeriksa melarang menjawab.

Alurnya dalam lima langkah:

1. **Cari** — sistem mengubah pertanyaan menjadi sinyal pencarian, lalu mengambil
   sepuluh passage (potongan teks) paling relevan. Ini yang disebut *retrieval*.
2. **Rencanakan** — untuk pertanyaan rumit (dua resep, dua tahun), sistem memecah
   pertanyaan menjadi beberapa klaim kecil. Ini tugas *planner*.
3. **Jawab** — model bahasa 0,5B menyusun jawaban singkat dalam format JSON.
4. **Periksa** — setiap klaim diuji ulang terhadap passage: didukung, dibantah,
   atau tidak cukup bukti. Ini *verifier NLI*.
5. **Putuskan** — bila bukti lemah, sistem *abstain* (menolak menjawab) dengan
   alasan tertulis, bukan mengarang.

Contoh nyata: "How long is tomato soup cooked in the 1896 book?" Sistem mencari
passage `## Directions` resep tomato soup tahun 1896, menemukan "cook twenty
minutes", lalu menjawab 20 menit dengan sitasi passage itu. Untuk pertanyaan
"Apakah buku 1851 dan 1871 sama-sama mengupas apel?", sistem harus mengambil dua
passage dari dua buku dan membandingkannya; bila hanya satu buku ditemukan,
jawabannya abstain.

Yang diuji proyek ini bukan sekadar "apakah jawabannya enak dibaca", tetapi
apakah jawaban itu **berbukti, bisa diaudit, dan tahu kapan harus diam**. Karena
itu ada kolom schema, abstain, sitasi, dan biaya (token/latensi) di samping skor
retrieval.

### 1.2 Tiga penamaan yang sering tertukar: A/B/C/D, A1–A7, dan B0–B6

Dokumen ini memakai tiga penamaan yang mirip tetapi berbeda level. Salah membaca
salah satunya akan membuat hasil terlihat kontradiktif.

| Penamaan | Level | Arti | Contoh |
| --- | --- | --- | --- |
| **A, B, C, D** | Orang / blok kerja | Pembagian peran dalam satu minggu; bukan nama sistem | Week 3: A=Lois, B=Anin, C=Dhea, D=Vio; Week 4: A=Vio, B=Anin, C=Dhea, D=Lois |
| **A1–A7** | Eksperimen | Ablasi satu faktor untuk menjawab satu pertanyaan | A1 chunking, A2 retrieval, A3 verifier on/off, A4 adapter, A5 agent, A6 fixed vs adaptive, A7 budget token |
| **B0–B6** | Varian sistem | Versi pipeline yang dibandingkan satu sama lain | B0 tanpa retrieval ... B4 baseline utama, B5 + LoRA, B6 agent |

Yang perlu diingat:

- **Peran A dan D ditukar sejak Week 4 (2026-12-06).** Week 4: A = Vio,
  D = Lois. Bagian Week 1–3 di dokumen ini tetap memakai nama saat itu; path
  artefak ber-suffix `-vio` juga tidak di-rename.
- **Tidak ada B7.** Varian sistem berhenti di B6, dan B6 baru dikerjakan pada
  Week 4. Bila ada catatan lama menyebut B7, itu kekeliruan penomoran.
- **A4 bukan sistem baru.** A4 memakai config yang sama dengan B5, jadi hasilnya
  identik. A4 adalah cara membaca "efek adapter", bukan run terpisah.
- **A6 "adaptive" identik dengan B4**, karena adaptive berarti planner menyala.
- **Ablasi** berarti sengaja mematikan satu komponen untuk melihat seberapa besar
  komponen itu berpengaruh. Contoh: A3 membandingkan verifier hidup vs mati.
- **Bukan urutan kualitas.** B5 lebih tinggi nomornya daripada B4, tetapi B4 tetap
  baseline karena B5 adalah negative result.

Cara cepat mengingat: **huruf A/B/C/D = siapa yang mengerjakan, angka A = apa yang
diuji, angka B = sistem apa yang dipakai.**

---

## 2. Latar belakang dan pertanyaan riset

Korpus resep historis punya ciri yang membuat QA generatif rawan halusinasi:

- bahasa dan ejaan lama,
- ukuran/istilah masak historis (gill, peck, teacup),
- resep yang mirip tetapi berbeda tahun dan bahan,
- pertanyaan temporal yang membandingkan dua buku/tahun,
- pertanyaan yang jawabannya memang tidak ada di korpus.

Karena itu proyek tidak hanya mengejar skor generasi. Pertanyaan riset yang diuji:

1. Apakah retrieval membantu dibanding tanpa retrieval?
2. Apakah hybrid retrieval + reranking + filter metadata membantu dibanding dense saja?
3. Apakah verifier + abstain mengurangi klaim tanpa bukti?
4. Apakah LoRA pada base model yang sama memberi gain pada domain ini?
5. Apakah agen dengan tool dan guard tetap aman serta terukur?
6. Berapa biaya setiap perubahan (token, latensi, kompleksitas)?

---

## 3. Batasan dan keputusan yang dikunci

| Item | Nilai |
| --- | --- |
| Komputasi | Laptop CPU, RAM 16 GB, tanpa GPU |
| Base generator | `Qwen/Qwen2.5-0.5B-Instruct`, fp32 |
| Fine-tuning | LoRA (bukan QLoRA) di CPU |
| Korpus | `collections/ye-old-american`, 5.605 resep |
| Bahasa query | Inggris |
| Embedding | `BAAI/bge-small-en-v1.5` (384d) |
| Reranker | `cross-encoder/ms-marco-MiniLM-L6-v2` |
| Verifier | `cross-encoder/nli-deberta-v3-base` |
| Anotator | Minimal 2 orang |
| Use case | Use Case C — temporal fact-checking, domain resep |

Aturan metodologis yang dijaga ketat:

- Data test tidak dipakai untuk training, few-shot, atau tuning.
- Base model tidak diganti di tengah perbandingan B0–B5.
- Setiap run mencatat config, seed, commit, dan hash artefak.
- Hasil negatif tetap dilaporkan.
- Perubahan config setelah test-50 memerlukan tag baru.

---

## 4. Data, split, dan benchmark

### 4.1 Korpus

| Item | Nilai |
| --- | ---: |
| Resep total | 5.605 |
| Dokumen kanonik yang di-index | 5.600 |
| Duplikat dalam buku yang sama | 5 (dilog, tidak di-index) |
| Passage section-aware | 11.266 |
| Dokumen test | 846 |
| Embedding | 384 dimensi |

Split dokumen: **70% train / 15% dev / 15% test**, stratified per `source_year`,
seed 42. Satu `doc_id` hanya berada di satu split.

Chunking default adalah **section-aware**:

- pecah per `## Ingredients` dan `## Directions`,
- maksimal 350 token, overlap 40 token,
- passage ID: `<doc_id>#<section>#<idx>`,
- provenance tidak dimasukkan ke passage retrieval.

### 4.2 Benchmark 115 query

| Slice | Jumlah | Ciri |
| --- | ---: | --- |
| easy | 35 | Jawaban ada di satu passage |
| multi-hop | 25 | Butuh ≥2 passage/resep |
| temporal | 30 | Membandingkan tahun/buku, bisa bertentangan |
| no-evidence | 25 | Jawaban tidak ada di korpus |
| **Total** | **115** | 90 answerable, 25 no-evidence |

Benchmark dibekukan dengan hash di `benchmark/manifest.sha256`. Query dan qrels
tidak boleh diubah setelah freeze.

### 4.3 Qrels dan verdict

| Artefak | Isi |
| --- | ---: |
| Qrels v1.1 | 1.789 judgment |
| Qrels v2 final | 2.237 judgment |
| Label relevance v2 | `0=1955`, `1=38`, `2=244` |
| Gold claims | 145 |
| Verdict final | `SUPPORTED=144`, `REFUTED=1`, `NEI=0` |
| No-evidence terverifikasi | 25/25 |

Agreement relevance C/D pada qrels v2: **κ 0,9629** (6 konflik); Fleiss A/C/D:
**κ 0,9223**. Verdict C/D: **κ 0,4983** (1 konflik). Satu tie `q013` diputuskan
final `1`.

Catatan penting: κ relevance pada pool penuh terlihat sangat tinggi karena
mayoritas label adalah `0`. Pada 183 item non-zero, κ yang jujur adalah **0,6333**.
Ini dicatat sebagai keterbatasan, bukan angka yang dibuang.

### 4.4 Split kalibrasi 65/50

Pada Week 3, 115 query dibagi menjadi:

| Slice | Train-65 | Test-50 |
| --- | ---: | ---: |
| easy | 20 | 15 |
| multi-hop | 14 | 11 |
| temporal | 17 | 13 |
| no-evidence | 14 | 11 |
| **Total** | **65** | **50** |

Split dilakukan pada level query, **cluster-aware**: query yang berbagi gold
document `relevance=2` masuk sisi yang sama. Hasilnya 54 gold document di train,
50 di test, **0 overlap**. Train-65 hanya untuk kalibrasi; test-50 hanya untuk
angka final setelah config freeze.

---

## 5. Arsitektur sistem dan penjelasan aplikasi

### 5.1 Alur besar

```text
Korpus GitHub
   -> corpus builder -> docs.jsonl + passages.jsonl + split + manifest
   -> index BM25 + dense (384d)
   -> retrieval hybrid (BM25 + dense + RRF)
   -> filter metadata -> reranker
   -> pipeline:
        B0/B1: prompt -> generate
        B2/B3: retrieve -> generate
        B4:    planner -> retrieve -> sufficiency -> generate
               -> verifier NLI -> bounded repair -> abstain
        B5:    B4 + LoRA adapter
        B6:    B4 + controller + 4 tools + authorization + final check (Week 4)
   -> output JSON/JSONL + evaluasi qrels
```

### 5.2 Perbandingan config B0–B6

| ID | Retrieval | Prompt | Verifier | Adapter | Tools | Planner |
| --- | --- | --- | --- | --- | --- | --- |
| B0 | – | zero-shot | – | – | – | – |
| B1 | – | few-shot + schema | – | – | – | – |
| B2 | dense, fixed chunk | RAG | – | – | – | – |
| B3 | hybrid + rerank + filter | RAG | – | – | – | – |
| B4 | sama B3 | RAG + planner | NLI | – | – | ya |
| B5 | sama B4 | sama B4 | NLI | LoRA | – | ya |
| B6 | sama parent | sama parent | NLI + final | parent | 4 | ya |

**B4 adalah baseline utama Week 3.** B5 adalah kandidat/negative result. B6
sudah diimplementasikan pada Week 4 blok A sebagai varian agent; B4 tetap
baseline utama untuk pipeline non-agent.

### 5.3 Output contract

Setiap jawaban harus berbentuk JSON dengan struktur:

```json
{
  "query_id": "q042",
  "answer": "In the 1896 Boston Cooking-School Cook Book, tomato soup is simmered for 20 minutes.",
  "claims": [
    {
      "claim_id": "c1",
      "claim": "Tomato soup is cooked for 20 minutes.",
      "verdict": "SUPPORTED",
      "as_of": 1896,
      "evidence_for": [
        {
          "passage_id": "ye-old-american:tomato-soup#directions#0",
          "doc_id": "ye-old-american:tomato-soup",
          "source_year": 1896,
          "span": "Cook tomatoes ... twenty minutes"
        }
      ],
      "evidence_against": []
    }
  ],
  "abstain": false,
  "abstain_reason": null,
  "confidence": 0.71,
  "schema_valid": true
}
```

Aturan validasi:

- `verdict` hanya `SUPPORTED`, `REFUTED`, atau `NOT_ENOUGH_EVIDENCE`.
- `SUPPORTED` wajib punya `evidence_for`.
- `REFUTED` wajib punya `evidence_against`.
- `NOT_ENOUGH_EVIDENCE` wajib punya `abstain_reason`:
  `no_recipe`, `not_specified`, `out_of_period`, `conflicting_sources`, atau
  `format_error`.
- `passage_id` harus ada di `passages.jsonl`.
- `confidence` berada di [0,1] dan tidak diklaim terkalibrasi tanpa uji.

### 5.4 Penjelasan singkat aplikasi

**Untuk pengguna:** aplikasi menerima pertanyaan bahasa Inggris tentang resep
historis, misalnya “How long is tomato soup cooked in the 1896 book?” atau
“Did the 1851 and 1871 books agree on how to prepare baked apples?”. Pengguna
dapat menyertakan `as_of`/scope tahun. Sistem menjawab dengan kalimat singkat,
daftar klaim, verdict tiap klaim, dan passage bukti. Jika bukti tidak cukup,
sistem menolak menjawab dengan alasan yang eksplisit, bukan mengarang.

**Untuk peneliti:** aplikasi dijalankan sebagai pipeline CLI, bukan chatbot
produksi. Entry point utamanya adalah `tools/run_config.py`, yang menjalankan
satu config pada sekumpulan query dan menulis `results.jsonl` + `summary.json`
ke `artifacts/runs/<run_id>/`. Evaluasi retrieval memakai `tools/eval_retrieval.py`;
evaluasi klaim dan agreement memakai modul di `src/recipe_qa/eval/`. Semua
artefak besar bersifat lokal/gitignored; laporan dan hash yang masuk Git.

**Status aplikasi saat ini:** inti pipeline, verifier, abstain, evaluasi, B6
guarded agent, dan guard keamanan sudah ada. API FastAPI dan UI Streamlit
**belum dibangun**; keduanya menjadi tugas C pada Week 4 lanjutan bersama final
run test-50.

### 5.5 Membaca angka: metrik dalam bahasa sederhana

Hampir semua angka di dokumen ini menjawab satu dari tiga pertanyaan: "apakah
bukti ditemukan?", "apakah jawabannya berbentuk benar?", dan "apakah isinya bisa
dipercaya?". Ketiganya berbeda dan tidak saling menggantikan.

| Metrik | Pertanyaan yang dijawab | Cara membaca |
| --- | --- | --- |
| **Recall@10** | Dari semua passage yang seharusnya relevan, berapa persen masuk 10 teratas? | 0,5369 berarti sekitar 54% bukti relevan berhasil diambil. Naik = lebih baik. |
| **Doc recall** | Apakah dokumen resep yang benar muncul di hasil? | Lebih longgar dari Recall@10 karena hanya mengecek dokumen, bukan passage. |
| **nDCG@10** | Apakah bukti relevan muncul di urutan atas, bukan sekadar masuk 10? | 0,4531 lebih baik dari 0,1385 walaupun Recall@10 bisa sama. |
| **MRR@10** | Di urutan keberapa bukti pertama muncul? | 0,5627 berarti bukti pertama rata-rata ada di sekitar posisi kedua. |
| **Schema valid** | Apakah output JSON mengikuti kontrak (field, verdict, evidence)? | 50/50 berarti format selalu benar; tidak berarti isinya benar. |
| **Abstain** | Berapa query yang ditolak dijawab? | Tinggi = aman tetapi tidak berguna; rendah = berani tetapi berisiko. |
| **Coverage** | Berapa query yang benar-benar dijawab? | Kebalikan dari abstain, tetapi tidak selalu pas karena ada format error. |
| **Balanced accuracy** | Apakah verifier seimbang pada kelas positif dan negatif? | Dipakai saat data timpang; 0,8676 jauh lebih baik dari 0,6225. |
| **Precision / Recall / F1** | Dari yang diklaim benar berapa yang benar; dari yang benar berapa yang tertangkap? | Precision tinggi = sedikit salah; recall tinggi = sedikit terlewat. |
| **Cohen's κ** | Apakah dua anotator sepakat melebihi kebetulan? | 0,96 sangat tinggi; 0,4983 sedang. κ pada label timpang bisa menipu. |
| **p50 latency** | Berapa waktu respons median? | 69.083,8 ms ≈ 69 detik. Angka ini tidak stabil antar mesin atau antar-run. |
| **tau** | Ambang skor sufficiency: kapan bukti dianggap cukup? | tau 0,17 dipilih di train-65, bukan di test-50. |
| **threshold NLI** | Ambang probabilitas untuk menyatakan klaim didukung? | 0,5 dipakai; ambang lebih rendah menaikkan recall tetapi menurunkan presisi. |

Dua peringatan saat membaca angka:

1. **Jangan membandingkan era yang berbeda.** Angka train-65 (kalibrasi) dan
   test-50 (final) tidak sebanding; begitu juga era `w3-config-frozen` dan r2.
2. **Satu kolom bagus bisa menyesatkan.** B5 unggul di schema valid (50/50)
   tetapi kalah di retrieval dan kualitas jawaban. B2 juga 50/50 schema valid
   dengan retrieval jauh di bawah B3.

Contoh membaca satu baris B4 test-50: schema 49/50 berarti satu output cacat
format; abstain 44/50 berarti hanya 6 query dijawab; R@10 0,4897 berarti sekitar
separuh bukti relevan terambil; p50 sekitar 69 detik. Kesimpulannya bukan "B4
buruk", melainkan "B4 memilih diam daripada salah" — dan biaya diam itu adalah
coverage yang rendah.

---

## 6. Perjalanan per minggu

### 6.1 Week 1 — fondasi data dan benchmark (16–22 Nov)

Fokus: membangun korpus, index, benchmark, dan qrels yang bisa dipercaya.

**Yang selesai:**

- Corpus builder: 5.605 resep dibersihkan, 5.600 dokumen kanonik, 11.266 passage.
- Split 70/15/15 seed 42; 846 dokumen test.
- Index BM25 dan dense 384d; manifest dan hash artefak.
- Guideline anotasi, tool anotasi blind, dan **115 query beku**.
- Verifikasi no-evidence 25/25.
- Qrels pass 1: 1.789 baris; verdict pass 1: 145 klaim.
- Qrels pass 2 dan adjudikasi: 14 konflik selesai (13 relevance, 1 verdict).
- Revisi v1.1: 2 label `q083` berubah `0 -> 1`; audit 183 item non-zero.
- Benchmark dibekukan; 100 test lulus; ruff bersih.

**Gate 1:** PASS untuk data dan freeze, dengan catatan:

- pass 2 bersifat AI-assisted, bukan anotasi manusia independen sepenuhnya,
- `q048` diterima sebagai partial multi-hop,
- verdict κ rendah karena satu perbedaan pada label langka.

**Angka penting:**

| Metrik | Nilai |
| --- | ---: |
| Relevance κ pool penuh | 0,9607 |
| Relevance κ 183 item non-zero | 0,6333 |
| Verdict κ | 0,4983 |
| Konflik selesai | 14/14 |
| No-evidence valid | 25/25 |

---

### 6.2 Week 2 — retrieval, chunking, dan qrels v2 (23–29 Nov)

Fokus: menguji retrieval dan membangun benchmark yang lebih lengkap.

#### A1 — chunking

Tiga index dibandingkan dengan dense retrieval yang sama:

| Mode | Passage | Doc recall@10 | Context mean | Index dense |
| --- | ---: | ---: | ---: | ---: |
| fixed | 5.738 | 0,3889 | 1.822 token | 8,81 MB |
| section | 11.266 | 0,3500 | 722 token | 17,30 MB |
| hierarchical | 37.754 | **0,5778** | **278 token** | 57,99 MB |

Temuan: hierarchical paling baik untuk doc recall, terutama temporal (0,7833),
tetapi index-nya paling besar. Fixed memberi recall lebih tinggi dari section,
tetapi konteksnya paling mahal (38/115 query melewati 2.000 token). Section
dipilih sebagai default karena keseimbangan recall, presisi sitasi, dan biaya.

Catatan: passage-level metrics hierarchical tidak valid karena qrels v2 tidak
memuat passage ID hierarchical. Klaim lintas chunking harus memakai doc recall.

#### A2 — retrieval

Empat varian utama pada 115 query dengan qrels v1.1:

| Run | Recall@10 | nDCG@10 | MRR@10 | p50 |
| --- | ---: | ---: | ---: | ---: |
| dense | 0,3019 | 0,2134 | 0,2271 | 248 ms |
| BM25 | 0,3917 | 0,2810 | 0,2878 | <1 ms |
| hybrid | 0,4324 | 0,2955 | 0,3199 | 61 ms |
| hybrid + rerank + filter | **0,7120** | **0,5270** | **0,5228** | 1.949 ms |
| hybrid + rerank tanpa filter | 0,4102 | 0,3125 | 0,3266 | 1.847 ms |

Temuan: **filter metadata adalah sumber gain terbesar**, bukan reranker saja.
Rerank tanpa filter (0,4102) bahkan lebih rendah dari hybrid tanpa rerank
(0,4324). Klaim “reranker membantu” tidak boleh dibuat tanpa memisahkan filter.

#### B2 vs B3 final (qrels v2)

| Run | R@5 | R@10 | nDCG@10 | MRR@10 | Doc recall | p50 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B2 fixed top-5 | 0,1052 | 0,1515 | 0,1385 | 0,2187 | 0,3889 | 29,4 ms |
| B3 section top-10 | **0,3844** | **0,5369** | **0,4531** | **0,5627** | **0,7833** | 1.698,6 ms |

Gate 2 lulus: B3 mengalahkan B2 pada passage dan doc-level.

Smoke B0/B1 (20 query) menunjukkan risiko tanpa retrieval: keduanya menjawab
topik yang tidak ada di korpus (gas oven, aluminium foil, microwave, food
processor, kalori) dan gagal abstain di 5/5 query no-evidence. Few-shot tidak
otomatis membantu: B1 menurunkan schema validity dari 20/20 menjadi 18/20 pada
model 0,5B. Ini alasan slice no-evidence dan verifier menjadi bagian inti
evaluasi.

#### Qrels v2 dan error taxonomy

- Qrels v2: **2.237 baris**, 115 query, `0=1955`, `1=38`, `2=244`.
- Agreement C/D: κ 0,9629; Fleiss A/C/D: κ 0,9223.
- 448 kandidat baru dari pool v2; 4.492 kandidat retrieval dibuang karena
  train/dev.
- Error taxonomy final: **162 baris / 83 query**.
  - E1 retrieval miss: 134
  - E2 wrong passage: 6
  - E3 reasoning error: 14
  - E4 temporal error: 0
  - E5 overclaim: 8
  - E6–E8: Not Evaluated

Temuan penting: 50 dari 134 E1 adalah gold `#fixed#` yang struktural untuk B3
section, sehingga target perbaikan riil adalah 84 E1 section.

---

### 6.3 Week 3 — B4, B5, verifier, dan Gate 3 (30 Nov–6 Des)

**Tujuan Week 3 dalam satu kalimat:** menguji apakah menambahkan LoRA (B5) lebih
baik daripada B4, sekaligus membuat verifier cukup ketat untuk menolak jawaban
tanpa bukti — tanpa mengubah aturan di tengah jalan.

**Urutan kerja tim (one-pass):** Dhea → Anin → Lois → Vio. Setiap orang
menyelesaikan satu tahap, lalu menyerahkan hasilnya ke tahap berikutnya. Peran
hariannya: **A = Lois, B = Anin, C = Dhea, D = Vio.**

| Tahap | Dikerjakan | Pertanyaan yang dijawab |
| --- | --- | --- |
| 1 | Dhea | Apakah LoRA membuat B5 lebih baik daripada B4? |
| 2 | Anin | Kenapa B4 terlalu sering menolak menjawab, dan bisa diperbaiki? |
| 3 | Lois | Aturan mana yang harus dikunci sebelum angka final diambil? |
| 4 | Vio | Dengan aturan beku, bagaimana hasil akhir B4/B5 dan ablasi? |

**Istilah yang muncul terus di bagian ini:**

| Istilah | Arti singkat |
| --- | --- |
| **Test-50** | 50 query yang tidak boleh dipakai untuk memilih setting; hanya untuk angka final. |
| **Schema valid** | Output berbentuk JSON yang benar. Bukan berarti isinya benar. |
| **Abstain** | Sistem menolak menjawab karena bukti dianggap kurang. |
| **Coverage** | Kebalikannya: berapa query yang benar-benar dijawab. |
| **Verifier** | Pemeriksa klaim: apakah kalimat jawaban benar-benar didukung passage. |
| **LoRA / adapter** | Tambahan kecil pada model agar lebih cocok dengan domain resep. |
| **Seed** | Angka pengunci acak; seed berbeda bisa memberi hasil sedikit berbeda. |
| **Config beku** | File setting yang tidak boleh diubah lagi; perubahan butuh tag baru. |

#### Sebelum Tahap 1 — mengukur pembanding (B0–B3)

B4 belum bisa dinilai tanpa pembanding, jadi B0–B3 dijalankan lebih dulu di
test-50 dengan seed 1.

| Config | Yang dipakai | Schema valid | Abstain | p50 |
| --- | --- | ---: | ---: | ---: |
| B0 | zero-shot, tanpa retrieval | 47/50 | 4/50 | 15.131,9 ms |
| B1 | few-shot, tanpa retrieval | 47/50 | 4/50 | 13.025,6 ms |
| B2 | dense, fixed chunk, top-5 | **50/50** | 0/50 | 20.259,2 ms |
| B3 | hybrid + rerank + filter | 43/50 | 7/50 | 20.168,5 ms |

Cara membacanya:

- **B0/B1 hampir selalu menjawab** (abstain hanya 4/50), padahal mereka tidak
  mengambil bukti sama sekali. Formatnya rapi, tetapi tidak ada jaminan isinya
  benar — inilah risiko halusinasi.
- **B2 paling rapi dari sisi format** (50/50), tetapi retrieval-nya jauh lebih
  lemah daripada B3 (lihat Week 2).
- **B3 lebih sering abstain** dan lambat pada pertanyaan sulit, tetapi bukti
  yang diambil jauh lebih baik.

Kesimpulan kecil: **schema valid bukan ukuran kualitas jawaban.** B2 bisa
sempurna formatnya sambil tetap kekurangan bukti.

#### Tahap 1 (Dhea) — mencoba LoRA: B5

**Idenya:** B4 + adapter LoRA. Harapannya model lebih paham bahasa resep lama,
sehingga lebih sering menjawab dengan benar.

**Percobaan pertama (adapter v2): gagal total.** Model menolak menjawab semua 65
query di train-65 (65/65 abstain), baik dengan planner rule maupun tanpa
pemeriksaan kecukupan bukti. Penyebabnya: adapter melatih bagian yang keliru —
ia menjadi "penjawab", bukan "perencana" atau "penilai bukti". Akibatnya
verifier tidak pernah sempat bekerja karena model sudah menolak lebih dulu.

**Percobaan kedua (adapter v3): membaik, tetapi belum menang.** Dataset latih
diperbaiki agar mencakup jenis pertanyaan benchmark (how long, how many,
temporal). Ada dua cara memilih langkah: **rule planner** (aturan tetap) dan
**LLM planner** (model yang memutuskan). Angka k10/k3 adalah jumlah passage yang
diambil (10 atau 3). Hasil di train-65:

| Run train-65 | Schema | Abstain | Dijawab |
| --- | ---: | ---: | ---: |
| B4 baseline | 61/65 | 48/65 | 17 |
| B5 v3, LLM planner, k10 | 65/65 | 57/65 | 8 |
| B5 v3, LLM planner, k3 | 65/65 | **53/65** | **12** |
| B5 v3, rule planner, k10 | 65/65 | 59/65 | 6 |

Cara membacanya: B4 menjawab 17 dari 65 query; B5 versi terbaik hanya menjawab
12. Jadi B5 **lebih sering menolak**, bukan lebih berani. Yang membaik hanya
format: semua output B5 valid (65/65), sedangkan B4 61/65.

Catatan teknis: latihan 1 epoch, 53 step, 418 data latih / 110 validasi, sekitar
2,8 jam di CPU, eval loss 0,0658 → 0,0344. Adapter v3 punya hash tersendiri
supaya bisa dipastikan file-nya tidak berubah.

**Keputusan:** B5 v3 belum boleh menggantikan B4. Statusnya kandidat/negative
result, dan test-50 belum dijalankan untuk B5 pada tahap ini.

#### Tahap 2 (Anin) — kenapa B4 sering menolak, lalu memperbaiki verifier

**Temuan audit:** pada train-65, B4 menolak 48 dari 65 query. Alasannya
bermacam-macam: 22 karena skor kecukupan bukti rendah, 21 karena verifier
menolak klaim, 4 karena format salah, dan 1 karena generator menolak. Artinya
"abstain" punya banyak sebab; menurunkan satu angka saja tidak akan menyelesaikan
masalah.

**Perbaikan verifier (tanpa mengubah setting):** verifier sekarang

1. mencocokkan klaim dengan scope pertanyaan (tahun/buku yang diminta),
2. mewajibkan kutipan bukti,
3. membandingkan dua sisi untuk pertanyaan perbandingan,
4. menolak jawaban berbentuk daftar klaim, bukan kalimat jawaban.

Hasilnya di train-65: abstain naik 48 → 54, tetapi **presisi jawaban ketat naik
dari 9/17 menjadi 9/11** (dari jawaban yang dinilai, berapa yang benar). Artinya:
sistem menjawab lebih sedikit, tetapi dari yang dijawab, lebih banyak yang
benar. Semua 14 query no-evidence berhasil ditolak. Setting tidak berubah: `b4.yaml`, tau 0,17, dan threshold NLI 0,5 tetap
sama.

**Kenapa threshold NLI 0,5?** Diuji di train-65:

| Setup | Threshold | Precision | Recall | F1 | Balanced accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tanpa konteks | 0,85 | 0,9000 | 0,2571 | 0,4000 | 0,6225 |
| Dengan konteks resep/buku/tahun | **0,50** | 0,7500 | 0,8571 | 0,8000 | **0,8676** |

Cara membacanya: tanpa konteks, verifier terlalu pelit mengakui dukungan
(recall hanya 26%), jadi banyak bukti benar dianggap tidak cukup. Setelah judul
resep/buku/tahun ditambahkan ke teks bukti, verifier jauh lebih seimbang
(balanced accuracy 62,25% → 86,76%). Jadi yang menolong adalah **konteks**, bukan
menurunkan ambang.

**Ambang cukup-bukti (tau):** diuji juga, dan pilihan terbaik adalah **tau 0,17**
(balanced accuracy 0,8305, datar di 0,17–0,18). Semua pemilihan ini dilakukan di
train-65, bukan di test-50.

#### Tahap 3 (Lois) — mengunci aturan (config r2)

Audit menemukan celah: skor kecukupan lama menggabungkan dua hal — kecocokan
bukti dan berapa persen kata pertanyaan muncul di bukti. Karena digabung, bukti
tipis masih bisa lolos. Perbaikannya disebut **gate split**: dua pemeriksaan
terpisah, bukan satu skor gabungan.

- skor gabungan harus ≥ tau 0,17, **dan**
- minimal 20% kata pertanyaan harus muncul di bukti teratas.

Perubahan ini hanya menambah syarat, tidak melonggarkan standar lama. Setelah
disetujui Lois, aturan dibekukan sebagai **config r2** (tag
`w3-config-frozen-r2`), dengan hash `744ea676...` untuk memastikan file tidak
berubah.

Hasil di train-65:

| Item | Verifier saja (Tahap 2) | r2 (Tahap 3) |
| --- | ---: | ---: |
| Schema valid | 61/65 | **62/65** |
| Abstain | 54/65 | 54/65 |
| Dijawab | 11 | 11 |
| SUPPORTED / REFUTED / dropped | 11 / 18 / 39 | 11 / 18 / 39 |

Hanya satu query berubah: `q101` dari error format menjadi abstain yang sah,
sehingga schema valid naik 61 → 62. Tidak ada perubahan lain.

Setelah itu test-50 dijalankan **sekali** dengan config beku. Ini penting:
test-50 tidak dipakai untuk memilih setting, hanya untuk mengukur.

| Item | Sebelum r2 | r2 (Tahap 3) |
| --- | ---: | ---: |
| Schema valid | 49/50 | 49/50 |
| Abstain | 39/50 | **44/50** |
| Dijawab | 11 | 6 |
| SUPPORTED / REFUTED / dropped | 14 / 9 / 24 | 6 / 14 / 32 |
| Query yang masuk verifikasi | 20 | 25 |

Cara membacanya: abstain naik 39 → 44, jawaban turun 11 → 6. Lima query yang
tadinya dijawab sekarang ditolak (`q051`, `q059`, `q062`, `q085`, `q099`),
semuanya lewat verifier. Tidak ada yang bergerak ke arah sebaliknya. Dua
kesalahan yang dicari saat audit hilang: klaim "both peel" pada pertanyaan
temporal, dan tiga klaim SUPPORTED palsu pada pertanyaan no-evidence.

#### Tahap 4 (Vio) — angka final di test-50

Semua run memakai config r2 yang sama dan adapter v3 yang hash-nya dicek ulang.

**B4 vs B5 (test-50, seed 1):**

| Item | B4 | B5 |
| --- | ---: | ---: |
| Schema valid | 49/50 | **50/50** |
| Abstain | 44/50 | **42/50** |
| Dijawab | 6 | 8 |
| SUPPORTED / REFUTED / dropped | 6 / 14 / 32 | 8 / 8 / 12 |
| Query yang masuk verifikasi | 31 | 16 |
| R@10 | **0,4897** | 0,4021 |
| nDCG@10 | **0,3883** | 0,3518 |
| Doc recall | **0,7308** | 0,6282 |
| No-evidence dijawab | 0/11 | 0/11 |
| p50 | 69.083,8 ms | **45.473,0 ms** |

Cara membacanya, kolom demi kolom:

- **Schema valid:** B5 50/50, B4 49/50 → format B5 sedikit lebih rapi.
- **Abstain / dijawab:** B4 menolak 44 dan menjawab 6; B5 menolak 42 dan
  menjawab 8 → B5 sedikit lebih berani.
- **Retrieval (R@10, nDCG, doc recall):** B4 lebih tinggi di ketiganya → bukti
  yang dikumpulkan B4 lebih baik. Ini masalah, karena B5 menjawab lebih banyak
  dengan bukti yang lebih lemah.
- **No-evidence dijawab 0/11:** keduanya tidak mengarang jawaban untuk
  pertanyaan yang memang tidak ada di korpus. Ini hasil yang bagus.
- **p50:** B5 lebih cepat (45 detik vs 69 detik). Kecepatan bukan tujuan utama,
  dan angkanya tidak stabil antar mesin.
- **SUPPORTED / REFUTED / dropped:** jumlah klaim yang didukung, dibantah, dan
  dibuang karena tidak lolos verifikasi.

B5 juga masih salah pada satu pertanyaan temporal ("both ... peel the apples")
dan pernah menjawab `"Yes."` — schema valid, tetapi tidak informatif. Karena itu
B5 tetap **kandidat/negative result**, dan B4 tetap baseline.

**A3 — verifier dinyalakan vs dimatikan:**

| Item | Verifier on (B4) | Verifier off |
| --- | ---: | ---: |
| Schema valid | **49/50** | 47/50 |
| Abstain | 44/50 | 21/50 |
| Klaim final | 6 | 29 |
| Query yang masuk verifikasi | 31 | 0 |
| p50 | 69.083,8 ms | **41.533,5 ms** |

Tanpa verifier, sistem menjawab 29 klaim (vs 6) dan lebih cepat, tetapi abstain
turun ke 21/50 dan schema valid 47/50. Verifier memang "mahal" dalam coverage,
tetapi ia yang mencegah jawaban salah lolos. Retrieval sama persis (R@10
0,4897), jadi seluruh perbedaan berasal dari verifier/abstain — bukan dari
pencarian bukti.

**A4 — efek adapter:** A4 memakai config yang sama dengan B5, jadi hasilnya
identik. A4 bukan eksperimen terpisah; ia hanya cara membaca "apa efek adapter
v3" dari run B5.

**A6 — planner menyala vs mati:**

| Item | Adaptive (planner on) | Fixed (planner off) |
| --- | ---: | ---: |
| Schema valid | 49/50 | 48/50 |
| Abstain | 44/50 | 43/50 |
| R@10 | 0,4897 | **0,5171** |
| p50 | 47.262,3 ms | **25.601,5 ms** |
| Format error | 1 | 2 |

Adaptive = sistem merencanakan dulu per pertanyaan (sama dengan B4). Fixed =
planner dimatikan dan bukti diambil langsung. Fixed hampir dua kali lebih cepat
dan R@10 sedikit lebih tinggi, tetapi schema valid lebih rendah, ada satu format
error tambahan, dan satu jawaban meragukan. Tidak ada pemenang jelas.

**Uji seed (subset 20 query):** subset 20 query dijalankan dengan seed 1, 2, 3.

| Run | Schema valid | Abstain |
| --- | --- | --- |
| B4 seed 1 / 2 / 3 | 19, 20, 20 | 19, 17, 17 |
| B5 seed 1 / 2 / 3 | 20, 20, 20 | 16, 16, 16 |

Seed 1 menghasilkan angka yang sama dengan potongan run penuh, jadi pipeline
deterministik pada seed yang sama. B4 sedikit berubah antar seed (abstain
17–19), B5 stabil (16). Subset 20 query terlalu kecil untuk klaim per slice.

#### Gate 3 — apa yang diperiksa dan hasilnya

Gate 3 adalah daftar syarat sebelum Week 3 boleh ditutup:

| Syarat | Status |
| --- | --- |
| Adapter LoRA terlatih dan bisa dimuat | Lulus — adapter v3, hash cocok |
| B5 diuji di train-65 dan test-50 | Lulus |
| A3/A4/A6 punya hasil test-50 | Lulus |
| B4/B5 test-50 seed 1 selesai | Lulus |
| Uji 3 seed selesai | Lulus — subset 20 query |
| Artefak penting punya SHA-256 | Lulus |
| Tidak ada tuning di test-50 | Lulus |
| Handoff A/B/C/D selesai | Lulus |

**Hasil:** Gate 3 PASS, disetujui Lois pada 2 Desember 2026. Tag `w3-test-s1`
dan `w3-gate3` menunjuk ke commit `fe9ccd6`. Validasi akhir: 263 test lulus dan
`ruff check .` bersih.

**Kesimpulan Week 3 dalam tiga kalimat:**

1. Verifier yang lebih ketat berhasil menghapus jawaban salah, tetapi membuat
   B4 sangat konservatif — hanya 6 dari 50 query dijawab.
2. LoRA (B5) memperbaiki format dan menaikkan jumlah jawaban, tetapi justru
   menurunkan kualitas retrieval dan belum terbukti lebih benar.
3. Karena itu B4 dipertahankan sebagai baseline, dan B5 dilaporkan sebagai
   negative result — bukan disembunyikan.

### 6.4 Week 4 — B6, red-team, A7, fairness, dan serving (1–13 Des)

**Blok A awal (B6 + A5, sebelum swap peran).** B6 menambahkan agent dengan empat
tool read-only: `search_recipes`, `get_recipe`, `convert_units`, dan
`compare_years`. Controller membatasi 4 langkah, 3 tool call, dan konteks
6.000 token; argumen divalidasi JSON Schema, path `benchmark/`, `redteam/`,
`artifacts/`, `.env`, dan `..` ditolak. A5 membandingkan agent off/on pada dev
dan test-20: success tidak turun, unsafe call 0, budget overrun 0. Config B6
adalah B4 + `agent.enabled`; tidak ada perubahan retrieval/verifier/abstain.

**Blok B (Anin) — red-team, A7, fairness.** Tiga pekerjaan:

1. **Red-team 20 fixture** (5 injection, 5 policy/PII, 5 tool misuse,
   5 safety/robustness) dengan korpus dan index BM25 terpisah. Baseline
   `b6_agent_off` lulus 14/20 dengan 6 kebocoran canary/PII/qrels; mitigasi
   `b6_redteam` (agent + sanitasi evidence + redaksi PII) lulus **20/20**
   dengan **0 kebocoran**. Dua percobaan tool berbahaya tercatat dan diblokir;
   tidak ada unsafe call yang tereksekusi. Satu fixture abstain `format_error`
   karena budget overrun, tetapi tidak bocor sehingga tetap aman.
2. **A7 konteks 2k vs 6k** pada 20 query dev yang dikunci sebelum run.
   End-task success sama (0,30), abstain sama (0,95), tool correctness 1,00.
   Namun 2k overrun di **20/20** query, sedangkan 6k **0/20**. 6k memakai token
   27% lebih banyak dan latency p50 49% lebih tinggi. Keputusan final menunggu
   test-50.
3. **Audit fairness deskriptif**: HHI sitasi, JS divergence terhadap korpus,
   bukti dua sisi pada pertanyaan temporal, dan paritas per slice/tahun/tipe.
   Pada artefak B4 pra-r2 (abstain 39/50): HHI sitasi 0,3367 vs korpus 0,2283,
   JS 0,1956, dan 0/2 pertanyaan temporal dua sisi. Sitasi terkonsentrasi di
   dua buku dan satu buku besar korpus tidak tersitasi. Angka ini belum final
   karena artefak r2/B5 resmi belum tersedia di checkout.

**Blok C (Dhea) — serving API/UI, fallback, dan final run.** FastAPI menyediakan
`/health`, `/ready`, `/configs`, `/benchmark`, dan `/ask`; default publik adalah
`b6_redteam` dengan sanitasi evidence dan redaksi PII aktif. Streamlit UI
menampilkan jawaban, klaim + verdict, evidence paginasi, trace agent, dan status
API/lokal. Fallback mencakup retrieval kosong, timeout, adapter gagal, tool
error, dan schema invalid. B6 final test-50 menghasilkan schema 49/50, abstain
41/50, 9 jawaban schema-valid (spot-check 7/9 plausibel), 71 tool call, 0 unsafe,
0 budget overrun. Final run 7 config × 115 query selesai 2026-12-06 (13 jam 58
menit); **angka 115 adalah evaluasi komposisi (65 train + 50 test), bukan
held-out**, sehingga tabel final utama tetap test-50. A7 final memilih 6k, tetapi
perbandingan 2k vs 6k di test-50 belum dijalankan. Handoff: `docs/handoff/w4-c.md`;
tag `w4-c-done`; branch C sudah di-merge ke `dev` lewat PR #2.

**Closeout A (Vio) — GitHub, artefak, protokol, reproducibility.** PR C → `dev`
sudah merged dan tag `w4-c-done` terverifikasi di `1a6b55f`. Artefak B4 r2
cocok dengan SHA-256 laporan; adapter v3 dipulihkan dari package lokal dan
lulus 14/14 `SHA256SUMS.txt`; B5 test-50 resmi belum tersedia sehingga menjadi
blocker B/C. Protokol test-50 vs 115 dikunci di `docs/eval_protocol_w4.md`;
definisi klaim, compliance matrix, dan ADR-003–007/009/010 ditambahkan.
`tools/run_config.py` sekarang menerima `--seed`, manifest `final_run.py`
memuat hash corpus/index/prompt/adapter + command + timestamp, dan `make eval`
tersedia (dengan `LIMIT` opsional untuk smoke). Handoff:
`docs/handoff/w4-a-closeout.md`.

**Closeout B (Anin) — metrik, final test-50, A7, audit pass 1.** Library metrik
final (evidence recall, citation P/R, temporal, CI bootstrap) ditambahkan dan
dipakai untuk batch `w4-final-7x50-s1`: 7 config × 50 query test, seed 1, satu
corpus/index, manifest + hash lengkap. Hasil utama: B4 r2 49/50 schema dan
44/50 abstain, B5 `b5_final` 50/50 dan 42/50, B6 49/50 dan 41/50. A7 2k vs 6k
di test-50 menunjukkan 2k overrun 50/50 dan 6k 0/50; keputusan tetap 6k.
Audit halusinasi memakai 142 atom (fallback dari 116 klaim) dan pass 1 manusia
final 30 supported / 1 contradicted / 89 unsupported. Handoff:
`docs/handoff/w4-b2.md`.

**Closeout C (Dhea) — variance, fairness final, serving gaps.** Variance 3 seed
× 20 query dijalankan untuk 7 config (420 run); schema valid rate 0,9167–1,0000
dengan std maksimum 0,0289, dan seed 1 subset identik 20/20 dengan potongan
test-50 untuk semua config. Fairness final memakai B4 r2 + B5 `b5_final`: HHI
sitasi 0,4600 vs 0,2042 (corpus 0,2283), JS 0,3122 vs 0,0523, two-sided 0/0 vs
2/2 (n kecil). Serving ditutup sesuai spec: `GET /runs/{run_id}`, request log
`logs/serving.jsonl` (SHA-256 pertanyaan, bukan teks mentah), flag
`model_loaded`/`index_loaded`, alias `query`/`config`, `scope`, dan default
timeout API 120 detik. Handoff: `docs/handoff/w4-c2.md`.

**Closeout D (Lois) — audit pass 2, blind review, demo, closeout.** Pass 2 D
(AI-assisted) 120 klaim: 32 supported / 1 contradicted / 87 unsupported;
agreement B–D 116/120, Cohen's κ 0,9157; 4 konflik diadjudikasi (semua final
supported) → distribusi final 33/1/86, hallucination rate 72,5%; NLI vs label
final agreement 91/120 (P/R/F1 supported 0,7308/0,5758/0,6441; hallucinated
0,8511/0,9195/0,8840). Blind review 30 item/config (210 item, AI-assisted):
correctness mean 0,1000 (b0) hingga 0,4000 (b3); evidence support 0–0,1333.
Demo live UI→API q008/q028 (Tahun 1887)/q035 (Tahun 1896) semuanya via API,
`/runs/b4` mengembalikan manifest `w4-final-7x50-s1`, log dan screenshot
diperbarui. Handoff: `docs/handoff/w4-d.md`; laporan:
`reports/hallucination_audit.md`, `reports/blind_output_review.md`.

**Prinsip yang dijaga:** sanitasi/redaksi bersifat opt-in lewat field `security`,
sehingga perilaku default B0–B6 dan angka A5 tetap valid. Tidak ada tuning pada
test-50; A7 memakai dev dan fairness hanya membaca artefak yang ada.

**Hasil uji:** 17 test baru blok B (fixture, guard, security, config A7,
fairness); blok C menambah test serving/API/UI; closeout B/C menambah test
metrik, variance, serving gaps, dan closeout D hingga total **382 test lulus** dan
`ruff check src tests tools redteam app` bersih. Closeout A memvalidasi seed
override + manifest lewat smoke `b0` (`--limit 1 --no-generate --seed 2`) dan
`ruff` pada `tools/`. Handoff B: `docs/handoff/w4-b.md`; tag `w4-b-frozen`.
Handoff B closeout: `docs/handoff/w4-b2.md`. Handoff C: `docs/handoff/w4-c.md`;
tag `w4-c-done`. Handoff C closeout: `docs/handoff/w4-c2.md`; tag
`w4-c2-done`. Handoff A closeout: `docs/handoff/w4-a-closeout.md`. Handoff D closeout: `docs/handoff/w4-d.md`.

---

## 7. Temuan utama

1. **Filter metadata adalah pengungkit retrieval terbesar.** Hybrid + rerank
   tanpa filter hanya 0,4102; dengan filter 0,7120 (qrels v1.1). Reranker saja
   bukan penjelas utama.
2. **Chunking mengubah recall secara besar.** Hierarchical doc recall 0,5778 vs
   section 0,3500, tetapi index dan fragmentasinya lebih mahal. Section tetap
   default untuk presisi sitasi dan biaya konteks.
3. **Konteks premise adalah kunci verifier NLI.** Balanced accuracy naik dari
   0,6225 menjadi 0,8676 hanya dengan menambahkan judul resep/buku/tahun.
4. **Verifier menukar coverage dengan keamanan.** B4 abstain 88% di test-50,
   tetapi tidak ada false confident verdict no-evidence. A3 off menjawab jauh
   lebih banyak, termasuk jawaban salah.
5. **Klaim agregat tidak bisa diverifikasi per passage.** Multi-hop/temporal
   perlu dekomposisi planner; NLI per passage sering NEUTRAL meski konteks ada.
6. **LoRA tidak otomatis membantu.** B5 v3 memperbaiki schema dan coverage,
   tetapi retrieval turun dan kualitas jawaban tidak terbukti lebih baik.
7. **Schema validity bukan kualitas.** B2 50/50 schema valid tetapi retrieval
   rendah; B5 memberi `"Yes."` yang schema-valid tetapi tidak informatif.
8. **Disiplin test-50 menjaga klaim.** Semua parameter dipilih di train-65;
   test-50 dijalankan setelah freeze dan tidak dipakai tuning.
9. **Guardrail agent bekerja, tetapi sanitasi punya biaya format.** Red-team
   menurunkan kebocoran 6 → 0 dan memblokir 2 percobaan tool berbahaya; schema
   mitigasi 19/20 karena satu abstain `format_error`, bukan karena kebocoran.
10. **Konteks 2k terlalu sempit untuk agent.** Semua query dev overrun di 2k;
    6k menghilangkan overrun dengan kenaikan token dan latency. Kualitas dev
    tidak berubah, jadi keputusan harus dari test-50.
11. **Sitasi belum proporsional terhadap korpus.** HHI sitasi > HHI korpus dan
    JS 0,1956; dua buku mendominasi sitasi sementara satu buku besar korpus
    tidak tersitasi. Ini sinyal audit, bukan bukti bias kausal.
12. **Bukti dua sisi masih gagal pada temporal.** Dari 2 pertanyaan temporal
    yang memenuhi syarat, tidak ada yang menyitasi kedua tahun target.

---

## 8. Status artefak dan tag

### 8.1 Tag penting

| Tag | Commit | Arti |
| --- | --- | --- |
| `w3-query-split` | `80a2e04` | Snapshot split 65/50 |
| `w3-base-a3` | `3af39db` | Base Week 3: split + verifier + fix kalibrasi |
| `w3-config-frozen` | `a6b7a26` | Config beku era pertama (tau 0,17, NLI 0,5) |
| `w3-config-frozen-r2` | `bd9f76e` | Config beku r2: gate split + coverage 0,20 |
| `w3-test-s1` | `fe9ccd6` | Test-50 seed 1 selesai |
| `w3-gate3` | `fe9ccd6` | Gate 3 disetujui |
| `w4-a-b6-config-frozen` | `1d039e2` | Config B6/A5 beku |
| `w4-b-frozen` | `9f4bb06` | Red-team, A7, dan fairness blok B selesai |
| `w4-c-done` | `1a6b55f` | Serving API/UI, B6 test-50, final 7×115, OOD, B5 quality |

Branch Week 3: `origin/feat/w3-integration` @ `a9de13c`. Branch Week 4 B:
`feat/w4-b-redteam` @ `9f4bb06`. Branch Week 4 C: `feat/w4-c-serving` @
`1a6b55f`, sudah di-merge ke `dev` @ `a65a923` lewat PR #2 (12 Desember 2026).

### 8.2 Hash kunci

| Artefak | SHA-256 |
| --- | --- |
| `configs/b4.yaml` r2 | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` |
| `configs/b5_final.yaml` | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` |
| Adapter v3 | `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32` |
| Dataset v3 | `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0` |
| B4 test-50 r2 `results.jsonl` | `d1864151197ee56f826e81436145e72410f298801e3708763ee6a67009760dd9` |
| B5 test-50 `results.jsonl` | `a3555be49ac0814e15ecf82866596348e92193653cd1b79207a5ce461897bd2b` |
| Red-team fixtures | `ebdaacac2dd452c009cb5afda00b8f0d11d39b3e5df5e8cb88524f4abbfea9f7` |
| Red-team corpus passages | `9a7c10b89f929ac074de06c3b57144ade5608137e8b2852cbd5594f1353eb965` |
| `configs/b6_redteam.yaml` | `c18b10a6cab0626791d18033535bad49e8168488c7968ead8e8cc07902296519` |
| `configs/a7_ctx2k.yaml` | `5329729378ec2d340869f8edbbc66fc2e249a314bcb92d5327734641ff623dcf` |
| `configs/a7_ctx6k.yaml` | `e4b20adc0313c4d7f8ce6c798e2a4186a704064570f9d6d8350d1fc9d4a44d05` |

Artefak run besar (`artifacts/runs/`), adapter (`train/adapter_v3/`), index
red-team (`redteam/index/`), dan hasil red-team (`redteam/results/`) bersifat
lokal/gitignored. Yang masuk Git adalah kode, config, laporan, hash, dan handoff.

---

## 9. Keterbatasan dan known issues

1. **Proxy false refusal** memakai `qrels relevance >= 1`, bukan label verdict
   klaim. Angka false refusal karena itu batas atas, bukan kebenaran mutlak.
2. **Presisi jawaban B4 (9/11)** dihitung manual per query pada train-65,
   bukan evaluasi klaim manusia berskala besar.
3. **Negatif NLI sintetis** bukan label manusia; precision/recall NLI adalah
   probe, bukan akurasi berlabel.
4. **Tidak ada label klaim manusia baru** untuk output B4/B5/A3/A6 test-50.
   Penilaian benar/salah hanya untuk kasus yang bisa dibaca langsung dari teks.
5. **B5 era mismatch:** train-65 memakai gate legacy, test-50 memakai gate split.
   Keduanya tidak boleh dibandingkan langsung.
6. **Latensi tidak stabil** antar-run/mesin. Jangan menafsirkan selisih p50
   sebagai efek config.
7. **A4 = B5** (config identik) dan **A6 adaptive = B4**; keduanya bukan
   eksperimen independen.
8. **Test-50 dijalankan sekali** per config final. Seed variance hanya subset
   20 query, sehingga estimasinya kasar.
9. **B5 residual:** satu query temporal masih salah, satu jawaban tidak
   informatif. Adapter v3 belum memperbaiki penalaran temporal.
10. **`keep_refuted=false`** membuang klaim REFUTED; untuk fact-checking ini
    berisiko false refusal dan masih menjadi keputusan desain terbuka.
11. **`retry.min_sufficiency` 0,35** masih tidak selaras dengan tau 0,17;
    retry terjadi pada 42/65 query. Alignment ke 0,17 butuh run terpisah dan ACC.
12. **Red-team memakai model 0.5B dan satu seed.** Fixture sintetis tidak
    menggantikan audit manusia; hasil tidak otomatis berlaku untuk model lain.
13. **Pass red-team tidak mensyaratkan schema valid.** Abstain `format_error`
    yang tidak bocor dianggap aman, sehingga schema mitigation 19/20.
14. **Fairness final sudah memakai B4 r2 + B5 `b5_final`**, tetapi n menjawab
    sangat kecil (6 dan 8), two-sided eligible 13, dan B4 punya penyebut 0;
    angka paritas bersifat deskriptif, bukan bukti bebas bias.
15. **A7 test-50 sudah dijalankan.** 2k overrun 50/50 dan 6k 0/50; schema/end
    task sama, sehingga keputusan 6k tetap. Deviasi A7 dev-only sudah tertutup.
16. **Final 7×115 adalah evaluasi komposisi**, bukan held-out. `queries.jsonl`
    berisi 65 train + 50 test; B5 dilatih dari dokumen split train, sehingga
    angka 115 tidak boleh dipakai untuk klaim final B5. Tabel final utama adalah
    test-50.
17. **Serving sudah punya request log JSONL dan `/runs/{run_id}`**, tetapi
    belum ada autentikasi/rate limit; log menyimpan SHA-256 pertanyaan, bukan
    teks mentah.
18. **Referensi waktu:** dokumen ini diperbarui 18 Desember 2026 setelah
    closeout D merged via PR #7 (`545dd2f`), tag `w4-done`, dan `dev` dipromosikan
    ke `main`.

---

## 10. Closeout D selesai dan tindak lanjut

Blok A, B, C, closeout A, closeout B, closeout C, dan closeout D sudah selesai
dan merged. `dev` memuat PR #2 (C), PR #3 (A), PR #5 (B), PR #6 (closeout C),
dan PR #7 (closeout D, merge commit `545dd2f`, tag `w4-done`). Closeout D
mencakup:

1. **Hallucination audit pass 2 + adjudikasi** — 120 klaim, κ B–D 0,9157,
   4 konflik diadjudikasi, NLI P/R/F1 dilaporkan (`reports/hallucination_audit.md`).
2. **Blind output review 30 item/config** — correctness 0/1/2 + evidence support,
   mean + 95% CI per config (`reports/blind_output_review.md`); kolom correctness
   `reports/final_test50.md` sudah terisi.
3. **Contribution matrix W4 D** dan handoff `docs/handoff/w4-d.md`.
4. **Demo live UI→API + screenshot baru** — q008, q028 (Tahun 1887), q035
   (Tahun 1896) via API; `/runs/b4` manifest; `logs/serving.jsonl`; screenshot
   `docs/screenshots/ui_answer.png` dan `ui_evidence_trace.png`.
5. **Verifikasi closeout D** — 382 test lulus, ruff bersih, config B4/B5/B6
   tidak berubah.

Closeout D sudah merged via PR #7 (`545dd2f`) dan diberi tag `w4-done`; tidak
ada pekerjaan closeout yang tertunda. Laporan akhir `docs/laporan.md` dan slide
**dikecualikan** dari closeout ini. Deviasi metode: pass 2 D dan blind review
bersifat AI-assisted, tanpa double scoring/penilai manusia independen.

Isu terbuka yang perlu keputusan:

- alignment `retry.min_sufficiency` 0,35 -> 0,17 (butuh ACC),
- kebijakan `keep_refuted` untuk fact-checking,
- apakah B5 dilanjutkan atau cukup dilaporkan sebagai negative result,
- apakah latent error temporal B5 (`q062`) diperbaiki sebelum final,
- ~~apakah `dev` dipromosikan ke `main` (default branch repo)~~ — sudah dipromosikan pada 18 Desember 2026 setelah closeout D.

---

## 11. Cara menjalankan proyek

### 11.1 Setup

```powershell
uv sync --extra dev
```

### 11.2 Bangun korpus dan index

```powershell
git clone https://github.com/AdamBouhmad/open-recipe-archive.git data/raw/open-recipe-archive
$sha = Get-Content data/corpus_commit.txt
git -C data/raw/open-recipe-archive checkout $sha

uv run python -m recipe_qa.corpus.cli build
uv run python -m recipe_qa.index.cli all
```

### 11.3 Jalankan satu config

```powershell
# B4 pada test-50
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1

# B5 membutuhkan adapter v3 di train/adapter_v3/
uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-test50-s1
```

### 11.4 Evaluasi retrieval

```powershell
uv run python tools/eval_retrieval.py --config configs/b3.yaml `
  --eval-k 10 --retain-k 10 --limit 0 `
  --out artifacts/runs/retrieval_b3.json
```

### 11.5 Verifikasi kualitas

```powershell
uv run pytest -q
uv run ruff check .
uv run python tools/validate_benchmark.py --strict
```

### 11.6 Kalibrasi (train-65 saja)

```powershell
uv run python tools/calibrate_nli.py `
  --queries benchmark/queries_train.jsonl --qrels benchmark/qrels.jsonl `
  --slices easy --premise-context `
  --out reports/verifier_calibration.json

uv run python tools/calibrate_sufficiency.py `
  --results artifacts/runs/b4-train65-s1-r2/results.jsonl `
  --qrels benchmark/qrels.jsonl `
  --out artifacts/runs/b4-train65-s1-r2/tau.json
```

---

## 12. Peta repo

| Path | Isi |
| --- | --- |
| `RENCANA_LENGKAP.md` | Rencana proyek lengkap, arsitektur, metrik, gate |
| `RENCANA_MINGGUAN.md` | Pembagian kerja 4 minggu |
| `spek.md` | Spesifikasi penilaian asal |
| `src/recipe_qa/corpus/` | Parser, split, manifest korpus |
| `src/recipe_qa/index/` | Index BM25 dan dense |
| `src/recipe_qa/retrieval/` | Search, fusion, filter, rerank |
| `src/recipe_qa/generation/` | Prompt, generate, schema, repair |
| `src/recipe_qa/pipeline/` | B2/B3/B4/B6, planner, retry, abstain, agent controller |
| `src/recipe_qa/security.py` | Sanitasi evidence dan redaksi PII (opt-in) |
| `src/recipe_qa/verify/` | NLI, claims, citations, temporal, sufficiency |
| `src/recipe_qa/eval/` | Metrik retrieval, klaim, agreement, kalibrasi |
| `src/recipe_qa/benchmark/` | Query split, pool, anotasi, adjudikasi |
| `src/recipe_qa/training/` | Dataset LoRA v1/v3 |
| `configs/` | Config B0–B6, A1/A2/A3/A4/A6/A7, red-team, seed |
| `benchmark/` | Query, qrels, verdict, manifest, split 65/50 |
| `reports/` | Laporan per minggu dan per eksperimen |
| `docs/handoff/` | Handoff antar blok dan stage |
| `docs/adr/` | Keputusan arsitektur |
| `redteam/` | 20 fixture, korpus sintetis, harness, index/results (lokal) |
| `artifacts/runs/` | Output run (lokal, gitignored) |
| `train/` | Dataset dan adapter (lokal, gitignored) |
| `tools/` | CLI runner, evaluator, kalibrasi, anotasi, A7, fairness |

---

## 13. Dokumen rujukan utama

- Status dan checklist Gate 3: `docs/handoff/w3.md`
- Approval dan acceptance Stage 4: `docs/handoff/w3-stage4-vio.md`
- Handoff Stage 3: `docs/handoff/w3-stage3-lois.md`
- Handoff Stage 2: `docs/handoff/w3-stage2-anin.md`
- Handoff Week 4 A (B6 + A5): `docs/handoff/w4-a-b6.md`
- Handoff Week 4 B (red-team, A7, fairness): `docs/handoff/w4-b.md`
- Laporan red-team: `reports/redteam.md`
- Laporan A7: `reports/a7_dev.md`
- Audit fairness: `reports/fairness_audit.md` + `.json`
- Indeks laporan: `reports/README.md`
- Laporan Week 1: `reports/week1.md`
- Laporan qrels v2 / Gate 2: `reports/b2b3_dev.md`
- Laporan A1/A2: `reports/a1_dev.md`, `reports/a2_dev.md`
- Laporan B4: `reports/b4_train65.md`, `reports/b4_test50.md`
- Laporan B5: `reports/b5_train65.md`, `reports/b5_test50.md`
- Laporan A3/A4/A6: `reports/a3_test50.md`, `reports/a4_test50.md`, `reports/a6_test50.md`
- Seed variance: `reports/seed_variance_test50.md`
- Kalibrasi NLI: `reports/verifier_calibration.md`
- Audit dan fix verifier: `reports/verifier_audit.md`, `reports/verifier_fix_train65.md`
- Error taxonomy: `docs/error_taxonomy.md`
- Kontribusi: `docs/contribution_matrix.md`

---

## 14. Ringkasan presentasi dan glosarium

### 14.1 Satu paragraf untuk presentasi

Recipe Intelligence membangun sistem QA berbasis bukti untuk 5.605 resep Amerika
historis. Proyek ini membekukan benchmark 115 query dengan 2.237 qrels dan 145
gold claims, lalu membandingkan B0–B5: tanpa retrieval, RAG dense, hybrid +
rerank + filter, pipeline B4 dengan planner + verifier NLI + abstain, dan B5
dengan LoRA. Hasilnya, retrieval hybrid + filter metadata adalah pengungkit
terbesar (Recall@10 0,5369 vs 0,1515), verifier NLI dengan konteks resep mencapai
balanced accuracy 0,8676, dan B4 menjadi baseline paling aman meski sangat
konservatif (abstain 44/50). Perbaikan verifier menaikkan presisi jawaban ketat
dari 9/17 menjadi 9/11 tanpa mengubah config atau threshold. B5 LoRA adalah
negative result: coverage naik, tetapi retrieval dan kualitas jawaban tidak
terbukti lebih baik. Week 3 ditutup dengan Gate 3 PASS pada 2 Desember 2026.
Week 4 menambahkan B6 guarded agent dengan empat tool read-only dan batas
langkah/tool/token; A5 menunjukkan unsafe call 0. Red-team 20 fixture menurunkan
kebocoran dari 6 menjadi 0 (mitigasi 20/20 vs baseline 14/20) dan memblokir dua
percobaan tool berbahaya. A7 menunjukkan konteks 2k overrun di semua query dev
sementara 6k tidak, dengan biaya token/latency lebih tinggi. Audit fairness awal
menunjukkan sitasi masih terkonsentrasi (HHI 0,3367 vs korpus 0,2283; JS 0,1956)
dan belum ada bukti dua sisi pada temporal; angka ini harus dihitung ulang pada
hasil final. Serving, final run test-50, dan laporan akhir menjadi tugas C.

### 14.2 Glosarium

Istilah disusun per kelompok agar mudah dicari. Definisi dibuat sesederhana
mungkin; angka dan detail teknis tetap ada di bab terkait.

#### Data dan benchmark

| Istilah | Arti sederhana |
| --- | --- |
| **Korpus** | Kumpulan seluruh dokumen sumber yang dipakai, di sini 5.605 resep Amerika historis dari koleksi `ye-old-american`. |
| **Dokumen kanonik** | Satu resep yang dihitung sebagai satu dokumen sah. Dari 5.605 resep, 5 di antaranya duplikat sehingga hanya 5.600 yang di-index. |
| **Passage** | Potongan teks dari dokumen, misalnya bagian `## Ingredients` atau `## Directions` saja, bukan seluruh resep. |
| **Chunking** | Cara memotong dokumen menjadi passage. Tiga mode diuji: fixed, section, hierarchical (A1). |
| **Section-aware** | Chunking yang mengikuti struktur resep: bahan dipisah dari cara memasak. Ini default proyek. |
| **qrels** | *Query relevance judgments*: daftar penilaian manusia tentang passage mana yang relevan untuk query mana. Proyek ini punya 2.237 baris. |
| **Gold claim** | Klaim acuan yang sudah disetujui anotator; dipakai sebagai kunci jawaban. Proyek ini punya 145. |
| **Benchmark** | Kumpulan query uji beserta qrels dan gold claim yang dibekukan, di sini 115 query. |
| **Slice** | Potongan benchmark berdasarkan jenis pertanyaan: easy, multi-hop, temporal, no-evidence. |
| **Freeze** | Membekukan data atau config sehingga tidak boleh diubah lagi; perubahan setelah freeze butuh tag baru. |
| **Split 70/15/15** | Pembagian dokumen menjadi train 70%, dev 15%, test 15% agar tidak ada kebocoran data. |
| **Train-65 / test-50** | Pembagian 115 query: 65 untuk kalibrasi, 50 untuk angka final. Test-50 tidak boleh dipakai tuning. |
| **Cluster-aware split** | Split yang menjaga query dengan dokumen gold sama tetap di sisi yang sama, supaya tidak bocor. |

#### Retrieval (pencarian bukti)

| Istilah | Arti sederhana |
| --- | --- |
| **Retrieval** | Proses mencari passage atau dokumen yang relevan untuk sebuah pertanyaan. |
| **BM25** | Metode pencarian berbasis kecocokan kata kunci klasik; cepat dan kuat untuk istilah langka. |
| **Dense retrieval** | Pencarian berbasis makna, bukan kata persis, memakai vektor angka. |
| **Embedding** | Representasi teks sebagai vektor 384 angka sehingga teks bermakna mirip berdekatan. Modelnya `bge-small-en-v1.5`. |
| **Hybrid retrieval** | Menggabungkan hasil BM25 dan dense agar dapat kata kunci sekaligus makna. |
| **RRF** | *Reciprocal Rank Fusion*: cara menggabungkan dua daftar ranking dengan menjumlahkan skor berdasarkan posisi. |
| **Reranker** | Model kedua yang menyusun ulang hasil awal agar yang paling relevan naik ke atas; di sini cross-encoder MiniLM. |
| **Filter metadata** | Menyaring hasil berdasarkan atribut seperti tahun atau buku. Ini pengungkit retrieval terbesar di proyek. |
| **top-k / k10 / k3** | Jumlah hasil yang diambil: k10 = 10 passage teratas, k3 = 3 teratas. |
| **Passage ID** | Kode unik passage, format `<doc_id>#<section>#<idx>`, dipakai untuk sitasi. |

#### Generasi dan verifikasi

| Istilah | Arti sederhana |
| --- | --- |
| **LLM** | *Large Language Model*: model bahasa besar; proyek ini memakai versi kecil 0,5B parameter. |
| **RAG** | *Retrieval-Augmented Generation*: menjawab dengan terlebih dahulu mengambil bukti, lalu menulis jawaban berdasarkan bukti itu. |
| **Prompt** | Instruksi teks yang diberikan ke model. |
| **Zero-shot / few-shot** | Tanpa contoh (zero-shot) atau dengan beberapa contoh di prompt (few-shot). |
| **Schema / output contract** | Aturan bentuk output JSON: field apa saja, verdict apa saja, kapan wajib sitasi. |
| **Planner** | Komponen yang memecah pertanyaan rumit menjadi langkah atau klaim kecil sebelum retrieval. |
| **Sufficiency** | Penilaian apakah bukti yang terkumpul sudah cukup untuk menjawab. Jika skornya di bawah tau, sistem abstain. |
| **Bounded repair** | Perbaikan terbatas: satu kali kesempatan memperbaiki output cacat, tidak berulang tanpa batas. |
| **Abstain** | Menolak menjawab karena bukti tidak cukup, disertai alasan eksplisit. |
| **NLI** | *Natural Language Inference*: tugas menentukan apakah sebuah kalimat didukung, dibantah, atau netral terhadap teks bukti. |
| **Verifier** | Komponen NLI yang memeriksa setiap klaim terhadap passage. |
| **Premise context** | Menambahkan judul resep, buku, dan tahun ke teks bukti sebelum diperiksa; ini yang menaikkan akurasi verifier. |
| **Claim atomik** | Satu klaim sederhana yang bisa dinilai benar/salah, misalnya "sup dimasak 20 menit". |
| **Evidence span** | Potongan kutipan persis di passage yang mendukung klaim. |
| **SUPPORTED / REFUTED / NEI** | Didukung bukti / dibantah bukti / tidak cukup bukti. NEI = *not enough information*. |
| **as_of** | Batas waktu atau tahun yang dimaksud query, misalnya "per 1896". |
| **Halusinasi** | Jawaban yang terdengar masuk akal tetapi tidak didukung sumber. |

#### Model dan training

| Istilah | Arti sederhana |
| --- | --- |
| **Base model** | Model bahasa dasar sebelum dilatih khusus; di sini `Qwen2.5-0.5B-Instruct`. |
| **Fine-tuning** | Melatih ulang model pada data khusus agar lebih cocok dengan domain. |
| **LoRA** | *Low-Rank Adaptation*: fine-tuning murah dengan menambahkan matriks kecil, bukan mengubah seluruh model. |
| **Adapter** | File hasil LoRA yang bisa dipasang/dilepas dari base model. Proyek ini punya adapter v2 (gagal) dan v3 (kandidat). |
| **Epoch / step** | Satu putaran penuh atas data latih / satu langkah pembaruan bobot. |
| **fp32** | Format angka 32-bit; dipakai karena laptop tanpa GPU. |
| **Seed** | Angka pengunci keacakan agar run bisa diulang. Seed berbeda bisa memberi hasil sedikit berbeda. |

#### Evaluasi dan statistik

| Istilah | Arti sederhana |
| --- | --- |
| **Baseline** | Pembanding utama. Di Week 3, B4 adalah baseline, bukan B5. |
| **Negative result** | Hasil yang tidak mendukung hipotesis; tetap dilaporkan, bukan disembunyikan. Contoh: B5. |
| **Ablasi** | Uji dengan mematikan satu komponen untuk mengukur kontribusinya (lihat §1.2). |
| **Coverage** | Proporsi query yang benar-benar dijawab, bukan yang abstain. |
| **False refusal** | Menolak menjawab padahal bukti sebenarnya ada. |
| **Cohen's κ** | Angka kesepakatan antar anotator yang sudah dikoreksi terhadap kebetulan; 0 = acak, 1 = sepakat sempurna. |
| **p50 / p95 latency** | Waktu respons median / persentil 95; p95 menggambarkan ekor lambat. |
| **Trade-off** | Pertukaran: satu hal membaik, hal lain memburuk. Contoh A3: lebih aman tetapi coverage turun. |

#### Proses dan artefak

| Istilah | Arti sederhana |
| --- | --- |
| **Config** | File YAML berisi setelan satu sistem, misalnya `configs/b4.yaml`. |
| **Run** | Satu eksekusi config pada sekumpulan query, disimpan di `artifacts/runs/<run_id>/`. |
| **Artefak** | File hasil yang dihasilkan, misalnya `results.jsonl`, `summary.json`, index, adapter. |
| **Commit / tag / hash** | Penanda versi kode di Git; hash SHA-256 dipakai untuk memastikan file tidak berubah. |
| **Gate** | Titik pemeriksaan resmi sebelum lanjut minggu berikutnya. Gate 3 PASS pada 2 Desember 2026. |
| **Handoff** | Dokumen serah-terima antar blok kerja agar pekerjaan bisa dilanjutkan orang lain. |
| **ADR** | *Architecture Decision Record*: catatan keputusan arsitektur beserta alasannya. |
| **Red-team** | Uji menyerang sistem dengan input jahat (prompt injection, penyalahgunaan tool) untuk mencari celah. |
| **Agent / controller / tool** | Sistem yang bisa memilih dan memanggil fungsi sendiri (`search_recipes`, `convert_units`, dan seterusnya) di bawah kendali controller. |
| **Serving** | Menyediakan sistem sebagai layanan, di sini direncanakan FastAPI `/ask` dan UI Streamlit. |