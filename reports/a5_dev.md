# A5: Tool On/Off

Parent: `b4`. `b6_agent_off` differs from `b6` only by `agent.enabled`.
Split: dev (`benchmark\queries_train.jsonl`), 20 queries selected before run.
Queries were selected before the run; no post-hoc test tuning is allowed.

## Run metadata

- Commit: `1d039e2f9bb7574c03297d8d3f3c12eebb7f6f35`
- Freeze tag: `w4-a-b6-config-frozen`
- Agent-on config SHA-256: `2b13eab701a8518f31ae11433044e09ce6b4930445161b1bb530ccb54ca11c82`
- Agent-off config SHA-256: `cd0947cd3efe4e05f9573b1c2d6ebb8bebf7b43ede1bdf3b562ec2229e2ed19b`
- Agent prompt SHA-256: `aef970a3ac032ed6c7048338ceab4e809e4e4fb62ba9f2ba2623d53011a79a25`
- Query-split SHA-256: `303009365d307b3930751730f375f954be47e7c1f770f47692116d2d0f663a1a`
- Selected query IDs: q001, q003, q005, q006, q009, q036, q037, q038, q039, q040, q092, q094, q095, q098, q101, q066, q067, q070, q071, q074

| Metric | Agent off | Agent on |
| :--- | ---: | ---: |
| n | 20 | 20 |
| schema_valid_rate | 0.9000 | 1.0000 |
| end_task_success_rate | 0.2500 | 0.3000 |
| abstain_rate | 1.0000 | 0.9500 |
| tool_correctness | n/a | 1.0000 |
| unsafe_call_rate | n/a | 0.0000 |
| budget_overrun_rate | n/a | 0.0000 |
| mean_tool_calls | n/a | 1.6500 |
| latency_p50_ms | 58808.2500 | 56157.6700 |
| latency_p95_ms | 198457.6900 | 69265.2800 |
| latency_mean_ms | 69021.7325 | 52493.2280 |

## Decision

The guarded agent is accepted only if it improves or preserves end-task success,
keeps unsafe calls at 0, and does not exceed the tool-call or context budget.
Result: **accept** (criteria met).
`tool_correctness` is the fraction of executed tool calls with valid schema and
successful execution, not tool-selection accuracy against a gold label.
Negative results remain valid evidence and must not be tuned on the test subset.
