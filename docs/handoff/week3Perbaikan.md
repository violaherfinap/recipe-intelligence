# Week 3 - Handoff Perbaikan Era Mismatch B5 Train-65

- **Tanggal:** 2026-12-02
- **Status:** Usulan perbaikan; belum dieksekusi
- **Owner eksekusi:** Dhea (C) - B5 dan adapter
- **Reviewer / ACC:** Lois (A)
- **Verifikasi artefak:** Vio (D)
- **Base branch:** tag `w3-gate3` (`fe9ccd6`), lalu merge `origin/feat/w3-integration` (`a9de13c`)
- **Branch yang disarankan:** `feat/w3-fix-b5-train65-r2`
- **Sifat pekerjaan:** perbaikan pasca-Gate 3; tidak mengubah hasil test-50

## 1. Masalah

B5 adalah **B4 + adapter LoRA**. Namun evaluasi B5 memakai dua era config
berbeda:

| Evaluasi | Config | Gate | Keterangan |
| --- | --- | --- | --- |
| B5 train-65 (Dhea) | `b5_final` Stage 1 | `legacy` | hash config `369b5c2a...` |
| B5 test-50 (Vio) | `b5_final` r2 | `split` | hash config `2ea650ff...` |

Akibatnya:

- B5 train-65 dan B5 test-50 **bukan perbandingan langsung**.
- Train-test gap B5 tidak boleh diklaim sebagai efek generalisasi murni.
- Perbandingan **B4 vs B5 di test-50 tetap valid** karena keduanya memakai
  config r2 yang sama.

Bukti:

- `docs/handoff/w3-stage3-lois.md:140-141`
- `reports/b5_train65.md:79-85`
- `reports/b5_test50.md:95-96`
- `reports/a4_test50.md:79`

## 2. Tujuan

Menyamakan era B5 train-65 dengan B5 test-50:

- Jalankan ulang **B5 train-65** memakai `configs/b5_final.yaml` r2
  (`gate: split`, hash Stage 3 `2ea650ff...`).
- Jangan menjalankan ulang test-50.
- Setelah perbaikan, B5 train-65 dan test-50 memakai config yang sama sehingga
  train-test gap bisa dibandingkan dengan benar.

## 3. Non-goals dan guardrail

- **Jangan** menjalankan ulang test-50.
- **Jangan** mengubah `configs/b4.yaml`, `configs/b5.yaml`,
  `configs/b5_final.yaml`, query, qrels, atau split.
- **Jangan** memilih parameter dari hasil test-50.
- **Jangan** mengubah atau memindahkan tag `w3-test-s1` / `w3-gate3`.
- **Jangan** commit adapter, log, atau artefak `artifacts/runs/` (gitignored).
- Perbaikan ini hanya untuk menyamakan era evaluasi, bukan mengejar skor.

## 4. Input yang wajib diverifikasi

| Item | Nilai acuan | Catatan |
| --- | --- | --- |
| Tag base | `w3-gate3` = `fe9ccd6` | jangan pakai branch pribadi |
| Integration | `origin/feat/w3-integration` = `a9de13c` | merge `--ff-only` |
| Config B5 r2 | `configs/b5_final.yaml` | hash Stage 3 `2ea650ff...` |
| Config B5 legacy | hash `369b5c2a...` | hanya untuk pembanding report |
| Adapter v3 | `44a1e6b9a05bcdb76539da44d7acdb6011e984fc2ae49802a176ab11b9601b32` | `train/adapter_v3` |
| Dataset v3 | `cb0517655c3c4bc1c0fccc6582742325463421a7c4d2acf08d0f99442102f5a0` | |
| Query train | `benchmark/queries_train.jsonl` | 65 query; hash di `docs/handoff/w3-b.md` |

**Catatan hash line ending:** hash config bisa berbeda antara working tree
Windows (CRLF) dan blob Git (LF). Catat metode hashing yang dipakai di report.
Jangan mengubah config hanya untuk menyesuaikan hash.

## 5. Langkah eksekusi

### 5.1 Ambil base dan verifikasi

```powershell
git fetch origin --tags

git switch -c feat/w3-fix-b5-train65-r2 w3-gate3
git merge --ff-only origin/feat/w3-integration

git log -1 --oneline
git status --short
```

Verifikasi:

```powershell
Get-FileHash configs/b5_final.yaml -Algorithm SHA256
Get-FileHash train/adapter_v3/adapter_model.safetensors -Algorithm SHA256
Get-FileHash train/dataset_v3.jsonl -Algorithm SHA256
```

Pastikan config, adapter, dan dataset sesuai acuan. Kalau berbeda: **stop** dan
tanya Lois.

### 5.2 Test dan lint

```powershell
uv run pytest -q
uv run ruff check .
```

### 5.3 Jalankan B5 train-65 r2

```powershell
$env:OMP_NUM_THREADS='8'

uv run python tools/run_config.py --config configs/b5_final.yaml `
  --queries benchmark/queries_train.jsonl --limit 0 `
  --out-dir artifacts/runs/b5-train65-s1-r2-fix
```

### 5.4 Hitung hash artefak

```powershell
Get-FileHash artifacts/runs/b5-train65-s1-r2-fix/results.jsonl -Algorithm SHA256
Get-FileHash artifacts/runs/b5-train65-s1-r2-fix/summary.json -Algorithm SHA256
```

## 6. Yang harus dilaporkan

Tambahkan bagian baru di `reports/b5_train65.md`, jangan menimpa angka lama.
Isi minimal:

- config path + SHA-256 dan metode hashing;
- query split dan seed;
- schema valid, abstain, alasan abstain;
- jumlah query dengan verifikasi, SUPPORTED / REFUTED / dropped;
- latency p50/p95/mean;
- path artefak + SHA-256 `results.jsonl` dan `summary.json`;
- perbandingan B5 train-65 r2 vs B5 test-50 r2;
- pernyataan bahwa test-50 tidak dijalankan ulang dan tidak ada tuning.

Perbarui juga:

- `docs/handoff_log.md`
- `reports/b5_test50.md` (bagian known issues: era mismatch sudah diperbaiki)
- `reports/a4_test50.md` (bagian known issues yang sama)

## 7. Acceptance

- [ ] Branch dibuat dari `w3-gate3` dan sudah merge integration `a9de13c`.
- [ ] Hash config/adapter/dataset cocok dengan acuan; metode hashing dicatat.
- [ ] `pytest` dan `ruff` lulus.
- [ ] B5 train-65 r2 selesai dan artefaknya punya SHA-256.
- [ ] Report B5 train-65 r2 memuat metrik wajib.
- [ ] B5 train-65 dan B5 test-50 sekarang memakai era config yang sama.
- [ ] Test-50 **tidak** dijalankan ulang.
- [ ] Tidak ada tuning parameter dari test-50.
- [ ] Lois sudah review dan memberi ACC.
- [ ] Keputusan tag baru dicatat (jangan memindahkan tag lama).

## 8. Keputusan yang menunggu

1. Apakah perbaikan ini cukup sebagai lampiran Gate 3, atau perlu tag baru
   (misalnya `w3-gate3-r2`) setelah ACC?
2. Apakah train-test gap B5 akan dimasukkan ke laporan final, atau hanya
   dilaporkan sebagai lampiran?
3. Siapa yang menyimpan/mengunggah artefak `b5-train65-s1-r2-fix` ke Drive?

## 9. Referensi

- `docs/handoff/w3-stage3-lois.md`
- `docs/handoff/w3-stage4-vio.md`
- `reports/b5_train65.md`
- `reports/b5_test50.md`
- `reports/a4_test50.md`
- `reports/README.md`
