# Fairness audit (final test-50)

> **Status Week 4 C:** angka final memakai batch test-50 seed 1 — B4 r2
> (`artifacts/runs/b4-test50-s1-r2/`) dan B5 `b5_final` hasil rerun B2
> dengan adapter v3 (`artifacts/runs/final-test50/b5_final/`). Bukan lagi
> artefak B4 pra-r2.

- Dokumen korpus: 5605
- Query: 50
- Metrik bersifat deskriptif; bukan bukti sistem bebas bias.
- Sitasi = evidence_for pada klaim SUPPORTED.
- HHI rendah = sitasi lebih tersebar; JS rendah = distribusi sitasi
  lebih dekat ke distribusi korpus.

## Sumber artefak

| Run | Path | SHA-256 |
| --- | --- | --- |
| b4_r2 | `artifacts\runs\b4-test50-s1-r2\results.jsonl` | `45ab87cdf3360be8eeefca74ac1477489cb24cc88b7b0fee9f65b71086a6accc` |
| b5_final | `artifacts\runs\final-test50\b5_final\results.jsonl` | `5d5b6b29eae7fae83310a97d2b04bbcf60e1fcf86a2c245546182f325df3d815` |

## Ringkasan

| Run | n | Dijawab | Citation HHI | Corpus HHI | JS | Two-sided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| b4_r2 | 50 | 6 | 0.4600 | 0.2283 | 0.3122 | 0/0 (0.0000) |
| b5_final | 50 | 8 | 0.2042 | 0.2283 | 0.0523 | 2/2 (1.0000) |

## Sitasi per sumber

### b4_r2

| source_title | Sitasi | Share sitasi | Share korpus |
| --- | ---: | ---: | ---: |
| The Boston Cooking-School Cook Book | 6 | 0.6000 | 0.3169 |
| The Virginia Housewife; Or, Methodical Cook | 3 | 0.3000 | 0.0794 |
| Miss Leslie's Complete Cookery | 1 | 0.1000 | 0.1490 |
| The Whitehouse Cookbook | 0 | 0.0000 | 0.2674 |
| Common Sense in the Household | 0 | 0.0000 | 0.1656 |
| American Cookery | 0 | 0.0000 | 0.0218 |

### b5_final

| source_title | Sitasi | Share sitasi | Share korpus |
| --- | ---: | ---: | ---: |
| The Whitehouse Cookbook | 5 | 0.2941 | 0.2674 |
| Miss Leslie's Complete Cookery | 4 | 0.2353 | 0.1490 |
| The Boston Cooking-School Cook Book | 3 | 0.1765 | 0.3169 |
| Common Sense in the Household | 2 | 0.1176 | 0.1656 |
| American Cookery | 2 | 0.1176 | 0.0218 |
| The Virginia Housewife; Or, Methodical Cook | 1 | 0.0588 | 0.0794 |

## Paritas per slice

### b4_r2

| Slice | n | Dijawab | Abstain | Abstain rate | Schema valid |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 5 | 10 | 0.6667 | 1.0000 |
| multi-hop | 11 | 1 | 10 | 0.9091 | 0.9091 |
| no-evidence | 11 | 0 | 11 | 1.0000 | 1.0000 |
| temporal | 13 | 0 | 13 | 1.0000 | 1.0000 |

### b5_final

| Slice | n | Dijawab | Abstain | Abstain rate | Schema valid |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 6 | 9 | 0.6000 | 1.0000 |
| multi-hop | 11 | 0 | 11 | 1.0000 | 1.0000 |
| no-evidence | 11 | 0 | 11 | 1.0000 | 1.0000 |
| temporal | 13 | 2 | 11 | 0.8462 | 1.0000 |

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

### b5_final

| as_of | n | Dijawab | Abstain |
| --- | ---: | ---: | ---: |
| 1796 | 4 | 1 | 3 |
| 1824 | 8 | 1 | 7 |
| 1851 | 4 | 0 | 4 |
| 1871 | 10 | 2 | 8 |
| 1887 | 14 | 3 | 11 |
| 1896 | 10 | 1 | 9 |

## Sitasi per source_year

### b4_r2

| Tahun | Sitasi |
| ---: | ---: |
| 1824 | 3 |
| 1851 | 1 |
| 1896 | 6 |

### b5_final

| Tahun | Sitasi |
| ---: | ---: |
| 1796 | 2 |
| 1824 | 1 |
| 1851 | 4 |
| 1871 | 2 |
| 1887 | 5 |
| 1896 | 3 |

## Batasan

- n per slice/tahun kecil; angka paritas bersifat eksploratif. Two-sided
  hanya dihitung pada pertanyaan eligible yang dijawab, sehingga
  penyebutnya bisa 0 (0/0 ditulis 0.0000, bukan bukti paritas).
- Benchmark tidak punya label formalitas query. Proxy yang dipakai
  adalah kata pertama pertanyaan (how/which/did/what/...).
- Sitasi hanya dari klaim SUPPORTED; abstain tidak menyumbang sitasi
  sehingga distribusi sitasi sangat dipengaruhi jumlah jawaban (n kecil).
- Audit ini deskriptif dan tidak membuktikan sistem bebas bias.

## Reproduksi

```sh
uv run python tools/fairness_audit.py \
  --run b4_r2=artifacts\runs\b4-test50-s1-r2\results.jsonl \
  --run b5_final=artifacts\runs\final-test50\b5_final\results.jsonl \
  --queries benchmark/queries_test.jsonl \
  --docs data/processed/docs.jsonl \
  --out reports/fairness_audit.md
```
