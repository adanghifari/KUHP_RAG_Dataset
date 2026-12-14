# Tugas lanjutan: dari ekstraksi ke korpus RAG aktif

## Status dan rencana terkini — 14 Desember 2026

**Belum siap masuk indeks RAG aktif.** Cakupan tetap 1.758 target (624 artikel, 55 butir perubahan, 1.079 penjelasan). Status: 412 `verified_source`, 0 `machine_agreement`, 1.346 `needs_review`. Source-review ledger memuat 373 single-pass review (30 pasal, 343 penjelasan); second reviewer belum dilakukan. Validator full-corpus lulus 93 pemeriksaan konsistensi, tetapi `rag_acceptance` tetap `NOT_PASSED`; curated validator hanya menguji struktur/span.

Antrean: 15 boundary (termasuk 12 target hold dalam 10 isu), 383 selisih kritis, 334 selisih biasa, dan 614 kandidat kesepakatan mesin. Perbandingan PyMuPDF/Tesseract hanya menurunkan antrean 0,86%, tidak memenuhi gate pra-evaluasi 25%. Karena itu kandidat kesepakatan tidak boleh diberi status machine_agreement memakai hasil run ini.

Review sumber terbaru: tujuh batch sejak checkpoint p.344 menambah 84 verifikasi pada p.263 (12), p.262 (11), pp.283–284 (12), pp.294–295 (12), pp.297–298 (12), pp.299–301 (12), dan pp.321–323 (13). Ditemukan koreksi OCR dan spillover page-marker; 13 locator terakhir diperbaiki dengan errata append-only tanpa mengubah batch sumber yang sudah terdaftar. Pasal 85 Ayat (6) di p.261 tetap terbuka karena scope beku menunjuk p.262; Pasal 474 Ayat (5) juga masih menunggu recuration.

### Pembagian review aktif menjadi empat sesi

Pembagian dibekukan dari `audit/full_corpus_v1/review_queue.jsonl` saat berisi 1.346 unit unik `needs_review`. Hash queue: `83a5929755c85e40912c2e3e521f5af0cdcfe1c7b2091fdd1459bb851f27500c`. Manifest dan daftar ID yang immutable ada di `audit/full_corpus_v1/work_assignments_4_sessions_v1/`. Semua sesi berisi unit belum selesai pada snapshot awal; daftar worklist adalah penugasan, bukan perubahan status.

| Sesi | Jumlah | Rentang halaman PDF utama | Batas ID untuk pemeriksaan cepat | Worklist |
| --- | ---: | --- | --- | --- |
| 1 | 339 | UU 1/2023 pp.4–133 | `UU-1-2023:pasal-5` → `UU-1-2023:pasal-391` | `session_01.jsonl` |
| 2 | 337 | UU 1/2023 pp.134–256 | `UU-1-2023:pasal-392` → `UU-1-2023:penjelasan:pasal-72:ayat-1` | `session_02.jsonl` |
| 3 | 334 | UU 1/2023 pp.257–309 | `UU-1-2023:penjelasan:pasal-72:ayat-5` → `UU-1-2023:penjelasan:pasal-406:huruf-b` | `session_03.jsonl` |
| 4 | 336 | UU 1/2023 pp.310–337 (171 unit) dan UU 1/2026 pp.9–71 (165 unit) | `UU-1-2023:penjelasan:pasal-407` → `UU-1-2026:penjelasan:pasal-VII:item-55:pasal-622` | `session_04.jsonl` |
| **Total** | **1.346** | Dua PDF | 1.346 ID unik, tanpa duplikasi/kehilangan | `manifest.json` |

Batas dibuat dengan mengelompokkan dokumen dan halaman PDF utama (`min(pdf_pages)`); unit pada halaman utama yang sama tidak dipecah. Sebagian unit mencakup halaman lanjutan. Untuk menghindari salah penugasan, **ID dalam JSONL worklist adalah otoritas**, bukan asumsi bahwa rentang halaman adalah batas inklusif mutlak. Pembagian seimbang menurut jumlah unit; waktu kerja dapat berbeda karena panjang/kompleksitas teks. Rincian kelas kandidat, hash tiap file, dan aturan urut ada di `manifest.json`.

Setiap sesi harus memeriksa semua unit yang ditugaskan langsung pada citra PDF, termasuk judul, label ayat/huruf, bunyi lengkap, angka/negasi, tanda baca bermakna, batas dan spillover halaman, serta parent/mapping. `candidate_class=machine_agreement` bukan status terminal. Status `machine_agreement` hanya dapat diberikan setelah protokol baru dan holdout independen yang dipraregistrasikan lulus. Bila tidak, verifikasi semua unit terkait terhadap sumber sebagai `verified_source`. Jika menemukan ID/scope tidak cocok, jangan paksa transkripsi ke ID tersebut; buka recuration versioned dan pertahankan hold.

