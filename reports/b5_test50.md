# B5 final - test-50 seed 1

- **Tanggal:** 2026-11-30
- **Owner:** D (Vio), Stage 4
- **Branch:** `feat/w3-d-stage4-vio`
- **Base:** tag `w3-config-frozen-r2` (commit `bd9f76e`), merge
  `origin/feat/w3-integration` sampai `5ddb1d9`
- **Config:** `configs/b5_final.yaml`
- **Config SHA-256:** `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47`
- **Adapter:** `train/adapter_v3` (lokal, gitignored)
- **Adapter SHA-256:** `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`
- **Dataset v3 SHA-256:** `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- **Query split:** `benchmark/queries_test.jsonl`, 50 query
  (easy 15 / multi-hop 11 / temporal 13 / no-evidence 11), qrels v2
- **Seed:** 1
- **Artefak:** `artifacts/runs/b5-test50-s1-vio/` (lokal, gitignored)

## Verifikasi sebelum run

- Config hash cocok dengan hash beku **`2ea650ff...`**.
- Adapter package diverifikasi ulang: 14/14 entri `SHA256SUMS.txt` cocok;
  `adapter_model.safetensors` cocok dengan **`44a1e6b9...`**.
- Dataset v3 cocok dengan **`cb051765...`**.
- NLI `cross-encoder/nli-deberta-v3-base` tersedia di cache HF.
- `uv run pytest -q` dan `uv run ruff check .` lulus sebelum run.

## Ringkasan overall

| Item | Nilai |
| --- | ---: |
| Query | 50 |
| Schema valid | 50 (1,0000) |
| Abstain | 42 (0,8400) |
| Latency p50 | 45.473,0 ms |
| Latency p95 | 110.683,7 ms |
| Latency mean | 54.032,9 ms |

Verifikasi:

| Item | Nilai |
| --- | ---: |
| Query dengan metadata verification | 16 |
| Klaim SUPPORTED | 8 |
| Klaim REFUTED | 8 |
| Klaim dropped | 12 |
| Query abstain karena verifikasi | 8 |

Alasan abstain: `not_specified` 28, `out_of_period` 9, `no_recipe` 5.
Tidak ada `format_error` di run ini.

## Per slice

| Slice | n | Schema valid | Abstain | R@10 | nDCG@10 | p50 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 9 (0,6000) | 0,4667 | 0,4204 | 53.278,2 |
| multi-hop | 11 | 11 | 11 (1,0000) | 0,4909 | 0,4004 | 33.762,2 |
| no-evidence | 11 | 11 | 11 (1,0000) | 0,0000 | 0,0000 | 44.261,9 |
| temporal | 13 | 13 | 11 (0,8462) | 0,2526 | 0,2314 | 70.463,8 |

## Perbandingan dengan B4

Pembanding B4 adalah run resmi Vio dengan config beku yang sama
(`artifacts/runs/b4-test50-s1-vio/`), bukan run lama Stage 3.

| Item | B4 | B5 |
| --- | ---: | ---: |
| Schema valid | 49 (0,9800) | **50 (1,0000)** |
| Abstain | 44 (0,8800) | **42 (0,8400)** |
| Klaim final | 6 | 8 |
| SUPPORTED / REFUTED / dropped | 6 / 14 / 32 | 8 / 8 / 12 |
| Query dengan verification | 31 | 16 |
| R@10 | **0,4897** | 0,4021 |
| nDCG@10 | **0,3883** | 0,3518 |
| Doc recall | **0,7308** | 0,6282 |
| Proxy false refusal (`relevance >= 1`) | 33/39 (0,8462) | 31/39 (0,7949) |
| No-evidence dijawab | 0/11 | 0/11 |
| p50 ms | 69.083,8 | **45.473,0** |

B5 menjawab 8 query: `q002`, `q008`, `q025`, `q026`, `q028`, `q031`, `q062`,
`q063`. B4 menjawab 6 query: `q008`, `q012`, `q017`, `q031`, `q035`, `q057`.

## Temuan dan known issues

- B5 menaikkan schema valid dan coverage (42 vs 44 abstain), tetapi retrieval
  B5 lebih rendah dari B4 (R@10 0,4021 vs 0,4897; doc recall 0,6282 vs 0,7308).
  Kenaikan coverage tidak otomatis berarti jawaban lebih benar.
- `q062` (temporal 1851 vs 1871) masih dijawab "both ... peel the apples".
  Ini residual yang sama dengan B4 era lama; verifier B5 tidak menangkapnya.
- `q063` dijawab `"Yes."` - schema valid, tetapi tidak informatif. Schema
  validity tidak menjamin kualitas jawaban.
- `q002` (easy) dijawab benar secara tekstual, tetapi bukti yang dipakai
  berasal dari passage 1796 yang sama.
- Spot-check 8 jawaban (`reports/b5_answer_quality_test50.md`): **4/8
  mengandung isi benar, 4/8 salah**. `q025` (20 menit) dijawab 5–10 menit
  karena gold di rank 7; `q026` (30–45 menit) dijawab "boil for two hours"
  karena gold tidak masuk top 10. Schema valid 8/8 tidak berarti 8 benar.
- Semua 11 query no-evidence tetap abstain; tidak ada false confident verdict
  no-evidence di run ini.
- B5 train-65 r2 sudah tersedia (lihat `reports/b5_train65.md`); run ini
  memakai gate split r2. Angka legacy tetap tidak dicampur dengan r2.
- Latensi antar-run tidak stabil karena mesin/beban. Jangan menafsirkan selisih
  p50 sebagai efek adapter.
- B5 tetap **kandidat / negative result**. Laporan ini tidak mengklaim adapter
  v3 memperbaiki kualitas jawaban.

## Artefak dan hash

| Artefak | SHA-256 |
| --- | --- |
| `results.jsonl` | `a3555be49ac0814e15ecf82866596348e92193653cd1b79207a5ce461897bd2b` |
| `summary.json` | `83418c543586356acbf3633ab79c637d64de57e02300adf947d807c53c29a655` |

## Reproduksi

```powershell
$env:OMP_NUM_THREADS='8'
uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-test50-s1-vio
```

## Guardrail

- Test-50 dijalankan **sekali** setelah `w3-config-frozen-r2`; tidak ada
  parameter, threshold, atau prompt yang diubah dari hasil test ini.
- Tidak ada test-50 tuning.
