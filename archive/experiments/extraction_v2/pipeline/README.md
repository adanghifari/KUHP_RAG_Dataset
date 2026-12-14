# Ekstraksi V2: layout-aware dan source-audited

## Tujuan

Membangun ulang kandidat teks dari dua PDF hukum dengan mempertahankan layout, batas halaman, dan bukti asal. Pipeline ini menangani kelemahan yang teramati pada ekstraksi lama: pemisahan berdasarkan pola Pasal membuat heading Bagian/Paragraf yang muncul sebelum pasal berikutnya ikut terbawa ke teks pasal sebelumnya.

Pipeline V2 adalah eksperimen segmentasi dan tidak pernah menjadi jalur status kurasi aktif. Pada 14 Desember 2026, kode, data, dan audit eksperimen dipindahkan bersama ke `archive/experiments/extraction_v2/`; seluruh 48 berkas yang dipindah dicocokkan hash-nya. Empat rujukan output pada skrip diperbarui agar rerun eksplisit tetap menulis di dalam arsip. V2 tidak berarti korpus RAG siap atau teks telah terverifikasi. Untuk kurasi/status aktif, rujuk `audit/full_corpus_v1/`.

## Struktur

```text
archive/experiments/extraction_v2/
  README.md
  MIGRATION_MANIFEST.json
  pipeline/
    README.md
    PROTOCOL.md
    scripts/extract_and_audit_v2.py
  data/<run_id>/
    page_layout.jsonl
    article_candidates.jsonl
    legacy_heading_leaks.jsonl
  audit/<run_id>/
    run_manifest.json
    anomaly_queue.jsonl
    summary.json
    source_reviews.jsonl
```

page_layout.jsonl mempertahankan teks per halaman, baris, koordinat, urutan objek PDF, urutan visual, dan sumber PDF. article_candidates.jsonl memisahkan konteks heading dari teks kandidat isi pasal tanpa menghapus bukti mentah. anomaly_queue.jsonl memuat kasus yang perlu diperiksa terhadap citra PDF. Setiap unit baru dimulai sebagai needs_review.

## Cara menjalankan

Dari root repository, menggunakan environment Python yang memiliki PyMuPDF:

    python archive/experiments/extraction_v2/pipeline/scripts/extract_and_audit_v2.py --root . --run-id <run_id_baru>

Eksperimen ini sudah diarsipkan; jangan gunakan outputnya untuk memperbarui status korpus aktif.

Output menolak menimpa run_id yang sudah ada. Pemeriksaan sumber, hash SHA-256, jumlah halaman, cakupan dan keluaran direkam dalam manifest. Script tidak menjalankan OCR, tidak memanggil LLM, tidak mengoreksi bunyi hukum, dan tidak mengubah ledger lama.

## Status awal

Sebelum V2 dibuat, audit statis mendapati 167/624 kandidat pasal lama memiliki baris yang cocok dengan pola heading struktur (BUKU, BAB, Bagian, atau Paragraf). Sampel Pasal 3 diperiksa pada citra PDF p.4: kandidat lama memuat Bagian Kedua dan Paragraf 1 setelah teks Ayat (7), padahal pada halaman sumber kedua heading itu mendahului Pasal 4. Ini membuktikan adanya masalah batas setidaknya pada kasus tersebut; 166 lainnya masih kandidat hasil deteksi otomatis, bukan temuan terverifikasi.

## Kriteria sebelum dataset dapat dipakai

- Tidak ada teks yang dibuang berdasarkan pola saja; semua baris mentah tetap dapat ditelusuri.
- Setiap pasal/angka/penjelasan memiliki halaman, koordinat atau line ID, dan hash sumber.
- Semua anomali batas serta semua perbedaan substantif diselesaikan dengan melihat PDF.
- Status machine_agreement hanya dapat diberikan lewat protokol holdout terpisah yang lulus; persamaan dua ekstraktor tidak membuktikan kebenaran.
- Status verified_source memerlukan catatan pemeriksaan langsung terhadap halaman sumber.
- Validator cakupan dan struktur lulus; status teks berbeda dari status keberlakuan hukum.
- Rilis RAG hanya dibuat dari snapshot terpisah setelah gate kurasi dan versi hukum selesai.

Lihat PROTOCOL.md untuk alur pemeriksaan, aturan anomali, bukti minimum, dan keputusan status.


Riwayat pemindahan, asal path, dan hash berkas tercatat pada `../MIGRATION_MANIFEST.json`. Path artefak dalam manifest run historis tetap menunjukkan lokasi saat run dibuat; artefak saat ini berada di `../data/` dan `../audit/`.
