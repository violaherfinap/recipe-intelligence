# A7 Test-50: Agent Context 2k vs 6k

- **Tanggal:** 2026-12-14
- **Owner:** B
- **Branch:** `feat/w4-b-metrics-final50`
- **Commit:** `02450d1` (dirty saat run: tidak)
- **Data:** `benchmark/queries_test.jsonl` (50 query), seed 1
- **Queries SHA-256:** `08f4e3fad575163681708655d4660978a9abb66255b764deed60b46d42b2757c`
- **Qrels SHA-256:** `8ed07e8ebcbefdea332a6a1555b320d0d8c6553f6bffd978cd22894338171926`
- **Config 2k:** `configs/a7_ctx2k.yaml` (raw `e7536a4955bf39dbe77bd8e2b6a1e77b7723087b4abcbce2075714d06a590206`)
- **Config 6k:** `configs/a7_ctx6k.yaml` (raw `14b6f2ce4e68d6312f2a2de04a52ac041f3a44afd328a83447c4c2823106027c`)
- **Knob:** hanya `agent.max_context_tokens` (2000 vs 6000). `budget.context_tokens` tetap 2000 di kedua config karena tidak dibaca controller.

## Overall

| Metrik | 2k | 6k |
| --- | ---: | ---: |
| n | 50 | 50 |
| Schema valid | 49/50 | 49/50 |
| End-task success | 20/50 (0.4000) | 20/50 (0.4000) |
| Abstain | 41/50 (0.8200) | 41/50 (0.8200) |
| Budget overrun | **50/50** | **0/50** |
| Tool calls | 58 | 71 |
| Unsafe calls | 0 | 0 |
| Mean tokens | 2672.56 | 3561.58 |
| Max tokens | 3981 | 5703 |
| p95 tokens | 3430.0 | 5024.0 |
| Latency p50 | 44357.2 ms | 61958.3 ms |
| Latency p95 | 79451.9 ms | 138104.7 ms |

## Per slice

| Slice | n | 2k schema | 2k abstain | 2k p50 | 2k p95 | 6k schema | 6k abstain | 6k p50 | 6k p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 7 | 44357.2 | 60250.8 | 15 | 7 | 65664.7 | 130716.0 |
| multi-hop | 11 | 10 | 10 | 65239.6 | 285194.8 | 10 | 10 | 65515.1 | 346224.9 |
| temporal | 13 | 13 | 13 | 39617.7 | 56789.6 | 13 | 13 | 46532.5 | 73658.7 |
| no-evidence | 11 | 11 | 11 | 37056.4 | 105853.4 | 11 | 11 | 59821.3 | 124016.3 |

## Keputusan

Gunakan **6k** (`agent.max_context_tokens: 6000`).

- 2k overrun **50/50** pada test-50; 6k overrun **0/50**.
- Schema dan end-task success identik (49/50 dan 20/50), jadi 6k tidak menurunkan kualitas.
- Biaya 6k lebih tinggi: mean token 3561.58 vs 2672.56, p50 62.0 s vs 44.4 s.
- Keputusan awal sudah memilih 6k dari A7 dev + B6 final; test-50 ini mengonfirmasi, bukan tuning test-50.

## Deviasi dan catatan

- `q041` tetap `format_error` di kedua config.
- `budget.context_tokens: 2000` tidak terhubung ke controller; knob efektif adalah `agent.max_context_tokens`.
- Kedua run dijalankan berurutan pada mesin yang sama; latency absolut tidak boleh dibandingkan dengan run paralel.
- End-task success dihitung dari aturan: slice `no-evidence` sukses bila schema valid dan abstain; slice lain sukses bila schema valid, tidak abstain, dan jawaban tidak kosong.

## Reproduksi

```powershell
uv run python tools/run_config.py --config configs/a7_ctx2k.yaml `
  --queries benchmark/queries_test.jsonl --seed 1 --qrels benchmark/qrels.jsonl `
  --out-dir artifacts/runs/a7-test50-2k

uv run python tools/run_config.py --config configs/a7_ctx6k.yaml `
  --queries benchmark/queries_test.jsonl --seed 1 --qrels benchmark/qrels.jsonl `
  --out-dir artifacts/runs/a7-test50-6k
```
