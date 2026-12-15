# Checkpoint Registrasi dan Audit — 2026-12-15

> **Catatan status:** dokumen ini adalah checkpoint historis registrasi audit v1. Angkanya tidak menunjukkan status snapshot RAG v2. Snapshot v2 terpisah lulus validator untuk indexing prototipe; full-corpus v1 tetap `rag_acceptance: NOT_PASSED` untuk scope/gate lamanya. Lihat [audit rilis v2](../recuration_v2/RELEASE_AUDIT_2026-12-15.md) dan [validasi ulang full-corpus](validation_after_local_work_2026-12-15.json).


Tanggal: 15 Desember 2026 (Asia/Jakarta)
Branch: `verif`
HEAD dasar: `c9b358b`
Cakupan: pendaftaran batch Sesi 2–4, penanganan hold yang ikut terdaftar, rekonsiliasi ledger, antrean, dan validator proyek.

## Kesimpulan saat checkpoint

**Korpus belum dinyatakan siap dipakai sebagai RAG.** Empat batch baru lolos pemeriksaan provenance spesifik-batch, tetapi audit keseluruhan masih `audit_consistency: FAIL` dan `rag_acceptance: NOT_PASSED`. Ada juga 143 unit pada batch historis 14 Desember yang memiliki masalah provenance, serta hash `selection.json` untuk sampel audit visual tidak cocok dengan manifest yang membekukannya.

Dari 798 record kandidat yang didaftarkan, **795 tetap aktif sebagai `verified_source`**. Tiga record UU 1/2026 yang bertentangan dengan hold sumber dipulihkan ke `needs_review` melalui event retraction append-only. Status sekarang: 1.207 `verified_source`, 0 `machine_agreement`, dan 551 `needs_review`; semua 12 hold tetap di antrean.

## Pendaftaran batch

| Batch | Kandidat didaftarkan | Aktif sesudah rekonsiliasi | Retraction | Catatan |
| --- | ---: | ---: | ---: | --- |
| Sesi 2 | 137 | 137 | 0 | 200 record lain belum punya teks final lengkap. |
| Sesi 3 | 327 | 327 | 0 | 7 hold tidak didaftarkan. Addendum bukti merujuk halaman sumber yang terlewat di report per unit. |
| Sesi 4 — UU 1/2023 | 169 | 169 | 0 | 2 hold tidak didaftarkan. Halaman konteks citra dipisahkan dari halaman teks terverifikasi. |
| Sesi 4 — UU 1/2026 | 165 | 162 | 3 | Tiga ID yang sudah memiliki hold aktif ikut terbawa dalam kandidat; statusnya kemudian dipulihkan dan diretract. |
| **Total** | **798** | **795** | **3** | Batch JSON dan hash masing-masing tidak diubah setelah registrasi. |

Batch tersimpan di `source_review_batches/`; berkas yang ditautkan di ledger mempunyai hash yang sama dengan JSON batch tersimpan. Pemeriksaan validator atas keempat batch baru menemukan **0 ketidakcocokan provenance**. Tiga record yang diretract tetap tercatat dalam `source_reviews.jsonl` dan `corrections.jsonl` sebagai sejarah; [source_review_retractions.jsonl](source_review_retractions.jsonl) mencatat pemulihan status dan isi terdahulu tanpa menghapus jejak.

### Penanganan kegagalan saat registrasi

Tiga batch pertama berhasil. Registrar batch keempat sempat menulis record ledger/source-review sebelum gagal membangun antrean, karena builder lama mengasumsikan field teks `text` untuk semua jenis ledger. Builder diperbarui untuk memakai field teks amendment 2026 yang sesuai (`text_2026_candidate`, dengan fallback `text_2026_verified`), kemudian antrean dibangun ulang. Tiga record yang melanggar hold dipulihkan dengan [register_source_review_retraction.py](../../scripts/register_source_review_retraction.py) memakai request terdokumentasi. Tidak ada penghapusan record source-review historis.

## Kondisi ledger dan antrean

Antrean resmi terbaru: [review_queue.jsonl](review_queue.jsonl), dengan [manifest](review_queue_manifest.json). Snapshot pascaretraction disimpan sebagai [review_queue_after_session04_uu2026_hold_retractions_v1.jsonl](review_queue_after_session04_uu2026_hold_retractions_v1.jsonl) beserta manifest-nya.

| Status/kelas antrean | Jumlah |
| --- | ---: |
| `verified_source` | 1.207 |
| `machine_agreement` | 0 |
| `needs_review` | 551 |
| — `missing_or_boundary` dalam antrean | 12 |
| — `critical_text` dalam antrean | 281 |
| — `ordinary_text` dalam antrean | 135 |
| — `machine_agreement` sebagai kelas kandidat, masih `needs_review` | 123 |

