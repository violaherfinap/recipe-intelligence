# B4 train-65 - semua era

- **Tanggal:** 2026-11-28
- **Owner report:** B (Anin)
- **Owner run:** A (Lois), 2026-11-28
- **Config:** `configs/b4.yaml` (frozen)
- **Config freeze:** commit `a6b7a26`, tag `w3-config-frozen`
- **Config SHA-256 (era `03cf7e5`):** `57339e7b6b4a9d06630f26d7485d80d7fc2e5469c1fe5ab35831b240029c6a44`
- **Data:** `benchmark/queries_train.jsonl` (65 query), qrels v2
- **Seed:** 1
- **Artefak:** `artifacts/runs/b4-train65-s1/` (lokal, gitignored)
  - `results.jsonl` SHA-256: `8db0f7dc3132dacceb1ee7dbdaf429e92a06e329617e60024d49cb99d28a299c`
  - `summary.json` SHA-256: `07bfe0fa9a455f842b673f31a7eaeecf552082a9eb4acceb3e6f1e8012e64fee`

Report ini ditulis dari artefak run A; tidak ada run duplikat. Angka train-65
adalah angka split kalibrasi, bukan angka final test. Satu file ini memuat
semua era yang diminta handoff Stage 2; angka antar-era tidak boleh dicampur.

## Daftar era

| Era | Sumber | Artefak | Status |
| --- | --- | --- | --- |
| `03cf7e5` | `configs/b4.yaml` freeze `w3-config-frozen` | `artifacts/runs/b4-train65-s1` | baseline awal |
| verifier-only Stage 2 | `configs/b4.yaml` (`gate: legacy`, tau 0,17) | `artifacts/runs/b4-train65-stage2-verifier` | fix verifier |
| r2 Stage 3 | config r2 + tag `w3-config-frozen-r2` | belum ada | placeholder A |

## Era 03cf7e5 - B4 final seed 1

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
| Query | 65 |
| Schema valid | 61 (0,9385) |
| Abstain | 48 (0,7385) |
| Latency p50 | 40.081,7 ms |
| Latency p95 | 128.439,7 ms |
| Latency mean | 45.914,2 ms |

Verifikasi:

| Item | Nilai |
| --- | ---: |
| Query dengan metadata verification | 38 |
| Klaim SUPPORTED | 17 |
| Klaim REFUTED | 12 |
| Klaim dropped | 33 |
| Query abstain karena verifikasi | 21 |

## Per slice

| Slice | n | Schema valid | Abstain | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 20 | 20 | 8 (0,4000) | 42.588,6 | 72.420,5 |
| multi-hop | 14 | 11 | 13 (0,9286) | 42.716,0 | 128.911,9 |
| no-evidence | 14 | 13 | 14 (1,0000) | 20.795,9 | 43.636,3 |
| temporal | 17 | 17 | 13 (0,7647) | 41.809,3 | 64.147,5 |

## Sumber abstain

| Sumber | Jumlah |
| --- | ---: |
| Sufficiency `abstained=true` | 22 |
| Verifikasi NLI (`abstained`) | 21 |
| `format_error` | 4 |
| Generator abstain sendiri | 1 |
| **Total** | **48** |

Rincian per slice:

| Slice | Dijawab | Sufficiency | Verifikasi | format_error | Generator |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 12 | 1 | 6 | 0 | 1 |
| multi-hop | 1 | 2 | 8 | 3 | 0 |
| no-evidence | 0 | 12 | 1 | 1 | 0 |
| temporal | 4 | 7 | 6 | 0 | 0 |

Di train-65 sufficiency menangkap 12 dari 14 query no-evidence. Satu query
abstain karena generator sendiri (`q014`), tanpa verifikasi.

## Jawaban yang tidak abstain

17 query: `q003`, `q009`, `q010`, `q013`, `q016`, `q020`, `q021`, `q023`,
`q024`, `q029`, `q032`, `q034`, `q044`, `q070`, `q083`, `q086`, `q090`.

## False refusal (proxy)

Label answerable memakai `qrels.jsonl` `relevance >= 1`, bukan verdict klaim.

