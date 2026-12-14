# A7 Final Decision - Context Budget

- **Tanggal:** 2026-12-14
- **Owner keputusan:** C (Dhea)
- **Basis:** A7 dev, A7 test-50, dan B6 final test-50

## Keputusan

Gunakan **6k** (`agent.max_context_tokens: 6000`).

## Bukti

| Sumber | 2k | 6k |
| --- | ---: | ---: |
| A7 dev budget overrun | 20/20 | 0/20 |
| A7 dev end-task success | 0.3000 | 0.3000 |
| A7 dev mean tokens | 2889.2 | 3668.1 |
| A7 dev latency p50 | 14763 ms | 22007 ms |
| A7 test-50 budget overrun | 50/50 | 0/50 |
| A7 test-50 end-task success | 20/50 | 20/50 |
| A7 test-50 mean tokens | 2672.56 | 3561.58 |
| A7 test-50 latency p50 | 44357.2 ms | 61958.3 ms |
| B6 final test-50 budget overrun | - | 0/50 |

## Alasan

- 2k selalu overrun: 20/20 di dev dan 50/50 di test-50.
- 6k tidak overrun di dev, test-50, maupun B6 final.
- Kualitas tidak turun: schema 49/50 dan end-task success 20/50 sama di kedua setting.
- Biaya 6k lebih tinggi (token dan latency), tetapi observasi agent tidak terpotong.

## Batasan

- Keputusan sudah diambil dari A7 dev + B6 final sebelum test-50; A7 test-50 hanya mengonfirmasi, bukan tuning test-50.
- `budget.context_tokens: 2000` tidak terhubung ke controller; knob efektif adalah `agent.max_context_tokens`.
- Latency absolut bergantung pada mesin dan beban; kedua run test-50 dijalankan berurutan pada mesin yang sama.