Input review disimpan sebagai batch baru yang immutable. Ikuti `audit/full_corpus_v1/source_review_batches/README.md`, daftarkan dengan `scripts/register_source_review_batch.py`, dan jangan mengubah ledger curated secara manual. Setelah registrasi, periksa queue terbaru dan jalankan validator sesuai instruksi batch. Bila gate baru mengubah unit queue, buat versi assignment baru ber-hash; jangan mengubah pembagian v1 tanpa jejak.

### Gerbang RAG dan task yang masih terbuka

1. Tutup seluruh 15 boundary dan 12 target hold dengan recuration versioned, alias/supersession eksplisit, serta rekonsiliasi cakupan satu-ke-satu. Hold tidak dapat ditutup hanya dengan mengganti label atau scope ID.
2. Selesaikan status teks semua 1.758 target. Saat ini 412 `verified_source`, 0 `machine_agreement`, 1.346 `needs_review`. Kandidat 614 agreement dapat menghemat review hanya jika gate penerimaan baru lulus; gate lama gagal 0,86% vs syarat 25%, dan holdout lama sudah terekspos. Tanpa gate baru yang lulus, verifikasi unit terhadap PDF.
3. Selesaikan 37 mapping penjelasan 2023 yang belum pasti, termasuk tujuh teks yang sudah `verified_source` tetapi parent normatifnya belum. Validasi juga seluruh anchor/rujukan silang dan dampak perubahan UU 1/2026.
4. Lakukan second-pass audit independen yang stratanya, sampel, reviewer kedua, adjudikasi, serta ambangnya ditetapkan sebelum melihat hasil. 373 source-review record yang ada adalah single-pass; sampel agreement 30 unit bukan estimasi error seluruh populasi.
5. Tentukan status/versi hukum pada tanggal snapshot menggunakan sumber resmi yang relevan. Catat tanggal, URL/identifier, hasil, keputusan tiap operasi perubahan, dan materi yang ditahan. Dua PDF saja tidak membuktikan semua perubahan atau pengaruh putusan.
6. Setelah seluruh gerbang teks, mapping, dan status hukum lulus, buat snapshot efektif serta `data/rag/active_chunks.jsonl`. Validasi ID, deduplikasi, parent/anchor, hash/halaman, cakupan, teks kosong, dan filter agar unit nonterminal tidak dapat diambil.
7. Bangun evaluasi retrieval dengan pertanyaan dan label pasal/sumber yang dibuat independen. Cakup pasal langsung, bahasa awam, fakta ambigu, rujukan silang, perubahan 2026, tanggal/status, dan di luar cakupan. Ukur recall dan false citation serta perilaku abstention; tetapkan target sebelum melihat hasil evaluasi.
8. Perbarui `README.md`, `DATASET_CARD.md`, laporan QA, manifest snapshot, tanggal, keterbatasan, dan instruksi reproduksi. Fine-tuning bukan bagian tahap kesiapan korpus ini.

### Rencana kerja presisi dengan biaya rendah

