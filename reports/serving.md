# Week 4 C - Serving API, UI, dan Fallback

- **Tanggal:** 2026-12-05
- **Owner:** C (Dhea)
- **Branch:** `feat/w4-c-serving`
- **Base:** `feat/w4-b-redteam` (`289884e`)

## Ringkasan

Blok C menambahkan layer serving di atas pipeline B6:

- FastAPI: `/health`, `/ready`, `/configs`, `/benchmark`, `/runs/{run_id}`, `/ask`
- Structured request log: `logs/serving.jsonl` (gitignored, tanpa teks pertanyaan mentah)
- Streamlit UI: pilih config, tanya, lihat jawaban, claims, evidence, trace
- Fallback eksplisit untuk lima kondisi gagal
- Smoke test API dan unit test fallback

Default endpoint publik memakai `configs/b6_redteam.yaml` dengan sanitasi
evidence dan redaksi PII aktif.

## File

| File | Isi |
| --- | --- |
| `app/api.py` | FastAPI app dan endpoint |
| `app/service.py` | lazy loader retriever/generator/verifier + fallback |
| `app/fallback.py` | helper fallback schema-valid |
| `app/ui.py` | Streamlit UI chat + landing, tab Configs & Benchmark |
| `app/theme.py` | tema, font self-hosted, bubble compact, tabel benchmark |
| `app/benchmark.py` | tabel B0-B6 + metadata mode (dipakai API dan UI) |
| `app/static/fonts/` | woff2 Cormorant Garamond, Source Sans 3, IBM Plex Mono |
| `tools/final_run.py` | runner matriks final + manifest hash |
| `tests/integration/test_api_smoke.py` | smoke API dengan stub pipeline |
| `tests/unit/test_app_fallback.py` | unit fallback |
| `tests/unit/test_serving_service.py` | timeout, adapter, retriever/verifier, schema, tool warning |
| `tests/unit/test_ui_helpers.py` | pagination history menjaga batas pesan user |

## API

Jalankan:

