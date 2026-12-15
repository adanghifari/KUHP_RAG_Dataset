# KUHP RAG Snapshot v2

Snapshot korpus untuk indexing dan prototipe RAG lokal. Snapshot bertanggal **15 Desember 2026** dan menggabungkan UU No. 1 Tahun 2023, perubahan KUHP yang tercantum dalam UU No. 1 Tahun 2026, serta tiga putusan final MK yang diperiksa. Status ini hanya berlaku untuk cakupan dan tanggal snapshot.

## Status penggunaan

**Siap diindeks dan digunakan untuk prototipe RAG bersitasi.** Paket lulus validator integritas, cakupan sumber, provenance, konsolidasi, dan cakupan chunk. Hasil ini bukan audit hukum menyeluruh dan bukan sertifikasi untuk penggunaan produksi atau nasihat hukum otomatis.

Semua 1.759 target pada scope v2 berstatus `verified_source`; paket tidak memuat status review `needs_review` atau `machine_agreement`. Tidak ada label `machine_agreement` karena bukti metode agreement independen tidak tersedia untuk mempromosikan catatan secara sah. Teks yang diperiksa tetapi terdampak putusan dapat tetap berstatus `verified_source`; status teks dan status hukumnya dipisahkan.

| File | Isi |
| --- | --- |
| `chunks.jsonl` | 1.928 chunk untuk embedding/retrieval. Pertahankan metadata sitasi, `legal_status`, dan `related_legal_effect_ids`. |
| `current_articles.jsonl` | 623 record pasal; dua pasal utuh yang dibatalkan MK tetap ada untuk konteks dan ditandai `not_in_force_as_of_snapshot`. |
| `current_explanations.jsonl` | 937 record penjelasan; lima record untuk Penjelasan Pasal 240 ditandai `not_in_force_as_of_snapshot`. |
| `legal_effects.jsonl` | Lima efek: tiga putusan MK dan dua pemberitahuan penghapusan Pasal 615/616. |
| `manifest.json` | Scope, tanggal, hash sumber/input/output, jumlah, batas, dan watchlist hukum. |
| `validation.json` | Salinan hasil validasi paket. Laporan kanonis: `audit/recuration_v2/rag_snapshot_v2/validation.json`. |
| `SCHEMA.md` | Kontrak field dan aturan ingest untuk integrator. |

## Konsolidasi dan status hukum

- 624 target pasal sumber: 48 teks pasal diganti berdasarkan UU 1/2026, Pasal 599A disisipkan, Pasal 615 dan 616 dihapus dari daftar pasal berlaku.
- Empat unit penjelasan diganti dengan teks yang ditetapkan perubahan UU 1/2026.
- Tiga putusan final MK yang dimasukkan: Putusan 275/PUU-XXIII/2025 (tafsir bersyarat Pasal 220 ayat (1)); Putusan 27/PUU-XXIV/2026 (Pasal 237 huruf c); dan Putusan 282/PUU-XXIII/2025 (Pasal 240, Penjelasan Pasal 240, serta Pasal 241 tidak mempunyai kekuatan hukum mengikat).
- Teks Pasal 240, Penjelasan Pasal 240, dan Pasal 241 dipertahankan dengan label non-operative dan catatan putusan agar retrieval tidak menampilkan bunyi lama seolah-olah berlaku.
- Perkara 439/PUU-XXIV/2026 dicatat pada `legal_watchlist`; pada pemeriksaan sumber 15 Desember 2026 belum tercatat putusan final.
- Cakupan putusan bukan indeks lengkap seluruh putusan yang mungkin berdampak pada KUHP. Tinjau lagi sumber resmi sebelum memakai tanggal yang lebih baru.

Rujukan utama untuk Putusan 282 adalah [halaman putusan resmi MK](https://www.mkri.id/perkara/persidangan/putusan?search=282%2FPUU-XXIII%2F2025) dan [salinan resmi](https://s.mkri.id/public/content/persidangan/putusan/putusan_mkri_14867_1787904875.pdf). Putusan memutus Pasal 240 dan Penjelasannya serta Pasal 241 tidak mempunyai kekuatan hukum mengikat.

## Integrasi RAG

Gunakan `chunks.jsonl` sebagai input embedding. Isi `text` dapat dipakai sebagai teks retrieval, tetapi simpan dan teruskan `legal_status`, `citation`, `related_legal_effect_ids`, `review_status`, locator, dan hash. Untuk menampilkan sumber, gunakan `citation.label`, `citation.official_urls`, dan `citation.pdf_pages`; jangan meminta model mengarang sitasi. Chunk dengan status `not_in_force_as_of_snapshot` dapat ditemukan untuk pertanyaan tentang teks/putusan, tetapi tidak boleh disajikan sebagai norma yang sedang berlaku. Aplikasi wajib membawa status dan efek hukum itu ke prompt serta UI.

Paket ini tidak menyertakan embedding atau vector database. Setelah `chunks.jsonl` berubah, bangun ulang indeks aplikasi dan cocokkan hash indeks terhadap `manifest.json`.

## Batasan audit

Validator memeriksa hash, jumlah, provenance, konsolidasi, hubungan efek hukum, serta cakupan teks chunk. Validator tidak membuktikan akurasi hukum menyeluruh atau bebas dari seluruh salah ekstraksi. Review yang tercatat masih single-pass; pemeriksa kedua independen belum dilakukan. Satu salah baca Pasal 477 ditemukan setelah status `verified_source` dan diperbaiki melalui overlay visual dengan bukti yang dapat direproduksi. Lisensi dataset belum ditetapkan; lihat `DATASET_CARD.md` sebelum redistribusi.

Audit full-corpus v1 tetap mencatat `rag_acceptance: NOT_PASSED` untuk scope historisnya (177 `needs_review`, 12 hold). Snapshot v2 adalah scope kurasi versioned yang divalidasi terpisah; angka queue v1 bukan status langsung chunk v2. Lihat [audit rilis](../../../audit/recuration_v2/RELEASE_AUDIT_2026-12-15.md) untuk pemetaan kedua hasil.

## Reproduksi

Jalankan dari root repo dengan Node.js 20+ dan tanpa dependensi npm:

```powershell
node scripts/build_rag_snapshot_v2.mjs
node scripts/validate_rag_snapshot_v2.mjs
```

Builder menulis artefak paket; validator menulis laporan. Jangan edit berkas output langsung. Ubah sumber/ledger atau builder, lalu bangun ulang dan verifikasi hash.
