# B5 Test-50 - Spot-check Kualitas Jawaban

- **Tanggal:** 2026-12-06
- **Owner:** C (Dhea)
- **Config:** `configs/b5_final.yaml` — SHA-256 `2ea650ffbac4adfb2d36bee9b7e18c06ca7885c92c79682b1a0417895c24fe47`
- **Adapter:** `train/adapter_v3` — SHA-256 `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32`
- **Tujuan:** menilai benar/salah 8 jawaban B5 test-50, bukan hanya schema/abstain
- **Metode:** 8 query yang dijawab B5 direproduksi dengan config beku
- **Hasil reproduksi:** 8/8 schema valid, 8/8 tetap menjawab; himpunan query sama dengan report resmi
- **Artefak:** `artifacts/runs/quality/b5-test50-answered/` (lokal, gitignored)

## Ringkasan

| Verdict | Jumlah |
| --- | ---: |
| Benar | 3 |
| Benar isi, tidak ringkas | 1 |
| Salah | 4 |

Dengan kata lain: **4/8 jawaban mengandung isi yang benar, 4/8 salah**.
Schema valid 8/8 tidak berarti kualitas jawaban 8/8.

## Tabel per query

| Query | Pertanyaan | Gold | Jawaban B5 | Verdict | Catatan |
| --- | --- | --- | --- | --- | --- |
| q002 | Berapa lama beef dipanggang per pon, resep 1796? | Seperempat jam per pon | “One quarter of an hour to every pound of beef” | **Benar** | Sesuai gold |
| q008 | Berapa banyak rice di rice bread 1824? | Six ounces of rice | “Boil six ounces of rice in a quart of water…” | **Benar isi** | Jumlah benar, tetapi menyalin kalimat directions |
| q025 | Berapa lama cocoanut custard 1887 dipanggang? | 20 menit | “Bake in a quick oven from five to ten minutes” | **Salah** | Gold ada di rank 7; model memakai resep cocoanut jumbles di rank 1 |
| q026 | Berapa lama lemon pudding 1887 dipanggang? | Setengah sampai tiga perempat jam | “Boil for two hours” | **Salah** | Gold tidak ada di top 10; model memakai Sunderland pudding |
| q028 | Berapa lama beefsteak roll 1887 dipanggang? | Setengah jam | “Bake half an hour” | **Benar** | Sesuai gold |
| q031 | Berapa lama apple pie 1896 dipanggang? | 40–45 menit | “Bake forty to forty-five minutes…” | **Benar** | Sesuai gold |
| q062 | Apakah resep apel 1851 dan 1871 sama-sama menyuruh mengupas apel? | 1851 mengupas; 1871 mencuci, tidak mengupas | “Both directions say: Peel and core eight apples…” | **Salah** | Generalisasi “both” salah; verifier tidak menangkap |
| q063 | Apakah oyster sauce 1851 dan 1871 sama-sama memakai mace? | 1851 mace + nutmeg; 1871 cayenne + nutmeg | “Yes.” | **Salah** | Jawaban tidak informatif dan bertentangan dengan gold |

## Penyebab yang terlihat

- **q025:** retrieval menaruh gold di rank 7, tetapi model memilih passage rank 1
  yang resepnya berbeda.
- **q026:** gold document tidak masuk top 10; model menjawab dari Sunderland
  pudding, bukan lemon pudding.
- **q062:** resep 1871 tetap digeneralisasi sebagai “both peel”, sama seperti
  residual yang sudah tercatat.
- **q063:** jawaban hanya “Yes.”; verifier memberi SUPPORTED, jadi ini contoh
  schema valid + verdict SUPPORTED yang tetap salah.

## Batasan

- Ini spot-check satu penilai, bukan anotasi manusia baru.
- Verdict memakai gold claim benchmark; tidak ada adjudikasi terpisah.
- Reproduksi subset tidak mengubah config, prompt, threshold, atau parameter.
- B5 tetap **negative result / candidate**; jangan memakai angka ini untuk
  tuning test-50.

## Artefak dan hash

| Artefak | SHA-256 |
| --- | --- |
| `results.jsonl` | `6bd3dd615733a368bb16be739d16ed37d95847d085668cd0b4c216a18caf722a` |
| `summary.json` | `64cf69a2fcd45bf5936f7b7d46af9c76061a364c8807ae548fad0a74dd54e2a6` |

## Reproduksi

```powershell
$env:OMP_NUM_THREADS='8'
uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_test.jsonl `
  --query-ids q002 q008 q025 q026 q028 q031 q062 q063 `
  --out-dir artifacts/runs/quality/b5-test50-answered
```
