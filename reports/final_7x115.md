# Week 4 Composition Run 7×115 - Seed 1

> **Status evaluasi:** ini **bukan** tabel final held-out. `queries.jsonl` berisi
> 115 query = **65 train + 50 test**; B5 dilatih dari dokumen split train.
> Tabel final utama ada di [`final_test50.md`](final_test50.md). Gunakan angka
> 115 hanya untuk komposisi/dev dan jangan memakainya untuk tuning atau klaim
> final B5.

- **Tanggal:** 2026-12-06
- **Owner:** C (Dhea)
- **Branch:** `feat/w4-c-serving`
- **Git commit:** `c8983dc` (kode yang dijalankan, UI clean full-screen belum masuk commit ini)
- **Data:** `benchmark/queries.jsonl` (115 query: 65 train + 50 test)
- **Seed:** 1
- **Runner:** `uv run python tools/final_run.py --out artifacts/runs/final`
- **Manifest:** `artifacts/runs/final/manifest.json` (lokal, gitignored)
- **Durasi:** 05:33:41 → 19:31:50 = **13 jam 58 menit** (CPU, `OMP_NUM_THREADS=8`)

## Ringkasan

Semua 7 config dijalankan pada 115 query yang sama (komposisi train+test, bukan
held-out).

| Config | Schema valid | Abstain | Menjawab | Verifikasi | p50 (dtk) | p95 (dtk) | Mean (dtk) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 | 107/115 | 10 | 105 | — | 32,1 | 92,6 | 40,2 |
| B1 | 108/115 | 7 | 108 | — | 20,1 | 28,3 | 21,2 |
| B2 | 113/115 | 2 | 113 | — | 34,0 | 48,7 | 35,4 |
| B3 | 103/115 | 12 | 103 | — | 33,9 | 63,8 | 37,2 |
| B4 | 111/115 | 98 | 17 | 69 | 70,0 | 187,4 | 78,7 |
| B5 | 115/115 | 103 | 12 | 27 | 97,3 | 334,7 | 129,1 |
| B6 redteam | 112/115 | 99 | 16 | 58 | 68,6 | 219,5 | 91,8 |

Kolom **Menjawab** adalah jumlah respons yang tidak abstain, **bukan** jumlah
jawaban benar. B0-B3 tidak memakai verifier sehingga tidak punya angka
verifikasi.

## Verifikasi klaim (B4-B6)

| Config | Query diverifikasi | Supported | Refuted | Dropped | Verifikasi abstain |
| --- | ---: | ---: | ---: | ---: | ---: |
| B4 | 69 | 17 | 32 | 71 | 20 |
| B5 | 27 | 12 | 14 | 22 | 42 |
| B6 | 58 | 16 | 21 | 54 | 42 |

## Per slice (abstain / schema)

| Slice | n | B4 | B5 | B6 |
| --- | ---: | --- | --- | --- |
| easy | 35 | abstain 20 · schema 35 | abstain 27 · schema 35 | abstain 21 · schema 34 |
| multi-hop | 25 | abstain 24 · schema 21 | abstain 24 · schema 25 | abstain 23 · schema 23 |
| no-evidence | 25 | abstain 25 · schema 25 | abstain 25 · schema 25 | abstain 25 · schema 25 |
| temporal | 30 | abstain 29 · schema 30 | abstain 27 · schema 30 | abstain 30 · schema 30 |

Pola konsisten dengan desain: verifier membuat B4-B6 abstain hampir total di
`no-evidence`, dan multi-hop tetap paling mahal serta paling sering abstain.

## B6 agent

| Item | Nilai |
| --- | ---: |
| Query | 115 |
| Tool calls | 167 |
| Unsafe calls | 0 |
| Budget overruns | 0 |
| Mean tool correctness | 0,9748 |
| Verified | 112/115 |

## Query schema invalid

| Config | Jumlah | Query |
| --- | ---: | --- |
| B0 | 8 | lihat `results.jsonl` |
| B1 | 7 | lihat `results.jsonl` |
| B2 | 2 | lihat `results.jsonl` |
| B3 | 12 | lihat `results.jsonl` |
| B4 | 4 | lihat `results.jsonl` |
| B5 | 0 | — |
| B6 | 3 | `q024`, `q041`, `q046` |