| Slice | Answerable | Abstain | Proporsi |
| --- | ---: | ---: | ---: |
| easy | 20 | 8 | 0,4000 |
| multi-hop | 14 | 13 | 0,9286 |
| temporal | 17 | 13 | 0,7647 |
| **Total answerable** | **51** | **34** | **0,6667** |

Semua 14 query no-evidence abstain (1,0000). Jadi 34 dari 51 query yang punya
passage relevan tetap tidak dijawab. Ini batas atas false refusal, karena
`relevance >= 1` tidak menjamin jawaban numerik tersedia untuk pertanyaan.

## Perbandingan train-65 vs test-50

Kedua kolom adalah hasil `configs/b4.yaml` pada dua split berbeda. Train-65
dipakai untuk kalibrasi tau/NLI; test-50 tidak dipakai memilih parameter.

| Metrik | Train-65 (n=65) | Test-50 (n=50) |
| --- | ---: | ---: |
| Schema valid | 0,9385 | 0,9800 |
| Abstain | 0,7385 | 0,7800 |
| Abstain dari sufficiency | 22 dari 48 | 17 dari 39 |
| Latency p50 | 40.081,7 ms | 43.441,1 ms |

Selisih abstain +4,2 poin dan schema valid +4,2 poin. Over-abstain muncul di
kedua split, jadi bukan efek test-50.

## Batasan

- `relevance >= 1` adalah proxy answerable, bukan label verdict klaim.
- 4 `format_error` tidak dianalisis lebih jauh di report ini.
- Angka train-65 tidak boleh dipakai sebagai angka final atau untuk memilih
  parameter test-50.
- Analisis penyebab abstain ada di `reports/verifier_audit.md`, bukan di sini.

## Reproduksi

```powershell
git switch -c feat/w3-b-b4-train65 w3-config-frozen

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-s1
```

Verifikasi artefak:

```powershell
Get-FileHash artifacts/runs/b4-train65-s1/results.jsonl -Algorithm SHA256
Get-FileHash artifacts/runs/b4-train65-s1/summary.json -Algorithm SHA256
```

## Guardrail

- Tidak ada parameter yang dipilih dari angka di report ini.
- Config, thresholds, dan seed sama dengan `w3-config-frozen`.
- Passage test tidak dipakai; report ini hanya membaca query train-65.

## Era verifier-only Stage 2

- **Tanggal:** 2026-11-30
- **Branch:** `feat/w3-b-stage2-anin` (base `a129e30` + `03cf7e5..780a110`)
- **Config:** `configs/b4.yaml` (SHA-256 `57339e7b...`, tidak diubah)
  dengan `abstain.gate: legacy` eksplisit + tau 0,17
- **Artefak:** `artifacts/runs/b4-train65-stage2-verifier/` (lokal, gitignored)
  - `results.jsonl` SHA-256:
    `9c0f076331e3a80775412bfdc6e031e35b0280718e1eb266cde9dff3519420d8`
  - `summary.json` SHA-256:
    `2d43453ac60774a4ca742322064c09721d2d975c34de68c076bc6e0632aa1e97`
- **Seed:** 1; 65 query train, tanpa test-50.

Run ini adalah **matched verifier-only**: hanya fix verifier Stage 2 yang
berbeda dari era `03cf7e5`; tau, gate, NLI threshold, retriever, dan prompt
sama.

### Ringkasan overall

| Item | Era `03cf7e5` | Stage 2 verifier-only |
| --- | ---: | ---: |
| Query | 65 | 65 |
| Schema valid | 61 (0,9385) | 61 (0,9385) |
| Abstain | 48 (0,7385) | **54 (0,8308)** |
| Latency p50 | 40.081,7 ms | 28.211,2 ms |
| Latency p95 | 128.439,7 ms | 71.855,9 ms |
| Latency mean | 45.914,2 ms | 33.631,5 ms |

Verifikasi:

| Item | Era `03cf7e5` | Stage 2 verifier-only |
| --- | ---: | ---: |
| Query dengan metadata verification | 38 | 38 |
| Klaim SUPPORTED | 17 | 11 |
| Klaim REFUTED | 12 | 18 |
| Klaim dropped | 33 | 39 |
| Query abstain karena verifikasi | 21 | 27 |

