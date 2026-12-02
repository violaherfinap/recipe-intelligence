# A6 - fixed vs adaptive retrieval, test-50 seed 1

- **Tanggal:** 2026-11-30
- **Owner:** D (Vio), Stage 4
- **Branch:** `feat/w3-d-stage4-vio`
- **Base:** tag `w3-config-frozen-r2` (commit `bd9f76e`), merge
  `origin/feat/w3-integration` sampai `5ddb1d9`
- **Query split:** `benchmark/queries_test.jsonl`, 50 query
  (easy 15 / multi-hop 11 / temporal 13 / no-evidence 11), qrels v2
- **Seed:** 1

## Definisi A6

A6 = fixed vs adaptive retrieval. Di repo ini satu-satunya mekanisme adaptif
adalah planner/subquery (`planner.enabled`), jadi definisi final:

| Kondisi | Config | SHA-256 | Perbedaan dari B4 |
| --- | --- | --- | --- |
| Adaptive | `configs/a6_adaptive.yaml` | `cfd7d9f921748ef386dfeb75703c0f8c2679c76c2cf9b4c7a2cf49b297c9ffcf` | **tidak ada** (identik dengan `b4.yaml`) |
| Fixed | `configs/a6_fixed.yaml` | `22e487fa7a636bf8d93c9091d5e32e3190a830e0dc0f39ab832e5c6fd05d7a89` | hanya `planner.enabled: false` |

Diff `a6_fixed` terhadap `b4.yaml` terverifikasi hanya pada `planner.enabled`.
`a6_adaptive` identik dengan `b4.yaml`; run adaptive dijalankan tetap untuk
memenuhi handoff. Metrik schema/abstain/verifikasi/retrieval dan himpunan
jawaban harus identik dengan B4; latensi tidak dibandingkan karena bergantung
pada beban mesin.

- **Artefak adaptive:** `artifacts/runs/a6-adaptive-test50-s1-vio/`
  (lokal, gitignored)
- **Artefak fixed:** `artifacts/runs/a6-fixed-test50-s1-vio/`
  (lokal, gitignored)

## Ringkasan overall

| Item | Adaptive (planner on) | Fixed (planner off) |
| --- | ---: | ---: |
| Query | 50 | 50 |
| Schema valid | 49 (0,9800) | 48 (0,9600) |
| Abstain | 44 (0,8800) | 43 (0,8600) |
| Klaim final | 6 | 7 |
| Query dengan verification | 31 | 29 |
| SUPPORTED / REFUTED / dropped | 6 / 14 / 32 | 7 / 9 / 23 |
| Query abstain karena verifikasi | 25 | 22 |
| p50 ms | 47.262,3 | **25.601,5** |
| p95 ms | 111.394,4 | 107.351,4 |
| Mean ms | 53.434,3 | 33.276,1 |

Alasan abstain:

| Alasan | Adaptive | Fixed |
| --- | ---: | ---: |
| `not_specified` | 43 | 41 |
| `format_error` | 1 (`q052`) | 2 (`q057`, `q060`) |

## Per slice

| Slice | n | Adaptive schema | Adaptive abstain | Fixed schema | Fixed abstain |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 10 (0,6667) | 15 | 8 (0,5333) |
| multi-hop | 11 | 10 | 10 (0,9091) | 9 | 11 (1,0000) |
| no-evidence | 11 | 11 | 11 (1,0000) | 11 | 11 (1,0000) |
| temporal | 13 | 13 | 13 (1,0000) | 13 | 13 (1,0000) |

## Retrieval dan jawaban

| Metrik | Adaptive | Fixed |
| --- | ---: | ---: |
| R@5 | 0,3333 | **0,3467** |
| R@10 | 0,4897 | **0,5171** |
| nDCG@10 | 0,3883 | **0,4097** |
| MRR@10 | 0,4439 | **0,4768** |

- Adaptive menjawab `q008`, `q012`, `q017`, `q031`, `q035`, `q057`.
- Fixed menjawab `q002`, `q008`, `q012`, `q027`, `q028`, `q031`, `q035`.
- Adaptive identik dengan B4 pada schema, abstain, verifikasi, retrieval, dan
  himpunan jawaban. Latensi tidak dibandingkan karena bergantung beban mesin.
  Ini bukti determinisme pipeline, bukan efek adaptive retrieval.
- Fixed lebih cepat di p50 (25,6 dtk vs 47,3 dtk) dan retrieval sedikit lebih
  baik, tetapi schema valid turun 1 dan ada 2 format error. Fixed juga menjawab
  `q027`/`q028` yang tidak dijawab adaptive, sementara adaptive menjawab
  `q017`/`q057`. Tidak ada label klaim manusia baru, jadi **jangan** menyimpulkan
  fixed lebih benar hanya dari angka ini.
- `q028` fixed dijawab "10-15 minutes"; ini kemungkinan salah/kurang tepat
  secara historis dan perlu audit manual sebelum diklaim benar.
- Semua 11 no-evidence abstain di kedua kondisi.

## Kesimpulan

A6 menunjukkan trade-off, bukan pemenang jelas. Adaptive (planner on) setara
dengan B4; fixed (planner off) lebih cepat dan retrieval sedikit lebih tinggi
pada R@10/nDCG/MRR, tetapi schema valid lebih rendah, ada format error
tambahan, dan potensi jawaban salah (`q028`). B4 tetap baseline utama.

## Known issues

- A6 adaptive = B4; jangan menghitung dua eksperimen independen.
- Perbedaan retrieval fixed kecil (R@10 +0,0274) dan subset query berbeda;
  tidak diuji signifikansinya.
- Tidak ada evaluasi klaim manusia baru untuk jawaban fixed.
- Latensi antar-run tidak stabil; p50 fixed yang lebih rendah bisa sebagian
  karena beban mesin.
- `format_error` fixed (`q057`, `q060`) adalah kegagalan schema, bukan
  kegagalan retrieval.

## Artefak dan hash

| Artefak | SHA-256 |
| --- | --- |
| Adaptive `results.jsonl` | `05b795047048c2547d27227f0563ce4c7615f4c065234748f477af0607a6ed26` |
| Adaptive `summary.json` | `622c39aac2580fcc9a13bc5136153d8a33453baee1514e72d5f9290ebf678022` |
| Fixed `results.jsonl` | `6a5eecfb3a7b957b19e7817c7d12f7a33f598cb707a801e88bd53f9fb44cf412` |
| Fixed `summary.json` | `1d8cbdd52409f276856b22eeef5188219764c4010fe06d2af4451adb7f44e21b` |

## Reproduksi

```powershell
$env:OMP_NUM_THREADS='8'

uv run python tools/run_config.py --config configs/a6_adaptive.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/a6-adaptive-test50-s1-vio

uv run python tools/run_config.py --config configs/a6_fixed.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/a6-fixed-test50-s1-vio
```

## Guardrail

- Definisi A6 dikunci sebelum run: adaptive = planner on, fixed = planner off.
- Test-50 dijalankan sekali per config setelah `w3-config-frozen-r2`.
- Tidak ada test-50 tuning.
