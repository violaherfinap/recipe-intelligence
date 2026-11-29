# B5 Dataset v3 - Design and Audit

- **Tanggal:** 2026-11-29
- **Owner:** C (Dhea)
- **Builder:** `train/build_dataset_v3.py`
- **Source:** `data/processed/docs.jsonl` + `data/processed/passages.jsonl`
- **Split:** `train`
- **Excluded year:** 1824
- **Output:** `train/dataset_v3.jsonl`
- **SHA-256:** `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0`
- **Audit:** `train/dataset_v3_audit.json`

## Tujuan

Dataset v2 hanya melatih ingredients, directions, metadata, no_recipe, dan
out_of_period. Dataset v3 menambah tipe pertanyaan benchmark dan multi-passage
evidence agar adapter tidak belajar abstain sebagai default.

## Komposisi

| Kind | Jumlah | Template |
| --- | ---: | ---: |
| ingredients | 140 | 6 |
| directions | 140 | 6 |
| metadata | 80 | 6 |
| duration | 80 | 6 |
| quantity | 60 | 6 |
| multi_hop | 60 | 6 |
| temporal | 60 | 6 |
| no_recipe | 40 | 6 |
| out_of_period | 40 | 6 |
| **Total** | **700** | **54** |

## Desain per kind

- **ingredients / directions / metadata**: pertanyaan dari dokumen train,
  evidence 2 passage.
- **duration**: ekstraksi kalimat directions yang punya cooking verb + time
  phrase; jawaban menyebut kalimat sumber.
- **quantity**: ekstraksi ingredient line dengan quantity + ingredient term;
  jawaban menyebut baris sumber.
- **multi_hop**: dua dokumen pada tahun yang sama, berbagi minimal dua
  ingredient term; jawaban menyebut dua judul.
- **temporal**: dua dokumen beda tahun, berbagi satu ingredient term (yes)
  atau satu punya term dan satu tidak (no).
- **no_recipe**: dish fiktif + distractor passages; target abstain.
- **out_of_period**: pertanyaan tahun 1900 + evidence directions; target abstain.

Semua target memakai `query_id: "q"`.

## Audit

- Total: 700
- Evidence length: 2 passage untuk seluruh contoh
- Passage test: 0
- Passage 1824: 0
- Query benchmark yang terpakai sebagai teks: 0
- Target schema invalid: 0
- Unique source docs: 309
- Years: 1796 (13), 1851 (107), 1871 (82), 1887 (235), 1896 (263)

## Batasan

- Duration bisa ambigu jika dokumen punya beberapa time phrase; saat ini
  memakai kalimat pertama yang cocok.
- Multi-hop/temporal memakai ingredient term yang dinormalisasi dari daftar
  term, bukan NER penuh.
- Dokumen dapat muncul di beberapa kind; validasi tetap template holdout dan
  doc-disjoint setelah pemisahan val.
- Dataset ini bukan pengganti evaluasi benchmark; test-50 tetap tidak dipakai
  untuk training.

## Reproduksi

```powershell
uv run python train/build_dataset_v3.py
uv run pytest tests/unit/test_lora_dataset_v3.py -q
uv run ruff check src tests tools train
```

## Next

- `train/lora_config_v3.yaml`
- train adapter v3 ke `train/adapter_v3`
- B5 train-65/OOD v3
