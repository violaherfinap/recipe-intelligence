# B4 final - test-50 seed 1

- **Tanggal:** 2026-11-26
- **Owner:** A (Lois)
- **Config:** `configs/b4.yaml`
- **Config freeze:** commit `a6b7a26`, tag `w3-config-frozen`
- **Data:** `benchmark/queries_test.jsonl` (50 query), qrels v2
- **Seed:** 1
- **Artefak:** `artifacts/runs/b4-test50-s1/` (lokal, gitignored)

## Freeze yang diuji

| Parameter | Nilai |
| --- | --- |
| Retrieval | `hybrid_rerank`, section, final_k 10, filter aktif |
| Planner | `llm`, maks. 3 subquery |
| Retry | maks. 2, `min_sufficiency` 0,35 |
| NLI | `cross-encoder/nli-deberta-v3-base`, threshold 0,5, `premise_context: true` |
| Sufficiency | aktif, tau **0,17** |
| Citation/temporal gate | aktif |
| `keep_refuted` | false |

## Ringkasan overall

| Item | Nilai |
| --- | ---: |
| Query | 50 |
| Schema valid | 49 (0,9800) |
| Abstain | 39 (0,7800) |
| Latency p50 | 43.441,1 ms |
| Latency p95 | 82.027,8 ms |
| Latency mean | 45.565,9 ms |

Verifikasi:

| Item | Nilai |
| --- | ---: |
| Query dengan metadata verification | 31 |
| Klaim SUPPORTED | 14 |
| Klaim REFUTED | 9 |
| Klaim dropped | 24 |
| Query abstain karena verifikasi | 20 |

## Per slice

| Slice | n | Schema valid | Abstain | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 10 (0,6667) | 39.596,6 | 68.094,6 |
| multi-hop | 11 | 10 | 8 (0,7273) | 45.173,4 | 130.330,9 |
| no-evidence | 11 | 11 | 10 (0,9091) | 22.563,8 | 169.964,3 |
| temporal | 13 | 13 | 11 (0,8462) | 50.074,6 | 59.289,9 |

## Kenapa abstain

| Sumber abstain | Jumlah |
| --- | ---: |
| Sufficiency `abstained=true` | 17 |
| Upstream/verifikasi (trigger `upstream_abstain`) | 39 total |
| `abstain_reason = not_specified` | 38 |
| `abstain_reason = format_error` | 1 |

Hanya 17 dari 39 abstain berasal dari tau sufficiency; sisanya dipicu
verifikasi NLI (`abstain_on_unsupported`) dan pembuangan klaim tanpa dukungan.
Artinya abstain tinggi di test-50 bukan efek tau saja.

## Jawaban yang tidak abstain

11 query menghasilkan jawaban: `q008`, `q012`, `q017`, `q031`, `q035`, `q051`,
`q057`, `q059`, `q062`, `q085`, `q099`.

- Klaim yang lolos semuanya `SUPPORTED` (14 klaim); tidak ada `REFUTED` yang
  dipertahankan karena `keep_refuted=false`.
- **Temuan penting:** `q099` (no-evidence) menghasilkan 3 klaim `SUPPORTED`.
  Ini false confident verdict pada slice no-evidence dan harus masuk audit E5/E7.
- `q062` (temporal, 1851 vs 1871 baked apples) dijawab "both ... peel the
  apples" padahal passage 1871 menyebut "wash, but do not pare them". Verifier
  tidak menangkap perbedaan ini; ini residual E3/E4 yang perlu diperiksa di A3.

## Perbandingan dengan baseline test-50

| Config | Schema rate | Abstain | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: |
| B3 | 0,8600 | 7 (0,1400) | 20.168,5 | 57.353,4 |
| B4 | 0,9800 | 39 (0,7800) | 43.441,1 | 82.027,8 |

B4 menaikkan schema validity tetapi jauh lebih konservatif (abstain 78%).
Jangan menyimpulkan kualitas akhir hanya dari schema validity; lihat juga
macro-F1 klaim, false refusal, dan false confident verdict.

## Guardrail

- Test-50 dijalankan **setelah** `w3-config-frozen`; tidak ada parameter yang
  dipilih dari hasil test ini.
- Tau 0,17 dan threshold NLI 0,5 berasal dari train-65 saja.
- Angka final ini dibekukan untuk perbandingan berikutnya; perubahan config
  setelah titik ini memerlukan tag baru.

## Reproduksi

```powershell
git switch -c feat/w3-a-calibration w3-config-frozen

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1
```

## Era r2 Stage 3 (2026-11-30)

- **Branch:** `feat/w3-integration` (merge Dhea `9a9b372` + Anin `18d4b1e`)
- **Config:** `configs/b4.yaml` (SHA-256
  `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1`)
  dengan `abstain.gate: split` + `abstain.coverage_threshold: 0.20`; tau 0,17