`q041` adalah `format_error` yang sama seperti pada run test-50 sebelumnya.
`q024` dan `q046` baru muncul di split 115; keduanya `format_error`, bukan
kegagalan runner.

## Reproduksibilitas

`manifest.json` mencatat hash config (LF), results, summary, dan trace B6:

| Config | Config SHA-256 (LF) | Results SHA-256 | Summary SHA-256 |
| --- | --- | --- | --- |
| B0 | `1389a2224d65e1b3d365455507d18b4e2d45c76b4f90723ec9168b6a57611f56` | `d6c0d7c4084bc45d4fcba0f028d98e820533a01d5eebba1ad499666f2fe4f4fb` | `ae20f14825fe8c6d29e7ca2b906c94597f520e61869e6b96b2e4ec9ae3cce65f` |
| B1 | `d207b47c932d75a0e64dede82aab3ff85df88447a9d1692bd34056f24ebedca6` | `d1b9e34d8f096d6a66cb6ff2c5be0d0f27c38fe19d6a6bdb91927304c95ee73d` | `6d83a3620dcf2b96d43a4ac8fa8c91b58cfdaa3817925ca5ce388e168b4dc0ea` |
| B2 | `835182763f9d83d06a3b4a23bd7246af0582ab027a5814aea774f400bcffa098` | `67c77578c01bd34790585468cebf8995e608691157744c8e15b69b4a5f341cc7` | `101d177f00333195b62c107a5af1ec0872b75ccbe4f618b5ccf1fc06bb953577` |
| B3 | `53f3ea725889fb0260f81a1b51f676466a773de4e6e7b386e2642480f0896b3c` | `74ea6f081d42f8966bab27a4192915aef31c2857bf6859dd107e55454ae5844a` | `eb521669d5099dd178452b643492b305310321fc1d37ee836a842d073d9fd77b` |
| B4 | `0f1e2d55f719ad4d0f455c950156bf30eed1e1fe547a6b138195e23306c00cbb` | `364ac4a6b7c7a4a94f9f5ed75a7a5558df6d1733436335a2cdf1dabbc6951280` | `4f1a6fa333124d60766e2256b377b3ab843a9bd39e4ea074067b0d6c065870a2` |
| B5 | `29f74c35f7b9cc43952e881f9f1a5e0b35b43d837900bf4a9c1e3982890a3cd6` | `3b2b6568b24420d0749bfeb78d899107e896c530b4f56573a64997c720377ba8` | `e32389d0ee6ceb7b2fcd4d1cc3ea11459adb99d28abac4115215202304272eba` |
| B6 | `c18b10a6cab0626791d18033535bad49e8168488c7968ead8e8cc07902296519` | `db0635413374f8e6475472aff1e8d4c237315a88979dba7bf4a86c6b0ceedd60` | `3a30373c4240854cbd159b57d899ee8d04272c974148becc2f1c806776aa9541` |

Trace B6: `9eddd24c029a3a88e477ec69f8624fc697bf976bf48129d03a30b5463f19cec6`.

## Catatan

- **Deviasi rencana 7×115 sudah ditutup.** Sebelumnya hanya B6 × 50 yang punya
  artefak lokal; sekarang semua config punya hasil lokal pada 115 query.
- **Jangan tuning dari run ini.** Angka ini adalah evaluasi akhir, bukan bahan
  pemilihan parameter.
- **Menjawab ≠ benar.** Run ini tidak mengukur kebenaran jawaban; itu tetap
  tanggung jawab spot-check manual (`reports/b5_answer_quality_test50.md`).
- B5 abstain 103/115 dan hanya menjawab 12; angka ini tidak bisa dibandingkan
  langsung dengan B5 test-50 (abstain 42/50) karena split dan komposisi query
  berbeda.
- B6 p95 di run ini 219,5 dtk, lebih rendah dari 319,7 dtk pada test-50; sampel
  dan komposisi query berbeda, jadi bukan perbaikan performa.
- B0-B3 sengaja tidak memakai verifier; banyaknya jawaban bukan indikasi
  kualitas.
- Hasil OOD 1824 tidak berubah dan tetap memakai artefak terpisah
  (`reports/b5_ood1824.md`).
