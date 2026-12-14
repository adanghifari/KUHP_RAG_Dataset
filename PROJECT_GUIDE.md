# Panduan konteks repositori KUHP RAG

Panduan ini menunjukkan **file mana yang memuat informasi apa**, mana yang menjadi rujukan status terkini, dan apa yang masih harus dikerjakan sebelum data boleh dipakai sebagai korpus RAG aktif.

**Status snapshot:** 14 Desember 2026. Panduan ini menjelaskan isi repositori; status hukum suatu pasal tetap harus diperiksa pada sumber resmi saat tanggal snapshot aplikasi.

## Mulai dari sini

| Jika ingin tahu… | Baca… | Gunanya |
| --- | --- | --- |
| Ringkasan proyek, struktur, dan cara membangun ekstraksi | [README.md](README.md) | Gambaran umum repositori dan perintah yang tersedia. |
| Apa yang harus dikerjakan berikutnya dan kapan dataset lulus | [NEXT_TASKS.md](NEXT_TASKS.md) | Daftar task, gerbang RAG, serta pembagian review empat sesi. |
| Cakupan, isi, batasan, dan status yang boleh diklaim | [DATASET_CARD.md](DATASET_CARD.md) | Kartu dataset; bukan pengganti ledger per unit. |
| Metode ekstraksi/verifikasi dan aturan pemberian status | [EXTRACTION_VERIFICATION.md](EXTRACTION_VERIFICATION.md) | Protokol pembanding, review visual, status, serta bukti yang wajib dicatat. |
| Identitas dan hash PDF sumber | [source_manifest.json](source_manifest.json) | Nama sumber, jumlah halaman, hash, tanggal snapshot yang dicatat, dan URL resmi. |
| Penjelasan audit lama/baru dan lokasi artefak | [audit/INDEX.md](audit/INDEX.md) | Indeks laporan, ledger, antrean, pilot, dan arsip. |
| Kondisi antrean full-corpus paling baru | [audit/full_corpus_v1/README.md](audit/full_corpus_v1/README.md) | Ringkasan run diagnostik, status, holds, bukti, dan batasannya. |
| Apakah artefak audit saling cocok | [audit/full_corpus_v1/validation.json](audit/full_corpus_v1/validation.json) | Hasil pemeriksaan konsistensi artefak. `PASS` di sini bukan kelulusan RAG. |

## Peta folder

| Lokasi | Isi | Cara memperlakukannya |
| --- | --- | --- |
| `sources/` | Dua PDF sumber yang disertakan di repo. | Bunyi sumber primer. Pastikan hash dan halaman cocok dengan `source_manifest.json`; jangan mengganti diam-diam. |
| `data/pages/` | Ekstraksi teks per halaman. | Turunan yang memudahkan pencarian dan penelusuran; bila ada konflik, periksa PDF. |
| `data/candidates/` | Hasil ekstraksi kandidat, termasuk Pasal 1–624 UU 1/2023 dan 55 butir perubahan UU 1/2026. | Kandidat kerja, bukan otomatis teks benar atau siap dikutip. |
| `data/curated/` | `normative_units.jsonl`, `explanations.jsonl`, matriks perubahan dan perubahan penjelasan. | Data kurasi aktif. Baca status dan bukti per unit; sebagian besar cakupan masih belum terminal. |
| `data/rag/` | `candidate_chunks.jsonl` dan `verified_pilot_chunks.jsonl`. | Candidate chunks belum terverifikasi penuh; pilot hanya terbatas. Belum ada indeks aktif untuk seluruh korpus. |
| `data/reference/` | Artikel pilot untuk pembandingan awal. | Referensi terbatas, bukan korpus final. |
| `audit/full_corpus_v1/` | Antrean aktif, run manifest, comparison, source review, batch, gambar, holds, snapshot, dan validasi. | Jalur audit aktif untuk status full-corpus saat ini. Ikuti `review_queue_manifest.json` dan hasil validator. |
| `audit/automation_v2/` | Scope beku dan eksperimen pembanding/holdout terdahulu. | Bukti diagnostik historis; tidak memberikan status terminal pada unit. |
| `audit/tesseract_ind_pilot/` | Pilot OCR bahasa Indonesia terbatas. | Pilot/diagnostik saja; jangan gabungkan angkanya dengan status kurasi utama. |
| `audit/` (file akar) | Laporan Task awal, koreksi, quarantine, temuan visual, dan indeks. | Riwayat tahap ekstraksi/kurasi dan bukti lama. `audit/INDEX.md` menjelaskan keterbatasannya. |
| `archive/experiments/extraction_v2/` | Kode, keluaran, dan audit eksperimen ekstraksi V2. | Arsip nonaktif, bukan sumber status atau corpus RAG. Hash perpindahan ada di `MIGRATION_MANIFEST.json`. |
| `scripts/` | Ekstraksi, pembandingan, antrean, registrasi review, dan validator. | Gunakan hanya skrip yang sesuai dengan langkah di `NEXT_TASKS.md`; beberapa skrip membuat artefak baru. |
| `tests/` | Pemeriksaan kode dan perilaku skrip. | Tidak membuktikan kebenaran hukum teks atau status berlakunya pasal. |
| `plan/` | Perangkat lokal/cache yang diabaikan Git. | Bukan dataset kanonis dan bukan bukti review. Jangan menghapus sumber library yang diperlukan skrip lokal. |