### Per slice

| Slice | n | Schema valid | Abstain | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 20 | 20 | 10 (0,5000) | 37.343,0 | 66.085,5 |
| multi-hop | 14 | 11 | 14 (1,0000) | 28.211,2 | 73.667,5 |
| no-evidence | 14 | 13 | 14 (1,0000) | 13.867,9 | 23.730,2 |
| temporal | 17 | 17 | 16 (0,9412) | 29.464,7 | 54.195,0 |

### Sumber abstain

| Sumber | Jumlah |
| --- | ---: |
| Sufficiency `abstained=true` | 22 |
| Verifikasi NLI (`abstained`) | 27 |
| `format_error` | 4 |
| Generator abstain sendiri | 1 |
| **Total** | **54** |

Per slice:

| Slice | Dijawab | Sufficiency | Verifikasi | format_error | Generator |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 10 | 1 | 8 | 0 | 1 |
| multi-hop | 0 | 2 | 9 | 3 | 0 |
| no-evidence | 0 | 12 | 1 | 1 | 0 |
| temporal | 1 | 7 | 9 | 0 | 0 |

### Jawaban yang tidak abstain

11 query: `q010`, `q013`, `q016`, `q020`, `q021`, `q023`, `q024`, `q029`,
`q032`, `q034`, `q083`.

6 query berubah dari dijawab menjadi abstain: `q003`, `q009`, `q044`, `q070`,
`q086`, `q090`. Tidak ada query yang berubah dari abstain menjadi dijawab.

### False refusal (proxy)

Label answerable memakai `qrels.jsonl` `relevance >= 1`.

| Slice | Answerable | Abstain | Proporsi |
| --- | ---: | ---: | ---: |
| easy | 20 | 10 | 0,5000 |
| multi-hop | 14 | 14 | 1,0000 |
| temporal | 17 | 16 | 0,9412 |
| **Total answerable** | **51** | **40** | **0,7843** |

Semua 14 query no-evidence abstain (1,0000). Presisi jawaban ketat 9/11
(perhitungan manual per query ada di
[`verifier_fix_train65.md`](verifier_fix_train65.md)).

