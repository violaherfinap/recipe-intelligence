# Week 4 Blok C - Serving, API, UI, dan Final Run

- **Tanggal:** 2026-12-05
- **Owner handoff:** C (Dhea)
- **Owner berikutnya:** D (Lois)
- **Branch:** `feat/w4-c-serving`
- **Base:** `origin/feat/w4-b-redteam` (`289884e`, tag `w4-b-frozen`)
- **Status:** API/UI/fallback selesai; UI clean full-screen selesai; live UI →
  API **terverifikasi** 2026-12-06 (termasuk filter tahun dari toggle Tahun);
  B6 final test-50 selesai; **final run 7×115 selesai** (2026-12-06, 13 jam 58
  menit, lihat `reports/final_7x115.md`); fairness r2 menunggu artefak B4/B5
  resmi.

## 1. Ringkasan

Blok C menambahkan serving layer di atas B6:

- FastAPI `/health`, `/configs`, `/ask`
- Streamlit UI
- Fallback eksplisit untuk lima kondisi gagal
- B6 final test-50 dengan `configs/b6_redteam.yaml`
- Keputusan A7: konteks final **6k**

B0-B5 final test-50 memakai report resmi karena artefak lokalnya tidak tersedia
di checkout ini. Pada 2026-12-06 seluruh 7 config dijalankan ulang pada 115
query (`reports/final_7x115.md`).

## 2. File baru/berubah

| File | Isi |
| --- | --- |
| `app/api.py` | FastAPI app (`/health`, `/ready`, `/configs`, `/benchmark`, `/ask`) |
| `app/service.py` | lazy service + fallback orchestration + metadata config |
| `app/fallback.py` | fallback schema-valid |
| `app/benchmark.py` | tabel B0-B6 dan metadata mode untuk API/UI |
| `app/ui.py` | Streamlit UI landing + chat + tab Configs & Benchmark |
| `app/theme.py` | tema, font self-hosted, bubble compact, tabel benchmark |
| `app/static/fonts/` | woff2 Cormorant Garamond, Source Sans 3, IBM Plex Mono |
| `tools/final_run.py` | runner matriks final + manifest hash |
| `.streamlit/config.toml` | tema Streamlit + headless |
| `docs/screenshots/` | screenshot chat, evidence/trace, form, landing |
| `tests/integration/test_api_smoke.py` | smoke API |
| `tests/unit/test_app_fallback.py` | unit fallback |
| `tests/unit/test_serving_service.py` | timeout/adapter/retriever/verifier/schema/tool |
| `Makefile` | target `api`, `ui`; lint termasuk `app` |
| `scripts/tasks.ps1` | task `api`, `ui`; lint termasuk `app` |
| `pyproject.toml` | dev dependency `httpx` untuk TestClient |

## 3. API

Jalankan:

```powershell
uv run uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Endpoint:

- `GET /health`
- `GET /ready` (503 bila tidak ada config yang bisa dimuat)
- `GET /configs` (metadata retrieval/verifier/abstain/budget/security)
- `GET /benchmark` (tabel B0-B6 test-50 + provenance + warning)
- `POST /ask`

Default publik: `b6_redteam` dengan:

```yaml
security:
  sanitize_evidence: true
  redact_pii: true
