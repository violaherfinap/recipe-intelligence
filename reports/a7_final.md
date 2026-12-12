# A7 Final Decision - Context Budget

- **Tanggal:** 2026-12-05
- **Owner keputusan:** C (Dhea)
- **Basis:** A7 dev oleh B + B6 final test-50

## Keputusan

Gunakan **6k** (`agent.max_context_tokens: 6000`).

## Bukti

| Sumber | 2k | 6k |
| --- | ---: | ---: |
| A7 dev budget overrun | 20/20 | 0/20 |
| A7 dev end-task success | 0,3000 | 0,3000 |
| A7 dev mean tokens | 2.889,2 | 3.668,1 |
| A7 dev latency p50 | 14.763 ms | 22.007 ms |
| B6 final test-50 budget overrun | — | 0/50 |

## Alasan

- 2k selalu overrun pada A7 dev.
- 6k tidak overrun di A7 dev maupun B6 final test-50.
- Kualitas dev sama; biaya 6k lebih tinggi, tetapi observasi agent tidak
  terpotong.

## Batasan

A7 test-50 2k vs 6k tidak dijalankan terpisah karena biaya generation. Keputusan
memakai A7 dev + bukti overrun B6 final. Ini deviasi yang harus dicatat di
handoff.
