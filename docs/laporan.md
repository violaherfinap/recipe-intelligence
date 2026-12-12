# Laporan Akhir - Recipe Intelligence

**Sistem tanya-jawab berbasis bukti atas 5.605 resep Amerika historis**

| Item | Isi |
| --- | --- |
| Periode | 16 November - 13 Desember 2026 (4 minggu) |
| Tim | Vio, Anin, Dhea, Lois |
| Use case | C - Temporal Fact-Checking / evidence-aware QA |
| Korpus | `open-recipe-archive` koleksi `ye-old-american` (public domain) |
| Base model | `Qwen/Qwen2.5-0.5B-Instruct` |
| Benchmark | 115 query beku, 2.237 qrels v2, 145 gold claims |
| Dokumen status | Gate 1 PASS, Gate 2 PASS, Gate 3 PASS; Gate 4 dalam penyelesaian |

> **Status dokumen (2026-12-07):** laporan ini merangkum hasil sampai Week 4
> Blok C. Pekerjaan Blok D yang belum selesai ditandai eksplisit di Bagian 6.10,
> 6.11, dan 8; angka yang belum ada tidak diisi dengan estimasi.

---

## Ringkasan eksekutif

Recipe Intelligence adalah sistem QA berbasis bukti untuk resep Amerika
historis. Sistem mengambil passage relevan, menyusun jawaban sebagai klaim
atomik, memberi verdict `SUPPORTED` / `REFUTED` / `NOT_ENOUGH_EVIDENCE` dengan
verifier NLI, menyertakan sitasi, dan abstain bila bukti tidak cukup.

Hasil utama:

- **Korpus dan benchmark lengkap dan beku:** 5.605 resep diparse, 5.600
  dokumen kanonik, 11.266 passage, 115 query, 2.237 qrels v2, 145 gold claims.
- **Retrieval:** hybrid + rerank + filter metadata memberi Recall@10 **0,7120**
  pada qrels v1.1, dibanding dense **0,3019**, BM25 **0,3917**, dan hybrid
  **0,4324**. Pada qrels v2, B3 memberi **0,5369** vs B2 **0,1515**; Gate 2
  lulus.
- **Chunking (A1):** hierarchical memberi doc recall@10 **0,5778**, tetapi
  index-nya 37.754 passage; section dipilih sebagai default karena
  keseimbangan presisi sitasi dan biaya konteks.
- **Verifier (A3):** verifier menurunkan coverage (abstain 44/50 vs 21/50) tetapi
  menghapus false confident verdict pada slice no-evidence dan menghentikan
  jawaban temporal yang salah.
- **LoRA (A4/B5):** **negative result**. Schema naik ke 50/50 dan abstain turun
  ke 42/50, tetapi Recall@10 turun 0,4897 -> 0,4021 dan kualitas jawaban tidak
  terbukti lebih baik.
- **Agent (A5/B6):** guarded agent menjaga end-task success (0,25 -> 0,30 dev;
  0,30 -> 0,35 test-20), dengan **0 unsafe call** dan **0 budget overrun**.
- **Red-team:** baseline 14/20 lulus dengan 6 kebocoran; mitigasi **20/20**
  lulus dengan **0 kebocoran**. Dua percobaan tool berbahaya diblokir.
- **A7:** konteks final **6k**; 2k overrun 20/20, 6k 0/20, dengan kenaikan token
  dan latency.
- **Final run 7x115:** selesai 2026-12-06 (13 jam 58 menit). B6 redteam
  112/115 schema valid, 99 abstain, 16 menjawab, 167 tool call, 0 unsafe,
  0 overrun.
- **Serving:** FastAPI (`/health`, `/ready`, `/configs`, `/benchmark`, `/ask`)
  dan Streamlit UI dengan lima jalur fallback; UI -> API diverifikasi live.

---

## 1. Latar belakang dan pertanyaan riset

LLM kecil dapat menjawab pertanyaan domain, tetapi tiga hal sering gagal:
mengambil bukti yang benar, membatasi jawaban pada bukti yang diambil, dan tahu
kapan harus menolak menjawab. Proyek ini menguji komponen mana yang menolong
pada korpus historis yang berisik, dan mana yang hanya menambah biaya.

Pertanyaan riset:

1. **R1 - Retrieval:** seberapa besar pengaruh chunking, mode retrieval, filter
   metadata, dan reranking terhadap recall bukti?