- **Config freeze:** commit `bd9f76e`, tag `w3-config-frozen-r2`
- **Data:** `benchmark/queries_test.jsonl` (50 query), qrels v2, seed 1
- **Artefak:** `artifacts/runs/b4-test50-s1-r2/` (lokal, gitignored)
  - `results.jsonl` SHA-256:
    `d1864151197ee56f826e81436145e72410f298801e3708763ee6a67009760dd9`
  - `summary.json` SHA-256:
    `438527a33c7c5cfad3f9814446e250d5c27c9e08e8629db71df908909aea4e98`

Test-50 r2 dijalankan **sekali** setelah freeze. Tidak ada parameter yang diubah
setelah hasil ini terlihat.

### Ringkasan overall

| Item | Era `w3-config-frozen` | Era r2 Stage 3 |
| --- | ---: | ---: |
| Query | 50 | 50 |
| Schema valid | 49 (0,9800) | 49 (0,9800) |
| Abstain | 39 (0,7800) | **44 (0,8800)** |
| Latency p50 | 43.441,1 ms | 44.767,4 ms |
| Latency p95 | 82.027,8 ms | 100.249,8 ms |
| Latency mean | 45.565,9 ms | 48.956,4 ms |

Verifikasi:

| Item | Era `w3-config-frozen` | Era r2 Stage 3 |
| --- | ---: | ---: |
| Query dengan metadata verification | 31 | 31 |
| Klaim SUPPORTED | 14 | 6 |
| Klaim REFUTED | 9 | 14 |
| Klaim dropped | 24 | 32 |
| Query abstain karena verifikasi | 20 | 25 |

### Per slice

| Slice | n | Schema valid | Abstain | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 10 (0,6667) | 41.109,1 | 81.257,0 |
| multi-hop | 11 | 10 | 10 (0,9091) | 49.337,0 | 159.593,1 |
| no-evidence | 11 | 11 | 11 (1,0000) | 22.457,7 | 154.902,9 |
| temporal | 13 | 13 | 13 (1,0000) | 53.892,8 | 64.423,5 |

### Sumber abstain

| Sumber | Jumlah |
| --- | ---: |
| Sufficiency `abstained=true` | 17 |
| Verifikasi NLI (`abstained`) | 25 |
| `format_error` | 1 |
| Generator abstain sendiri | 1 |
| **Total** | **44** |

`format_error` tetap satu (`q052`), sama seperti era sebelumnya.

### Jawaban yang tidak abstain

6 query: `q008`, `q012`, `q017`, `q031`, `q035`, `q057`.

Lima query berubah dari dijawab menjadi abstain, semuanya lewat verifikasi:
`q051`, `q059`, `q062`, `q085`, `q099`. Tidak ada query yang berubah dari
abstain menjadi dijawab.

Spot-check manual lima flip:

- `q051` dan `q059` (multi-hop): jawaban lama hanya potongan citation / fragmen
  dengan tanda kutip rusak, bukan jawaban lengkap; abstain dapat dibenarkan.
- `q062` (temporal): jawaban lama "both ... peel the apples" salah karena resep
  1871 menyebut "wash, but do not pare them"; verifikasi sekarang menjatuhkan
  klaim. Target fix Stage 3.4 tercapai.
- `q085` (temporal): jawaban lama hanya menjawab resep 1851, bukan perbandingan
  1851 vs 1871; abstain dapat dibenarkan.
- `q099` (no-evidence): 4 klaim lama (3 SUPPORTED) sekarang semuanya dropped;
  false confident verdict hilang. Target fix Stage 3.4 tercapai.

### False refusal (proxy)

Label answerable memakai `qrels.jsonl` `relevance >= 1`.

| Slice | Answerable | Abstain era lama | Abstain r2 | Proporsi r2 |
| --- | ---: | ---: | ---: | ---: |
| easy | 15 | 10 | 10 | 0,6667 |
| multi-hop | 11 | 8 | 10 | 0,9091 |
| temporal | 13 | 11 | 13 | 1,0000 |
| **Total answerable** | **39** | **29** | **33** | **0,8462** |

Proxy false refusal naik dari 0,7436 ke 0,8462. Kenaikan ini berasal dari lima
flip di atas; empat di antaranya answerable menurut qrels, tetapi jawaban lama
tidak lengkap/rusak, dan satu (`q099`) memang no-evidence. Karena itu proxy ini
tidak otomatis berarti refusal yang merugikan.

### Guardrail era ini

- Test-50 dijalankan setelah `w3-config-frozen-r2`; tidak ada tuning setelahnya.
- Hanya `abstain.gate` dan `abstain.coverage_threshold` yang berubah dari era
  lama; tau 0,17, NLI 0,5, dan `retry.min_sufficiency` 0,35 tetap.
- Angka era lama tetap disimpan di atas; jangan mencampur kedua era dalam satu
  tabel tanpa label.
- B5 test-50 belum dijalankan; B5 tetap kandidat dan memakai adapter v3.

### Reproduksi era r2

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1-r2
```

Verifikasi artefak:

```powershell
Get-FileHash artifacts/runs/b4-test50-s1-r2/results.jsonl -Algorithm SHA256
Get-FileHash artifacts/runs/b4-test50-s1-r2/summary.json -Algorithm SHA256
```
