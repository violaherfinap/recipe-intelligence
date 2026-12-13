# ADR-006 — NLI sebagai verifier, bukan LLM-as-judge

- **Status:** accepted
- **Date:** 2026-12-12
- **Owner:** A (Vio)
- **Related:** `RENCANA_LENGKAP.md` §9, §24; `configs/b4.yaml`; `reports/verifier_calibration.md`

## Context

Sistem perlu memutuskan apakah klaim jawaban didukung passage. Generator hanya 0.5B, sehingga memakai generator yang sama sebagai judge berisiko bias dan tidak reliabel.

## Decision

Gunakan **`cross-encoder/nli-deberta-v3-base`** sebagai verifier independen:

- premise = passage (dengan konteks judul/tahun),
- hypothesis = klaim atomik,
- threshold entailment `0.5`,
- `premise_context: true`,
- `max_repair_rounds: 2`,
- abstain jika klaim tidak didukung (`abstain_on_unsupported: true`).

## Consequences

- Verifier tidak berbagi parameter dengan generator, sehingga lebih independen.
- Coverage turun: B4 test-50 abstain 44/50, tetapi tidak ada false confident verdict pada no-evidence.
- Premise context menaikkan balanced accuracy dari 0.6225 ke 0.8676.
- Klaim agregat/multi-hop masih sulit diverifikasi per passage; ini batasan yang harus dilaporkan.

## Alternatives considered

| Alternatif | Alasan tidak dipakai |
| --- | --- |
| LLM-as-judge dari generator 0.5B | Terlalu lemah dan bias |
| Tanpa verifier | A3 off menjawab lebih banyak, termasuk jawaban salah |
| Overlap string/ROUGE | Tidak menangkap entailment/contradiction |