1. **Tutup locator dan cakupan terlebih dahulu.** Tangani 15 boundary dalam klaster halaman; untuk 12 hold, lakukan versioned recuration dengan alias/supersession eksplisit. Jangan mengubah ID scope beku diam-diam. Reconcile Pasal 110, 411, 103, 466, 73, 85, 92, 257, 395, dan 474.
2. **Verifikasi per halaman, bukan membuka setiap unit satu per satu.** Pertahankan ekstraksi PyMuPDF dan OCR yang ada sebagai teks pembanding/diff. Periksa citra PDF lokal pada klaster halaman, cocokkan semua unit di halaman itu sekaligus, lalu daftarkan batch dengan teks sebelum/sesudah, span, hash PDF/citra/teks, dan snapshot antrean. Jalankan OCR ulang hanya jika citra atau hasil lama gagal dibaca.
3. **Prioritaskan risiko, tetapi tuntaskan semua unit.** Selesaikan 383 critical terlebih dahulu (angka, negasi, ancaman, rujukan, nomor ayat/huruf), lalu 334 ordinary, lalu 614 kandidat agreement yang tetap nonterminal. Jika gate mesin tetap gagal, verifikasi langsung semuanya terhadap PDF sebagai `verified_source`; jangan mencari jalan pintas dengan mengganti ambang setelah hasil terlihat.
4. **Buka pemetaan RAG secara terpisah dari ketepatan teks.** Ada 37 mapping penjelasan 2023 `needs_review`; tujuh di antaranya sudah `verified_source` secara teks: Pasal 66 Ayat (2), Pasal 82 Ayat (2), Pasal 103 Ayat (2) Huruf b-d, Pasal 127 Ayat (2), dan Pasal 426 Ayat (2). Reconcile unit normatif yang hilang/berbeda dan hold Pasal 474 Ayat (5); jangan aktifkan penjelasan tanpa target yang terbukti.
5. **Pertahankan jalur `machine_agreement` hanya dengan penerimaan baru yang sah.** Jika optimasi baru dicoba, bekukan parser, gold independen, komposisi strata, holdout yang belum pernah dibuka, ambang false-agreement, dan aturan stop sebelum evaluasi. Gold lama single-pass dan run V3/V4/full-corpus yang sudah terbuka tidak dapat menjadi holdout penerimaan. Jika gate gagal, tidak ada promosi mesin.
6. **Audit mutu dan versi sebelum rilis.** Setelah seluruh 1.758 target punya status teks terminal, lakukan second-pass independen pada sampel berstrata/risiko yang ditetapkan sebelum dipilih; dokumentasikan semua temuan dan koreksi. Kemudian cek sumber resmi untuk keberlakuan dan konsolidasi UU 1/2026 pada tanggal snapshot; validasi semua parent/anchor/hash/page; bangun `active_chunks.jsonl` hanya dari unit yang status teks, mapping, dan versi hukumnya lulus; lalu jalankan evaluasi retrieval berlabel sumber untuk mengukur recall dan false citation serta memastikan unit nonterminal tidak dapat diambil.

**Kriteria selesai:** 1.758 target cakupan seluruhnya `machine_agreement` yang lulus gate atau `verified_source`; nol konflik/hold dalam scope, nol mapping aktif yang belum pasti, seluruh versi hukum pada tanggal snapshot terdokumentasi; audit dan validator lulus. Sampai saat itu, korpus tetap nonaktif.


Dokumen ini adalah daftar kerja untuk repo **KUHP_RAG_Dataset**. Ekstraksi awal sudah selesai; status kandidat dalam `data/rag/candidate_chunks.jsonl` masih `needs_review`. Jangan menaikkan status hanya karena jumlah halaman dan judul pasal lengkap. Tugas ini berhenti sebelum fine-tuning.

## Kriteria wajib dataset siap digunakan

Setiap unit teks yang termasuk cakupan KUHP untuk RAG harus berakhir dengan tepat salah satu status verifikasi teks: `machine_agreement` atau `verified_source`. Status akhir `needs_review`, konflik terbuka, atau karantina **tidak diperbolehkan** untuk unit dalam cakupan. Materi di luar cakupan KUHP boleh dikecualikan hanya bila pengecualian dan alasannya tercatat; jangan diam-diam menghilangkan materi.

Untuk menghemat biaya, PyMuPDF dan OCR Tesseract `ind` tetap dipakai sebagai pembanding dan pembuat diff. Namun gate yang sudah diuji hanya menurunkan antrean 0,86% terhadap ambang pra-evaluasi 25%; hasil tersebut tidak mengizinkan promosi 806 kandidat agreement. Status `machine_agreement` hanya boleh dipakai setelah protokol baru yang dibekukan sebelumnya lulus holdout independen yang belum pernah dibuka dan kriteria false-agreement yang eksplisit. Jika tidak lulus, verifikasi kandidat langsung terhadap citra PDF secara berkelompok per halaman dan tandai `verified_source` hanya setelah bunyi serta batas target cocok.

Status verifikasi teks ini terpisah dari status keberlakuan hukum. Unit hanya boleh masuk snapshot/indeks aktif jika status teks terminal, versi/perubahan dapat ditentukan, dan status hukum pada tanggal snapshot telah diperiksa. `machine_agreement` bukan sinonim `verified_source`, tetapi keduanya dapat memenuhi gerbang verifikasi teks sesuai kriteria di atas.

## Kondisi awal yang sudah tersedia

- [x] Dua PDF teridentifikasi dengan SHA-256 dalam `source_manifest.json` dan disertakan dalam `sources/`.
- [x] 345/345 halaman UU 1/2023 dan 260/260 halaman UU 1/2026 tersimpan di `data/pages/`.
- [x] Kandidat Pasal 1–624 UU 1/2023 tersimpan di `data/candidates/kuhp_2023_articles.jsonl`; audit judul menunjukkan tidak ada nomor yang terlewat.
- [x] Bagian perubahan KUHP pada Pasal VII UU 1/2026 dipisah menjadi 55 butir kandidat dalam `data/candidates/uu_2026_kuhp_amendment_items.jsonl`.
- [x] 815 potongan calon RAG disiapkan untuk kurasi; delapan pasal pilot yang pernah dicek visual tersedia terpisah.
- [x] Laporan mesin awal tersimpan dalam `audit/extraction_report.json` dan ringkasannya dalam `audit/QA_REPORT.md`.

