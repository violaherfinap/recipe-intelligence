# Week 4 Blok 1 — B6 + A5

**Branch:** `feat/w4-a-b6`  
**Base:** `w3-gate3` + `origin/feat/w3-integration` (`ae65f9a`)

## Keputusan yang direkonsiliasi dengan Week 3

- Parent B6 adalah **B4**, bukan B5. B4 adalah baseline utama Week 3; B5 tetap
  kandidat/negative result dan tidak dipakai sebagai parent B6.
- Karena parent B6 = B4, config equality yang dipakai adalah **B4 vs B6**:
  perbedaannya hanya `agent.enabled`. Test `B5 vs B6` dari rencana awal tidak
  dipakai karena akan mencampur adapter dan agent.
- Split evaluasi mengikuti split beku Week 3: **65 train / 50 test**. A5
  memakai dev dari `benchmark/queries_train.jsonl`; test-50 hanya untuk angka
  final setelah config freeze. Tidak ada tuning dari test-50.
- B4/B5 test-50 dan 3-seed subset B4/B5 sudah selesai di Week 3 dan tidak
  diulang di Week 4.
- B6 hanya menambahkan agent; retrieval, prompt, verifier, abstain, planner,
  retry, dan budget tetap sama dengan B4.

## Implementasi

- `src/recipe_qa/tools/`: empat tool read-only, JSON Schema, authorization,
  `get_recipe` berbasis `doc_id` korpus, unit allowlist, dan compare-years.
- `src/recipe_qa/pipeline/controller.py`: batas 4 langkah, 3 tool call, 6.000
  token, validasi argumen, retry argumen maksimal 2, trace, dan penolakan path
  terlarang (`benchmark/`, `redteam/`, `artifacts/`, `.env`, `..`).
- `src/recipe_qa/pipeline/b6.py`: loop agent LLM + fallback rule, pengumpulan
  bukti tool, generation B4, dan final verification.
- `configs/b6.yaml`: B4 + `agent.enabled: true`.
- `configs/b6_agent_off.yaml`: kontrol A5; beda dari B6 hanya `agent.enabled`.
- `tools/eval_agent.py`: A5 dev tool-on/off, menulis `reports/a5_dev.md`.

## Hasil A5 dev

- 20 query dev dari train, dipilih deterministik 5 per slice sebelum run.
- End-task success: 0.25 (off) vs 0.30 (on); abstain 1.00 vs 0.95.
- Tool correctness 1.00, unsafe call 0.00, budget overrun 0.00, mean tool
  calls 1.65 dari batas 3, schema valid 1.00.
- Hasil diterima secara modis; test-50 belum disentuh dan tidak dipakai untuk
  tuning.

## Batas dan guardrail

- Jangan memakai test-50 untuk memilih tool, prompt, threshold, atau parameter.
- Jangan mengubah qrels, queries, split, `configs/b4.yaml`, `configs/b5.yaml`,
  atau `configs/b5_final.yaml`.
- Jangan commit adapter, logs, atau artifacts.
- Trace agent ditulis ke `artifacts/runs/.../trace.jsonl`; artifacts tetap
  gitignored.
