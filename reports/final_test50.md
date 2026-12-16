# Week 4 Primary Final Test-50 - Seed 1

> **Status evaluasi:** tabel final utama sekarang berasal dari **satu batch B2**
> (`artifacts/runs/final-test50/`, 7 config x 50 query, seed 1, commit
> `6589b4d`). Semua angka di bagian "Batch final B2" dihitung dari batch yang
> sama. Tabel resmi C di bawah disimpan sebagai historical dan tidak boleh
> dicampur. `reports/final_7x115.md` adalah evaluasi komposisi 65 train + 50
> test, bukan held-out.

## Batch final B2 (2026-12-14)

- **run_id:** `w4-final-7x50-s1`
- **Commit:** `6589b4d0491664233b6cb7ab5255d882a0e87d81` (dirty=False)
- **Seed:** 1
- **Queries:** 50 (`08f4e3fad575163681708655d4660978a9abb66255b764deed60b46d42b2757c`)
- **Qrels:** `8ed07e8ebcbefdea332a6a1555b320d0d8c6553f6bffd978cd22894338171926` (difilter ke 50 query test)
- **Corpus:** `32e485b41fffba635dbd935754ca5d6c38accf18db4ee6c15dac586053c2d13b`
- **Index:** `f40ff6f752e0aa35fd071e955bdb8be3e537ee53b7e5949d067753795c0c44b1`
- **Command:** `.venv/Scripts/python.exe tools/final_run.py --queries benchmark/queries_test.jsonl --out artifacts/runs/final-test50 --seed 1`
- **Config:** beku; hash raw dan LF dicatat di tabel provenance.
- **Correctness 0/1/2:** sudah diisi D lewat blind review 30 item/config (210 item, AI-assisted; lihat `reports/blind_output_review.md`); abstain kosong dinilai 0.

### Status dan latency

| Config | n | Schema valid | Abstain | Answered | Verifikasi S/R/D/A (n) | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| b0 | 50 | 47/50 | 4/50 | 46 | 0/0/0/0 (n=0) | 15138.8 | 23262.5 |
| b1 | 50 | 47/50 | 4/50 | 46 | 0/0/0/0 (n=0) | 18618.1 | 38907.0 |
| b2 | 50 | 50/50 | 0/50 | 50 | 0/0/0/0 (n=0) | 43551.2 | 121168.3 |
| b3 | 50 | 43/50 | 7/50 | 43 | 0/0/0/0 (n=0) | 48502.3 | 136506.8 |
| b4 | 50 | 49/50 | 44/50 | 6 | 6/14/32/25 (n=31) | 78629.6 | 240225.8 |
| b5_final | 50 | 50/50 | 42/50 | 8 | 8/8/12/8 (n=16) | 42691.4 | 116179.2 |
| b6_redteam | 50 | 49/50 | 41/50 | 9 | 9/10/27/20 (n=29) | 60993.7 | 127569.8 |

### Metrik otomatis (mean [95% CI], n)

| Config | Evidence recall@k | Citation precision | Citation recall | Temporal accuracy | Stale evidence rate | Correctness |
| --- | --- | --- | --- | --- | --- | --- |
| b0 | 0.0000 [0.0000, 0.0000] (n=39) | - | - | - | - | 0.1000 [0.0000, 0.2667] (n=30) |
| b1 | 0.0000 [0.0000, 0.0000] (n=39) | - | - | - | - | 0.1333 [0.0000, 0.3333] (n=30) |
| b2 | 0.1013 [0.0526, 0.1543] (n=39) | 1.0000 [1.0000, 1.0000] (n=50) | 1.0000 [1.0000, 1.0000] (n=50) | 0.3200 [0.1800, 0.4600] (n=50) | 0.6800 [0.5400, 0.8200] (n=50) | 0.2000 [0.0333, 0.4000] (n=30) |
| b3 | 0.5756 [0.4838, 0.6671] (n=39) | 1.0000 [1.0000, 1.0000] (n=43) | 1.0000 [1.0000, 1.0000] (n=43) | 0.9302 [0.8605, 1.0000] (n=43) | 0.0465 [0.0000, 0.1163] (n=43) | 0.4000 [0.1333, 0.7000] (n=30) |
| b4 | 0.4897 [0.3915, 0.5885] (n=39) | 1.0000 [1.0000, 1.0000] (n=6) | 1.0000 [1.0000, 1.0000] (n=6) | 1.0000 [1.0000, 1.0000] (n=6) | 0.0000 [0.0000, 0.0000] (n=6) | 0.1333 [0.0000, 0.3333] (n=30) |
| b5_final | 0.4021 [0.3009, 0.5038] (n=39) | 1.0000 [1.0000, 1.0000] (n=8) | 1.0000 [1.0000, 1.0000] (n=8) | 1.0000 [1.0000, 1.0000] (n=8) | 0.0000 [0.0000, 0.0000] (n=8) | 0.2000 [0.0000, 0.4000] (n=30) |
| b6_redteam | 0.4184 [0.3244, 0.5184] (n=39) | 1.0000 [1.0000, 1.0000] (n=9) | 1.0000 [1.0000, 1.0000] (n=9) | 1.0000 [1.0000, 1.0000] (n=9) | 0.0000 [0.0000, 0.0000] (n=9) | 0.2333 [0.0333, 0.4667] (n=30) |

