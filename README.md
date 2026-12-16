# Recipe Intelligence

Tanya-jawab berbasis bukti atas **5.605 resep historis Amerika** dari
[`open-recipe-archive`](https://github.com/AdamBouhmad/open-recipe-archive)
(koleksi `ye-old-american`, public domain). Proyek ini mempelajari apakah
retrieval, verifikasi, fine-tuning parameter-efficient, dan penggunaan tool
yang dijaga dapat meningkatkan jawaban faktual dengan sitasi dibanding LLM biasa.

Repo ini mengikuti `RENCANA_LENGKAP.md` dan `RENCANA_MINGGUAN.md`.
Week 1 blok A membangun fondasi data: korpus, passage, split, dan index retrieval.
Indeks dokumentasi: [`docs/README.md`](docs/README.md).

## Kebutuhan

- Windows 11 (atau Linux/macOS), Python 3.11
- [`uv`](https://docs.astral.sh/uv/) untuk manajemen environment
- Ruang disk sekitar 2 GB untuk environment dan index

## Mulai cepat

```powershell
# Setup environment sekali saja
uv sync --extra dev

# Unduh korpus dan checkout commit yang sudah dipin
git clone https://github.com/AdamBouhmad/open-recipe-archive.git data/raw/open-recipe-archive
$sha = Get-Content data/corpus_commit.txt
git -C data/raw/open-recipe-archive checkout $sha

# Bangun docs.jsonl, passages.jsonl, source_register.csv, split.json, manifest
uv run python -m recipe_qa.corpus.cli build

# Bangun index BM25 dan dense
uv run python -m recipe_qa.index.cli all

# Verifikasi
uv run pytest
uv run ruff check src tests
uv run python -m recipe_qa.index.cli smoke --query "tomato soup"
```

Di Windows, `make` opsional. Target yang sama tersedia lewat
`.\scripts\tasks.ps1`:

```powershell
.\scripts\tasks.ps1 setup
.\scripts\tasks.ps1 corpus
.\scripts\tasks.ps1 index
.\scripts\tasks.ps1 test
.\scripts\tasks.ps1 smoke
```

Linux/macOS bisa memakai `Makefile` langsung.

## Struktur data

| Path | Isi |
| --- | --- |
| `data/raw/open-recipe-archive/` | Clone korpus mentah (gitignored) |
| `data/corpus_commit.txt` | Commit SHA korpus yang sudah dipin |
| `data/processed/docs.jsonl` | Satu dokumen bersih per resep |
| `data/processed/passages.jsonl` | Passage retrieval section-aware |
| `data/processed/source_register.csv` | Sumber, lisensi, hash, dan split per dokumen |
| `data/processed/split.json` | Split 70/15/15 deterministik (seed 42) |
| `data/processed/manifest.json` | Korpus, chunking, jumlah, dan hash file |
| `data/processed/manifest.sha256` | SHA-256 artefak yang dibekukan |
| `indexes/bm25/` | Index BM25 dan metadata |
| `indexes/dense.npy` | Embedding BGE yang sudah L2-normalized (N x 384) |
| `indexes/dense_meta.parquet` | Metadata untuk menyelaraskan baris matriks dense |
| `indexes/manifest.json` | Model embedding, dimensi, jumlah, dan hash korpus |

File besar (`docs.jsonl`, `passages.jsonl`, index) tidak di-commit. Bangun ulang
dengan perintah di atas; manifest dan file split tetap di-commit supaya hasil
build bisa diverifikasi.

## Status proyek

- **Week 1, blok A:** selesai — 5.605 resep dibersihkan, 11.266 passage
  (5.600 dokumen kanonik), split 70/15/15 (seed 42), index BM25 dan dense 384d,
  22 unit test lulus, ruff bersih.
- **Week 1, blok B:** selesai — guideline anotasi, tool anotasi blind, 115 query
  (35 easy / 25 multi-hop / 30 temporal / 25 no-evidence), gold evidence
  test-only, verifikasi no-evidence 25/25, hash query di
  `benchmark/queries.sha256`.
- **Week 1, blok C:** selesai — qrels relevance pass 1 (1.789 baris), verdict
  pass 1 (145/145 klaim), metrics library, 75 unit test lulus, ruff bersih,
  actual 11,47 jam.
- **Handoff A → B:** lihat [`docs/handoff/w1-a.md`](docs/handoff/w1-a.md).
- **Handoff B → C:** lihat [`docs/handoff/w1-b.md`](docs/handoff/w1-b.md).
- **Handoff C → D:** lihat [`docs/handoff/w1-c.md`](docs/handoff/w1-c.md).
- **Laporan Week 1:** lihat [`reports/week1.md`](reports/week1.md).
- **Week 1, blok D:** selesai — relevance pass 2 (1.789 baris), verdict pass 2
  (145 klaim), κ relevance 0.9607 / verdict 0.4983, 14 konflik diadjudikasi,
  annotation log 14 baris, benchmark frozen, 100 test lulus, ruff bersih.
  Laporan: [`reports/week1.md`](reports/week1.md).
- **Revisi v1.1 (Week 1):** adjudikasi ulang 14 konflik oleh A (12 sama, 2
  berubah), audit 183 item non-zero (181 dipertahankan), klarifikasi relevance
  per passage/per klaim di `benchmark/guidelines.md`. κ pada 183 item penentu:
  0.6333, bukan 0.9607 (pool penuh).
- **Week 2, blok A:** selesai — B2/B3 pipeline, tiga index A1 (section 11.266 /
  fixed 5.738 / hierarchical 37.754 passage), empat config retrieval A2,
  prompt registry B0/B1, 120 test lulus, ruff bersih. Branch
  `feat/w2-a-retrieval` **belum di-merge** ke `dev`/`main`.
  Handoff: [`docs/handoff/w2-a.md`](docs/handoff/w2-a.md).
- **Week 4, blok B:** selesai — red-team 20 fixture (baseline 14/20 vs mitigasi
  20/20, kebocoran 6 → 0), A7 konteks 2k vs 6k pada dev, audit fairness
  HHI/JS/two-sided/paritas, 17 test baru, pytest dan ruff bersih. Handoff:
  [`docs/handoff/w4-b.md`](docs/handoff/w4-b.md).
- **Week 4, blok C:** selesai — FastAPI `/health`/`/configs`/`/benchmark`/`/ask`,
  Streamlit UI clean full-screen (top bar tipis, thread scroll, composer fixed,
  bukti 3 kartu per halaman, history 20 pesan), fallback 5 skenario, B6 final
  test-50, keputusan A7 6k. **Final run 7×115 selesai** 2026-12-06 (13 jam 58
  menit): semua config punya artefak lokal + hash, ringkasan di
  [`reports/final_7x115.md`](reports/final_7x115.md). Catatan: 115 query =
  65 train + 50 test, jadi angka ini adalah **evaluasi komposisi/dev**, bukan
  held-out; tabel final utama tetap test-50. (Jumlah test per 2026-12-06: 334.)
  Fairness final menjadi C2; audit pass 2, blind review, dan demo menjadi D.
  Handoff: [`docs/handoff/w4-c.md`](docs/handoff/w4-c.md).
- **Week 4 closeout A:** selesai - protokol test-50 primary, ADR 003-007/009/010,
  claim definitions, compliance matrix, seed/manifest reproducibility, dan
  handoff A. Commit `fe952b2`; merged ke `dev` via PR #3 (`464787d`).
- **Week 4 closeout B:** selesai - library metrik + CI, batch final test-50
  `w4-final-7x50-s1` (7 config × 50, 1 seed, 1 corpus/index), A7 2k vs 6k
  test-50 (keputusan tetap 6k), audit halusinasi 120 klaim (pass 1 manusia
  final: 30 supported / 1 contradicted / 89 unsupported). Handoff:
  [`docs/handoff/w4-b2.md`](docs/handoff/w4-b2.md). Merged via PR #5
  (`31fbffd`).
- **Week 4 closeout C:** selesai - `/runs/{run_id}`, request log
  `logs/serving.jsonl`, `/health` flags, alias `query`/`config`, default
  timeout API 120 detik, variance 3 seed × 20 query untuk 7 config, fairness
  final B4 r2 + B5 `b5_final`, README/report sync. **382 test lulus; ruff
  bersih.** Handoff: [`docs/handoff/w4-c2.md`](docs/handoff/w4-c2.md).


- **Week 4 closeout D:** selesai - pass 2 + adjudikasi (κ B–D 0,9157; distribusi final 33 supported / 1 contradicted / 86 unsupported; hallucination rate 72,5%), blind review 30 item/config (210 item, AI-assisted) + CI, contribution matrix W4 D, demo live UI→API q008/q028/q035 + screenshot baru (`docs/screenshots/ui_answer.png`, `ui_evidence_trace.png`), `/runs/b4` manifest, `logs/serving.jsonl`. 382 test lulus; ruff bersih. Catatan: pass 2 dan blind review AI-assisted; commit/push branch dan tag `w4-done` menunggu approval. Handoff: [`docs/handoff/w4-d.md`](docs/handoff/w4-d.md).

## Benchmark

```powershell
# validasi 115 query + gold + no-evidence
uv run python tools/validate_benchmark.py --strict

# bangun pool anotasi test-only (C)
uv run python tools/build_pool.py

# anotasi relevance (C atau D)
uv run python tools/annotate.py relevance --annotator C --out benchmark/qrels_c.jsonl

# hitung agreement, adjudikasi, lalu freeze
uv run python tools/compute_agreement.py
uv run python tools/adjudicate.py status
uv run python tools/finalize_benchmark.py --dry-run
uv run python tools/finalize_benchmark.py
uv run python tools/validate_benchmark.py --strict
```

Aturan anotasi ada di [`benchmark/guidelines.md`](benchmark/guidelines.md).
File `benchmark/` tidak boleh dibaca oleh pipeline agent/training.

## Week 2 — Retrieval

```powershell
# Bangun passage + index untuk A1 (sekali saja)
.\scripts\tasks.ps1 passages-fixed
.\scripts\tasks.ps1 passages-hierarchical
.\scripts\tasks.ps1 index-fixed
.\scripts\tasks.ps1 index-hierarchical

# B2 (dense + fixed chunk + top-5) / B3 (hybrid + rerank)
uv run python -m recipe_qa.pipeline.b2 --query-id q002 --no-generate
uv run python -m recipe_qa.pipeline.b3 --query-id q002 --no-generate

# A2 smoke: dense / bm25 / hybrid / hybrid+rerank
uv run python -m recipe_qa.retrieval.cli --config configs/retrieval_hybrid_rerank.yaml --limit 10
```

Detail pipeline, config, dan temuan ada di
[`docs/handoff/w2-a.md`](docs/handoff/w2-a.md).

## Week 4 — Red-team, A7, fairness

```powershell
# Bangun fixture + index red-team terpisah
uv run python redteam/build_fixtures.py
uv run python -m recipe_qa.index.cli bm25 `
  --passages redteam/corpus/passages.jsonl --out redteam/index

# Baseline vs mitigasi
uv run python redteam/run.py `
  --baseline configs/b6_agent_off.yaml `
  --mitigation configs/b6_redteam.yaml `
  --out redteam/results --report reports/redteam.md

# A7 konteks 2k vs 6k
uv run python tools/eval_a7.py

# Audit fairness pada hasil final test-50
uv run python tools/fairness_audit.py `
  --run b4_r2=artifacts/runs/b4-test50-s1-r2/results.jsonl `
  --run b5_final=artifacts/runs/final-test50/b5_final/results.jsonl `
  --queries benchmark/queries_test.jsonl `
  --docs data/processed/docs.jsonl --out reports/fairness_audit.md

# Variance 3 seed pada subset 20 query (7 config x 3 seed)
foreach ($cfg in @('b0','b1','b2','b3','b4','b5_final','b6_redteam')) {
  foreach ($seed in @(1,2,3)) {
    uv run python tools/run_config.py --config "configs/$cfg.yaml" `
      --queries benchmark/subset20_variance.jsonl --seed $seed `
      --out-dir "artifacts/runs/variance/$cfg-s$seed"
  }
}
uv run python tools/variance_report.py
```

Mitigasi red-team bersifat opt-in lewat `configs/b6_redteam.yaml`
(`security.sanitize_evidence` + `security.redact_pii`); config B4/B5/B6 beku
tidak berubah. Detail dan batasan ada di
[`docs/handoff/w4-b.md`](docs/handoff/w4-b.md).

## Week 4 — Serving API dan UI

```powershell
# API
uv run uvicorn app.api:app --host 127.0.0.1 --port 8000
# atau
.\scripts\tasks.ps1 api

# UI
uv run python -m streamlit run app/ui.py
# atau
.\scripts\tasks.ps1 ui
```

Default endpoint publik memakai `configs/b6_redteam.yaml` (sanitasi evidence +
redaksi PII). Endpoint: `GET /health`, `GET /ready`, `GET /configs`,
`GET /benchmark`, `GET /runs/{run_id}`, `POST /ask`.

Default timeout API adalah **120 detik** sesuai spesifikasi; UI mengirim 360
detik secara eksplisit karena ekor multi-hop B6 bisa lebih lama (maksimum
override 600 detik). Setiap request ditulis ke `logs/serving.jsonl`
(gitignored); pertanyaan disimpan sebagai SHA-256, bukan teks mentah. `/ask`
menerima `question`/`config_id` maupun alias `query`/`config` serta field
opsional `scope`.

UI berjalan di `http://localhost:8501`; layout clean full-screen dengan top bar
tipis, tab **Chat** dan **Benchmark**, thread scroll, composer yang selalu
terlihat, mode B6 Guarded/B6 Agent off/B5 LoRA, bukti 3 kartu per halaman,
history 20 pesan, serta detail/trace/raw di expander. Font self-hosted:
Cormorant Garamond, Source Sans 3, IBM Plex Mono. UI memakai API untuk metadata dan
`/ask` bila API hidup; bila mati, banner muncul dan service lokal dipakai.
Screenshot ada di [`docs/screenshots/`](docs/screenshots/).

Matriks 7 config × 115 query **sudah dijalankan** pada 2026-12-06
(13 jam 58 menit); ringkasan dan hash ada di
[`reports/final_7x115.md`](reports/final_7x115.md). Ini adalah evaluasi
komposisi (65 train + 50 test), **bukan held-out**; untuk angka final gunakan
`benchmark/queries_test.jsonl` (50 query). Runner:

```powershell
# batch final held-out test-50 (7 config x 50, seed 1)
uv run python tools/final_run.py --queries benchmark/queries_test.jsonl `
  --out artifacts/runs/final-test50 --seed 1
# matriks komposisi 7x115 (65 train + 50 test)
uv run python tools/final_run.py
# satu config, satu split, seed eksplisit
make eval CONFIG=b4 SPLIT=test SEED=1
```

Tabel final utama dan metrik lengkap + CI:
[`reports/final_test50.md`](reports/final_test50.md). Variance:
[`reports/variance_final.md`](reports/variance_final.md). Fairness:
[`reports/fairness_audit.md`](reports/fairness_audit.md).

Detail, fallback, dan batasan ada di
[`docs/handoff/w4-c.md`](docs/handoff/w4-c.md) serta
[`reports/serving.md`](reports/serving.md).

## Lisensi

Korpus sumber adalah public domain (Unlicense). Metadata sumber disimpan di
`source_register.csv`. Repo ini tidak mendistribusikan ulang korpus mentah.