## 1. Audit teks PDF dan OCR

**Metode yang dipilih:** bandingkan ekstraksi PyMuPDF dengan OCR bahasa Indonesia yang membaca gambar halaman secara independen; periksa selisih bermakna dan sampel hasil yang sama. Spesifikasi lengkap, aturan status, serta kriteria selesainya ada di [EXTRACTION_VERIFICATION.md](EXTRACTION_VERIFICATION.md). Pilot terbatas sudah dijalankan; seluruh korpus belum.

**Checkpoint lanjutan 13 Desember 2026:** 624/624 pasal memiliki status; 36 pasal `verified_source`, 588 `needs_review` (494 dengan selisih OCR masuk karantina). OCR independen mencakup 365 halaman sebelumnya dan 42 halaman Pasal VII UU 1/2026 yang baru diperiksa. Dari 51 butir perubahan normatif, satu bunyi butir lengkap terverifikasi visual dan 50 masih memerlukan audit kata demi kata. Empat butir perubahan penjelasan memiliki bunyi unit yang berubah terverifikasi, tetapi teks item lengkap tetap ditahan. Rincian ada di `audit/QA_REPORT.md`.

**Checkpoint pilot Indonesia:** 72 unit unik (46 pasal, 12 butir, 14 penjelasan), 73 halaman; pilihan calibration 200 dpi/PSM 6. Antrean selisih 47 menjadi 40, belum merupakan penghematan waktu manusia. Audit agreement 30 unit (20 bukti lama, 10 baru), tanpa false agreement yang ditemukan; 14 unit pilot dikarantina, termasuk 4 kegagalan batas. Holdout sudah terpakai sebelum perbaikan parser TSV: buat konfirmasi baru yang belum dilihat, ukur durasi review, lalu tinjau hasil sebelum menyetujui pembandingan penuh. Ledger pilot terpisah; angka status korpus utama di atas tetap berlaku. Laporan: `audit/tesseract_ind_pilot/REPORT.md`.

- [x] Jalankan pilot OCR `ind`, empat konfigurasi calibration, pembandingan unit dan audit agreement minimal 30 unit; laporkan hasil dan keterbatasan.
- [ ] Jalankan konfirmasi baru setelah perbaikan parser dan ukur durasi review manusia sebelum mengusulkan perluasan korpus.

- [ ] Bandingkan setiap pasal 2023 dengan OCR independen dari gambar PDF, periksa selisih bermakna secara visual, dan ambil sampel dari hasil yang sama. Prioritaskan angka pidana, kategori denda, nilai rupiah, nomor ayat/huruf, definisi, negasi (`tidak`), dan rujukan antar pasal. Catat status setiap pasal; kesamaan mesin bukan `verified_source`.
- [ ] Terapkan pembandingan yang sama pada 51 butir normatif UU 1/2026; 1/51 sudah diperiksa visual (butir 1), 50/51 menunggu metode baru. Pemetaan operasi terverifikasi pada Task 3, tetapi `text_2026_candidate` lainnya masih OCR dan tidak boleh masuk indeks aktif.
- [x] Tinjau `ignored_heading_candidates` dalam laporan JSON: 72/72 selesai: 69 judul pasal sebenarnya berada di halaman berikutnya (penanda bawah halaman sebelumnya keliru diterima), 3 rujukan silang.
- [x] Tinjau tiga selisih dengan delapan pasal pilot: 487, 494, 495. Perbandingan teks otomatis hanya membantu menemukan selisih; keputusan koreksi harus merujuk PDF.
- [x] Untuk setiap koreksi yang dilakukan, simpan teks sebelum/sesudah, ID unit, halaman PDF, alasan, tanggal, dan pemeriksa dalam `audit/corrections.jsonl`. Jangan memperbaiki angka/huruf berdasarkan tebakan model.
- [x] Unit yang saat ini memiliki selisih OCR belum diputuskan atau pemetaan ambigu masuk `audit/quarantine.jsonl` dengan alasan, bukan masuk indeks aktif.