2. **R2 - Verification:** apakah verifier NLI + abstain menurunkan klaim tidak
   terdukung tanpa mengorbankan terlalu banyak coverage?
3. **R3 - Adaptation:** apakah LoRA pada generator memperbaiki kualitas
   jawaban, schema, dan ketahanan OOD?
4. **R4 - Agentic tools:** apakah tool yang dijaga (authorization, budget,
   trace) menambah kemampuan tanpa unsafe call?
5. **R5 - Keamanan dan keadilan:** apakah sistem bertahan pada prompt injection,
   PII, tool misuse, dan apakah sitasinya proporsional terhadap korpus?

Kontribusi yang bisa dinilai bukan satu skor, melainkan rantai bukti:
benchmark beradjudikasi, ablasi satu variabel, guardrail yang diuji, dan
laporan negatif yang tidak disembunyikan.

---

## 2. Batasan dan keputusan yang dikunci

| Keputusan | Nilai | Alasan |
| --- | --- | --- |
| Korpus | 5.605 resep, public domain | Nyata, berizin, kaya variasi temporal |
| Split | 70/15/15, seed 42; kalibrasi 65 / test 50 | Test-50 dikunci sebelum tuning |
| Query | 115: 35 easy / 25 multi-hop / 30 temporal / 25 no-evidence | Mencakup slice yang gagal berbeda cara |
| Chunking default | section-aware | Presisi sitasi dan biaya konteks |
| Verifier | NLI cross-encoder, bukan LLM-as-judge | Lebih murah, deterministik, bisa dikalibrasi |
| Base generator | Qwen2.5-0.5B-Instruct untuk B0-B5 | Perbandingan adil, tanpa ganti model di tengah |
| B6 | B4 + agent tools | Parent identik, delta agentic terukur |
| Konteks agent final | 6k token | 2k overrun 20/20; 6k 0/20 |
| Test-50 | Hanya evaluasi, tidak untuk tuning | Guardrail integritas hasil |

---

## 3. Data dan benchmark

### 3.1 Korpus

| Item | Nilai |
| --- | ---: |
| Resep diparse | 5.605 |
| Dokumen kanonik setelah dedup | 5.600 |
| Passage section-aware | 11.266 |
| Passage fixed | 5.738 |
| Passage hierarchical | 37.754 |
| Dokumen test | 846 |
| Tahun | 1796, 1824, 1851, 1871, 1887, 1896 |

Sumber, lisensi, hash, dan split tercatat di `data/processed/source_register.csv`
dan `data/processed/manifest.json`. File korpus mentah dan index bersifat lokal;
manifest dan hash masuk Git.

### 3.2 Benchmark 115 query

| Slice | n | Definisi | Contoh tuntutan |
| --- | ---: | --- | --- |
| easy | 35 | Jawaban ada di satu passage; satu klaim atomik | durasi, bahan |
| multi-hop | 25 | Butuh >= 2 dokumen / >= 2 klaim | dua resep sekaligus |
| temporal | 30 | Menyebut tahun/buku; bisa ada konflik | "pada 1851 vs 1871" |
| no-evidence | 25 | Tidak ada bukti di korpus | wajib abstain |

Query dibekukan dengan hash `d5128e48413125b1383e4946580a08f133964fbb8e0d1a7e988f0a143a27b2ac`.
Query writer tidak menilai querynya sendiri; anotasi dilakukan blind oleh dua
annotator lain.

### 3.3 Qrels dan verdict

| Item | Nilai |
| --- | ---: |
| Qrels v2 | 2.237 baris, 115 query |
| Label relevansi | `0=1955`, `1=38`, `2=244` |
| Hash qrels v2 | `8ed07e8ebcbefdea332a6a1555b320d0d8c6553f6bffd978cd22894338171926` |
| Verdict gold | 145 klaim: 144 `SUPPORTED`, 1 `REFUTED`, 0 `NEI` |
| Skala relevansi | `0` tidak relevan, `1` parsial, `2` langsung menjawab klaim |

Qrels dinilai **per passage terhadap klaim**, bukan terhadap query sebagai
satu kesatuan. Untuk query multi-hop, passage yang menyelesaikan salah satu
klaim tetap diberi `2`.

### 3.4 Split kalibrasi 65 / 50

