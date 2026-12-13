# Tugas lanjutan: dari ekstraksi ke korpus RAG aktif

Dokumen ini adalah daftar kerja untuk repo **KUHP_RAG_Dataset**. Ekstraksi awal sudah selesai; status kandidat dalam `data/rag/candidate_chunks.jsonl` masih `needs_review`. Jangan menaikkan status hanya karena jumlah halaman dan judul pasal lengkap. Tugas ini berhenti sebelum fine-tuning.

## Kondisi awal yang sudah tersedia

- [x] Dua PDF teridentifikasi dengan SHA-256 dalam `source_manifest.json`; salinan lokal ada di `sources/` dan dikecualikan dari Git.
- [x] 345/345 halaman UU 1/2023 dan 260/260 halaman UU 1/2026 tersimpan di `data/pages/`.
- [x] Kandidat Pasal 1–624 UU 1/2023 tersimpan di `data/candidates/kuhp_2023_articles.jsonl`; audit judul menunjukkan tidak ada nomor yang terlewat.
- [x] Bagian perubahan KUHP pada Pasal VII UU 1/2026 dipisah menjadi 55 butir kandidat dalam `data/candidates/uu_2026_kuhp_amendment_items.jsonl`.
- [x] 815 potongan calon RAG disiapkan untuk kurasi; delapan pasal pilot yang pernah dicek visual tersedia terpisah.
- [x] Laporan mesin awal tersimpan dalam `audit/extraction_report.json` dan ringkasannya dalam `audit/QA_REPORT.md`.

## 1. Audit teks PDF dan OCR

- [ ] Cocokkan isi setiap pasal dengan tampilan halaman PDF sumber. Prioritaskan angka pidana, kategori denda, nilai rupiah, nomor ayat/huruf, definisi, negasi (`tidak`), dan rujukan antar pasal. Tetap catat status setiap pasal, termasuk yang belum diperiksa.
- [ ] Tinjau `ignored_heading_candidates` dalam laporan JSON: pastikan 72 kandidat yang diabaikan memang penanda ulang atau rujukan, bukan pasal yang hilang.
- [ ] Tinjau tiga selisih dengan delapan pasal pilot: 487, 494, 495. Perbandingan teks otomatis hanya membantu menemukan selisih; keputusan koreksi harus merujuk PDF.
- [ ] Untuk setiap koreksi, simpan teks sebelum/sesudah, ID unit, halaman PDF, alasan, tanggal, dan pemeriksa dalam `audit/corrections.jsonl`. Jangan memperbaiki angka/huruf berdasarkan tebakan model.
- [ ] Unit yang tidak terbaca pasti masuk `audit/quarantine.jsonl` dengan alasan, bukan masuk indeks aktif.

**Selesai bila:** setiap Pasal 1–624 memiliki status review dan catatan sumber; semua selisih yang diketahui selesai atau dikarantina; tidak ada teks aktif tanpa halaman PDF dan hash sumber.

## 2. Pisahkan dan hubungkan penjelasan

- [ ] Pecah 116 halaman penjelasan UU 1/2023 menjadi penjelasan umum dan penjelasan per pasal/ayat. Pertahankan teks mentah per halaman sebagai arsip.
- [ ] Pecah 20 halaman penjelasan UU 1/2026 dan hubungkan bagian yang mengubah penjelasan KUHP. Jangan menganggap judul `Pasal X` di bagian penjelasan sebagai norma baru.
- [ ] Simpan `unit_type` (`pasal`, `ayat`, `penjelasan`, dan sebagainya), `parent_id`, halaman, dan versi sumber. Rujukan silang yang belum jelas masuk daftar review.

**Selesai bila:** setiap unit penjelasan aktif menunjuk unit normatif yang tepat atau jelas ditandai sebagai penjelasan umum/belum dipetakan.

## 3. Petakan perubahan UU 1/2026

- [ ] Baca seluruh 55 butir Pasal VII terhadap PDF; identifikasi pasal UU 1/2023 yang diubah, ditambah, dihapus, atau hanya penjelasannya yang berubah.
- [ ] Simpan tabel `data/curated/amendments_2026.jsonl`: nomor butir, target pasal/ayat, jenis operasi, teks 2023, teks 2026, halaman kedua PDF, dan status pemeriksaan.
- [ ] Periksa bahwa setiap butir 1–55 terpetakan atau masuk karantina dengan alasan. Butir panjang yang berlanjut lintas halaman harus diperiksa batas awal/akhirnya.
- [ ] Arsipkan bagian UU 1/2026 yang mengatur UU lain dalam `data/pages/`; jangan memasukkannya otomatis sebagai pasal KUHP.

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
