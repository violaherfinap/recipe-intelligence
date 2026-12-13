# ADR-003 — Base model 0.5B dan konsekuensi kualitas

- **Status:** accepted
- **Date:** 2026-12-12
- **Owner:** A (Vio)
- **Related:** `RENCANA_LENGKAP.md` §5, §9, §24; `configs/b0.yaml`–`configs/b6.yaml`

## Context

Seluruh sistem B0–B6 harus berjalan di CPU tanpa GPU dan tanpa API berbayar. Model yang dipakai juga harus cukup kecil agar retrieval, verifier, planner, agent, dan LoRA dapat dijalankan berulang pada satu laptop.

## Decision

Gunakan **`Qwen/Qwen2.5-0.5B-Instruct`** dengan `torch_dtype=float32` di CPU untuk semua config. Decoding memakai `max_new_tokens=320`, `temperature=0.2`, `top_p=0.9`, dan `repetition_penalty=1.05`.

## Consequences

- Model dapat dimuat dan dijalankan di CPU; tidak ada biaya API.
- Kualitas generasi terbatas: jawaban pendek, sering abstain, dan lemah pada multi-hop/temporal.
- Banyak kegagalan sistem berasal dari generator 0.5B, bukan hanya retrieval. Karena itu laporan harus memisahkan kegagalan retrieval, verifier, dan generasi.
- Hasil tidak otomatis berlaku untuk model yang lebih besar.

## Alternatives considered

| Alternatif | Alasan tidak dipakai |
| --- | --- |
| Qwen2.5-1.5B/3B | Terlalu berat untuk CPU dan waktu run matriks |
| API model besar | Bertentangan dengan batas biaya/offline dan reproducibility |
| Qwen3-0.6B | Belum menjadi baseline proyek; mode thinking menambah kompleksitas |
