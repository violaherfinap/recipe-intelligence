# Seed variance - subset 20 query, B4 dan B5

- **Tanggal:** 2026-11-30
- **Owner:** D (Vio), Stage 4
- **Branch:** `feat/w3-d-stage4-vio`
- **Base:** tag `w3-config-frozen-r2` (commit `bd9f76e`), merge
  `origin/feat/w3-integration` sampai `5ddb1d9`
- **Tujuan:** mengukur variance schema valid dan abstain B4/B5 pada seed 1/2/3
  tanpa menjalankan 300 query (3 x 50 x 2).

## Subset

Subset 20 query dipilih **sebelum** run: 5 query dengan `query_id` terendah per
slice. Tidak ada query yang dipilih berdasarkan hasil test-50.

| Slice | Query ID |
| --- | --- |
| easy | `q002`, `q004`, `q007`, `q008`, `q011` |
| multi-hop | `q041`, `q042`, `q047`, `q051`, `q052` |
| temporal | `q061`, `q062`, `q063`, `q064`, `q065` |
| no-evidence | `q091`, `q093`, `q096`, `q097`, `q099` |

File pendukung (gitignored, lokal):

| File | SHA-256 |
| --- | --- |
| `artifacts/runs/subset20-vio.txt` | `0cd8885ae5231650565b210b37e09dee23a7e841b3122d3ce9b7655e90bc4966` |
| `artifacts/runs/subset20-queries-vio.jsonl` | `f4ecf0553cb15c94d7b2552a9d74888fc5865e3ea316826b5b8bbb1d3901c03d` |
| `artifacts/runs/subset20-vio.json` | `54dbc09aaa4e4cbdb7fb81d496a130682528a0bc76707e6e8b97c04a9082cc59b` |

## Config

| Run | Config | SHA-256 |
| --- | --- | --- |
| B4 seed 1 | `configs/b4.yaml` | `744ea676662ad74e89b3ece8f5e5bbd1ed6b987ee686169369d42c186c6518e1` |
| B4 seed 2 | `configs/b4_seed2.yaml` | `cc7d57966a93010dda62e4b8798b0854e9ed3d8e04fa62009b1f99dbc26dc41f` |
| B4 seed 3 | `configs/b4_seed3.yaml` | `c7ef789fe0c3fd3b04597c4c231c54661a2b360e60de42b2b895eaa77c36d5fe` |
| B5 seed 1 | `configs/b5_final.yaml` | `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47` |
| B5 seed 2 | `configs/b5_seed2.yaml` | `7206dcb1af189ca006faba749a522ef23d032f43302fd7e7524011d8242281c1` |
| B5 seed 3 | `configs/b5_seed3.yaml` | `abc7a5ebeedbbd107fd869593718bb994e4b517bdbc0788518f34e48a7af91cc` |

Config seed 2/3 dibuat dari config resmi masing-masing; diff terverifikasi hanya
pada `model.seed`. B5 seed 2/3 tetap memakai adapter v3
(`44a1e6b9...`).

## Variance schema valid dan abstain

| Run | n | Schema valid | Abstain | Klaim final | Supported | p50 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B4 seed 1 | 20 | 19 | 19 | 1 | 1 | 63.298,6 |
| B4 seed 2 | 20 | 20 | 17 | 3 | 3 | 62.898,7 |
| B4 seed 3 | 20 | 20 | 17 | 3 | 3 | 61.416,8 |
| B5 seed 1 | 20 | 20 | 16 | 4 | 4 | 51.892,7 |
| B5 seed 2 | 20 | 20 | 16 | 4 | 4 | 59.734,9 |
| B5 seed 3 | 20 | 20 | 16 | 4 | 4 | 61.100,9 |

Statistik:

| Model | Metrik | Mean | pstdev | Range | Nilai |
| --- | --- | ---: | ---: | ---: | --- |
| B4 | Schema valid | 19,6667 | 0,4714 | 1 | 19, 20, 20 |
| B4 | Abstain | 17,6667 | 0,9428 | 2 | 19, 17, 17 |
| B5 | Schema valid | 20,0000 | 0,0000 | 0 | 20, 20, 20 |
| B5 | Abstain | 16,0000 | 0,0000 | 0 | 16, 16, 16 |

## Per slice (schema valid / abstain)

| Slice | B4 s1 | B4 s2 | B4 s3 | B5 s1 | B5 s2 | B5 s3 |
| --- | --- | --- | --- | --- | --- | --- |
| easy (n=5) | 5 / 4 | 5 / 2 | 5 / 2 | 5 / 3 | 5 / 3 | 5 / 3 |
| multi-hop (n=5) | 4 / 5 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 |
| temporal (n=5) | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 3 | 5 / 3 | 5 / 3 |
| no-evidence (n=5) | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 |

## Determinisme

- Hasil subset B4 seed 1 sama persis dengan potongan hasil penuh B4 test-50
  untuk 20 query yang sama: 19/19 query identik, termasuk schema dan abstain.
