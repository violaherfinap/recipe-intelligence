# Handoff Stage 1a - Dhea

- **Tanggal:** 2026-11-29
- **Stage:** 1a (deterministik)
- **Owner:** C (Dhea)
- **Branch:** `feat/w3-c-b5-diag`
- **Base:** `03cf7e5` + B5 code `6d75cdc`
- **Status:** **NEGATIVE RESULT** untuk adapter v2

## Yang dikerjakan

- menambah `configs/b5_rule.yaml`
- menambah `configs/b5_rule_nosuff.yaml`
- rerun B5 train-65 dengan rule planner
- run B5 train-65 dengan rule planner + sufficiency off
- branch di-push ke origin

## Hasil

| Config | Planner | Sufficiency | Schema | Abstain | Verification |
| --- | --- | --- | ---: | ---: | ---: |
| `b5_rule` | rule | on, tau 0.17 | 65/65 | 65/65 | 0 |
| `b5_rule_nosuff` | rule | off | 65/65 | 65/65 | 0 |

Alasan abstain:

- `b5_rule`: `not_specified` 26, `no_recipe` 32, `out_of_period` 7
- `b5_rule_nosuff`: `no_recipe` 52, `out_of_period` 13

## Kesimpulan

1. Planner rule tidak memperbaiki abstain.
2. Sufficiency off tidak memperbaiki abstain.
3. Adapter v2 answer generator selalu abstain (`no_recipe`/`out_of_period`).
4. Verification tidak pernah berjalan.
5. **Stage 1a tidak memenuhi acceptance B5.**
6. Adapter v2 tidak layak untuk `b5_final.yaml`.

## Known issues

- 39 query dengan sufficiency >= 0.17 tetap abstain.
- Raw output adapter v2 konsisten `abstain: true`, `answer: ""`.
- B5 candidate belum ada.

## Handoff ke Anin

Anin boleh mulai:

- unit test pola q099/q062
- verifier/sufficiency di B4 train-65
- B4 train-65 verifier-only

Anin **tidak bisa** memvalidasi B5 sampai adapter v3 tersedia.

## Handoff ke Lois / Stage 1b

- `b5_final.yaml` belum dibuat.
- Stage 1b (dataset v3 + adapter v3) menjadi **wajib**.
- Kalau 1b gagal, B5 ditulis sebagai negative result/known limitation.
- Test-50 tetap tidak dijalankan.

## Artefak

- `reports/b5_diagnostic_stage1a.md`
- `artifacts/runs/b5-train65-rule/`
- `artifacts/runs/b5-train65-rule-nosuff/`
- `configs/b5_rule.yaml`
- `configs/b5_rule_nosuff.yaml`

Hash lengkap ada di `reports/b5_diagnostic_stage1a.md`.

## Checklist owner berikutnya

- [ ] terima handoff 1a
- [ ] baca `reports/b5_diagnostic_stage1a.md`
- [ ] mulai unit test verifier q099/q062
- [ ] jangan test-50
- [ ] jangan menganggap adapter v2 layak

## Update Stage 1b

Adapter v3 juga **negative result**: B5 train-65 terbaik 53/65 abstain.
B4 tetap baseline utama. Lihat `docs/handoff/w3-stage1b-dhea.md` dan
`reports/b5_train65.md`. Jangan test-50.