```powershell
uv run uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Atau:

```powershell
.\scripts\tasks.ps1 api
```

Endpoint:

### `GET /health`

Contoh respons:

```json
{
  "status": "ok",
  "service": "recipe-intelligence",
  "default_config": "b6_redteam",
  "configs": 10,
  "model_loaded": false,
  "index_loaded": false
}
```

`model_loaded`/`index_loaded` menjadi `true` setelah model/index pertama kali
dimuat (lazy).

### `GET /ready`

Mengembalikan `200` dengan jumlah config yang berhasil dimuat, atau `503` bila
tidak ada config yang bisa dimuat.

### `GET /configs`

Mengembalikan allowlist config. Path config arbitrer ditolak. Tiap item memuat
`retrieval` (mode, chunking, rerank, final_k), `verification` (enabled, model),
`abstain`, `budget`, dan `security` sehingga UI tidak perlu menebak komponen.

### `GET /benchmark`

Mengembalikan tabel B0-B6 test-50 (`schema_valid`, `abstain`, `answered`,
provenance report/lokal), catatan “menjawab ≠ benar”, dan provenance. Sumber
tunggalnya `app/benchmark.py`, dipakai juga saat API mati.

### `GET /runs/{run_id}`

Mengembalikan `summary` dan (bila ada) `manifest` dari run yang selesai.
`run_id` dicari di `artifacts/runs/<run_id>/` lalu subdirektori
`final-test50/`, `final/`, `variance/`. `run_id` divalidasi dengan pola
allowlist dan penolakan `..`/path traversal; run yang tidak ada → `404`.

### `POST /ask`

Request:

```json
{
  "question": "How long is the 1796 cheap seed cake baked?",
  "config_id": "b6_redteam",
  "query_id": "adhoc",
  "as_of": 1796,
  "filters": null,
  "scope": null,
  "timeout_s": 360
}
```

Alias `query` dan `config` juga diterima di samping `question`/`config_id`.
Field `scope` opsional diteruskan ke query runner.

Default API `timeout_s` adalah **120 detik** sesuai spesifikasi. UI mengirim
**360 detik** secara eksplisit karena p95 B6 test-50 ~320 detik; ekor
multi-hop masih bisa melewati 360 detik (~680 detik), jadi client boleh
menaikkan sampai 600 detik.

Setiap request ditulis ke `logs/serving.jsonl` (gitignored) dengan field:
`request_id`, `timestamp`, `config_id`, `query_id`, `question_sha256`
(bukan teks mentah), `as_of`, `filters`, `scope`, `latency_ms`, `wall_ms`,
`schema_valid`, `abstain`, `abstain_reason`, `fallback_trigger`,
`fallback_triggered`, `error`, `served_by`. Append dijaga lock; kegagalan log
tidak menggagalkan request.

Respons memuat:

- `request_id`
- `answer`
- `claims` + verdict
- `retrieved` evidence
- `agent.trace`
- `schema_valid`
- `latency_ms`
- `fallback`/`warnings` jika ada

Config tidak dikenal → `400`. Question kosong → `422`.

## UI

Jalankan:

```powershell
uv run python -m streamlit run app/ui.py
```

Atau:

```powershell
.\scripts\tasks.ps1 ui
```

UI menampilkan:

- landing page editorial (hero image, floating nav, search, stats, features)
- layout **clean full-screen**: top bar tipis untuk tab Chat/Benchmark, mode,
  status sumber, dan `+ Baru`; tidak ada hero/appbar marketing di halaman chat
- mode utama **B6 Guarded / B6 Agent off / B5 LoRA** di sidebar; B0-B4 hanya di
  expander **Advanced**
- header bot `Recipe Intelligence` + pill mode + badge contoh + jam;
  bubble user dan assistant compact, tanpa label `Kamu`/`JAWABAN`
- jawaban dan klaim ringkas; schema, retrieved, latency, confidence, trace, dan
  raw response dipindah ke expander **Detail**
- evidence masuk expander **Bukti · N**, **3 kartu per halaman** dengan
  `← Sebelumnya`, `Berikutnya →`, dan `Lihat semua`; halaman disimpan per pesan
- riwayat **20 pesan** terakhir dengan tombol `Muat N pesan sebelumnya`
- top bar menampilkan status `API`/`lokal`; banner API panjang dihapus
- tab Benchmark hanya berisi tabel B0-B6 + catatan singkat; provenance dan
  detail B6 ada di expander
- sidebar lebih ramping: mode, Advanced, toggle tahun, bersihkan, dan Tentang;
  input tahun hanya muncul saat toggle aktif
- mobile: sidebar drawer dengan tombol menu, composer safe-area, dan tabel
  benchmark menyembunyikan kolom komponen agar tidak perlu scroll horizontal

Font sekarang self-hosted di `app/static/fonts/`: **Cormorant Garamond** untuk
display, **Source Sans 3** untuk body/UI, dan **IBM Plex Mono** untuk label
teknis. Tidak ada lagi `@import` Google Fonts.

Metadata config/benchmark diambil dari API (`/configs`, `/benchmark`) memakai
`httpx`. Bila API hidup, `/ask` juga dikirim ke API; bila API mati, UI
menampilkan banner dan memakai service lokal. Respons live menampilkan status
bertahap dan timer; tombol “Lihat contoh instan” menampilkan contoh rice bread
tanpa memanggil model.

Screenshot UI terbaru:

![Chat compact dan pagination](../docs/screenshots/ui_answer.png)

![Tab Configs & Benchmark](../docs/screenshots/ui_benchmark.png)

![Evidence dan trace](../docs/screenshots/ui_evidence_trace.png)

![Landing page](../docs/screenshots/ui_landing.png)

![Chat mobile](../docs/screenshots/ui_chat_mobile.png)

![Landing mobile](../docs/screenshots/ui_landing_mobile.png)

Screenshot diambil dari mode demo tanpa memanggil model; status `lokal`
ditampilkan karena API tidak dijalankan. Screenshot lama yang menampilkan
timeout 120 detik sudah diganti (UI memakai timeout 360 detik).

Validasi live di UI: pertanyaan `q008` (rice bread 1824) selesai dalam
**124,5 detik**, menjawab “Six ounces of rice”, 5 retrieved passage, 1 claim
SUPPORTED, dan 3 tool call. Ini membuktikan UI + pipeline berjalan, bukan hanya
demo.

## Analisis jawaban dan abstain

Final B6 test-50 mencatat 9 jawaban schema-valid, tetapi spot-check manual
menunjukkan **7/9 plausibel**: `q002` memakai passage roast veal (salah resep)
dan `q056` tidak menjawab “dua resep”. Detail ada di
[`reports/final_test50.md`](final_test50.md).

Abstain 41/50 terdiri dari 40 `not_specified` dan 1 `format_error`. Tidak ada
`no_recipe` karena retrieval selalu mengembalikan hit; jalur retrieval kosong
tetap diuji di unit test.

Latency B6: p50 **110 detik**, p95 **320 detik**, mean 147 detik; mean token
agent 3.562 dan maksimum 5.703 dari budget 6.000. Ekor multi-hop p95 mencapai
**680 detik**, di atas timeout UI 360 detik dan batas API 600 detik.

## Fallback

| Kondisi | Perilaku |
| --- | --- |
| Retrieval kosong | abstain `no_recipe` (pipeline, ditegakkan juga di service) |
| Timeout > `timeout_s` | abstain `format_error` + flag timeout |
| Adapter gagal load | coba base model + `adapter_error=true` |
| Retriever gagal load | fallback `retriever_error` |
| Verifier gagal load | fallback `verifier_error` |
| Tool error | lanjut + warning |
| Schema invalid setelah repair | abstain `format_error`, evidence/trace tetap disimpan |

## Test dan validasi

```powershell
uv run pytest -q
uv run ruff check src tests tools redteam app
```

Status:

- Full suite lulus (**TEST_COUNT test**), termasuk smoke `/benchmark`,
  `/runs`, request log, dan pagination history.
- Ruff bersih (`uv run ruff check src tests tools redteam app`).
- Smoke API dengan stub pipeline lulus.
- `/health`, `/configs`, `/benchmark`, `/runs/{run_id}`, dan `/ask` dengan
  service asli/stub lulus; path traversal ditolak dan log tidak memuat
  pertanyaan mentah.
- Fallback lima skenario tercakup unit test, termasuk retrieval kosong,
  retriever gagal, verifier gagal, dan schema invalid yang tetap menyimpan
  evidence/trace.
- Final run **7 config × 115 query** selesai: `reports/final_7x115.md`.
- B6 final test-50 dijalankan terpisah: lihat `reports/final_test50.md`.
- Verifikasi visual desktop + mobile: chat, pagination evidence, trace, tab
  benchmark, landing.

### Verifikasi live UI → API (2026-12-06)

API `:8000` dan UI `:8501` dijalankan bersamaan; top bar UI menampilkan status
**API**. Hasil:

| Uji | Hasil |
| --- | --- |
| `q008` lewat UI: *How much rice goes into the 1824 rice bread?* | **Six ounces of rice**, SUPPORTED, confidence 0,90, 5 evidence, 2 mnt 31 dtk; panel Detail menulis **via API** |
| `q028` lewat UI sebelum perbaikan filter: *How long does the 1887 beefsteak roll bake in a brisk oven?* | abstain `not_specified`, baik tanpa maupun dengan `as_of 1887` |
| `q021` lewat API (`as_of 1871`): *How long are the 1871 quinces steamed in the oven?* | **one hour**, SUPPORTED, 88 dtk |
| `q031` lewat API (`as_of 1896`): *How long is the 1896 apple pie baked?* | **approximately 45 minutes**, SUPPORTED, 78 dtk |

### Perbaikan filter tahun UI (2026-12-06)

Awalnya UI hanya mengirim `as_of`, bukan `filters` seperti runner benchmark,
sehingga `q028` abstain. UI sekarang menurunkan filter tahun dari toggle
**Tahun**: `{"year_min": as_of, "year_max": as_of}` (helper `_build_filters`),
dikirim ke `POST /ask` dan ke fallback `service.ask`. Tanpa toggle, payload
tidak berubah.

| Uji setelah perbaikan | Hasil |
| --- | --- |
| `q028` lewat UI, Tahun **1887** | **half an hour**, SUPPORTED, confidence 0,90, 5 retrieved, 1 mnt 42 dtk, 2 langkah, 1 tool call; panel Detail menulis **via API** |
| `q035` lewat UI, Tahun **1896** | **20 minutes**, SUPPORTED, 3 bukti, ~1 mnt; Detail **via API** |

Log API mencatat tepat **2 `POST /ask`** untuk kedua pertanyaan itu, jadi
jalurnya live, bukan mock. Filter buku belum ditambahkan karena filter tahun
sudah cukup untuk kedua kasus ini.

Kesimpulan: jalur **UI → `POST /ask` terbukti live**, dan toggle Tahun kini
mengirim filter yang sama dengan runner benchmark. Contoh demo yang aman:
`q008` (tanpa Tahun) serta `q028`/`q035` dengan Tahun aktif.

## Batasan

- Model dimuat lazy; request pertama akan lambat.
- Timeout membatasi respons API, tetapi thread generation yang sedang berjalan
  tidak bisa dibunuh paksa di Python.
- Screenshot UI diambil dari mode demo, bukan request model live. Jalur
  `UI → API /ask` sudah diuji live terpisah pada 2026-12-06 (lihat di atas).
- Tabel benchmark adalah ringkasan test-50; angka final resmi ada di
  `reports/final_test50.md` (batch B2). Matriks 115 (komposisi) ada di
  `reports/final_7x115.md`.
- Final run 7×115 selesai 2026-12-06 (13 jam 58 menit); artefak dan hash ada di
  `artifacts/runs/final/` (gitignored), ringkasan di `reports/final_7x115.md`.
- A7 test-50 sudah dijalankan B (`reports/a7_test50.md`); keputusan tetap 6k.
- Fairness final memakai B4 r2 + B5 `b5_final` batch test-50
  (`reports/fairness_audit.md`).
