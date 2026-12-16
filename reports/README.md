# Reports index

| Minggu | Laporan | Owner | Isi |
| --- | --- | --- | --- |
| 1 | [`week1.md`](week1.md) | D | qrels pass 2, κ, adjudikasi, freeze v1.1 |
| 2 | [`a1_dev.md`](a1_dev.md) | C/D | A1 fixed/section/hierarchical dengan qrels v2; doc recall, passage, index, context |
| 2 | [`a2_dev.md`](a2_dev.md) | B | A2 dense/BM25/hybrid/rerank, filter vs rerank |
| 2 | [`b2b3_dev.md`](b2b3_dev.md) | B | B2/B3 final, smoke B0/B1, pool v2, Gate 2 lulus |
| 2 | [`../docs/error_taxonomy.md`](../docs/error_taxonomy.md) | D | qrels v2 final, Fleiss, error taxonomy 162 kegagalan |
| 3 (dev) | [`a3_verify_dev.md`](a3_verify_dev.md) | D | P0 grounding gate: verifier NLI, abstain, repair; sample 24 query |
| 3 (train) | [`verifier_calibration.md`](verifier_calibration.md) | B | NLI threshold di 65 train; premise context, ablasi, error analysis |
| 3 (dev) | [`b0_b3_test_s1.md`](b0_b3_test_s1.md) | A | Baseline B0-B3 development evaluation (115 query); angka test final dihitung di test-50 |
| 3 (train) | [`b4_train65.md`](b4_train65.md) | B | B4 train-65 semua era (`03cf7e5`, verifier-only Stage 2, r2 Stage 3); sumber abstain, false refusal proxy, gap ke test-50 |
| 3 (test) | [`b4_test50.md`](b4_test50.md) | A | B4 test-50 era `w3-config-frozen` dan r2 Stage 3; schema, abstain, false refusal, audit `q062`/`q099` |
| 3 (train) | [`b5_train65.md`](b5_train65.md) | C | B5 v3 legacy + r2, k10/k3, artefak/hash, dan OOD 1824 |
| 3 (test) | [`b5_test50.md`](b5_test50.md) | D | B5 (B4 + adapter v3) test-50 seed 1; coverage naik, retrieval turun, residual `q062`/`q063` |
| 3 (test) | [`b5_answer_quality_test50.md`](b5_answer_quality_test50.md) | C | Spot-check 8 jawaban B5: 4/8 isi benar, 4/8 salah; `q025`/`q026` akibat retrieval |
| 3 (OOD) | [`b5_ood1824.md`](b5_ood1824.md) | C | OOD 1824 22 query: k10 1 menjawab, 21 abstain; k3 dev 1/12 (salah) |
| 3 (test) | [`a3_test50.md`](a3_test50.md) | D | A3 verifier on/off (B4) test-50; verifier memblokir `q104` tetapi menurunkan coverage |
| 3 (test) | [`a4_test50.md`](a4_test50.md) | D | A4 efek adapter v3 pada B4; memakai artefak B5 karena config identik |
| 3 (test) | [`a6_test50.md`](a6_test50.md) | D | A6 fixed vs adaptive (planner on/off) test-50; trade-off latency/retrieval/schema |
| 3 (seed) | [`seed_variance_test50.md`](seed_variance_test50.md) | D | Variance schema/abstain B4/B5 pada 3 seed, subset 20 query |
| 3 (audit) | [`verifier_audit.md`](verifier_audit.md) | B | Diagnosis verifier/abstain: floor coverage, klaim agregat, citation gate, relevansi klaim |
| 3 (fix) | [`verifier_fix_train65.md`](verifier_fix_train65.md) | B | Fix verify_claims + breakdown 27 abstain verifikasi dan 22 abstain sufficiency; usulan tau + gate split untuk ACC A |
| 4 (komposisi) | [`final_7x115.md`](final_7x115.md) | C | Run komposisi 7 config × 115 (65 train + 50 test), **bukan held-out** |
| 4 (test) | [`final_test50.md`](final_test50.md) | B | **Tabel final utama test-50** batch B2 (`w4-final-7x50-s1`) + metrik otomatis + CI |
| 4 (serving) | [`serving.md`](serving.md) | C | API FastAPI (`/runs`, request log JSONL), UI Streamlit, fallback, benchmark tab, batasan |
| 4 (A7 dev) | [`a7_dev.md`](a7_dev.md) | B | A7 awal 2k vs 6k pada 20 query dev |
| 4 (A7 test-50) | [`a7_test50.md`](a7_test50.md) | B | A7 2k vs 6k pada test-50; 2k overrun 50/50, 6k 0/50 |
| 4 (A7 final) | [`a7_final.md`](a7_final.md) | B | Keputusan konteks final 6k (dev + test-50) |
| 4 (variance) | [`variance_final.md`](variance_final.md) | C | Variance 3 seed × subset 20 query untuk 7 config + cek determinisme seed 1 |
| 4 (fairness) | [`fairness_audit.md`](fairness_audit.md) | C | Fairness final B4 r2 + B5 `b5_final` (HHI, JS, two-sided, paritas) |
| 4 (audit) | [`../docs/handoff/w4-b2.md`](../docs/handoff/w4-b2.md) | B | Handoff audit halusinasi pass 1 (file blind + label) |
| 4 (audit pass 2) | [`hallucination_audit.md`](hallucination_audit.md) | D | Pass 2 AI-assisted, κ B–D 0,9157, adjudikasi 4 konflik, NLI P/R/F1 |
| 4 (blind review) | [`blind_output_review.md`](blind_output_review.md) | D | Correctness 0/1/2 + evidence support 30 item/config (210 item, AI-assisted) |

## Konteks Week 2

- Handoff A → B: [`../docs/handoff/w2-a.md`](../docs/handoff/w2-a.md)
- Handoff B → C/D: [`../docs/handoff/w2-b.md`](../docs/handoff/w2-b.md)
- Handoff C → D: [`../docs/handoff/w2-c.md`](../docs/handoff/w2-c.md)
- Closeout D: [`../docs/handoff/w2-d.md`](../docs/handoff/w2-d.md)
- Aturan anotasi: [`../benchmark/guidelines.md`](../benchmark/guidelines.md)
- Pool v2: `../benchmark/pool_v2.jsonl` + `pool_v2.sha256`

## Konteks Week 3

- Catatan peringatan: [`../docs/handoff/w3-notes.md`](../docs/handoff/w3-notes.md)
- Laporan P0: [`a3_verify_dev.md`](a3_verify_dev.md)
- Error taxonomy Week 2: [`../docs/error_taxonomy.md`](../docs/error_taxonomy.md)

## Konteks Week 1

- Handoff D: [`../docs/handoff/w1-c.md`](../docs/handoff/w1-c.md)
- Handoff B: [`../docs/handoff/w1-b.md`](../docs/handoff/w1-b.md)
- Handoff A: [`../docs/handoff/w1-a.md`](../docs/handoff/w1-a.md)
