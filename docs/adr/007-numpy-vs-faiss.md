# ADR-007 — numpy vs FAISS untuk vector search

- **Status:** accepted
- **Date:** 2026-12-12
- **Owner:** A (Vio)
- **Related:** `RENCANA_LENGKAP.md` §5, §24; `src/recipe_qa/index/build.py`

## Context

Dense retrieval memakai embedding `BAAI/bge-small-en-v1.5` (384 dimensi). Jumlah passage aktual adalah 11.266, lebih kecil dari estimasi awal 17k. Pencarian harus exact, mudah direproduksi, dan tidak menambah server/dependency berat.

## Decision

Gunakan **numpy matrix** untuk vector search:

- simpan embedding di `indexes/dense.npy`,
- metadata di `indexes/dense_meta.parquet`,
- skor dihitung dengan dot product,
- ranking memakai `np.argsort` dan filter mask bila perlu.

Tidak memakai FAISS.

## Consequences

- Pencarian exact dan deterministik; tidak ada approximation error.
- Index cukup kecil (~17 MB untuk 11.266 x 384 float32) dan bisa dimuat penuh di RAM.
- Tidak ada dependency FAISS atau sinkronisasi index terpisah.
- Jika korpus tumbuh jauh lebih besar, pendekatan ini bisa menjadi bottleneck dan perlu dievaluasi ulang.

## Alternatives considered

| Alternatif | Alasan tidak dipakai |
| --- | --- |
| FAISS IVF/HNSW | Data terlalu kecil; menambah complexity dan approximation |
| sklearn NearestNeighbors | Overhead tambahan tanpa manfaat untuk ukuran ini |
| BM25 saja | Tidak menangkap semantic match; dense tetap diperlukan |