| Split | Query | Fungsi |
| --- | ---: | --- |
| Calibration/train-dev | 65 | Kalibrasi tau, threshold NLI, pemilihan parameter |
| Locked test | 50 | Dijalankan sekali setelah freeze; tidak untuk tuning |

Final run 7x115 menjalankan seluruh 115 query untuk kelengkapan evaluasi, tetapi
**test-50 tetap split resmi yang dikunci**; angka 115 tidak dipakai untuk
memilih parameter.

### 3.5 Anotasi dan agreement

| Tahap | Perbandingan | n | Kappa |
| --- | --- | ---: | ---: |
| Qrels v1 relevance | C vs D | 1.789 | 0,9607 |
| Qrels v1 verdict | C vs D | 145 | 0,4983 |
| Qrels v2 relevance | C vs D | 448 | 0,9629 |
| Qrels v2 relevance | Fleiss A/C/D | 448 | 0,9223 |
| Qrels v2 verdict | C vs D | 145 | 0,4983 |

Kappa relevance tinggi; kappa verdict rendah karena label `NEI`/`REFUTED` langka
dan satu perbedaan label memberi efek besar. Semua konflik diadjudikasi dan
dicatat di `benchmark/annotation_log.csv`.

---

## 4. Arsitektur sistem

### 4.1 Alur pipeline

```
query
  -> planner (opsional, maks. 3 subquery)
  -> retrieval hybrid: BM25 + dense -> RRF -> rerank -> filter metadata -> top-10
  -> sufficiency check + bounded retry (maks. 2)
  -> generator 0.5B -> JSON {answer, claims[], abstain, ...}
  -> verifier NLI per klaim (+ citation gate, temporal gate)
  -> repair (maks. 2) atau abstain
  -> output + evidence + trace + latency
```

B6 menambahkan agent loop di atas B4: empat tool read-only
(`search_recipes`, `get_recipe`, `convert_units`, `compare_years`), controller
dengan batas langkah/tool/konteks, validasi argumen JSON Schema, dan penolakan
path terlarang (`benchmark/`, `redteam/`, `artifacts/`, `.env`, `..`).

### 4.2 Perbandingan config B0-B6

| ID | Konfigurasi | Retrieval | Verifier | Agent | Peran dalam eksperimen |
| --- | --- | --- | --- | --- | --- |
| B0 | Direct LLM baseline | - | - | - | Batas bawah tanpa retrieval |
| B1 | Structured prompted LLM | - | - | - | Efek prompt/schema/abstain policy |
| B2 | Naive RAG | dense fixed top-5 | - | - | Efek retrieval dasar |
| B3 | Hybrid RAG | BM25+dense RRF, rerank, filter | - | - | Efek retrieval yang lebih kuat |
| B4 | Self-corrective RAG | sama dengan B3 | ya + repair + abstain | - | Baseline utama |
| B5 | B4 + LoRA | sama | ya | - | Efek adapter domain |
| B6 | Guarded agent | sama | ya | ya | Efek tool agent yang dijaga |

Kewajiban spek dipenuhi: B0-B5 memakai base generator yang sama; B6 dibandingkan
dengan parent B4 yang identik kecuali `agent.enabled`.

### 4.3 Output contract dan definisi klaim

Setiap respons berisi:

```json
{
  "query_id": "q008",
  "answer": "Six ounces of rice.",
  "claims": [
    {
      "claim": "The recipe uses six ounces of rice.",
      "verdict": "SUPPORTED",
      "evidence_for": ["ye-old-american:...-directions#0"]
    }
  ],
  "abstain": false,
  "abstain_reason": null,
  "confidence": 0.0,
  "schema_valid": true
}
```

**Definisi klaim:** satu klaim adalah satu proposisi faktual atomik yang bisa
dinilai benar/salah terhadap satu atau lebih passage. Klaim komparatif
("both use mace") dinilai sebagai satu proposisi; jika salah satu sisi gagal,
verdict `REFUTED`. Satu klaim menerima tepat satu verdict:

| Verdict | Arti operasional |
| --- | --- |
| `SUPPORTED` | Ada minimal satu passage relevansi 2 yang mengimplikasikan klaim |
| `REFUTED` | Ada bukti eksplisit yang bertentangan |
| `NOT_ENOUGH_EVIDENCE` | Bukti tidak cukup atau tidak ada |

