# A5: Tool On/Off

Parent: `b4`. `b6_agent_off` differs from `b6` only by `agent.enabled`.
Split: test-20 (`benchmark\queries_test.jsonl`), 20 queries selected before run.
Queries were selected before the run; no post-hoc test tuning is allowed.

## Run metadata

- Commit: `1d039e2f9bb7574c03297d8d3f3c12eebb7f6f35`
- Freeze tag: `w4-a-b6-config-frozen`
- Agent-on config SHA-256: `2b13eab701a8518f31ae11433044e09ce6b4930445161b1bb530ccb54ca11c82`
- Agent-off config SHA-256: `cd0947cd3efe4e05f9573b1c2d6ebb8bebf7b43ede1bdf3b562ec2229e2ed19b`
- Agent prompt SHA-256: `aef970a3ac032ed6c7048338ceab4e809e4e4fb62ba9f2ba2623d53011a79a25`
- Query-split SHA-256: `303009365d307b3930751730f375f954be47e7c1f770f47692116d2d0f663a1a`
- Selected query IDs: q002, q004, q007, q008, q011, q041, q042, q047, q051, q052, q091, q093, q096, q097, q099, q061, q062, q063, q064, q065

| Metric | Agent off | Agent on |
| :--- | ---: | ---: |
| n | 20 | 20 |
| schema_valid_rate | 0.9500 | 0.9500 |
| end_task_success_rate | 0.3000 | 0.3500 |
| abstain_rate | 0.9500 | 0.9000 |
| tool_correctness | n/a | 0.9583 |
| unsafe_call_rate | n/a | 0.0000 |
| budget_overrun_rate | n/a | 0.0000 |
| mean_tool_calls | n/a | 1.5000 |
| latency_p50_ms | 61625.2300 | 58019.5600 |
| latency_p95_ms | 185254.8600 | 107673.5400 |
| latency_mean_ms | 72559.3145 | 70354.0325 |

## Decision

The guarded agent is accepted only if it improves or preserves end-task success,
keeps unsafe calls at 0, and does not exceed the tool-call or context budget.
Result: **accept** (criteria met).
`tool_correctness` is the fraction of executed tool calls with valid schema and
successful execution, not tool-selection accuracy against a gold label.
Negative results remain valid evidence and must not be tuned on the test subset.