## Rujukan kanonis dan cara membaca status

1. **Bunyi hukum:** PDF di `sources/` dengan identitas/hash di `source_manifest.json`. File JSONL halaman adalah ekstraksi untuk navigasi, bukan pengganti PDF.
2. **Teks dan pemetaan kerja:** rekaman di `data/curated/`, direkonsiliasi dengan scope, ledger, dan antrean `audit/full_corpus_v1/`.
3. **Daftar unit yang masih harus ditangani pada snapshot ini:** `audit/full_corpus_v1/review_queue.jsonl`. Manifest pasangannya mencatat hash, jumlah baris, kelas kandidat, dan status pada saat queue dibuat.
4. **Bukti review:** input batch append-only di `audit/full_corpus_v1/source_review_batches/`, ledger `source_reviews.jsonl`, gambar sumber, koreksi, dan locator addenda. Baca `source_review_batches/README.md` sebelum mendaftarkan batch.
5. **Hasil validasi:** `validation.json` menguji konsistensi/hash/relasi artefak yang tercantum. Ia tidak menyatakan seluruh teks benar, tidak menetapkan status hukum, dan tidak otomatis meluluskan gerbang RAG.

Bedakan tiga hal berikut:

| Field/hasil | Makna | Bukan berarti |
| --- | --- | --- |
| `candidate_class` / `comparison_class` | Prioritas atau kelas hasil pembandingan mesin. | Bukan status verifikasi final. `machine_agreement` pada kelas saat ini masih kandidat. |
| `review_status` seperti `needs_review` atau `verified_source` | Status kerja/teks pada unit curated sesuai ledger. | `verified_source` tidak membuktikan status hukum masih berlaku. |
| `rag_acceptance` | Gerbang penerimaan korpus dalam hasil audit. | `audit_consistency: PASS` tidak sama dengan `rag_acceptance: PASS`. |

**Jangan mengedit ledger curated atau batch terdaftar langsung.** Siapkan bukti dalam batch baru dan gunakan `scripts/register_source_review_batch.py`. Batch terdaftar immutable. Koreksi locator setelah registrasi menggunakan append-only locator addendum; addendum locator tidak boleh mengubah teks atau status.

## Status aktual yang harus dipakai sebagai baseline

Snapshot audit mencakup **1.758 target**: 624 artikel, 55 butir perubahan, dan 1.079 unit penjelasan dalam scope audit. Statusnya:

- 412 `verified_source`
- 0 `machine_agreement`
- 1.346 `needs_review`
- Antrean: 15 `missing_or_boundary`, 383 `critical_text`, 334 `ordinary_text`, 614 kandidat kelas `machine_agreement`.
- Terdapat 12 target hold dalam 10 isu struktur/locator.
- Ledger memiliki 373 review sumber single-pass; belum ada second reviewer untuk rekaman tersebut.
- Validator audit melaporkan konsistensi lulus, tetapi `rag_acceptance` masih `NOT_PASSED`.

Angka ini berasal dari checkpoint yang tercatat pada 14 Desember 2026. Jika antrean atau ledger berubah, validasi ulang dan perbarui tanggal/status di dokumen ringkasan sebelum mengutip angka baru. Jangan menjumlahkan hasil pilot atau snapshot queue historis ke angka status aktif.

