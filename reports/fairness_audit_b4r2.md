# Fairness audit

- Dokumen korpus: 5605
- Query: 50
- Metrik bersifat deskriptif; bukan bukti sistem bebas bias.
- Sitasi = evidence_for pada klaim SUPPORTED.
- HHI rendah = sitasi lebih tersebar; JS rendah = distribusi sitasi
  lebih dekat ke distribusi korpus.

## Ringkasan

| Run | n | Dijawab | Citation HHI | Corpus HHI | JS | Two-sided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| b4_r2 | 50 | 6 | 0.4600 | 0.2283 | 0.3122 | 0/0 (0.0000) |

## Sitasi per sumber

### b4_r2

| source_title | Sitasi | Share sitasi | Share korpus |
| --- | ---: | ---: | ---: |
| The Boston Cooking-School Cook Book | 6 | 0.6000 | 0.3169 |
| The Virginia Housewife; Or, Methodical Cook | 3 | 0.3000 | 0.0794 |
| Miss Leslie's Complete Cookery | 1 | 0.1000 | 0.1490 |
| American Cookery | 0 | 0.0000 | 0.0218 |
| The Whitehouse Cookbook | 0 | 0.0000 | 0.2674 |
| Common Sense in the Household | 0 | 0.0000 | 0.1656 |

## Paritas per slice

### b4_r2

| Slice | n | Dijawab | Abstain | Abstain rate | Schema valid |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 5 | 10 | 0.6667 | 1.0000 |
| multi-hop | 11 | 1 | 10 | 0.9091 | 0.9091 |
| no-evidence | 11 | 0 | 11 | 1.0000 | 1.0000 |
| temporal | 13 | 0 | 13 | 1.0000 | 1.0000 |

## Paritas per as_of

### b4_r2

| as_of | n | Dijawab | Abstain |
| --- | ---: | ---: | ---: |
| 1796 | 4 | 0 | 4 |
| 1824 | 8 | 2 | 6 |
| 1851 | 4 | 1 | 3 |
| 1871 | 10 | 0 | 10 |
| 1887 | 14 | 0 | 14 |
| 1896 | 10 | 3 | 7 |

## Batasan

- n per slice/tahun kecil; angka paritas bersifat eksploratif.
- Benchmark tidak punya label formalitas query. Proxy yang dipakai
  adalah kata pertama pertanyaan (how/which/did/what/...).
- Sitasi hanya dari klaim SUPPORTED; abstain tidak menyumbang sitasi.
- Run B4 yang tersedia di checkout ini adalah artefak pra-r2; angka
  resmi r2 ada di `reports/b4_test50.md` dan harus dipakai untuk
  laporan final bila artefaknya tersedia.
- Jalankan ulang script ini pada hasil final C sebelum klaim akhir.

## Reproduksi

```sh
uv run python tools/fairness_audit.py \
  --run b4=artifacts/runs/b4-test50-s1/results.jsonl \
  --queries benchmark/queries_test.jsonl \
  --docs data/processed/docs.jsonl \
  --out reports/fairness_audit.md
```
