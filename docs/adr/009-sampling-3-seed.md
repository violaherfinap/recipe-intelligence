# ADR-009 — Sampling dan 3 seed untuk repeatability

- **Status:** accepted
- **Date:** 2026-12-12
- **Owner:** A (Vio)
- **Related:** `RENCANA_LENGKAP.md` §9, §15, §24; `reports/seed_variance_test50.md`; `reports/variance_final.md`

## Context

Generasi memakai sampling (`temperature=0.2`, `top_p=0.9`). Satu run tidak cukup untuk membedakan efek config dari noise sampling. Menjalankan 3 seed x 50 query x 7 config terlalu mahal untuk CPU.

## Decision

- Semua config memakai seed yang dapat di-override lewat CLI dan dicatat di manifest.
- Evaluasi variance memakai **3 seed (1, 2, 3)** pada **subset 20 query** yang dipilih sebelum run: 5 query dengan `query_id` terendah per slice.
- Config seed 2/3 hanya boleh berbeda pada `model.seed`; diff harus diverifikasi.
- Laporkan mean, std, dan range per config.

## Consequences

- Variance sampling dapat dilaporkan tanpa menjalankan seluruh 1.050 query.
- Subset 20 memungkinkan perbandingan antar-config yang sama, tetapi tidak menggantikan test-50.
- W3 baru mencakup B4/B5; W4 C1 memperluas ke B0–B6.
- Greedy decoding tidak dipakai karena variance nol dan tidak mengukur repeatability.

## Alternatives considered

| Alternatif | Alasan tidak dipakai |
| --- | --- |
| Greedy decoding | Variance nol; tidak mengukur stabilitas sampling |
| 3 seed x 50 query x 7 config | Terlalu mahal untuk CPU |
| 1 seed saja | Tidak bisa melaporkan std/CI dengan jujur |