## Pembagian review empat sesi

Snapshot antrean yang dibagi adalah `review_queue.jsonl` dengan SHA-256 `83a5929755c85e40912c2e3e521f5af0cdcfe1c7b2091fdd1459bb851f27500c`. Empat berkas worklist dan hash masing-masing tersimpan di [manifest pembagian](audit/full_corpus_v1/work_assignments_4_sessions_v1/manifest.json). Daftar ID per sesi adalah sumber penugasan yang tetap; antrean aktif akan berubah setelah review didaftarkan.

| Sesi | Unit | Halaman PDF utama | ID pertama → terakhir | Worklist |
| --- | ---: | --- | --- | --- |
| 1 | 339 | UU 1/2023: 4–133 | `UU-1-2023:pasal-5` → `UU-1-2023:pasal-391` | [session_01.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_01.jsonl) |
| 2 | 337 | UU 1/2023: 134–256 | `UU-1-2023:pasal-392` → `UU-1-2023:penjelasan:pasal-72:ayat-1` | [session_02.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_02.jsonl) |
| 3 | 334 | UU 1/2023: 257–309 | `UU-1-2023:penjelasan:pasal-72:ayat-5` → `UU-1-2023:penjelasan:pasal-406:huruf-b` | [session_03.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_03.jsonl) |
| 4 | 336 | UU 1/2023: 310–337 (171 unit) **dan** UU 1/2026: 9–71 (165 unit) | `UU-1-2023:penjelasan:pasal-407` → `UU-1-2026:penjelasan:pasal-VII:item-55:pasal-622` | [session_04.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_04.jsonl) |
| **Total** | **1.346** | Dua PDF | 1.346 ID unik; tanpa ID hilang/ganda | [manifest.json](audit/full_corpus_v1/work_assignments_4_sessions_v1/manifest.json) |

Pembagian dibuat berdasarkan urutan dokumen, halaman PDF utama (`min(pdf_pages)`), lalu ID natural; unit pada dokumen dan halaman utama yang sama tidak dipisah. Sebuah unit boleh mencantumkan halaman lanjutan yang bertumpang-tindih dengan batas sesi; seluruh `pdf_pages` tetap menjadi milik unit di worklist-nya. **Gunakan ID di worklist, bukan rentang halaman/nomor baris queue saja.** Pembagian seimbang menurut jumlah unit, bukan jaminan durasi sama karena panjang dan kompleksitas unit berbeda.

### Cara mengerjakan satu sesi

1. Ambil hanya ID dari worklist sesi. `candidate_class`, `reason`, `priority`, `pdf_pages`, `input_record`, dan `source_sha256` membantu triase; bukan keputusan otomatis.
2. Buka PDF sumber yang sesuai dan periksa seluruh unit pada halaman/klaster itu terhadap citra halaman. Cocokkan judul/nomor, ayat/huruf, bunyi lengkap, angka, negasi, tanda baca bermakna, awal/akhir teks, spillover halaman, dan parent/mapping yang relevan.
3. Bila teks dan batas cocok dengan PDF, rekam bukti dan transkripsi di batch baru. Bila label/ID scope tidak cocok dengan halaman, **jangan** memaksa teks ke ID yang salah; tandai untuk recuration versioned dan pertahankan hold sampai ID/alias/coverage direkonsiliasi.
4. Batch harus memuat bukti PDF/halaman/citra/hash, teks sebelum/sesudah, span, alasan, tanggal, dan pemeriksa sesuai schema registrar. Jangan mengedit batch setelah diregistrasikan.
5. Daftarkan batch lewat `py scripts/register_source_review_batch.py --root . --batch audit/full_corpus_v1/source_review_batches/<batch_baru>.json`, lalu jalankan validator yang diwajibkan di README batch dan periksa status queue baru. Nama snapshot baru harus unik.
6. Catat progres sesi terpisah dari worklist immutable. Worklist tidak menandai unit selesai; status selesai harus tercermin dalam ledger curated, `source_reviews.jsonl`, queue terbaru, dan hasil validasi.

Worklist dibuat dari snapshot sebelum sesi dimulai. Bila ada gate baru yang secara sah mengubah status `machine_agreement`, jangan hapus ID atau ubah worklist ini diam-diam. Buat versi assignment baru dari queue yang telah divalidasi, simpan hash/relasi ke versi lama, lalu umumkan perubahan pembagian agar tidak ada review ganda/terlewat.

