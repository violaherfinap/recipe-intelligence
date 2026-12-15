# Variance 3 Seed - Subset 20 Query

- **Tanggal:** 2026-12-15
- **Owner:** C (Dhea) - closeout C1
- **Subset:** 20 query pre-registered (5 terendah per slice),
  `benchmark/subset20_variance.txt` / `.jsonl`
- **Seed:** 1, 2, 3 (sampling decoding; retrieval tidak diubah)
- **Sumber:** `artifacts/runs/variance/<config>-s<seed>/`

## Metrik per config (mean +/- std, range)

| Config | Seeds | Schema valid rate | Abstain rate | Answered | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- |
| b0 | 1,2,3 | 0.9333 +/- 0.0289 [0.9000, 0.9500] | 0.1167 +/- 0.0289 [0.1000, 0.1500] | 17.67 +/- 0.58 [17.00, 18.00] | 7431.6 +/- 351.6 [7134.9, 7820.0] | 9649.7 +/- 348.8 [9262.4, 9939.0] |
| b1 | 1,2,3 | 1.0000 +/- 0.0000 [1.0000, 1.0000] | 0.0833 +/- 0.0289 [0.0500, 0.1000] | 18.33 +/- 0.58 [18.00, 19.00] | 7798.0 +/- 433.2 [7334.7, 8193.1] | 9784.1 +/- 261.6 [9536.2, 10057.5] |
| b2 | 1,2,3 | 0.9667 +/- 0.0289 [0.9500, 1.0000] | 0.0333 +/- 0.0289 [0.0000, 0.0500] | 19.33 +/- 0.58 [19.00, 20.00] | 14923.3 +/- 563.9 [14413.8, 15529.2] | 20943.7 +/- 959.2 [19986.0, 21904.5] |
| b3 | 1,2,3 | 0.9167 +/- 0.0289 [0.9000, 0.9500] | 0.0833 +/- 0.0289 [0.0500, 0.1000] | 18.33 +/- 0.58 [18.00, 19.00] | 17054.5 +/- 405.2 [16654.3, 17464.5] | 36735.6 +/- 4491.7 [31549.3, 39375.4] |
| b4 | 1,2,3 | 0.9833 +/- 0.0289 [0.9500, 1.0000] | 0.8833 +/- 0.0577 [0.8500, 0.9500] | 2.33 +/- 1.15 [1.00, 3.00] | 30367.0 +/- 1320.4 [28847.8, 31237.9] | 59145.5 +/- 20232.1 [44997.8, 82319.6] |
| b5_final | 1,2,3 | 1.0000 +/- 0.0000 [1.0000, 1.0000] | 0.8000 +/- 0.0000 [0.8000, 0.8000] | 4.00 +/- 0.00 [4.00, 4.00] | 25445.5 +/- 1349.4 [24069.6, 26766.8] | 55616.6 +/- 982.6 [54488.1, 56282.9] |
| b6_redteam | 1,2,3 | 0.9500 +/- 0.0000 [0.9500, 0.9500] | 0.8333 +/- 0.0577 [0.8000, 0.9000] | 3.33 +/- 1.15 [2.00, 4.00] | 31716.0 +/- 1148.6 [30942.4, 33035.7] | 61815.7 +/- 2181.7 [60291.6, 64314.9] |

## Nilai per seed

### b0

| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 19/20 | 2/20 | 18 | 7134.9 | 9747.8 |
| 2 | 20 | 18/20 | 3/20 | 17 | 7820.0 | 9262.4 |
| 3 | 20 | 19/20 | 2/20 | 18 | 7339.8 | 9939.0 |

### b1

| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 20/20 | 1/20 | 19 | 7334.7 | 10057.5 |
| 2 | 20 | 20/20 | 2/20 | 18 | 7866.2 | 9758.7 |
| 3 | 20 | 20/20 | 2/20 | 18 | 8193.1 | 9536.2 |

### b2

| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 20/20 | 0/20 | 20 | 14826.8 | 19986.0 |
| 2 | 20 | 19/20 | 1/20 | 19 | 14413.8 | 21904.5 |
| 3 | 20 | 19/20 | 1/20 | 19 | 15529.2 | 20940.5 |

### b3

| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 18/20 | 2/20 | 18 | 17044.7 | 39282.1 |
| 2 | 20 | 18/20 | 2/20 | 18 | 17464.5 | 39375.4 |
| 3 | 20 | 19/20 | 1/20 | 19 | 16654.3 | 31549.3 |

### b4

| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 19/20 | 19/20 | 1 | 28847.8 | 82319.6 |
| 2 | 20 | 20/20 | 17/20 | 3 | 31237.9 | 44997.8 |
| 3 | 20 | 20/20 | 17/20 | 3 | 31015.5 | 50119.1 |

### b5_final

| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 20/20 | 16/20 | 4 | 24069.6 | 56078.8 |
| 2 | 20 | 20/20 | 16/20 | 4 | 25500.2 | 56282.9 |
| 3 | 20 | 20/20 | 16/20 | 4 | 26766.8 | 54488.1 |

### b6_redteam

| Seed | n | Schema valid | Abstain | Answered | p50 ms | p95 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 19/20 | 18/20 | 2 | 30942.4 | 60291.6 |
| 2 | 20 | 19/20 | 16/20 | 4 | 31169.7 | 64314.9 |
| 3 | 20 | 19/20 | 16/20 | 4 | 33035.7 | 60840.6 |

## Cek determinisme seed 1 vs final test-50

Seed 1 subset dibandingkan dengan 20 query yang sama di
`artifacts/runs/final-test50/<config>/results.jsonl`. Field yang
dibandingkan: `schema_valid`, `answer`, dan daftar `passage_id`.
Latency dan trace diabaikan.

| Config | Status | Cocok | Mismatch |
| --- | --- | ---: | --- |
| b0 | identik | 20/20 | - |
| b1 | identik | 20/20 | - |
| b2 | identik | 20/20 | - |
| b3 | identik | 20/20 | - |
| b4 | identik | 20/20 | - |
| b5_final | identik | 20/20 | - |
| b6_redteam | identik | 20/20 | - |

## Catatan

- Variance dihitung dari 3 seed pada subset 20 query; bukan variance
  test-50 penuh. Jangan mengekstrapolasi std subset ke test-50.
- Config B4/B5/B6 tidak diubah; `--seed` hanya override in-memory.
- B5 memakai adapter v3 `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`.
- Output schema/abstain bisa berbeda antar-seed karena sampling
  decoding (`temperature 0.2`, `top_p 0.9`).