### Reproduksi

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-stage2-verifier
```

### Guardrail era ini

- `configs/b4.yaml`, tau 0,17, dan NLI threshold 0,5 tidak diubah.
- `abstain.gate` tetap `legacy`; `split` hanya usulan untuk ACC A.
- Tidak ada query test-50 yang dibaca.

## Era r2 Stage 3

- **Tanggal:** 2026-11-30
- **Branch:** `feat/w3-integration` (merge Dhea `9a9b372` + Anin `18d4b1e`)
- **Config:** `configs/b4.yaml` (SHA-256
  `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1`)
  dengan `abstain.gate: split` + `abstain.coverage_threshold: 0.20`; tau 0,17
- **Config freeze:** commit r2, tag `w3-config-frozen-r2`
- **Data:** `benchmark/queries_train.jsonl` (65 query), seed 1
- **Artefak:** `artifacts/runs/b4-train65-s1-r2/` (lokal, gitignored)
  - `results.jsonl` SHA-256:
    `18d2e0b1bd2552a4e5e309242f1c6e5b3493a4b71d4439674d63c43f6ba52382`
  - `summary.json` SHA-256:
    `2ad0a6076160850ec77500c6b5909bea8291b1fc51ff4da3d5e655b3a567f3a1`

Satu-satunya perubahan perilaku dari verifier-only Stage 2 adalah gate sufficiency
`legacy` -> `split` (coverage 0,20). Retry `min_sufficiency` tetap 0,35; alignment
ke 0,17 tetap ditunda.

### Ringkasan overall

| Item | Verifier-only Stage 2 | r2 Stage 3 |
| --- | ---: | ---: |
| Query | 65 | 65 |
| Schema valid | 61 (0,9385) | **62 (0,9538)** |
| Abstain | 54 (0,8308) | 54 (0,8308) |
| Latency p50 | 28.211,2 ms | 57.171,1 ms |
| Latency p95 | 71.855,9 ms | 128.751,6 ms |
| Latency mean | 33.631,5 ms | 64.426,8 ms |

Latensi r2 lebih tinggi dari run Stage 2, tetapi jumlah retry identik (89) dan
himpunan jawaban identik. Selisih ini berasal dari mesin/beban run, bukan dari
gate split; jangan bandingkan latensi antar-era secara ketat.

Verifikasi:

| Item | Verifier-only Stage 2 | r2 Stage 3 |
| --- | ---: | ---: |
| Query dengan metadata verification | 38 | 38 |
| Klaim SUPPORTED | 11 | 11 |
| Klaim REFUTED | 18 | 18 |
| Klaim dropped | 39 | 39 |
| Query abstain karena verifikasi | 27 | 27 |

### Per slice

| Slice | n | Schema valid | Abstain | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 20 | 20 | 10 (0,5000) | 59.471,6 | 86.939,8 |
| multi-hop | 14 | 11 | 14 (1,0000) | 61.166,1 | 174.786,0 |
| no-evidence | 14 | 14 | 14 (1,0000) | 31.708,6 | 43.146,9 |
| temporal | 17 | 17 | 16 (0,9412) | 69.250,5 | 123.819,8 |

### Sumber abstain

| Sumber | Jumlah |
| --- | ---: |
| Sufficiency `abstained=true` | 23 |
| Verifikasi NLI (`abstained`) | 27 |
| `format_error` | 3 |
| Generator abstain sendiri | 1 |
| **Total** | **54** |

Per slice:

| Slice | Dijawab | Sufficiency | Verifikasi | format_error | Generator |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 10 | 1 | 8 | 0 | 1 |
| multi-hop | 0 | 2 | 9 | 3 | 0 |
| no-evidence | 0 | 13 | 1 | 0 | 0 |
| temporal | 1 | 7 | 9 | 0 | 0 |

`q101` berpindah dari `format_error` (era Stage 2) menjadi abstain sufficiency
dengan alasan `not_specified` (coverage 0,000), sehingga schema valid naik
61 -> 62 tanpa menambah abstain.

### Jawaban yang tidak abstain

11 query: `q010`, `q013`, `q016`, `q020`, `q021`, `q023`, `q024`, `q029`,
`q032`, `q034`, `q083`.

Dibanding era `03cf7e5`, 6 query berubah dari dijawab menjadi abstain:
`q003`, `q009`, `q044`, `q070`, `q086`, `q090`. Tidak ada query yang berubah
dari abstain menjadi dijawab. Dibanding verifier-only Stage 2, tidak ada
perubahan status abstain; hanya `q101` yang berubah schema valid.

### False refusal (proxy)

Label answerable memakai `qrels.jsonl` `relevance >= 1`.

| Slice | Answerable | Abstain | Proporsi |
| --- | ---: | ---: | ---: |
| easy | 20 | 10 | 0,5000 |
| multi-hop | 14 | 14 | 1,0000 |
| temporal | 17 | 16 | 0,9412 |
| **Total answerable** | **51** | **40** | **0,7843** |

Semua 14 query no-evidence abstain (1,0000). Presisi jawaban ketat 9/11, sama
dengan verifier-only Stage 2 karena himpunan jawaban identik.

### Reproduksi

```powershell
uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-train65-s1-r2
```

Verifikasi artefak:

```powershell
Get-FileHash artifacts/runs/b4-train65-s1-r2/results.jsonl -Algorithm SHA256
Get-FileHash artifacts/runs/b4-train65-s1-r2/summary.json -Algorithm SHA256
```

### Guardrail era ini

- `configs/b4.yaml` hanya berubah pada `abstain.gate` dan
  `abstain.coverage_threshold`; tau 0,17 dan NLI threshold 0,5 tetap.
- `retry.min_sufficiency` tetap 0,35 (alignment ditunda).
- Tidak ada query test-50 yang dibaca atau dipakai memilih parameter.
- Angka train-65 tetap angka kalibrasi, bukan angka final.