**Selesai bila:** seluruh unit teks KUHP yang masuk cakupan—624 pasal, 55 butir perubahan normatif, serta unit penjelasan yang ditetapkan dalam inventaris—berstatus terminal `machine_agreement` atau `verified_source`; tidak ada konflik terbuka atau unit dalam cakupan yang tersisa di karantina. Setiap unit mempunyai halaman PDF dan hash sumber. Audit holdout baru dan audit agreement melaporkan tingkat false-agreement serta lulus ambang yang dipraregistrasikan. `machine_agreement` tetap dibedakan dari verifikasi visual; kelulusan teks tidak dengan sendirinya menetapkan keberlakuan hukum.

## 2. Pisahkan dan hubungkan penjelasan

**Checkpoint 13 Desember 2026:** 1.103 unit dari 136/136 halaman, 624/624 judul penjelasan 2023 dan 55/55 Angka Pasal VII 2026. 898 unit 2023 memiliki parent kandidat; 37 relasi ambigu dikarantina. 142 unit 2026 terhubung konteks butir, 24 di luar KUHP, dan dua unit umum. Tiga teks penjelasan telah diverifikasi visual; sisanya belum.

Pilot Indonesia memproses 14 unit penjelasan terpisah di luar 12 butir perubahan. Bukti visual tambahan dicatat pada ledger pilot; belum digabungkan ke kurasi utama atau dipakai menyatakan seluruh relasi penjelasan selesai.

- [x] Pecah 116 halaman penjelasan UU 1/2023 menjadi penjelasan umum dan penjelasan per pasal/ayat. Pertahankan teks mentah per halaman sebagai arsip.
- [x] Pecah 20 halaman penjelasan UU 1/2026 dan hubungkan bagian yang mengubah penjelasan KUHP. Jangan menganggap judul `Pasal X` di bagian penjelasan sebagai norma baru.
- [x] Simpan `unit_type` (`pasal`, `ayat`, `penjelasan`, dan sebagainya), `parent_id`, halaman, dan versi sumber. Rujukan silang yang belum jelas masuk daftar review.
- [ ] Selesaikan review visual teks dan relasi penjelasan; status candidate_mapped bukan pemetaan terverifikasi.

**Selesai bila:** setiap unit penjelasan dalam cakupan mempunyai status teks terminal `machine_agreement` atau `verified_source`, dan relasi ke unit normatif telah diverifikasi atau unit dijelaskan dengan benar sebagai penjelasan umum. Tidak ada unit aktif dengan parent ambigu.

## 3. Petakan perubahan UU 1/2026

**Audit pemetaan selesai 13 Desember 2026:** seluruh 55 butir Pasal VII mempunyai target, operasi, subunit, dan batas awal/akhir yang dicocokkan dengan citra PDF halaman 9–50. Jejak per butir ada di `audit/amendment_visual_reviews_2026.jsonl`; matriks ada di `data/curated/amendments_2026.jsonl`. Empat perubahan penjelasan memiliki perbandingan bunyi lama/baru yang dicocokkan visual dalam `data/curated/explanation_changes_2026.jsonl`. Ini pengesahan **pemetaan**, bukan pengesahan semua teks OCR atau status hukum efektif.

- [x] Baca seluruh 55 butir Pasal VII terhadap PDF; identifikasi pasal UU 1/2023 yang diubah, ditambah, dihapus, atau hanya penjelasannya yang berubah.
- [x] Simpan tabel `data/curated/amendments_2026.jsonl`: nomor butir, target pasal/ayat, jenis operasi, teks 2023, teks 2026, halaman kedua PDF, dan status pemeriksaan. Teks yang belum diverifikasi diberi `needs_review`.
- [x] Periksa bahwa setiap butir 1–55 terpetakan atau masuk karantina dengan alasan. Semua 55 terpetakan; batas butir lintas halaman 20, 44, dan 55 diperiksa. Item 55 berakhir sebelum BAB IV pada halaman 50.
- [x] Arsipkan bagian UU 1/2026 yang mengatur UU lain dalam `data/pages/`; jangan memasukkannya otomatis sebagai pasal KUHP.

**Selesai bila:** matriks perubahan memiliki satu jejak untuk setiap butir, tanpa menimpa teks awal atau menebak target yang ambigu. **Terpenuhi untuk pemetaan struktural.** Audit isi pasal 2023/2026 yang masih berstatus `needs_review` berada pada Task 1; penentuan bunyi efektif dan status hukum berada pada Task 4. Tidak ada promosi ke indeks RAG aktif.

## 4. Periksa status dan buat snapshot KUHP

