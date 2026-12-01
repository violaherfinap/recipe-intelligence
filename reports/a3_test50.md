# A3 - verifier off vs on, test-50 seed 1

- **Tanggal:** 2026-11-30
- **Owner:** D (Vio), Stage 4
- **Branch:** `feat/w3-d-stage4-vio`
- **Base:** tag `w3-config-frozen-r2` (commit `bd9f76e`), merge
  `origin/feat/w3-integration` sampai `5ddb1d9`
- **Query split:** `benchmark/queries_test.jsonl`, 50 query
  (easy 15 / multi-hop 11 / temporal 13 / no-evidence 11), qrels v2
- **Seed:** 1

## Definisi A3

A3 final adalah **B4 verifier off vs B4 verifier on + repair**, bukan B3 vs B4.

| Kondisi | Config | SHA-256 | Perbedaan |
| --- | --- | --- | --- |
| Verifier on | `configs/b4.yaml` | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` | config beku |
| Verifier off | `configs/a3_b4_verifier_off.yaml` | `ad0e196e7ebfc65f69d9cded0457e0903f71285164549291159be272aca6dec4` | hanya `verification.enabled: false` |

Config off dibuat dari `b4.yaml`; diff terverifikasi hanya pada
`verification.enabled`. Repair tetap aktif di kedua kondisi.

- **Artefak on:** `artifacts/runs/b4-test50-s1-vio/` (lokal, gitignored)
- **Artefak off:** `artifacts/runs/a3-b4-verifier-off-test50-s1-vio/`
  (lokal, gitignored)

## Ringkasan overall

| Item | Verifier on (B4) | Verifier off |
| --- | ---: | ---: |
| Query | 50 | 50 |
| Schema valid | **49 (0,9800)** | 47 (0,9400) |
| Abstain | 44 (0,8800) | 21 (0,4200) |
| Klaim final | 6 | 29 |
| Query dengan verification | 31 | 0 |
| SUPPORTED / REFUTED / dropped | 6 / 14 / 32 | n/a |
| Query abstain karena verifikasi | 25 | 0 |
| p50 ms | 69.083,8 | **41.533,5** |
| p95 ms | 148.910,9 | **94.546,3** |
| Mean ms | 77.352,8 | **45.711,3** |

Alasan abstain:

| Alasan | On | Off |
| --- | ---: | ---: |
| `not_specified` | 43 | 18 |
| `format_error` | 1 (`q052`) | 3 (`q015`, `q052`, `q099`) |

## Per slice

| Slice | n | On schema | On abstain | Off schema | Off abstain |
| --- | ---: | ---: | ---: | ---: | ---: |
| easy | 15 | 15 | 10 (0,6667) | 14 | 5 (0,3333) |
| multi-hop | 11 | 10 | 10 (0,9091) | 10 | 3 (0,2727) |
| no-evidence | 11 | 11 | 11 (1,0000) | 10 | 10 (0,9091) |
| temporal | 13 | 13 | 13 (1,0000) | 13 | 3 (0,2308) |

## Efek verifier

- Verifier menurunkan coverage dari 29 jawaban menjadi 6 jawaban. Semua
  abstain tambahan lewat verifikasi NLI atau pembuangan klaim.
- Verifier memblokir false confident verdict no-evidence: saat off, `q104`
  dijawab "The 1871 book mentions that the danger zone for cooked meat is
  around 10-12 minutes per pound." Saat on, seluruh slice no-evidence abstain.
- `q062` (temporal 1851 vs 1871): saat off dijawab "Yes, both recipes instruct
  the cook to peel the apples."; saat on abstain. Ini konsisten dengan target
  Stage 3.4.
- Saat off, 29 klaim dilaporkan generator sebagai `SUPPORTED` karena tidak ada
  verifier. Ini **bukan** bukti klaim benar; tidak ada label manusia baru untuk
  klaim output off. Citation precision 1,0 juga artefak konstruksi citation
  gate (T3 accepted no-op), bukan bukti kualitas.
- Proxy false refusal (`qrels relevance >= 1`): on 33/39 (0,8462), off
  11/39 (0,2821). Angka off rendah karena sistem menjawab lebih agresif,
  termasuk jawaban yang salah; jangan menafsirkan sebagai kualitas lebih baik.

## Perbandingan retrieval dan klaim

Retrieval identik karena config retrieval sama:

| Metrik | On | Off |
| --- | ---: | ---: |
| R@5 | 0,3333 | 0,3333 |
| R@10 | 0,4897 | 0,4897 |
| nDCG@10 | 0,3883 | 0,3883 |
| MRR@10 | 0,4439 | 0,4439 |

Perbedaan hasil murni berasal dari verifier/abstain, bukan retrieval.

## Known issues

- A3 off bukan konfigurasi final; ia hanya kontrol ablasi.
- Tiga `format_error` saat off (`q015`, `q052`, `q099`) menurunkan schema valid
  menjadi 47. Dua error tambahan berasal dari output generator yang tidak
  berhasil diperbaiki.
- Tidak ada evaluasi klaim manusia untuk jawaban off; `unsupported claim rate`
  tidak dapat dihitung secara valid dari output yang tidak diverifikasi.
- `keep_refuted=false`: klaim REFUTED dibuang, sehingga verifier bisa
  menyebabkan false refusal. Ini known limitation, bukan bug baru.
- Latensi on lebih tinggi karena NLI + repair; perbedaan latensi bukan target
  optimasi test-50.

## Artefak dan hash

| Artefak | SHA-256 |
| --- | --- |
| On `results.jsonl` | `db96b38a1105653e992b5180e9b12f4ab245267ea1e400981051e33cc5479293` |
| On `summary.json` | `e763d8614534794087b028a4c2bf55316919f5cbbff98b14df7c400ab78c9fc8` |
| Off `results.jsonl` | `92bb542d2971b4e2cee40bcf46203073377b4adff8891353d1547e2c0d9f523d` |
| Off `summary.json` | `501c27d5440ef408e19b56196a01cae9b1576ebfd5ab6a7ff0ecb87faf4faefc` |

## Reproduksi

```powershell
$env:OMP_NUM_THREADS='8'

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-test50-s1-vio

uv run python tools/run_config.py --config configs/a3_b4_verifier_off.yaml `
  --queries benchmark/queries_test.jsonl --limit 0 `
  --out-dir artifacts/runs/a3-b4-verifier-off-test50-s1-vio
```

## Guardrail

- Kedua run dijalankan setelah `w3-config-frozen-r2`; tidak ada parameter yang
  dipilih dari hasil test-50.
- Tidak ada test-50 tuning.