```

Request `/ask`:

```json
{
  "question": "How long is the 1796 cheap seed cake baked?",
  "config_id": "b6_redteam",
  "query_id": "adhoc",
  "as_of": 1796,
  "filters": null,
  "timeout_s": 360
}
```

Default `timeout_s` adalah 360 detik (p95 B6 ~320 detik). Ekor multi-hop masih
bisa melewati 360 detik (~680 detik), jadi naikkan sampai 600 detik bila perlu.

Respons memuat answer, claims, evidence, trace, schema_valid, latency, dan
fallback/warnings.

## 4. UI

```powershell
uv run python -m streamlit run app/ui.py
```

UI memiliki dua tab: **Chat** dan **Configs & Benchmark**.

Chat:

- layout **clean full-screen**: top bar tipis (Chat/Benchmark, mode, status,
  `+ Baru`), thread scroll, composer fixed; appbar marketing dihapus
- sidebar ramping: mode B6 Guarded / B6 Agent off / B5 LoRA, Advanced, toggle
  tahun, bersihkan, Tentang
- header bot ringkas; jawaban + klaim tanpa label `JAWABAN`
- schema/retrieved/latency/confidence/trace/raw di expander **Detail**
- evidence di expander **Bukti · N**, 3 kartu per halaman + `Lihat semua`
- history 20 pesan + `Muat sebelumnya`
- status API/lokal di top bar; banner panjang dihapus
- mobile: drawer dengan tombol menu dan composer safe-area

Configs & Benchmark:

- tabel B0-B6 saja; intro panjang dihapus
- catatan singkat **menjawab ≠ benar**
- provenance dan detail B6 di expander
- di mobile kolom retrieval/verifier/agent disembunyikan agar tabel muat

Font self-hosted di `app/static/fonts/` (Cormorant Garamond, Source Sans 3, IBM
Plex Mono); tidak ada `@import` Google Fonts. UI mengambil metadata dari
`/configs` dan `/benchmark`; bila API hidup, `/ask` juga lewat API, bila mati
UI menampilkan banner dan memakai service lokal.

Screenshot terbaru ada di `docs/screenshots/`:

- `ui_answer.png` - chat compact, claims, pagination evidence
- `ui_benchmark.png` - tab Configs & Benchmark
- `ui_evidence_trace.png` - evidence + trace expander
- `ui_landing.png` - landing page desktop
- `ui_chat_mobile.png` - chat mobile
- `ui_landing_mobile.png` - landing mobile

Screenshot diambil dari mode demo (`?view=chat&demo=1`) tanpa memanggil model;
status top bar menunjukkan `lokal` saat API tidak dijalankan. Satu request live sudah diverifikasi pada sesi
sebelumnya: `q008` selesai ~124,5 detik, menjawab “Six ounces of rice”,
5 retrieved, 1 claim SUPPORTED, 3 tool call. Jalur UI → API `/ask` belum diuji
live pada sesi ini; fallback lokal tersedia.

## 5. Fallback

| Kondisi | Perilaku |
| --- | --- |
| Retrieval kosong | abstain `no_recipe` (pipeline + service) |
| Timeout | abstain `format_error` + flag |
| Adapter gagal load | base model + `adapter_error=true` |
| Tool error | lanjut + warning |
| Schema invalid | abstain `format_error` |

## 6. B6 final test-50

Config: `configs/b6_redteam.yaml`
Out dir: `artifacts/runs/final/b6-test50-s1/`

| Item | Nilai |
| --- | ---: |
| Schema valid | 49/50 |
| Abstain | 41/50 |
| Menjawab | 9 |
| Verification | 29 query, 9 supported, 10 refuted |
| Tool calls | 71 |
| Unsafe calls | 0 |
| Budget overruns | 0 |
| Mean tool correctness | 0,9733 |
| Latency p50 | 110.208,76 ms |
| Latency p95 | 319.736,84 ms |

Query dijawab: `q002`, `q008`, `q012`, `q025`, `q027`, `q028`, `q031`, `q035`,
`q056`. Schema invalid: `q041`.

Artefak:

| File | SHA-256 |
| --- | --- |
| results | `29a5f569482d9dd7e30e93df3dd36473a4ade15fac9f750937f711430d8d3d8e` |
| summary | `b5f3ceb0b651d845246047b8b1a8f076baf26a5805832a3650493d645595b5b4` |
| trace | `255bb453353b3e611f48afb81ae867e97878999666b1bfcc9c9d84d0ce7a9a58` |

## 7. Final test-50 table

| Config | Schema | Abstain | Menjawab |
| --- | ---: | ---: | ---: |
| B0 | 47/50 | 4 | 46 |
| B1 | 47/50 | 4 | 46 |
| B2 | 50/50 | 0 | 50 |
| B3 | 43/50 | 7 | 43 |
| B4 r2 | 49/50 | 44 | 6 |
| B5 r2 | 50/50 | 42 | 8 |
| B6 redteam | 49/50 | 41 | 9 |

**Deviasi rencana (tertutup):** acceptance awal adalah 7 config × 115 query.
Tabel test-50 di atas adalah bukti historis; pada 2026-12-06 final run 7×115
selesai (13 jam 58 menit) dan semua config kini punya artefak lokal + hash di
`artifacts/runs/final/`. Ringkasan:

| Config | Schema | Abstain | Menjawab |
| --- | ---: | ---: | ---: |
| B0 | 107/115 | 10 | 105 |
| B1 | 108/115 | 7 | 108 |
| B2 | 113/115 | 2 | 113 |
| B3 | 103/115 | 12 | 103 |
| B4 | 111/115 | 98 | 17 |
| B5 | 115/115 | 103 | 12 |
| B6 redteam | 112/115 | 99 | 16 |

Detail verifikasi, slice, hash, dan catatan ada di `reports/final_7x115.md`.

**Kualitas jawaban:** “9 menjawab” adalah schema-answered, bukan 9 benar.
Spot-check manual: 7/9 plausibel; `q002` memakai passage roast veal (salah
resep) dan `q056` tidak menjawab “dua resep”. Jangan pakai keduanya sebagai
contoh demo, dan jangan tuning dari test-50.

Lihat `reports/final_test50.md`.

## 8. A7 final

Keputusan: **6k**.

- A7 dev: 2k overrun 20/20; 6k 0/20.
- B6 final test-50: 0/50 overrun.
- A7 test-50 terpisah tidak dijalankan; ini deviasi.

Lihat `reports/a7_final.md`.

## 9. Fairness audit

Belum dijalankan ulang. Artefak B4 r2 dan B5 test-50 resmi tidak tersedia lokal.
Report `reports/fairness_audit.md` yang ada masih memakai B4 pra-r2.

Lois harus menjalankan ulang setelah artefak tersedia:

```powershell
uv run python tools/fairness_audit.py `
  --run b4=artifacts/runs/b4-test50-s1-r2/results.jsonl `
  --run b5=artifacts/runs/b5-test50-s1-vio/results.jsonl `
  --queries benchmark/queries_test.jsonl `
  --docs data/processed/docs.jsonl `
  --out reports/fairness_audit.md
```