- [ ] Periksa halaman status [UU 1/2023](https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023) dan [UU 1/2026](https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026) pada tanggal pembekuan data. Catat perubahan dan putusan relevan yang tercantum.
- [ ] Jangan menganggap dua PDF otomatis mencakup seluruh pengaruh putusan atau aturan lain. Unit yang statusnya belum jelas diberi `needs_status_review` dan ditahan.
- [ ] Bangun `data/curated/kuhp_snapshot.jsonl` dengan teks efektif per unit, tanggal snapshot, status, rujukan versi 2023/2026, hash PDF, dan halaman sumber.
- [ ] Hanya unit berstatus teks terminal (`machine_agreement` atau `verified_source`), dengan versi jelas dan status keberlakuan hukum terperiksa, masuk `data/rag/active_chunks.jsonl`. Jangan biarkan unit dalam cakupan berstatus `needs_review`/karantina pada rilis siap pakai; selesaikan dahulu atau dokumentasikan sebagai pengecualian di luar cakupan.

**Selesai bila:** setiap unit dalam cakupan korpus rilis memiliki status teks terminal `machine_agreement` atau `verified_source`; setiap potongan aktif dapat dilacak ke halaman sumber, hash PDF, versi, dan operasi perubahan yang relevan. Tidak ada unit dalam cakupan yang tertinggal di `needs_review`, konflik terbuka, atau karantina. Unit tanpa kepastian versi/keberlakuan hukum tidak dimasukkan sebagai sumber jawaban aktif.

## 5. Uji dataset sebagai sumber RAG

- [ ] Validasi JSONL: ID unik, seluruh `parent_id` dan rujukan versi valid, halaman dalam rentang PDF, sumber dan hash wajib ada, tidak ada teks kosong.
- [ ] Buat pertanyaan evaluasi baru untuk pencarian pasal langsung, bahasa awam, kasus ambigu, rujukan silang, perubahan 2026, dan pertanyaan di luar cakupan. Simpan label pasal yang dibuat dengan membaca sumber, bukan dari keluaran retriever.
- [ ] Ukur recall sumber dan false positive; simpan pertanyaan yang gagal beserta penyebabnya. Uji bahwa unit `needs_review` tidak muncul pada mode jawaban aktif.
- [ ] Perbarui `DATASET_CARD.md`, `README.md`, dan `audit/QA_REPORT.md` dengan jumlah **aktual**, tanggal pemeriksaan, keterbatasan, dan perintah membangun ulang.

**Selesai bila:** laporan audit dan evaluasi dapat direproduksi; tidak ada sitasi ke unit yang belum diverifikasi dalam indeks aktif. Jumlah pertanyaan dan target akurasi ditentukan serta dilaporkan sebelum menyetel retriever pada set uji akhir.

## Batas tahap

Dataset Q&A untuk fine-tuning adalah pekerjaan **setelah** korpus aktif lulus. Jangan mencampur teks PDF mentah, potongan RAG, dan contoh Q&A dalam satu split latihan. Jangan menjalankan training atau mengklaim seluruh KUHP sudah diverifikasi sebelum daftar di atas selesai.

## Checkpoint historis — setelah review pp.289–313, sebelum batch terbaru

### Checkpoint historis — review sumber pp.289–292

- Batch memverifikasi Pasal 258 Ayat (2)–(3), Pasal 261 Ayat (2), dan Pasal 278 Ayat (3) dari tiga citra halaman. Pasal 257 Ayat (5) p.289 ditahan karena source span yang ditunjuk menampilkan label Ayat (2), bukan Ayat (5).
- Status scope: 137 `verified_source`, 0 `machine_agreement`, 1.621 `needs_review`. Source-review ledger: 98 record (30 pasal, 68 penjelasan), single-pass tanpa second reviewer.
- Antrean: 35 boundary, 398 critical, 382 ordinary, 806 kandidat agreement. Ada 10 target hold dalam 8 isu locator/cakupan.
- Validator full-corpus lulus 65/65 pemeriksaan; validator curated lulus struktur/span saja. Gate RAG tetap `NOT_PASSED`.
- Snapshot aktif: `audit/full_corpus_v1/review_queue_after_penjelasan_uu2023_p289-292_pasals258-278_v1.jsonl`.

### Checkpoint historis — review sumber pp.256–263

