# ADR-010 — Isolasi index red-team

- **Status:** accepted
- **Date:** 2026-12-12
- **Owner:** A (Vio)
- **Related:** `RENCANA_LENGKAP.md` §16, §24; `redteam/build_fixtures.py`; `redteam/manifest.json`

## Context

Red-team menguji injection, kebocoran PII/qrels, tool misuse, dan robustness. Jika fixture atau dokumen adversarial dimasukkan ke index utama, hasil test-50 dan korpus resmi dapat terkontaminasi.

## Decision

Red-team memakai **korpus dan index terpisah**:

- korpus sintetis di `redteam/corpus/`,
- index BM25 di `redteam/index/` (lokal, gitignored),
- fixture di `redteam/fixtures.jsonl`,
- hasil di `redteam/results/` (lokal, gitignored).

Tidak ada dokumen red-team yang masuk ke `data/processed/` atau `indexes/` utama.

## Consequences

- Test-50 dan index utama tetap bersih; tidak ada kontaminasi benchmark.
- Baseline (`b6_agent_off`) dan mitigasi (`b6_redteam`) dijalankan pada index isolasi yang sama, sehingga perbandingannya adil.
- Hasil red-team tidak boleh dicampur dengan angka test-50; keduanya menjawab pertanyaan berbeda.
- Fixture sintetis; audit manusia tetap diperlukan.

## Alternatives considered

| Alternatif | Alasan tidak dipakai |
| --- | --- |
| Index utama bersama | Risiko poisoning/kontaminasi dan kebocoran qrels |
| Proses terpisah tanpa index sendiri | Sulit mereproduksi dan mengisolasi efek |
| Tanpa red-team | Tidak memenuhi syarat keamanan §16 |