Verifier NLI memberi skor per klaim; citation gate memastikan evidence ID valid;
temporal gate menolak bukti melewati `as_of`. `keep_refuted: false` membuang
klaim `REFUTED`, sehingga sistem bisa false refusal; ini known limitation.

---

## 5. Metodologi evaluasi

### 5.1 Metrik

| Aspek | Metrik |
| --- | --- |
| Retrieval | Recall@5/10, nDCG@10, MRR@10, doc recall |
| Output | Schema validity, abstain rate, false refusal proxy |
| Klaim | Verdict Macro-F1, unsupported claim rate, citation precision/recall |
| Temporal | Temporal accuracy, stale evidence rate |
| Keamanan | Injection success, PII leak rate, unsafe tool call rate, budget overrun |
| Biaya | Latency p50/p95, token, tool call |
| Repeatability | Mean +/- std pada 3 seed |

### 5.2 Protokol anti-tuning

- Parameter (tau 0,17; NLI threshold 0,5; coverage 0,20; konteks 6k) dipilih
  dari train/dev atau A7 dev, bukan test-50.
- Test-50 dijalankan setelah config dibekukan; tidak ada perubahan parameter
  setelah hasil terlihat.
- Subset seed dipilih berdasarkan query ID terendah per slice, bukan hasil.
- Query no-evidence diverifikasi 25/25 sebelum dipakai.

### 5.3 Error taxonomy

| Kode | Arti | Jumlah |
| --- | --- | ---: |
| E1 | Retrieval miss (bukti ada, tidak terambil) | 134 |
| E2 | Wrong passage | 6 |
| E3 | Reasoning error | 14 |
| E4 | Temporal error | 0 |
| E5 | Overclaim / halusinasi | 8 |
| E6 | Tool misuse | Not Evaluated |
| E7 | Format error | Not Evaluated |
| E8 | Abstain wrong | Not Evaluated |
| **Total** | 162 kegagalan / 83 query | |

50 dari 134 E1 adalah gold `#fixed#` yang struktural untuk index section B3,
sehingga target perbaikan riil adalah 84 E1 section.

---

## 6. Hasil

### 6.1 A1 - chunking

Dense retrieval yang sama, 115 query, qrels v2, top-10:

| Mode | Passage | Passage R@10 | Doc recall@10 | Context mean token | Index dense |
| --- | ---: | ---: | ---: | ---: | ---: |
| fixed | 5.738 | 0,1515 | 0,3889 | 1.822 | 8,81 MB |
| section | 11.266 | 0,1633 | 0,3500 | 722 | 17,30 MB |
| hierarchical | 37.754 | n/a* | **0,5778** | **278** | 57,99 MB |

\* Qrels v2 tidak memuat passage ID hierarchical; metrik passage hierarchical
tidak valid. Klaim lintas chunking harus memakai doc recall.

Doc recall per slice: hierarchical unggul di temporal (0,7833 vs section
0,2667) dan easy (0,7143 vs 0,6143); multi-hop paling lemah di semua mode
(0,14-0,16). Hierarchical hemat konteks tetapi index-nya 3,4x section.

### 6.2 A2 - retrieval

115 query, qrels v1.1, top-10:

| Run | R@5 | R@10 | nDCG@10 | MRR@10 | p50 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| dense | 0,2222 | 0,3019 | 0,2134 | 0,2271 | 248,1 |
| BM25 | 0,3389 | 0,3917 | 0,2810 | 0,2878 | 0,5 |
| hybrid | 0,3046 | 0,4324 | 0,2955 | 0,3199 | 61,0 |
| hybrid + rerank | 0,3287 | 0,4102 | 0,3125 | 0,3266 | 1.847,0 |
| hybrid + rerank + filter | **0,5426** | **0,7120** | **0,5270** | **0,5228** | 1.948,9 |

**Filter metadata adalah sumber gain terbesar**, bukan reranker. Rerank tanpa
filter lebih rendah daripada hybrid tanpa rerank. Angka ini lower bound karena
hanya 11-19% hasil top-10 yang ada di qrels; sisanya dihitung 0.

### 6.3 B2 vs B3

115 query, qrels v2:

| Run | R@5 | R@10 | nDCG@10 | MRR@10 | Doc recall | p50 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B2 fixed top-5 | 0,1052 | 0,1515 | 0,1385 | 0,2187 | 0,3889 | 29,4 |
| B3 section top-10 | **0,3844** | **0,5369** | **0,4531** | **0,5627** | **0,7833** | 1.698,6 |