## 10. Test dan validasi

```powershell
uv run pytest -q
uv run ruff check src tests tools redteam app
```

Status:

- Full suite lulus (334 test, termasuk retrieval kosong, retriever/verifier
  gagal, schema invalid, `/ready`, `/benchmark`, dan pagination history).
- Ruff bersih.
- API smoke dengan stub lulus.
- `/health`, `/configs`, `/benchmark` service asli lulus.
- Fallback lima skenario tercakup unit test.
- UI diverifikasi visual desktop dan mobile; screenshot diperbarui.
- Final run 7×115 **selesai** 2026-12-06; lihat `reports/final_7x115.md`.

## 11. Handoff ke Lois

1. Live UI → API **sudah diverifikasi** 2026-12-06 (`q008` tanpa filter,
   `q028`/`q035` dengan toggle Tahun aktif, Detail menulis “via API”); screenshot
   terbaru ada di `docs/screenshots/`. Detail hasil: `reports/serving.md`.
   UI kini mengirim filter tahun (`year_min`/`year_max`) ke `POST /ask`.
2. `/health`, `/configs`, `/benchmark`, `/ask` dengan `b6_redteam` sudah
   diverifikasi live.
3. Jalankan ulang fairness audit setelah artefak B4/B5 resmi tersedia.
4. Jangan tuning dari test-50.
5. Jangan commit adapter/logs/artifacts.
6. Perbarui laporan/demo dan tag final setelah approval koordinator.

## 12. Guardrail

- Jangan mengubah config B4/B5/B6 beku.
- Jangan memakai test-50 untuk memilih parameter.
- Jangan commit adapter, logs, `artifacts/`, `redteam/index/`, `redteam/results/`.
- Jangan klaim fairness final dari report pra-r2.
- Jangan klaim B6 final tanpa menyebut biaya latency dan `q041` format error.
