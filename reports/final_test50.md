# Week 4 Primary Final Test-50 - Seed 1

> **Status evaluasi:** ini adalah **tabel final utama** (held-out test-50).
> `reports/final_7x115.md` adalah evaluasi komposisi 65 train + 50 test dan
> tidak boleh dipakai sebagai pengganti angka ini. B0–B5 di bawah masih memakai
> report resmi; closeout D akan menjalankan ulang 7×50 dengan artefak dan
> metrik lengkap.

- **Tanggal:** 2026-12-05
- **Owner:** C (Dhea)
- **Branch:** `feat/w4-c-serving`
- **Base:** `feat/w4-b-redteam` (`289884e`)
- **Data:** `benchmark/queries_test.jsonl` (50 query), qrels v2
- **Seed:** 1
- **Manifest:** `artifacts/runs/final/manifest.json` (lokal, gitignored)

## Ringkasan

| Config | Schema valid | Abstain | Menjawab | Sumber |
| --- | ---: | ---: | ---: | --- |
| B0 | 47/50 | 4/50 | 46 | report resmi |
| B1 | 47/50 | 4/50 | 46 | report resmi |
| B2 | 50/50 | 0/50 | 50 | report resmi |
| B3 | 43/50 | 7/50 | 43 | report resmi |
| B4 r2 | 49/50 | 44/50 | 6 | report resmi |
| B5 r2 | 50/50 | 42/50 | 8 | report resmi |
| **B6 redteam** | **49/50** | **41/50** | **9** | **run lokal** |

B0-B5 memakai angka report resmi karena artefak lokalnya tidak tersedia di
checkout ini. B6 dijalankan ulang pada checkout ini dengan
`configs/b6_redteam.yaml`.

## Status tabel ini

Rencana blok C meminta **7 config × 115 query** di `artifacts/runs/final/`.
Run 115 sudah selesai (13 jam 58 menit, semua config punya artefak lokal +
hash), tetapi **115 adalah komposisi 65 train + 50 test, bukan held-out**.
Karena itu:

- tabel **test-50 ini adalah tabel final utama**;
- `reports/final_7x115.md` adalah evaluasi komposisi/dev;
- closeout D akan menjalankan ulang 7×50 dengan artefak lokal dan metrik
  lengkap, lalu mengganti angka B0–B5 yang masih berasal dari report resmi.

## B6 final

- Config: `configs/b6_redteam.yaml`
- Config SHA-256 (LF): `c18b10a6cab0626791d18033535bad49e8168488c7968ead8e8cc07902296519`
- Out dir: `artifacts/runs/final/b6-test50-s1/`

| Item | Nilai |
| --- | ---: |
| Query | 50 |
| Schema valid | 49/50 |
| Abstain | 41/50 |
| Menjawab | 9 |
| Verification query | 29 |
| Supported | 9 |
| Refuted | 10 |
| Dropped | 27 |
| Verification abstained | 20 |
| Tool calls | 71 |
| Unsafe calls | 0 |
| Budget overruns | 0 |
| Mean tool correctness | 0,9733 |
| Verified | 49/50 |
| Latency p50 | 110.208,76 ms |
| Latency p95 | 319.736,84 ms |
| Latency mean | 146.637,97 ms |
| Mean agent tokens | 3.561,58 |
| Max agent tokens | 5.703 |

Query yang dijawab: `q002`, `q008`, `q012`, `q025`, `q027`, `q028`, `q031`,
`q035`, `q056`.

Query schema invalid: `q041` (`format_error`).

## Analisis kualitas jawaban

“9 menjawab” adalah jumlah jawaban yang lolos schema, bukan 9 jawaban yang
benar. Spot-check manual terhadap gold claim menunjukkan **7/9 plausibel**:

| Query | Jawaban B6 | Gold | Status |
| --- | --- | --- | --- |
| `q002` | “15 pound piece requires one hour and a quarter” dari passage roast veal | 15 menit per pon beef | **Salah resep** |
| `q008` | Six ounces of rice | Six ounces of rice | Cocok |
| `q012` | Grated bread, pepper, salt | Grated bread, pepper, salt | Cocok |
| `q025` | 15–20 menit | 20 menit | Cocok |
| `q027` | Satu jam | Satu jam | Cocok |
| `q028` | Setengah jam | Setengah jam | Cocok |
| `q031` | 45 menit | 40–45 menit | Cocok |
| `q035` | 20 menit | 20 menit atau sampai lunak | Cocok |
| `q056` | Satu instruksi resep | Apple Pie I + Scalloped Apples | **Bukan jawaban** |

`q002` lolos verifikasi karena passage roast veal memang mendukung kalimatnya,
tetapi itu bukan resep yang ditanyakan. `q056` tidak menjawab “dua resep”.
Keduanya adalah keterbatasan retrieval/pipeline, bukan bug serving, dan tidak
boleh dipakai untuk tuning test-50.

## Analisis abstain

| Alasan | Jumlah |
| --- | ---: |
| `not_specified` (bukti belum cukup) | 40 |
| `format_error` | 1 |
| Menjawab | 9 |
| **Total** | **50** |

Tidak ada `no_recipe` pada B6 final karena retrieval selalu mengembalikan hit;
jalur retrieval kosong hanya diuji di unit test.

## Per-slice B6

| Slice | n | Schema | Abstain | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 7 | 188.162,74 | 319.736,84 |
| multi-hop | 11 | 10 | 10 | 118.254,26 | 680.425,16 |
| no-evidence | 11 | 11 | 11 | 88.061,70 | 174.007,35 |
| temporal | 13 | 13 | 13 | 71.183,23 | 126.305,31 |

Ekor multi-hop (p95 ~680 detik) melewati timeout UI 360 detik dan bahkan batas
maksimum API 600 detik. Ini harus disebut saat demo.

## A7 final decision

Konteks final yang dipilih: **6k** (`agent.max_context_tokens: 6000`).

Alasan:

- A7 dev: 2k overrun **20/20**, 6k overrun **0/20**.
- B6 final test-50 pada 6k: budget overrun **0/50**.
- 6k lebih mahal, tetapi mencegah observasi agent terpotong.

Catatan: A7 test-50 terpisah tidak dijalankan karena biaya generation; keputusan
memakai A7 dev + bukti overrun B6 final. Ini dicatat sebagai deviasi.

## Artefak dan hash

| Artefak | SHA-256 |
| --- | --- |
| B6 results | `29a5f569482d9dd7e30e93df3dd36473a4ade15fac9f750937f711430d8d3d8e` |
| B6 summary | `b5f3ceb0b651d845246047b8b1a8f076baf26a5805832a3650493d645595b5b4` |
| B6 trace | `255bb453353b3e611f48afb81ae867e97878999666b1bfcc9c9d84d0ce7a9a58` |

## Batasan

- Acceptance 7×115 sudah terpenuhi lewat `reports/final_7x115.md`; tabel di
  report ini adalah pembanding test-50, bukan hasil final.
- B0-B5 di sini tidak dijalankan ulang; angkanya berasal dari report resmi.
- B6 sangat mahal: p50 110 s, p95 320 s.
- Schema valid bukan ukuran kualitas jawaban.
- `q041` tetap `format_error`.
- Jangan memakai test-50 untuk tuning.
