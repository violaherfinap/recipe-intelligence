# ADR-004 — LoRA vs QLoRA di CPU

- **Status:** accepted
- **Date:** 2026-12-12
- **Owner:** A (Vio)
- **Related:** `RENCANA_LENGKAP.md` §5, §9, §24; `train/lora_config.yaml`; `reports/b5_train65.md`

## Context

Eksperimen B5 membutuhkan fine-tuning parameter-efficient di CPU. Pilihan utama adalah LoRA penuh fp32 atau QLoRA 4-bit. Lingkungan tidak memiliki GPU, dan stabilitas QLoRA di CPU menjadi risiko.

## Decision

Gunakan **PEFT LoRA** pada base model yang sama:

- `r=16`, `lora_alpha=32`, `lora_dropout=0.05`
- target modules: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
- dtype `float32`, gradient checkpointing, 1 epoch, dataset v3
- adapter final: `train/adapter_v3/`

## Consequences

- Adapter kecil (~35 MB) dan bisa dipisahkan dari base model.
- Training dapat diselesaikan di CPU dalam hitungan jam, bukan hari.
- B5 adalah **negative result**: schema/coverage membaik, tetapi kualitas jawaban tidak otomatis lebih baik dari B4.
- QLoRA tidak diuji; klaim perbandingan LoRA vs QLoRA tidak boleh dibuat.

## Alternatives considered

| Alternatif | Alasan tidak dipakai |
| --- | --- |
| QLoRA 4-bit | 4-bit di CPU rapuh; menambah confound kuantisasi |
| Full fine-tuning | Terlalu mahal untuk CPU dan tidak perlu untuk pertanyaan PEFT |
| Tanpa fine-tuning | B5 tidak akan ada; B4 tetap baseline |