- Batch terbaru memverifikasi 7 unit: Pasal 72 Ayat (2)–(4), Pasal 73 Ayat (5) fragment-2, Pasal 82 Ayat (2)–(3), dan Pasal 85 Ayat (5) fragment-2. Bunyi OCR “1 (sah:)”, “dllalani”, dan “harrs” dikoreksi berdasarkan citra menjadi “1 (satu)”, “dijalani”, dan “harus”.
- Empat target terkait ditahan: Pasal 73 Ayat (5) non-fragment menunjuk Ayat (3); Pasal 85 Ayat (5) menunjuk isi Ayat (3); Pasal 85 Ayat (6) menunjuk marker/header halaman; Pasal 92 Ayat (5) menunjuk isi Ayat (3). Semua tetap `needs_review` menunggu versioned recuration.
- Status scope: 133 `verified_source`, 0 `machine_agreement`, 1.625 `needs_review`. Source-review ledger: 94 record (30 pasal, 64 penjelasan), single-pass tanpa second reviewer.
- Antrean: 39 boundary, 398 critical, 382 ordinary, 806 kandidat agreement. Ada 9 target hold dalam 7 isu locator/cakupan.
- Validator full-corpus lulus 65/65 pemeriksaan; validator curated lulus struktur/span saja. Gate RAG tetap `NOT_PASSED`.
- Snapshot aktif: `audit/full_corpus_v1/review_queue_after_penjelasan_uu2023_p256-263_pasals72-85-92_v1.jsonl`.

### Checkpoint historis — review sumber pp.69–71

- Batch terbaru memverifikasi 7 unit UU 1/2026 pada pp.69–71: Pasal 466 Ayat (4) dan (5), Pasal 473 Ayat (4)–(5), Pasal 599A, serta Angka 53–54. Pasal 599A terlihat sebagai Angka 47 pada PDF; OCR mentah `Angka4T` dipertahankan sebagai provenance dan perbedaan dicatat.
- Target Pasal 466 Ayat (5) p.68 ditahan. PDF menunjukkan Ayat (3) diikuti `Cukup jelas.` lalu cue `Ayat (4) ...`; label frozen Ayat (5) tidak sesuai. Recuration harus menyelesaikan missing Ayat (3) dan mempertahankan unit p.69.
- Status scope: 126 `verified_source`, 0 `machine_agreement`, 1.632 `needs_review`. Source-review ledger: 87 unit (30 pasal, 57 penjelasan), single-pass tanpa second reviewer.
- Antrean: 46 boundary, 398 critical, 382 ordinary, 806 kandidat agreement. Ada 5 target hold dalam 4 isu locator/cakupan; seluruhnya tetap `needs_review`.
- Validator full-corpus lulus 65/65 pemeriksaan; validator curated lulus struktur/span saja. Gate RAG tetap `NOT_PASSED`.
- Snapshot aktif: `audit/full_corpus_v1/review_queue_after_penjelasan_uu2026_p069-071_pasals466-473-599A_items53-54_v1.jsonl`.

### Hasil diagnostik dan checkpoint sebelum review p.135–267

- Integrasi ekstraksi primer PyMuPDF dan pembanding Tesseract Indonesia berjalan untuk 1.758 unit cakupan di 403 halaman PDF. Hash sumber cocok dengan manifest; OCR halaman tidak gagal. Artefak lengkap ada di [audit/full_corpus_v1](audit/full_corpus_v1/README.md).
- Baseline menghasilkan antrean 927/1.758; candidate 919/1.758, pengurangan 0,86%. Candidate kelas: 839 `machine_agreement`, 397 `ordinary_text`, 423 `critical_text`, 99 `missing_or_boundary`.
- Sampel agreement dibekukan sebelum visual review: 30 unit/30 halaman pada empat strata. Tidak ditemukan false agreement teramati; PyMuPDF dan Tesseract masing-masing cocok dengan transkripsi visual pada 30/30 unit di baseline dan candidate. Gold berstatus `provisional_single_pass` oleh assistant, sehingga hasilnya hanya diagnostik. Rincian dan hash ada di [laporan agreement](audit/full_corpus_v1/agreement_audit/REPORT.md).
- Pembandingan full-corpus tidak mengubah status. Dua puluh sembilan unit kemudian diverifikasi langsung terhadap citra PDF: Pasal 100–101 p.38, 103–104 p.39, 105–106 p.39–40, 110 p.40–41, 112–113 p.41–42, 114–116 p.42, 118 p.43, 120 p.43–44, 121 p.44, 123 dan 125–126 p.45, 127–129 p.46, 238–241 p.76–78, serta 369–372 p.124–125. Locator yang terbukti memasukkan teks di luar pasal diperbaiki. Status terkini 68 `verified_source`, 0 `machine_agreement`, 1.690 `needs_review`. Bukti before/after, halaman, hash dan temuan tercatat di ledger audit; semua review single-pass, second reviewer belum dilakukan.
- Validator integritas lulus 52/52 pemeriksaan, termasuk hash batch sumber dan seluruh snapshot antrean; `validate_curated.py` lulus struktural saja. Antrean terkini memuat 1.690 target nonterminal: 91 boundary, 398 `critical_text`, 384 `ordinary_text`, dan 817 kandidat `machine_agreement` yang masih menunggu gate. Snapshot 1.719, 1.718, 1.716, 1.715, 1.714, 1.712, 1.710, 1.707, 1.704, 1.698, 1.694, dan 1.690 unit dipertahankan.

