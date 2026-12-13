# ADR-005 — Tanpa GGUF/kuantisasi

- **Status:** accepted
- **Date:** 2026-12-12
- **Owner:** A (Vio)
- **Related:** `RENCANA_LENGKAP.md` §5, §24; `configs/b4.yaml`, `configs/b5_final.yaml`

## Context

Proyek membandingkan B4 (base model) dan B5 (base + adapter LoRA). Jika salah satu sisi memakai kuantisasi GGUF/int8, perbedaan hasil tidak lagi hanya berasal dari adapter.

## Decision

Tetap memakai **Hugging Face Transformers dengan `float32`** untuk B0–B6. Tidak memakai GGUF, llama.cpp, atau kuantisasi 4/8-bit pada eksperimen final.

## Consequences

- B4 vs B5 menjadi perbandingan yang bersih: base model, prompt, retrieval, dan decoding sama; hanya adapter yang berbeda.
- Adapter, tokenizer, dan model NLI tetap kompatibel tanpa konversi tambahan.
- Konsekuensinya lebih banyak RAM dan latency CPU dibanding GGUF.
- Optimasi kuantisasi dapat menjadi pekerjaan lanjutan, tetapi bukan bagian dari klaim final saat ini.

## Alternatives considered

| Alternatif | Alasan tidak dipakai |
| --- | --- |
| GGUF Q4/Q8 | Menambah confound kuantisasi dan memutus pipeline PEFT |
| int8 dynamic quantization | Belum diuji stabilitasnya untuk generasi + verifier |
| llama.cpp | Ekosistem berbeda; adapter/NLI perlu jalur terpisah |