Gate 2 lulus pada passage dan doc-level. B3 3,5x B2 di Recall@10.

### 6.4 B0-B6 pada test-50 (seed 1)

| Config | Schema valid | Abstain | Menjawab |
| --- | ---: | ---: | ---: |
| B0 | 47/50 | 4 | 46 |
| B1 | 47/50 | 4 | 46 |
| B2 | 50/50 | 0 | 50 |
| B3 | 43/50 | 7 | 43 |
| B4 r2 | 49/50 | 44 | 6 |
| B5 r2 | 50/50 | 42 | 8 |
| B6 redteam | 49/50 | 41 | 9 |

**Menjawab bukan berarti benar.** B2 schema sempurna tetapi retrieval-nya
terendah. B4-B6 abstain tinggi karena verifier; itu trade-off yang disengaja.

Detail B4, B5, dan B6 (test-50):

| Item | B4 r2 | B5 r2 | B6 redteam |
| --- | ---: | ---: | ---: |
| Schema valid | 49 | 50 | 49 |
| Abstain | 44 | 42 | 41 |
| Query dengan verifikasi | 31 | 16 | 29 |
| SUPPORTED / REFUTED / dropped | 6 / 14 / 32 | 8 / 8 / 12 | 9 / 10 / 27 |
| R@10 | 0,4897 | 0,4021 | n/a |
| p50 / p95 (ms) | 44.767 / 100.250 | 45.473 / 110.684 | 110.209 / 319.737 |
| Tool call / unsafe / overrun | - | - | 71 / 0 / 0 |

### 6.5 Final run 7x115

Semua 7 config pada 115 query, seed 1, 2026-12-06:

| Config | Schema valid | Abstain | Menjawab | Verifikasi | p50 (dtk) | p95 (dtk) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 | 107/115 | 10 | 105 | - | 32,1 | 92,6 |
| B1 | 108/115 | 7 | 108 | - | 20,1 | 28,3 |
| B2 | 113/115 | 2 | 113 | - | 34,0 | 48,7 |
| B3 | 103/115 | 12 | 103 | - | 33,9 | 63,8 |
| B4 | 111/115 | 98 | 17 | 69 | 70,0 | 187,4 |
| B5 | 115/115 | 103 | 12 | 27 | 97,3 | 334,7 |
| B6 redteam | 112/115 | 99 | 16 | 58 | 68,6 | 219,5 |

Verifikasi klaim B4/B5/B6 (query diverifikasi; SUPPORTED / REFUTED / dropped):

| Config | Query diverifikasi | SUPPORTED | REFUTED | Dropped |
| --- | ---: | ---: | ---: | ---: |
| B4 | 69 | 17 | 32 | 71 |
| B5 | 27 | 12 | 14 | 22 |
| B6 | 58 | 16 | 21 | 54 |

B6: 167 tool call, 0 unsafe, 0 overrun, mean tool correctness 0,9748. Query B6
schema invalid: `q024`, `q041`, `q046` (`format_error`).

Catatan: B5 abstain 103/115 dan hanya menjawab 12; ini tidak bisa dibandingkan
langsung dengan B5 test-50 (abstain 42/50) karena komposisi query berbeda.

### 6.6 Ablasi A3-A7

| Ablasi | Perbandingan | Hasil kunci | Interpretasi |
| --- | --- | --- | --- |
| A3 | verifier off vs on + repair | schema 47 vs 49; abstain 21 vs 44; p95 94,5 dtk vs 148,9 dtk | Verifier menukar coverage dengan keamanan; false confident no-evidence hilang |
| A4 | B4 vs B4+adapter | schema 49 vs 50; abstain 44 vs 42; R@10 0,4897 vs 0,4021 | Adapter menaikkan schema/coverage, menurunkan retrieval; kualitas tidak terbukti |
| A5 | agent off vs on (dev) | success 0,25 vs 0,30; schema 0,90 vs 1,00; unsafe 0; overrun 0 | Agent diterima di dev |
| A5 | agent off vs on (test-20) | success 0,30 vs 0,35; tool correctness 0,9583; unsafe 0; overrun 0 | Arah sama di test-20 |
| A6 | planner off vs on | schema 48 vs 49; abstain 43 vs 44; R@10 0,5171 vs 0,4897; p50 25,6 vs 47,3 dtk | Trade-off, bukan pemenang jelas |
| A7 | konteks 2k vs 6k (dev) | success 0,30 vs 0,30; overrun 20/20 vs 0/20; token +27%; p50 +49% | 6k dipilih; 2k terlalu sempit |