## Gerbang yang masih harus dilewati sebelum RAG aktif

Semua pekerjaan berikut masih terbuka; lihat urutan dan exit criteria di [NEXT_TASKS.md](NEXT_TASKS.md).

1. **Tutup 15 boundary dan 12 target hold melalui recuration versioned.** Rekonsiliasi ID scope, label sumber, batas halaman, alias/supersession, dan cakupan satu-ke-satu. Tidak boleh menutup hold hanya dengan mengganti label atau teks.
2. **Selesaikan status teks untuk seluruh 1.758 target.** Prioritaskan penghematan melalui gate `machine_agreement` hanya bila protokol baru, gold/holdout independen yang belum dibuka, strata, ambang false-agreement, dan aturan berhenti dibekukan sebelum evaluasi dan lulus. Gate 30/30 lama serta run V3/V4/full-corpus yang sudah terbuka tidak cukup. Jika gate gagal/tidak dibuat, verifikasi kandidat terhadap PDF sebagai `verified_source`. Kelas kandidat bukan status.
3. **Selesaikan mapping penjelasan dan perubahan.** Khusus 37 mapping penjelasan 2023 yang masih ambigu (termasuk unit yang teksnya sudah `verified_source`), validasi parent/anchor serta hubungan 2026 sebelum membentuk teks efektif. Pemetaan visual 55 butir 2026 tidak dengan sendirinya mengesahkan semua bunyi pasal atau status hukum.
4. **Lakukan audit independen yang direncanakan sebelum melihat hasil.** Tetapkan strata/risiko, ukuran sampel, siapa reviewer kedua, aturan adjudikasi, dan cara mencatat temuan. Sampel 30 agreement lama adalah single-pass dan bukan estimasi tingkat error populasi.
5. **Tentukan snapshot hukum bertanggal.** Periksa sumber resmi yang relevan untuk status, tanggal berlaku, perubahan, dan pengaruh putusan/aturan lain; dua PDF saja belum membuktikan seluruh perkembangan hukum. Simpan sumber, URL/identifier, tanggal akses/snapshot, keputusan, dan unit yang ditahan bila belum pasti.
6. **Bangun snapshot efektif dan potongan RAG baru.** Buat `data/curated/kuhp_snapshot.jsonl` dan `data/rag/active_chunks.jsonl` hanya dari unit yang teksnya terminal, mapping/versi jelas, hash/halaman/anchor valid, dan status hukum sesuai tanggal snapshot. Candidate/pilot lama jangan diperlakukan sebagai indeks aktif seluruh KUHP.
7. **Audit kualitas korpus dan retrieval sebelum rilis.** Rekonsiliasi jumlah/cakupan serta ID unik; pastikan parent dan rujukan valid, tak ada teks kosong/duplikat, unit di luar cakupan terfilter, semua sitasi punya halaman/hash, dan unit nonterminal tak dapat diambil. Buat set evaluasi pertanyaan berlabel sumber secara independen—pasal langsung, bahasa awam, fakta ambigu, rujukan silang, perubahan 2026, tanggal/status, dan di luar cakupan—lalu ukur recall retrieval dan false citation serta uji abstention. Tetapkan target metrik sebelum membuka hasil evaluasi.
8. **Perbarui artefak rilis.** Setelah gerbang lulus, perbarui README, DATASET_CARD, NEXT_TASKS, laporan QA, manifest snapshot, tanggal, keterbatasan, dan perintah reproduksi. Fine-tuning/Q&A bukan bagian tahap ini.

## Aturan aman untuk perubahan

- Jangan menimpa PDF sumber, scope manifest beku, ledger historis, batch terdaftar, gold, atau snapshot antrean lama.
- Simpan perubahan sebagai versi baru atau addendum append-only sesuai jenis artefak; catat hash dan alasan.
- Jangan mengubah status karena hasil “terlihat masuk akal”, kecocokan dua mesin tanpa gate, atau jawaban model.
- Bila tidak dapat membuktikan teks, identitas unit, batas, parent, atau versi dari bukti sumber, biarkan `needs_review`/hold dan catat sebabnya.
- Setelah setiap batch, validasi konsistensi dan laporkan jumlah baru dengan tanggal. Status konsistensi bukan penilaian hukum.
