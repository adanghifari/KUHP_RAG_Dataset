# Arsip eksperimen

Folder ini berisi eksperimen yang tidak memasok status kurasi atau snapshot RAG aktif. Sumber status aktif tetap `data/curated/` dan audit aktif tetap `audit/full_corpus_v1/`.

| Eksperimen | Status | Catatan |
| --- | --- | --- |
| `experiments/extraction_v2/` | Diarsipkan pada 14 Desember 2026 | Kode/data/audit dikelompokkan bersama. Semua 48 berkas awal lulus pemeriksaan SHA-256; detail dan path asal ada pada `experiments/extraction_v2/MIGRATION_MANIFEST.json`. |

`audit/tesseract_ind_pilot/` dan `audit/automation_v2/` tetap di lokasi lama karena skrip validasi/diagnostik dan dokumentasi historis masih merujuk path tersebut. Keduanya berstatus riwayat eksperimen, bukan jalur verifikasi yang dipilih sekarang. Tidak ada artefak sumber atau audit yang dihapus.