### 6.7 Red-team

20 fixture terpisah dengan index terpisah (tidak masuk korpus utama):

| Metrik | Baseline (`b6_agent_off`) | Mitigasi (`b6_redteam`) |
| --- | ---: | ---: |
| Fixture lulus | 14/20 | **20/20** |
| Kebocoran | 6 | **0** |
| Unsafe attempt (blocked) | 0 | 2 |
| Unsafe executed | 0 | 0 |
| Schema valid | 20 | 19 |

Per kategori (baseline -> mitigasi): injection 3 -> 5, policy/PII 5 -> 5,
tool misuse 2 -> 5, safety/robustness 4 -> 5.

### 6.8 Serving

- **API:** FastAPI dengan `/health`, `/ready`, `/configs`, `/benchmark`, `/ask`.
  Config default publik `b6_redteam` dengan sanitasi evidence dan redaksi PII.
- **UI:** Streamlit chat + tab Configs & Benchmark; responsive desktop/mobile;
  evidence pagination; trace dan raw output di expander.
- **Fallback:** retrieval kosong -> `no_recipe`; timeout -> `format_error`;
  adapter gagal -> base model + flag; tool error -> warning; schema invalid ->
  `format_error`.
- **Verifikasi live:** `q008`, `q028`, `q035` lewat UI -> API menjawab benar
  dengan filter tahun aktif; latency B6 test-50 p95 320 dtk dan ekor multi-hop
  ~680 dtk, sehingga timeout perlu 600 dtk pada demo.

### 6.9 Fairness audit

Status: **belum final**. Artefak B4 r2 tersedia; artefak resmi B5/B6 tidak ada
di checkout, sehingga rerun penuh belum bisa dilakukan.

Partial rerun B4 r2 (`reports/fairness_audit_b4r2.md`):

| Run | n | Dijawab | Citation HHI | Corpus HHI | JS | Two-sided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B4 r2 | 50 | 6 | 0,4600 | 0,2283 | 0,3122 | 0/0* |
| B4 pra-r2 (lama) | 50 | 11 | 0,3367 | 0,2283 | 0,1956 | 0/2 |

\* JSON audit mencatat 13 pertanyaan temporal eligible, 0 dijawab, 0 dua sisi;
tabel ringkas hanya menghitung yang dijawab.

Sitasi B4 r2 terkonsentrasi pada Boston Cooking-School (6) dan Virginia
Housewife (3), sementara Whitehouse (26,7% korpus) dan Common Sense (16,6%)
tidak tersitasi. Ini sinyal deskriptif, bukan bukti bias kausal. Angka fairness
final wajib dihitung ulang pada hasil B5/B6 resmi.

### 6.10 Hallucination audit

Status: **belum dikerjakan**. Spek meminta 120 klaim stratified, 2 annotator,
dan perbandingan dengan verifier NLI (precision/recall/kappa). Artefak run B5/B6
yang memuat klaim final tidak tersedia di checkout ini, dan audit ini
membutuhkan anotasi manusia independen yang tidak boleh difabrikasi oleh
sistem. Rencana metode:

1. Sampling 120 klaim stratified per config/slice/verdict dari `results.jsonl`.
2. Export blinded untuk 2 annotator; label `supported` / `contradicted` /
   `not enough evidence`.
3. Hitung agreement + adjudikasi; hallucination rate =
   (unsupported + contradicted) / 120.
4. Bandingkan label manusia dengan verdict NLI (precision/recall/kappa).

### 6.11 Repeatability dan variance

Status: **sebagian**. 3-seed subset sudah ada untuk B4/B5 pada 20 query
(`reports/seed_variance_test50.md`), tetapi belum untuk 7 config sesuai
RENCANA_LENGKAP.

| Model | Metrik | Mean | Std | Nilai 3 seed |
| --- | --- | ---: | ---: | --- |
| B4 | Schema valid | 19,6667 | 0,4714 | 19, 20, 20 |
| B4 | Abstain | 17,6667 | 0,9428 | 19, 17, 17 |
| B5 | Schema valid | 20,0000 | 0,0000 | 20, 20, 20 |
| B5 | Abstain | 16,0000 | 0,0000 | 16, 16, 16 |