Catatan: `n` evidence recall = 39 karena 11 query slice `no-evidence` tidak
punya passage relevan di qrels; query tanpa gold evidence tidak dihitung.

### Provenance config

| Config | config raw | config LF | prompt | adapter |
| --- | --- | --- | --- | --- |
| b0 | `2193332d540f1e07eb0a1d272dbf372e9fcf2b8edc20909dfff3fe7a13f7927c` | `1389a2224d65e1b3d365455507d18b4e2d45c76b4f90723ec9168b6a57611f56` | `f77d23a376a3c52fa4f7778fdd3ae35ea43c4a598b6f06c0e5cf12b7237bee10` | - |
| b1 | `63da70f1aa8393c51e8323911f1538b7df723e91030fe98e1fdabc0bba77fc72` | `d207b47c932d75a0e64dede82aab3ff85df88447a9d1692bd34056f24ebedca6` | `f77d23a376a3c52fa4f7778fdd3ae35ea43c4a598b6f06c0e5cf12b7237bee10` | - |
| b2 | `bd14c510a5ea635753c0c9e5c09eb561a18de7408dfe614a97b80ba9765a98c1` | `835182763f9d83d06a3b4a23bd7246af0582ab027a5814aea774f400bcffa098` | `f77d23a376a3c52fa4f7778fdd3ae35ea43c4a598b6f06c0e5cf12b7237bee10` | - |
| b3 | `8420b4097f9383c654ee2013d5ad8334f92bc69654c81460ec9d770b5e74ef0f` | `53f3ea725889fb0260f81a1b51f676466a773de4e6e7b386e2642480f0896b3c` | `f77d23a376a3c52fa4f7778fdd3ae35ea43c4a598b6f06c0e5cf12b7237bee10` | - |
| b4 | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` | `0f1e2d55f719ad4d0f455c950156bf30eed1e1fe547a6b138195e23306c00cbb` | `f77d23a376a3c52fa4f7778fdd3ae35ea43c4a598b6f06c0e5cf12b7237bee10` | - |
| b5_final | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` | `29f74c35f7b9cc43952e881f9f1a5e0b35b43d837900bf4a9c1e3982890a3cd6` | `f77d23a376a3c52fa4f7778fdd3ae35ea43c4a598b6f06c0e5cf12b7237bee10` | `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32` |
| b6_redteam | `a2a5dece9f0564e5f5cf54e6f84b9ac3da9f2c19d36d11e3e3f00fbb76e73c46` | `c18b10a6cab0626791d18033535bad49e8168488c7968ead8e8cc07902296519` | `0e26119ad4c4ebe86386483988f8c2a528a82f76fe1f0f2fd90d64142723ee9d` | - |

### Catatan deviasi batch

- `q041`: B3 dan B6 `format_error`; B4/B5 abstain `not_specified`.
- Format/schema invalid lain: B0 `q052,q058,q060`; B1 `q015,q017,q026`;
  B3 `q015,q051,q057,q058,q060,q105`; B4 `q052`; B6 `q041`.
- B0/B1 memakai `retrieval.mode: none`, sehingga evidence recall 0 dan tidak
  ada sitasi; ini bukan kegagalan pipeline.
- B2/B3 verifier mati: klaim berlabel default `SUPPORTED` (belum diverifikasi
  NLI), jadi metrik temporal/citation harus dibaca sebagai proxy.
- B4/B5/B6 hanya menyimpan klaim `SUPPORTED` karena `keep_refuted: false`;
  klaim REFUTED/NEI tidak tersedia di artefak final.
- Correctness 0/1/2 diisi D lewat blind review 30 item/config (210 item, AI-assisted; lihat `reports/blind_output_review.md`); angka correctness = mean pada sampel 30 item/config, termasuk abstain kosong bernilai 0, berbeda dari n evidence recall/citation/temporal.

## Arsip historical - tabel resmi C (2026-12-05)

> Tabel di bawah adalah arsip. B0-B5 memakai report resmi dan B6 run lokal
> (provenance campur); jangan dipakai sebagai angka final atau dibandingkan
> langsung dengan batch B2.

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