### Checkpoint historis — setelah review sumber p.310–312

- Pada checkpoint tersebut, status scope 93 `verified_source`, 0 `machine_agreement`, dan 1.665 `needs_review`. Queue pada saat itu: 808 kandidat agreement, 398 critical, 382 ordinary, dan 77 boundary.
- Pada checkpoint tersebut, source-review ledger berisi 54 rekaman single-pass: 30 pasal dan 24 penjelasan. Batch p.267 memeriksa 11 unit; batch pp.310–312 memeriksa 10 unit dalam tiga halaman; second reviewer belum dilakukan.
- Dua target `UU-1-2023:penjelasan:pasal-110:ayat-5` dan `UU-1-2023:penjelasan:pasal-411:ayat-3` tetap `needs_review` karena konflik locator/struktur. Bukti dan tindakan ada di `audit/full_corpus_v1/source_review_holds.jsonl`.
- Validator full-corpus saat itu lulus 58/58 pemeriksaan dan validator kurasi lulus struktur serta rekonsiliasi raw-span/source-review. Gate machine-agreement tetap `NOT_PASSED`.
- Snapshot 1.686 unit yang sempat tertimpa berhasil direkonstruksi dengan hash yang cocok; snapshot pada checkpoint tersebut memuat 1.665 unit. Recovery dan guard no-overwrite tercatat di `audit/full_corpus_v1/SNAPSHOT_RECOVERY.md`.

### Rencana kerja sebelumnya (digantikan oleh rencana di bagian atas)

1. Selesaikan 32 boundary dan sepuluh target hold (delapan isu locator/cakupan) secara berkelompok per halaman. Lakukan recuration versioned untuk Pasal 110, Pasal 411, dua target Pasal 103 p.62, Pasal 466 p.68, Pasal 73 p.257, dua target Pasal 85 pp.261–262, dan Pasal 92 p.263, dan Pasal 257 p.289; jangan ubah frozen scope diam-diam.
2. Untuk 780 perbedaan teks (398 critical dan 382 ordinary), gunakan diff per-span untuk menentukan rentang yang perlu dibaca; salin teks final dari citra PDF dan simpan bukti before/after.
3. Untuk 806 kandidat machine-agreement, bekukan parser baru dan holdout yang belum dibuka. Transkripsikan sumber secara independen sebelum OCR, audit hasil secara berstrata, dan tetapkan acceptance threshold sebelum hasil terlihat. Sampel lama 30 unit masih single-pass sehingga tidak dapat menjadi dasar promosi.
4. Jika holdout baru tidak lulus, jangan promosikan machine-agreement; lanjutkan verifikasi PDF per-unit, dikelompokkan per halaman. Hanya unit yang teks dan batasnya terbukti dapat menjadi `verified_source`.
5. Setelah semua target terminal, validasi ulang 1.758 ID, parent, text/page hash, span, hold/karantina, lalu tinjau versi hukum sebelum membangun indeks RAG aktif.

### Status penerimaan

Gate belum lulus. Protokol menetapkan queue reduction minimal 25%; hasil V4 adalah 0%, sementara run full-corpus v1 hanya 0,86%. V4 dan run penuh sudah terbuka, jadi keduanya bukan holdout penerimaan baru. Label pembandingan tidak dapat menggantikan status verifikasi. Sampel agreement 30/30 juga tidak cukup untuk menyimpulkan nol kesalahan pada populasi.

Pada checkpoint setelah review pp.313 dan 317, 101 review sumber pasca-run menghasilkan 140 `verified_source` dari 1.758 target. Pasal 426 Ayat (2) cocok dengan sumber, tetapi target normatifnya belum ada. Pemeriksaan 65/65 saat itu hanya mengonfirmasi konsistensi artefak, bukan acceptance machine-agreement atau keberlakuan hukum.

### Langkah berikutnya

Urutan kerja saat ini tercantum di subbagian **Rencana kerja dengan biaya review rendah** tepat di atas. Batas tidak berubah: status target tidak terminal sampai bunyi teks dan locator terbukti; tidak ada promosi otomatis berdasarkan kesepakatan dua mesin.

Folder audit tetap dipisahkan per tahap; struktur saat ini dipertahankan karena artefak lama dirujuk skrip dan laporan. Indeks artefak ada di [audit/INDEX.md](audit/INDEX.md).