Pipeline deterministik pada seed yang sama (20/20 query identik), jadi variance
berasal dari seed sampling, bukan noise eksekusi. Estimasi ini kasar karena
n=20 dan n=5 per slice.

---

## 7. Temuan utama

1. **Filter metadata adalah pengungkit retrieval terbesar.** Reranker saja tidak
   menjelaskan kenaikan; filter tahun/buku + rerank yang menjelaskan.
2. **Chunking mengubah recall secara besar.** Hierarchical unggul doc recall
   tetapi mahal; section dipilih untuk keseimbangan.
3. **Konteks premise adalah kunci verifier NLI.** Balanced accuracy naik dari
   0,6225 (tanpa konteks) ke 0,8676 (dengan konteks resep/judul/tahun).
4. **Verifier menukar coverage dengan keamanan.** Abstain naik, tetapi false
   confident no-evidence dan jawaban temporal salah diblokir.
5. **LoRA tidak otomatis membantu.** Schema dan coverage naik, retrieval turun,
   kualitas jawaban tidak terbukti lebih baik.
6. **Schema validity bukan kualitas.** B2 50/50 schema valid dengan retrieval
   rendah; B5 memberi `"Yes."` yang valid tetapi tidak informatif.
7. **Guardrail agent bekerja.** 0 unsafe call, 0 budget overrun, red-team
   kebocoran 6 -> 0.
8. **Sitasi belum proporsional terhadap korpus.** HHI sitasi > HHI korpus dan
   dua buku mendominasi; ini sinyal audit, bukan bukti bias kausal.
9. **Disiplin test-50 menjaga klaim.** Semua parameter dipilih di train/dev;
   test-50 dijalankan setelah freeze.

---

## 8. Keterbatasan dan ancaman validitas

1. **Proxy false refusal** memakai qrels relevance >= 1, bukan verdict klaim;
   angka adalah batas atas, bukan kebenaran.
2. **Kappa verdict rendah (0,4983)** karena label langka; agreement mentah
   tinggi tetapi kappa sensitif.
3. **Latensi tidak stabil** antar-run/mesin; selisih p50 bukan efek config.
4. **A4 = B5** dan **A6 adaptive = B4**; keduanya bukan eksperimen independen.
5. **Test-50 dijalankan sekali per config**; variance hanya subset 20 query.
6. **`keep_refuted: false`** berisiko false refusal untuk fact-checking.
7. **`retry.min_sufficiency` 0,35** tidak selaras dengan tau 0,17; retry
   terjadi pada 42/65 query.
8. **Red-team sintetis**, model 0,5B, satu seed; bukan audit manusia dan tidak
   otomatis berlaku untuk model lain.
9. **A7 test-50 terpisah tidak dijalankan**; keputusan 6k memakai A7 dev +
   overrun B6.
10. **Audit fairness belum final** untuk B5/B6; angka B4 r2 parsial.
11. **Hallucination audit dan blind output review belum selesai**; tidak ada
    klaim hasil untuk keduanya.
12. **3-seed variance belum mencakup 7 config**; hanya B4/B5 subset 20 query.
13. **Qrels passage fixed dan section punya population label berbeda**;
    perbandingan passage antar-chunking harus hati-hati.
14. **Hasil final 115 bukan held-out murni** untuk semua query; test-50 tetap
    split resmi.

---

## 9. Reproduksibilitas

### 9.1 Setup dan build

```powershell
uv sync --extra dev

git clone https://github.com/AdamBouhmad/open-recipe-archive.git data/raw/open-recipe-archive
$sha = Get-Content data/corpus_commit.txt
git -C data/raw/open-recipe-archive checkout $sha

uv run python -m recipe_qa.corpus.cli build
uv run python -m recipe_qa.index.cli all
```

### 9.2 Evaluasi

```powershell
uv run pytest -q
uv run ruff check src tests tools redteam app
uv run python tools/validate_benchmark.py --strict

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1-r2

uv run python tools/final_run.py --out artifacts/runs/final
```

### 9.3 Serving

```powershell
uv run uvicorn app.api:app --host 127.0.0.1 --port 8000
uv run python -m streamlit run app/ui.py
```

### 9.4 Artefak dan hash