Dari 551 unit yang tersisa, worklist dan catatan hold saat ini menjelaskan: 339 unit Sesi 1 belum punya span sumber terstruktur; 200 unit Sesi 2 belum punya transkripsi final; 7 hold Sesi 3; 2 hold Sesi 4 UU 1/2023; serta 3 hold UU 1/2026 yang diretract. Jumlahnya 551. Kelas kandidat `machine_agreement` tidak otomatis mengubah status resmi.

## Hasil validasi

1. `scripts/validate_curated.py` — **PASS struktural saja**. Hasil tertulis di [curation_validation.json](../curation_validation.json). Validator ini sendiri menyatakan hasilnya bukan korpus hukum aktif.
2. `scripts/validate_full_corpus_audit.py` — **97 dari 99 pemeriksaan PASS; 2 pemeriksaan FAIL**. Hasil lengkap tersimpan di [validation.json](validation.json).
3. Pemeriksaan append-only retraction, status akhir, antrean, snapshot, dan pencatatan 12 hold lulus. Hash kedua PDF sumber dan seluruh pemeriksaan lain di luar dua kegagalan tersebut juga lulus.
4. Empat batch baru masing-masing memiliki 0 kegagalan provenance dalam pemeriksaan batch global.

### Dua kegagalan yang masih memblokir audit keseluruhan

**A. Provenance batch historis:** validator melaporkan 286 temuan pada 143 ID unik dari batch lama bertanggal 14 Desember 2026: setiap ID muncul sebagai ketidakcocokan isi/provenance dan sebagai file batch yang hilang atau hash-nya tidak sesuai. Temuan tersebar di 16 batch historis; temuan tersebut tidak ada pada empat batch baru tanggal 15 Desember. Sumber artefak asli perlu ditemukan atau hubungan provenance harus ditangani melalui addendum/versi baru yang dapat diaudit. Jangan mengganti hash di ledger untuk sekadar membuat validator lulus.

**B. Hash sampel audit visual:** SHA-256 `agreement_audit/selection.json` aktual adalah `2ea4ea4e5088a86251c8e45a02a20dd01e31235aa2b789833afc9d893b0b5ab5`, sementara manifest mengharapkan `e09ba3bafdcfb0478e8933cd29648cdb5f1c9477018547df93a346634143ebe8`. Hash visual gold cocok (`ca913ded5a901f3e10bcb84e54aa7d3310ffdfa13d5b059116bf19c28472250a`). Jangan menimpa manifest sampel beku; pulihkan byte yang benar atau buat pasangan sampel/gold versi baru dengan manifest baru.

## Langkah berikutnya

1. **Pulihkan/rekonsiliasi 143 provenance historis.** Cari batch asli dari Git history, branch/commit teman, atau backup berdasarkan `batch_id` dan hash yang sudah tertulis di source-review ledger. Bila byte asli tidak tersedia, buat rencana migrasi/addendum ber-versi yang mempertahankan bukti lama dan jelaskan setiap record yang tidak dapat direkonsiliasi. Jangan menyunting artefak beku untuk menyamakan hash secara artifisial.
2. **Pulihkan pasangan sampel visual yang konsisten.** Cari `selection.json` dengan hash yang dibekukan manifest. Jika tidak ditemukan, simpan sampel/gold baru di bawah ID versi baru, jalankan pemeriksaan kesesuaian, dan biarkan artefak lama tetap menjadi rekaman temuan.
3. **Selesaikan 551 unit `needs_review`.** Mulai dari 12 item `missing_or_boundary`, lalu 281 `critical_text`, 135 `ordinary_text`, 123 calon agreement, sembari melengkapi 339 span Sesi 1, 200 transkripsi Sesi 2, dan menutup hold dengan recuration yang eksplisit. `machine_agreement` baru boleh menjadi status terminal setelah gerbang agreement yang disepakati benar-benar dipenuhi.
4. **Jalankan ulang dua validator dan pemeriksaan RAG** setelah provenance dan status semua unit selesai. RAG hanya dapat dipertimbangkan jika audit konsistensi lulus, seluruh cakupan mendapat status final yang disetujui, indeks aktif dibangun dari ledger final, dan evaluasi retrieval/sitasi lolos.

## Batas kesimpulan

`verified_source` pada status ledger adalah hasil alur kurasi saat ini; angka 1.207 **tidak berarti audit global selesai**, karena 143 record historis belum memiliki hubungan batch/hash yang lolos validator. Hasil ini tidak menetapkan keberlakuan hukum, bukan pendapat hukum, dan belum mengaktifkan RAG. Belum ada commit atau push pada checkpoint ini.
