# Arsip Extraction V2

Eksperimen segmentasi layout-aware disimpan utuh dari tiga lokasi lama:

- `pipeline/extraction_v2/` -> `pipeline/`
- `data/extraction_v2/` -> `data/`
- `audit/extraction_v2/` -> `audit/`

Artefak ini tidak memberi status verifikasi dan tidak menjadi sumber dataset RAG aktif. Setiap file yang dipindah tercantum beserta hash SHA-256 sebelum/sesudah pada `MIGRATION_MANIFEST.json`. Manifest run historis tidak diedit. README dan runner diperbarui hanya untuk path arsip yang sekarang.

Lihat `pipeline/README.md` dan `pipeline/PROTOCOL.md` untuk metode eksperimen. Rerun hanya untuk reproduksi eksperimen; output tetap masuk ke folder arsip ini.
