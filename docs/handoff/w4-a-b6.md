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
- `tools/eval_agent.py`: A5 tool-on/off, metadata split, selected query IDs,
  commit/tag, dan SHA-256 config/prompt/query-split.
- `convert_units` yang sukses menjadi synthetic `Hit` (`tool:convert_units`)
  dan di-prepend ke evidence generation/verification, sehingga hasil konversi
  tidak lagi hilang sebelum jawaban.

## Freeze

- Commit: `1d039e2f9bb7574c03297d8d3f3c12eebb7f6f35`
- Tag: `w4-a-b6-config-frozen`
- SHA-256:
  - `configs/b6.yaml`: `2b13eab701a8518f31ae11433044e09ce6b4930445161b1bb530ccb54ca11c82`
  - `configs/b6_agent_off.yaml`: `cd0947cd3efe4e05f9573b1c2d6ebb8bebf7b43ede1bdf3b562ec2229e2ed19b`
  - `prompts/registry/agent_v1.yaml`: `aef970a3ac032ed6c7048338ceab4e809e4e4fb62ba9f2ba2623d53011a79a25`
  - `benchmark/query_split.json`: `303009365d307b3930751730f375f954be47e7c1f770f47692116d2d0f663a1a`
- A5 dev dan test-20 dijalankan setelah freeze; tidak ada perubahan config,
  prompt, atau kode setelah angka test-20 keluar.

## Hasil A5 dev

- 20 query dev dari train, dipilih deterministik 5 per slice sebelum run.
- End-task success: 0.25 (off) vs 0.30 (on); abstain 1.00 vs 0.95.
- Tool correctness 1.00, unsafe call 0.00, budget overrun 0.00, mean tool
  calls 1.65 dari batas 3, schema valid 1.00.
- Hasil diterima; test-50 tidak dipakai untuk tuning.
- Report: `reports/a5_dev.md`; run: `artifacts/runs/a5-dev-vio-final/`.

## Hasil A5 test-20 (frozen)

- 20 query test, dipilih deterministik 5 per slice sebelum run.
- End-task success: 0.30 (off) vs 0.35 (on); abstain 0.95 vs 0.90.
- Tool correctness 0.9583, unsafe call 0.00, budget overrun 0.00, mean tool
  calls 1.50 dari batas 3, schema valid 0.95.
- Hasil test-20 diterima dengan kriteria A5: success tidak turun, unsafe 0,
  budget overrun 0.
- Satu tool call tidak valid karena model menyisipkan `toolbench_rapidapi_key`
  (q011); q041 menyisipkan `tool`/`args` bersarang. Keduanya ditolak schema,
  bukan unsafe call. Ini batas sanitasi argumen yang dicatat, bukan alasan
  tuning ulang pada test.
- Report: `reports/a5_test20.md`; run: `artifacts/runs/a5-test20-vio/`.

## Batas dan guardrail

- Jangan memakai test-50 untuk memilih tool, prompt, threshold, atau parameter.
- Jangan mengubah qrels, queries, split, `configs/b4.yaml`, `configs/b5.yaml`,
  atau `configs/b5_final.yaml`.
- Jangan commit adapter, logs, atau artifacts.
- Trace agent ditulis ke `artifacts/runs/.../trace.jsonl`; artifacts tetap
  gitignored.
- `tool_correctness` adalah rasio tool call tervalidasi dan berhasil dieksekusi,
  bukan akurasi pemilihan tool terhadap gold label.
- Setelah tag `w4-a-b6-config-frozen`, perubahan config/prompt/kode memerlukan
  freeze baru dan tidak boleh menimpa angka test-20 ini.