- Hasil subset B5 seed 1 sama persis dengan potongan hasil penuh B5 test-50:
  20/20 query identik, dengan 16 abstain dan 4 jawaban.
- Ini menunjukkan pipeline deterministik pada seed yang sama; variance di atas
  berasal dari seed, bukan noise eksekusi.

## Interpretasi

- B4 memiliki variance kecil tetapi nyata: seed 1 adalah outlier (schema 19,
  abstain 19); seed 2 dan 3 stabil di 20/17. Selisih 2 abstain terjadi di easy;
  multi-hop seed 1 juga kehilangan schema (`q052` format error).
- B5 stabil di subset ini: schema 20 dan abstain 16 untuk ketiga seed, dengan
  klaim final 4. Stabilitas agregat tidak menjamin identitas jawaban sama;
  subset 20 query terlalu kecil untuk menyimpulkan stabilitas per query.
- B5 tetap abstain lebih sedikit dari B4 pada subset (16 vs 17-19), konsisten
  dengan arah test-50 (42 vs 44). Namun B5 juga punya jawaban temporal yang
  salah (`q062`) dan jawaban tidak informatif (`q063`) di subset ini.
- Jangan mengekstrapolasi mean subset ke test-50; estimasi variance dari 20
  query tidak presisi.

## Artefak dan hash

| Artefak | SHA-256 |
| --- | --- |
| `b4-seed1-vio/results.jsonl` | `c4f39875916dd75487066b2c2d7a992dbff031592deaded1fb2e184fb9b8b833` |
| `b4-seed1-vio/summary.json` | `1e5c5e1b88c0daa6f1bb2282fe0cf6e95fe46616f684a12f3752e9eeabdc48cc` |
| `b4-seed2-vio/results.jsonl` | `0c12fae7da3c0f906599ec54e018757f1314f4977def32e649246bb265242bc9` |
| `b4-seed2-vio/summary.json` | `240b4ad37babed31b5a2a76ee873241da886eb7e98c2d4c2039d2d34731454e7` |
| `b4-seed3-vio/results.jsonl` | `2d305d3e37b47dda2951109086035f60df8740c451e00829aa61b87d3fd3eba9` |
| `b4-seed3-vio/summary.json` | `4dd1bc7a2a574730cb86947ff326731477dd0be38b65565a6f4fe1efaddbb69c` |
| `b5-seed1-vio/results.jsonl` | `f8f4f07431157121ffdd002a450e69330017e8bd19fddbb15aaca9ef2c5269d0` |
| `b5-seed1-vio/summary.json` | `6206f6ed7aa2414d7ea28ad7baad32309e5a58c2df39dad2c1aa15c144611482` |
| `b5-seed2-vio/results.jsonl` | `eccda23ecf4ef37148d6ac5f9483ec9e23ff15cac33468960d901abd94271770` |
| `b5-seed2-vio/summary.json` | `1b509323fead523d635bd5e95e6e6cef778d68e236c5a44ce849818689814fc9` |
| `b5-seed3-vio/results.jsonl` | `38ef4dada6335f5827190031b469224a5a388c85f481ea3b921213104b92f04b` |
| `b5-seed3-vio/summary.json` | `6dc9faf88f10f6d8c36931f4b9a6c4b63d5c504ecd46048ddca7218f3b6a59c2` |

## Reproduksi

```powershell
$env:OMP_NUM_THREADS='8'

uv run python tools/run_config.py --config configs/b4.yaml `
  --queries artifacts/runs/subset20-queries-vio.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-seed1-vio

uv run python tools/run_config.py --config configs/b4_seed2.yaml `
  --queries artifacts/runs/subset20-queries-vio.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-seed2-vio

uv run python tools/run_config.py --config configs/b4_seed3.yaml `
  --queries artifacts/runs/subset20-queries-vio.jsonl --limit 0 `
  --out-dir artifacts/runs/b4-seed3-vio

uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries artifacts/runs/subset20-queries-vio.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-seed1-vio

uv run python tools/run_config.py --config configs/b5_seed2.yaml `
  --queries artifacts/runs/subset20-queries-vio.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-seed2-vio

uv run python tools/run_config.py --config configs/b5_seed3.yaml `
  --queries artifacts/runs/subset20-queries-vio.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-seed3-vio
```

## Known issues

- Subset hanya 20 query; variance per slice sangat kasar (n=5 per slice).
- `seed` hanya memengaruhi sampling generasi; retrieval tidak di-seed ulang.
- B5 seed 1 memakai `b5_final.yaml`, bukan config terpisah; seed 1 adalah seed
  resmi.
- Latensi dipengaruhi beban mesin dan tidak stabil; jangan menafsirkan
  perbedaan p50 sebagai efek seed.
- Tidak ada evaluasi klaim manusia baru untuk subset seed.

## Guardrail

- Subset dan daftar query dikunci sebelum run.
- Tidak ada test-50 tuning; tidak ada pemilihan query berdasarkan hasil.
