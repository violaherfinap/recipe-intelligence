# Fairness audit

> **Status Week 4 C:** hasil di bawah masih memakai artefak B4 pra-r2. Rerun
> final dengan B4 r2 dan B5 test-50 resmi belum dilakukan karena artefak
> results-nya tidak tersedia di checkout ini. Jangan memakai angka ini sebagai
> klaim fairness final.
>
> **Rerun parsial (2026-12-07, D):** B4 r2 sudah dihitung di
> [`fairness_audit_b4r2.md`](fairness_audit_b4r2.md) (HHI sitasi 0,4600, JS
> 0,3122). B5/B6 masih menunggu artefak.

- Dokumen korpus: 5605
- Query: 50
- Metrik bersifat deskriptif; bukan bukti sistem bebas bias.
- Sitasi = evidence_for pada klaim SUPPORTED.
- HHI rendah = sitasi lebih tersebar; JS rendah = distribusi sitasi
  lebih dekat ke distribusi korpus.

## Ringkasan

| Run | n | Dijawab | Citation HHI | Corpus HHI | JS | Two-sided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| b4 | 50 | 11 | 0.3367 | 0.2283 | 0.1956 | 0/2 (0.0000) |

## Sitasi per sumber

### b4

| source_title | Sitasi | Share sitasi | Share korpus |
| --- | ---: | ---: | ---: |
| Miss Leslie's Complete Cookery | 6 | 0.4286 | 0.1490 |
| The Boston Cooking-School Cook Book | 5 | 0.3571 | 0.3169 |
| The Virginia Housewife; Or, Methodical Cook | 2 | 0.1429 | 0.0794 |
| The Whitehouse Cookbook | 1 | 0.0714 | 0.2674 |
| Common Sense in the Household | 0 | 0.0000 | 0.1656 |
| American Cookery | 0 | 0.0000 | 0.0218 |

## Paritas per slice

### b4

| Slice | n | Dijawab | Abstain | Abstain rate | Schema valid |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 5 | 10 | 0.6667 | 1.0000 |
| multi-hop | 11 | 3 | 8 | 0.7273 | 0.9091 |
| no-evidence | 11 | 1 | 10 | 0.9091 | 1.0000 |
| temporal | 13 | 2 | 11 | 0.8462 | 1.0000 |

## Paritas per as_of

### b4

| as_of | n | Dijawab | Abstain |
| --- | ---: | ---: | ---: |
| 1796 | 4 | 0 | 4 |
| 1824 | 8 | 2 | 6 |
| 1851 | 4 | 2 | 2 |
| 1871 | 10 | 2 | 8 |
| 1887 | 14 | 1 | 13 |
| 1896 | 10 | 4 | 6 |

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
