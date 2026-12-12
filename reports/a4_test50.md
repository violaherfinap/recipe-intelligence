# A4 - efek adapter v3 pada B4, test-50 seed 1

- **Tanggal:** 2026-11-30
- **Owner:** D (Vio), Stage 4
- **Branch:** `feat/w3-d-stage4-vio`
- **Base:** tag `w3-config-frozen-r2` (commit `bd9f76e`), merge
  `origin/feat/w3-integration` sampai `5ddb1d9`
- **Query split:** `benchmark/queries_test.jsonl`, 50 query
  (easy 15 / multi-hop 11 / temporal 13 / no-evidence 11), qrels v2
- **Seed:** 1

## Keputusan config

A4 = efek adapter pada B4. Di repo ini `configs/b5_final.yaml` adalah B4 +
adapter v3; diff terhadap `b4.yaml` hanya `model.adapter`.

Sesuai handoff, A4 memakai config yang sama dengan B5. Karena itu **tidak ada
run test-50 duplikat**: laporan ini memakai artefak B5 dan menyatakan eksplisit
bahwa A4 dan B5 memakai config identik.

| Item | Nilai |
| --- | --- |
| Config | `configs/b5_final.yaml` |
| Config SHA-256 | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` |
| Adapter | `train/adapter_v3` |
| Adapter SHA-256 | `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32` |
| Dataset v3 SHA-256 | `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0` |
| Artefak | `artifacts/runs/b5-test50-s1-vio/` (lokal, gitignored) |

## Ringkasan overall (B4 vs B4 + adapter)

| Item | B4 | B4 + adapter v3 (B5) |
| --- | ---: | ---: |
| Query | 50 | 50 |
| Schema valid | 49 (0,9800) | **50 (1,0000)** |
| Abstain | 44 (0,8800) | **42 (0,8400)** |
| Klaim final | 6 | 8 |
| Query dengan verification | 31 | 16 |
| SUPPORTED / REFUTED / dropped | 6 / 14 / 32 | 8 / 8 / 12 |
| Query abstain karena verifikasi | 25 | 8 |
| p50 ms | 69.083,8 | **45.473,0** |
| p95 ms | 148.910,9 | **110.683,7** |

## Per slice

| Slice | n | B4 schema | B4 abstain | B5 schema | B5 abstain |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 10 (0,6667) | 15 | 9 (0,6000) |
| multi-hop | 11 | 10 | 10 (0,9091) | 11 | 11 (1,0000) |
| no-evidence | 11 | 11 | 11 (1,0000) | 11 | 11 (1,0000) |
| temporal | 13 | 13 | 13 (1,0000) | 13 | 11 (0,8462) |

## Efek adapter

- Adapter menaikkan schema valid 49 -> 50 dan menurunkan abstain 44 -> 42.
  Dua query tambahan dijawab, tetapi himpunan jawaban berubah: B4 menjawab
  `q008`, `q012`, `q017`, `q031`, `q035`, `q057`; B5 menjawab `q002`, `q008`,
  `q025`, `q026`, `q028`, `q031`, `q062`, `q063`.
- Adapter menurunkan kualitas retrieval efektif: R@10 0,4897 -> 0,4021,
  nDCG@10 0,3883 -> 0,3518, doc recall 0,7308 -> 0,6282. Artinya jawaban
  tambahan tidak berasal dari retrieval yang lebih baik.
- Proxy false refusal turun 33/39 -> 31/39, tetapi ini karena lebih banyak
  jawaban, bukan karena jawaban lebih benar.
- Semua 11 query no-evidence tetap abstain. Tidak ada false confident verdict
  no-evidence.
- `q062` masih salah ("both ... peel the apples"); `q063` dijawab `"Yes."`
  yang tidak informatif. Schema valid tidak menjamin kualitas.

## Kesimpulan

A4 tidak memberikan bukti bahwa adapter v3 memperbaiki kualitas jawaban.
Yang terlihat di test-50 adalah kenaikan schema validity dan coverage, disertai
penurunan retrieval dan residual temporal yang sama. B5/A4 tetap
**kandidat / negative result**; B4 tetap baseline utama.

## Known issues

- A4 dan B5 identik; jangan menghitungnya sebagai dua eksperimen independen.
- B5 train-65 r2 sudah tersedia; angka legacy tidak dicampur dengan test-50 r2.
- Tidak ada label klaim manusia baru untuk jawaban B5; penilaian benar/salah
  di atas hanya untuk kasus yang bisa dibaca langsung dari teks.
- Latensi antar-run tidak stabil.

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

Tidak ada run A4 terpisah; hash di atas adalah artefak B5 yang dipakai ulang.

## Guardrail

- Test-50 dijalankan sekali setelah `w3-config-frozen-r2`; tidak ada parameter
  yang dipilih dari hasil test-50.
- Tidak ada test-50 tuning.
