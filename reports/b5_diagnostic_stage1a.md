# B5 Diagnostic - Stage 1a

- **Tanggal:** 2026-11-29
- **Owner:** C (Dhea)
- **Branch:** `feat/w3-c-b5-diag`
- **Base:** `03cf7e5` + B5 code `6d75cdc`
- **Adapter:** `train/adapter` (v2)
- **Adapter SHA-256:** `392fe5f5fd1b9b11676fc06fd5318757edaf887275c0745397660f1bf469b58e`
- **Dataset SHA-256:** `20deed873ddc10a734709590ccdbf3be84b78ff78d6e516c7e11aa143534f827`

## Tujuan

Memisahkan penyebab B5 train-65 65/65 abstain:

1. planner memakai adapter
2. sufficiency gate
3. adapter answer generator

## Run

| Run | Config | Planner | Sufficiency | Hasil |
| --- | --- | --- | --- | --- |
| A | `configs/b5_rule.yaml` | rule | true, tau 0.17 | 65/65 abstain |
| B | `configs/b5_rule_nosuff.yaml` | rule | false | 65/65 abstain |

## Hasil

### Run A - rule planner, sufficiency on

- Schema valid: 65/65
- Abstain: 65/65
- Verification: 0
- Alasan:
  - `not_specified`: 26
  - `no_recipe`: 32
  - `out_of_period`: 7
- Latency p50/mean: 25.832 / 25.703 ms
- 39 query memiliki sufficiency >= 0.17 tetapi tetap abstain

### Run B - rule planner, sufficiency off

- Schema valid: 65/65
- Abstain: 65/65
- Verification: 0
- Alasan:
  - `no_recipe`: 52
  - `out_of_period`: 13
- Latency p50/mean: 41.941 / 45.126 ms

## Kesimpulan

1. **Planner rule tidak memperbaiki abstain.** Run A tetap 65/65.
2. **Mematikan sufficiency tidak memperbaiki abstain.** Run B tetap 65/65.
3. **Adapter v2 answer generator adalah bottleneck utama.** Banyak query dengan
   sufficiency tinggi tetap menghasilkan `no_recipe`.
4. **Verification tidak pernah berjalan** karena generator abstain lebih dulu.
5. Stage 1a **tidak memenuhi acceptance** untuk B5 candidate. Ini negative result
   yang sah, bukan alasan untuk mengulang diagnostic yang sama.

## Keputusan

- Adapter v2 **tidak layak** dijadikan `b5_final.yaml` untuk B5.
- Lanjut **Stage 1b**: dataset v3 + adapter v3.
- Anin boleh mulai unit test verifier/B4, tetapi validasi B5 menunggu adapter v3.
- Test-50 tetap tidak dijalankan.

## Artefak

- `artifacts/runs/b5-train65-rule/`
  - `results.jsonl` SHA-256 `cffa9d0faf74b908f879194843e2b108215af7d8cc98281f6ad255ad1165f292`
  - `summary.json` SHA-256 `4f883dbc5bb5393ede733d839eae1fbe3ee8f01b9946bcf352cf7282735e4f0e`
- `artifacts/runs/b5-train65-rule-nosuff/`
  - `results.jsonl` SHA-256 `4e34601279937d2794fb9a9b8893bda343d6876b687a562cae6276c8bdbd14a7`
  - `summary.json` SHA-256 `ea2ff7ebd8be95638fe8b4c971de9e50ec0cb38d5d42571d6eba46dba123c641`
- `configs/b5_rule.yaml` SHA-256 `18931b9d3f68f0167f0b076fa8ba14e4b7a057df6881bec2b6626622e0d1b531`
- `configs/b5_rule_nosuff.yaml` SHA-256 `407b052171665e97e0c4bd9dbc99f7ae6bff3c39479299f519c9743197dce138`
