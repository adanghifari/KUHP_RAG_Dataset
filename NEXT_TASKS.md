# Tugas lanjutan: dari ekstraksi ke korpus RAG aktif

Dokumen ini adalah daftar kerja untuk repo **KUHP_RAG_Dataset**. Ekstraksi awal sudah selesai; status kandidat dalam `data/rag/candidate_chunks.jsonl` masih `needs_review`. Jangan menaikkan status hanya karena jumlah halaman dan judul pasal lengkap. Tugas ini berhenti sebelum fine-tuning.

## Kondisi awal yang sudah tersedia

- [x] Dua PDF teridentifikasi dengan SHA-256 dalam `source_manifest.json` dan disertakan dalam `sources/`.
- [x] 345/345 halaman UU 1/2023 dan 260/260 halaman UU 1/2026 tersimpan di `data/pages/`.
- [x] Kandidat Pasal 1–624 UU 1/2023 tersimpan di `data/candidates/kuhp_2023_articles.jsonl`; audit judul menunjukkan tidak ada nomor yang terlewat.
- [x] Bagian perubahan KUHP pada Pasal VII UU 1/2026 dipisah menjadi 55 butir kandidat dalam `data/candidates/uu_2026_kuhp_amendment_items.jsonl`.
- [x] 815 potongan calon RAG disiapkan untuk kurasi; delapan pasal pilot yang pernah dicek visual tersedia terpisah.
- [x] Laporan mesin awal tersimpan dalam `audit/extraction_report.json` dan ringkasannya dalam `audit/QA_REPORT.md`.

## 1. Audit teks PDF dan OCR

**Checkpoint 13 Desember 2026:** 624/624 pasal memiliki status; 365 halaman dirender dan OCR independen dibandingkan terhadap 624 pasal + 136 halaman penjelasan. 17 pasal verified_source, 607 masih needs_review (506 dengan selisih OCR masuk karantina).

- [ ] Cocokkan isi setiap pasal dengan tampilan halaman PDF sumber. Prioritaskan angka pidana, kategori denda, nilai rupiah, nomor ayat/huruf, definisi, negasi (`tidak`), dan rujukan antar pasal. Tetap catat status setiap pasal, termasuk yang belum diperiksa.
- [x] Tinjau `ignored_heading_candidates` dalam laporan JSON: 72/72 selesai: 69 judul pasal sebenarnya berada di halaman berikutnya (penanda bawah halaman sebelumnya keliru diterima), 3 rujukan silang.
- [x] Tinjau tiga selisih dengan delapan pasal pilot: 487, 494, 495. Perbandingan teks otomatis hanya membantu menemukan selisih; keputusan koreksi harus merujuk PDF.
- [x] Untuk setiap koreksi yang dilakukan, simpan teks sebelum/sesudah, ID unit, halaman PDF, alasan, tanggal, dan pemeriksa dalam `audit/corrections.jsonl`. Jangan memperbaiki angka/huruf berdasarkan tebakan model.
- [x] Unit yang saat ini memiliki selisih OCR belum diputuskan atau pemetaan ambigu masuk `audit/quarantine.jsonl` dengan alasan, bukan masuk indeks aktif.

**Selesai bila:** setiap Pasal 1–624 memiliki status review dan catatan sumber; semua selisih yang diketahui selesai atau dikarantina; tidak ada teks aktif tanpa halaman PDF dan hash sumber.

## 2. Pisahkan dan hubungkan penjelasan

**Checkpoint 13 Desember 2026:** 1.103 unit dari 136/136 halaman, 624/624 judul penjelasan 2023 dan 55/55 Angka Pasal VII 2026. 898 unit 2023 memiliki parent kandidat; 37 relasi ambigu dikarantina. 142 unit 2026 terhubung konteks butir, 24 di luar KUHP, dan dua unit umum. Tiga teks penjelasan telah diverifikasi visual; sisanya belum.

- [x] Pecah 116 halaman penjelasan UU 1/2023 menjadi penjelasan umum dan penjelasan per pasal/ayat. Pertahankan teks mentah per halaman sebagai arsip.
- [x] Pecah 20 halaman penjelasan UU 1/2026 dan hubungkan bagian yang mengubah penjelasan KUHP. Jangan menganggap judul `Pasal X` di bagian penjelasan sebagai norma baru.
- [x] Simpan `unit_type` (`pasal`, `ayat`, `penjelasan`, dan sebagainya), `parent_id`, halaman, dan versi sumber. Rujukan silang yang belum jelas masuk daftar review.
- [ ] Selesaikan review visual teks dan relasi penjelasan; status candidate_mapped bukan pemetaan terverifikasi.