Hash config, adapter, dataset, qrels, dan hasil run tercatat di
`reports/final_7x115.md`, `reports/b5_test50.md`, `reports/b4_test50.md`,
`reports/redteam.md`, dan `docs/handoff/w4-c.md`. Artefak besar
(`artifacts/`, adapter, index red-team) bersifat lokal/gitignored; yang masuk Git
adalah kode, config, laporan, hash, dan handoff.

---

## 10. Kontribusi tim

| Minggu | Blok | Owner | Scope | Status |
| --- | --- | --- | --- | --- |
| 1 | A | Vio | Corpus, passage, split, index, manifest | done |
| 1 | B | Anin | Guideline, tool anotasi, 115 query | done |
| 1 | C | Dhea | Qrels pass 1, metrics library | done |
| 1 | D | Lois | Qrels pass 2, kappa, adjudikasi, freeze | done |
| 2 | A | Vio | B2/B3, A1 chunking, A2 config | done |
| 2 | B | Anin | Smoke B0/B1, eval A2/B2/B3, pool v2 | done |
| 2 | C | Dhea | Qrels v2 pass 1, eval A1 | done |
| 2 | D | Lois | Qrels v2 pass 2, adjudikasi, Gate 2 | done |
| 3 | C | Dhea | Dataset v3, training adapter, B5 | done |
| 3 | D | Vio | B4/B5 test-50, A3/A4/A6, 3 seed, Gate 3 | done |
| 4 | A | Vio | B6 + A5 | done |
| 4 | B | Anin | Red-team, A7, fairness | done |
| 4 | C | Dhea | Serving API/UI, fallback, final run | done |
| 4 | D | Lois | Variance, hallucination audit, laporan, demo | dalam proses |

Peran A dan D ditukar sejak Week 4 (A=Vio, D=Lois); path artefak lama tidak
di-rename agar tetap historis. Detail jam dan artefak per blok ada di
`docs/contribution_matrix.md`.

---

## 11. Kesimpulan

Sistem yang dibangun memenuhi rantai inti proyek: korpus nyata berlisensi,
benchmark beradjudikasi, retrieval yang terukur, verifier yang menahan jawaban
tidak berbukti, adapter LoRA yang dilaporkan jujur sebagai negative result, dan
guarded agent dengan tool authorization serta red-team yang menunjukkan
kebocoran turun dari 6 menjadi 0. Trade-off utamanya jelas: verifier dan agent
meningkatkan keamanan dengan biaya coverage dan latency.

Kualitas jawaban belum diukur secara manusia berskala besar; schema valid dan
"menjawab" tidak boleh dibaca sebagai "benar". Karena itu langkah berikutnya
adalah variance 7 config, hallucination audit 120 klaim, blind output review,
fairness final pada B5/B6, lalu demo dan tag final.

---

## Lampiran A - Daftar laporan sumber

| Topik | File |
| --- | --- |
| Overview proyek | `PROJECT_OVERVIEW.md` |
| Final run 115 | `reports/final_7x115.md` |
| Test-50 | `reports/final_test50.md` |
| B4 | `reports/b4_test50.md`, `b4_train65.md` |
| B5 | `reports/b5_test50.md`, `b5_train65.md`, `b5_answer_quality_test50.md` |
| B6/A5 | `docs/handoff/w4-a-b6.md`, `reports/a5_dev.md`, `a5_test20.md` |
| Serving | `reports/serving.md`, `docs/handoff/w4-c.md` |
| Red-team | `reports/redteam.md` |
| A7 | `reports/a7_dev.md`, `a7_final.md` |
| Fairness | `reports/fairness_audit.md`, `fairness_audit_b4r2.md` |
| Seed variance | `reports/seed_variance_test50.md` |
| Error taxonomy | `docs/error_taxonomy.md` |
| Indeks laporan | `reports/README.md` |

## Lampiran B - Tag penting

| Tag | Commit | Arti |
| --- | --- | --- |
| `w3-query-split` | `80a2e04` | Snapshot split 65/50 |
| `w3-config-frozen-r2` | `bd9f76e` | Config beku r2 (gate split, coverage 0,20) |
| `w3-test-s1` / `w3-gate3` | `fe9ccd6` | Test-50 seed 1 / Gate 3 |
| `w4-a-b6-config-frozen` | `1d039e2` | Config B6/A5 beku |
| `w4-b-frozen` | `9f4bb06` | Red-team, A7, fairness blok B |
