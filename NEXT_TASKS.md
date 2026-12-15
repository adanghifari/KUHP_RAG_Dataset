# Tugas lanjutan dataset dan aplikasi RAG KUHP

## Status dataset — 15 Desember 2026

Snapshot `data/rag/v2/` lulus validator dan siap diindeks untuk prototipe bersitasi. Scope recuration v2 mencakup 1.759 target, semuanya `verified_source`; paket berisi 623 record pasal, 937 record penjelasan, 5 efek hukum, dan 1.928 chunk. Tidak ada `needs_review`/`machine_agreement` di paket. Dua pasal utuh dan lima record Penjelasan Pasal 240 berstatus tidak mengikat karena Putusan MK 282.

Audit full-corpus v1 tetap `audit_consistency: PASS`, `rag_acceptance: NOT_PASSED`, 177 `needs_review`, dan 12 hold untuk scope/gate historis. Jangan mencampur antrean tersebut dengan status paket v2. Baca [audit rilis](audit/recuration_v2/RELEASE_AUDIT_2026-12-15.md) dan [panduan paket](data/rag/v2/README.md).

## Selesai pada pembaruan ini

- Indeks BM25 + multilingual-E5-small dibangun ulang untuk 1.928 chunk; SHA-256 corpus sama dengan manifest snapshot.
- Source-only dicoba untuk Pasal 220, 237, 240, dan 241. Status hukum serta tautan efek Putusan MK tampil pada hasil; norma yang tidak mengikat ditandai eksplisit.
- Suite aplikasi lulus 11/11 pemeriksaan unit.

## Langkah aktif

1. Susun benchmark retrieval berlabel emas secara independen. Tetapkan set pengembangan/evaluasi dan kriteria recall@k, ranking, sitasi, penanganan efek parsial/bersyarat, serta abstention sebelum mengevaluasi hasil akhir.
2. Jalankan UI Gradio dalam mode source-only dan dokumentasikan alur pertanyaan, hasil, sitasi, URL, dan halaman PDF. UI belum dijalankan pada pembaruan ini.
3. Evaluasi jawaban LLM terpisah dari mutu dataset/retrieval: grounding klaim, fakta kasus yang kurang, out-of-scope, sitasi, dan waktu berlakunya aturan. Tinjau jawaban sampel secara manusia.
4. Minta reviewer kedua independen memeriksa sampel risiko tinggi (angka, negasi, pengecualian, rujukan silang, batas halaman, dan amendemen); catat hasil dalam audit versioned.
5. Periksa sumber resmi dan watchlist sebelum menetapkan snapshot tanggal baru; rebuild snapshot dan indeks bila ada perubahan.
6. Tetapkan lisensi kode, data turunan, dan PDF secara terpisah. Tambahkan JSON Schema machine-readable untuk antarmuka lintas aplikasi.
**Batas penggunaan saat ini:** layak untuk indexing dan prototipe RAG bersitasi. Belum dinyatakan bebas kesalahan atau siap memberi nasihat hukum otomatis; retrieval belum benchmark menyeluruh dan pemeriksa independen kedua belum dilakukan.

## Artefak historis

Pembagian empat sesi review ada di `audit/full_corpus_v1/work_assignments_4_sessions_v1/`. Itu worklist immutable dari antrean lama, bukan antrean aktif snapshot v2. Laporan registrasi dan antrean v1 dipertahankan untuk provenance; gunakan `audit/INDEX.md` untuk navigasinya.
