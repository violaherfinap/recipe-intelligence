# A7: agent context budget 2k vs 6k (dev)

- Commit: `3a26e294f441f049679d4f62de543dfa59d695d0`
- Queries: 20 dev IDs fixed before the run (`redteam/a7_query_ids.txt`).
- Config 2k: `configs\a7_ctx2k.yaml` (`5329729378ec2d340869f8edbbc66fc2e249a314bcb92d5327734641ff623dcf`)
- Config 6k: `configs\a7_ctx6k.yaml` (`e4b20adc0313c4d7f8ce6c798e2a4186a704064570f9d6d8350d1fc9d4a44d05`)
- Effective knob: `agent.max_context_tokens`; `budget.context_tokens` stays
  2.000 in both configs because the controller does not read it.

## Hasil

| Metrik | 2k | 6k |
| --- | ---: | ---: |
| n | 20 | 20 |
| schema_valid_rate | 1.0000 | 1.0000 |
| end_task_success_rate | 0.3000 | 0.3000 |
| abstain_rate | 0.9500 | 0.9500 |
| mean_tool_calls | 1.3000 | 1.6500 |
| mean_tokens | 2889.2000 | 3668.0500 |
| p95_tokens | 4457.0000 | 5515.0000 |
| budget_overruns | 20 | 0 |
| mean_tool_correctness | 1.0000 | 1.0000 |
| latency_p50_ms | 14763.2600 | 22006.5600 |
| latency_p95_ms | 24457.1400 | 26607.7800 |

## Interpretasi

- Konteks 6k memberi ruang observasi lebih banyak, tetapi biaya token
  dan latency juga naik.
- Kalau kualitas tidak naik, 2k lebih murah; kalau 6k menaikkan
  success tanpa budget overrun, 6k lebih baik.
- Ini dev-only; jangan memilih setting dari test-50.

## Batasan

- Model 0.5B dan 20 query dev; selisih kecil tidak stabil.
- `agent.tokens` adalah estimasi 4 karakter/token, bukan tokenizer asli.
- `budget.context_tokens` tidak terhubung ke controller; lihat catatan
  deviasi di handoff.

## Reproduksi

```sh
uv run python tools/eval_a7.py \
  --config-2k configs/a7_ctx2k.yaml \
  --config-6k configs/a7_ctx6k.yaml \
  --queries benchmark/queries_train.jsonl \
  --query-ids-file redteam/a7_query_ids.txt \
  --out-dir artifacts/runs/a7 \
  --report reports/a7_dev.md
```