**Selesai bila:** setiap unit penjelasan aktif menunjuk unit normatif yang tepat atau jelas ditandai sebagai penjelasan umum/belum dipetakan.

## 3. Petakan perubahan UU 1/2026

**Checkpoint kandidat 13 Desember 2026:** 55/55 butir punya target dan operasi kandidat dalam `data/curated/amendments_2026.jsonl`. Seluruhnya `needs_review`; 54 teks target UU 2023 juga `needs_review`, sedangkan Pasal 599A belum ada di 2023. Butir 20, 44, dan 55 melintasi lebih dari dua halaman; butir 55 mencapai 13 halaman; batas akhirnya sebelum BAB IV pada halaman 50 sudah diperiksa visual dan judul BAB IV dipotong dari matriks kandidat. Pemetaan ini belum lolos pembacaan visual seluruh butir atau penetapan bunyi efektif.

- [ ] Baca seluruh 55 butir Pasal VII terhadap PDF; identifikasi pasal UU 1/2023 yang diubah, ditambah, dihapus, atau hanya penjelasannya yang berubah.
- [x] Simpan tabel kandidat `data/curated/amendments_2026.jsonl`: nomor butir, target pasal/ayat, jenis operasi, teks 2023, teks 2026, halaman kedua PDF, dan status pemeriksaan.
- [ ] Periksa bahwa setiap butir 1–55 terpetakan atau masuk karantina dengan alasan. Butir panjang yang berlanjut lintas halaman harus diperiksa batas awal/akhirnya.
- [x] Arsipkan bagian UU 1/2026 yang mengatur UU lain dalam `data/pages/`; jangan memasukkannya otomatis sebagai pasal KUHP.

**Selesai bila:** matriks perubahan memiliki satu jejak untuk setiap butir, tanpa menimpa teks awal atau menebak target yang ambigu.

## 4. Periksa status dan buat snapshot KUHP

- [ ] Periksa halaman status [UU 1/2023](https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023) dan [UU 1/2026](https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026) pada tanggal pembekuan data. Catat perubahan dan putusan relevan yang tercantum.
- [ ] Jangan menganggap dua PDF otomatis mencakup seluruh pengaruh putusan atau aturan lain. Unit yang statusnya belum jelas diberi `needs_status_review` dan ditahan.
- [ ] Bangun `data/curated/kuhp_snapshot.jsonl` dengan teks efektif per unit, tanggal snapshot, status, rujukan versi 2023/2026, hash PDF, dan halaman sumber.
- [ ] Hanya `verified` dengan versi jelas masuk `data/rag/active_chunks.jsonl`. Simpan unit lain dalam berkas kandidat/karantina agar tidak hilang.

**Selesai bila:** setiap potongan aktif dapat dilacak ke halaman sumber dan operasi perubahan yang relevan; potongan yang ambigu tidak dapat dimuat oleh aplikasi sebagai jawaban hukum.

## 5. Uji dataset sebagai sumber RAG

- [ ] Validasi JSONL: ID unik, seluruh `parent_id` dan rujukan versi valid, halaman dalam rentang PDF, sumber dan hash wajib ada, tidak ada teks kosong.
- [ ] Buat pertanyaan evaluasi baru untuk pencarian pasal langsung, bahasa awam, kasus ambigu, rujukan silang, perubahan 2026, dan pertanyaan di luar cakupan. Simpan label pasal yang dibuat dengan membaca sumber, bukan dari keluaran retriever.
- [ ] Ukur recall sumber dan false positive; simpan pertanyaan yang gagal beserta penyebabnya. Uji bahwa unit `needs_review` tidak muncul pada mode jawaban aktif.
- [ ] Perbarui `DATASET_CARD.md`, `README.md`, dan `audit/QA_REPORT.md` dengan jumlah **aktual**, tanggal pemeriksaan, keterbatasan, dan perintah membangun ulang.

**Selesai bila:** laporan audit dan evaluasi dapat direproduksi; tidak ada sitasi ke unit yang belum diverifikasi dalam indeks aktif. Jumlah pertanyaan dan target akurasi ditentukan serta dilaporkan sebelum menyetel retriever pada set uji akhir.

## Batas tahap

Dataset Q&A untuk fine-tuning adalah pekerjaan **setelah** korpus aktif lulus. Jangan mencampur teks PDF mentah, potongan RAG, dan contoh Q&A dalam satu split latihan. Jangan menjalankan training atau mengklaim seluruh KUHP sudah diverifikasi sebelum daftar di atas selesai.
