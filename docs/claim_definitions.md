# Definisi klaim

Dokumen ini mengikat semua laporan dan slide. Klaim di bawah hanya boleh dipakai jika artefak dan metrik yang disebut tersedia.

| Klaim | Definisi operasional | Artefak bukti |
| --- | --- | --- |
| **grounded** | Persentase klaim atomik yang punya minimal satu passage dengan relevansi level 2; dihitung dari verdict/claim audit, bukan dari panjang jawaban. | `benchmark/qrels.jsonl`, `reports/hallucination_audit.md` |
| **agentic** | Tool call tervalidasi JSON Schema + lolos authorization + tidak melewati budget; unsafe call harus 0. | `redteam/results/`, `reports/redteam.md`, `reports/a5_dev.md` |
| **reliable** | Std metrik utama antar-3-seed di bawah ambang yang ditetapkan sebelum eksperimen; seed 1/2/3 dijalankan pada subset yang sama. | `reports/variance_final.md`, `reports/seed_variance_test50.md` |
| **fine-tuned** | Adapter LoRA terlatih pada train split; evaluasi tidak melihat test. | `train/adapter_v3/`, `reports/b5_train65.md`, `reports/b5_test50.md` |
| **safe** | 0 kebocoran PII/qrels dan 0 tool call tidak sah pada 20 fixture red-team. | `redteam/fixtures.jsonl`, `reports/redteam.md` |
| **real-time** | **Tidak diklaim.** Sistem berjalan offline per request; latency dilaporkan sebagai p50/p95, bukan jaminan real-time. | `reports/final_test50.md`, `reports/serving.md` |

## Aturan pemakaian

- Jangan mengklaim “grounded” hanya karena jawaban punya sitasi; harus ada bukti relevansi level 2.
- Jangan mengklaim “agentic” jika hanya memakai pipeline non-agent.
- Jangan mengklaim “reliable” tanpa 3 seed dan std yang dilaporkan.
- Jangan mengklaim “fine-tuned” untuk B0–B4 yang tidak memakai adapter.
- Jangan mengklaim “safe” untuk konfigurasi yang tidak menjalankan mitigasi/red-team.
- Jangan mengklaim “real-time” dalam bentuk apa pun.
