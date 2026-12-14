# Diagnostik full-corpus v1

## Status

Run diagnostik selesai pada 14 Desember 2026. Cakupan target 1.758 unit pada 403 halaman PDF; OCR Tesseract bahasa Indonesia berjalan tanpa kegagalan halaman. Hasil dipakai untuk memetakan antrean verifikasi dan **tidak** mengubah status kurasi.

Validator ledger yang sudah ada juga menghasilkan `PASS: structural validation only; not active legal corpus`. Ini memastikan bentuk/relasi kurasi, bukan kebenaran teks per unit.

**Korpus belum siap dipakai sebagai sumber RAG aktif.** Gate penerimaan tetap `NOT_PASSED`: queue reduction hanya 0,86%, di bawah ambang 25% yang dipraregistrasikan. Kelas `machine_agreement` dalam artefak ini adalah hasil pembandingan diagnostik; bukan status verifikasi terminal.

## Identitas run dan sumber

- Run ID: `2026-12-14_full-corpus-diagnostic-v1`
- Commit saat preflight: `a5aeca2e5232f8724960880562369d09e0244366`
- Konfigurasi OCR: Tesseract `ind`, 200 dpi, OEM 1, PSM 6
- UU 1/2023 PDF SHA-256: `975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0`
- UU 1/2026 PDF SHA-256: `30093fb70627df6a22327bb58a959502634d4efc110cd931291dd135b6eef389`
- Durasi tercatat: 401,08 detik
- Baseline status kurasi sebelum run: 39 `verified_source`, 1.719 `needs_review`, 0 `machine_agreement`

## Hasil pembandingan

| Mode | Unit | `machine_agreement` | `ordinary_text` | `critical_text` | `missing_or_boundary` | Antrean review |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 1.758 | 831 | 393 | 418 | 116 | 927 |
| Candidate | 1.758 | 839 | 397 | 423 | 99 | 919 |

Perubahan antrean diagnostik adalah 8 unit, atau 0,86%. `machine_agreement` candidate terbagi 181 artikel, 9 butir perubahan, dan 649 penjelasan; 22 telah `verified_source` pada ledger awal. Snapshot awal memuat 1.719 unit needs-review: 817 agreement, 414 critical, 389 ordinary, 99 boundary. Diagnostik tidak mengubah ledger.

## Checkpoint kurasi terbaru — 14 Desember 2026

Checkpoint terbaru setelah batch pp.321–323: ledger mencatat 412 `verified_source`, 0 `machine_agreement`, dan 1.346 `needs_review` dari 1.758 target. Source-review records berjumlah 373 single-pass (30 pasal, 343 penjelasan); second reviewer belum dilakukan. Queue memuat 614 agreement candidate, 383 critical, 334 ordinary, dan 15 boundary. Ada 12 target hold dalam 10 isu locator/cakupan.

Sejak checkpoint p.344, tujuh batch menambah 84 unit visual pada p.263 (12), p.262 (11), pp.283–284 (12), pp.294–295 (12), pp.297–298 (12), pp.299–301 (12), dan pp.321–323 (13). Ditemukan salah baca OCR dan spillover batas; locator Pasal 221, 291, 318, Pasal 336 Huruf d, Pasal 342 Ayat (1), Pasal 466 Ayat (4), dan Pasal 473 Ayat (3) dipersempit setelah halaman tetangga dicek. Locator 13 unit pada batch pp.321–323 awalnya memakai urutan baris OCR; `source_review_locator_addenda.jsonl` merekam errata ke nomor baris PyMuPDF tanpa mengubah teks, status, batch, atau review sumber asli. Pasal 85 Ayat (6) p.261 tetap `needs_review` karena locator scope frozen menunjuk p.262; hold Pasal 474 Ayat (5) tetap menunggu recuration. Tujuh unit penjelasan yang sudah `verified_source` masih memiliki mapping normatif `needs_review`. Full-corpus validator lulus 93 pemeriksaan konsistensi, tetapi `rag_acceptance` tetap `NOT_PASSED`; curated validator menguji struktur/span saja.

## Triage antrean boundary

Ke-99 unit candidate `missing_or_boundary` dipecah menurut pesan kegagalan parser berikut:

| Penyebab | Unit | Penanganan yang disarankan |
| --- | ---: | --- |
| OCR tidak menemukan atau menemukan ambigu label leaf penjelasan | 55 | Cocokkan hierarchy heading dan halaman ke citra PDF; uji parser label tanpa mengubah teks bunyi.
| Penanda halaman cetak/batas badan tidak ditemukan | 40 | Periksa layout halaman; gunakan fallback hanya dengan bukti marker/header/footer yang eksplisit.
| Label leaf tidak tersedia dalam metadata | 2 | Lengkapi provenance hierarchy dari sumber atau lakukan verifikasi manual.
| Judul akar pasal OCR hilang/ambigu | 1 | Cocokkan awal unit dengan citra dan heading sekitar.
| Leaf parent berada di luar halaman pertama terpilih | 1 | Telusuri halaman parent sebelum menentukan batas unit.

Klasifikasi tersebut menjelaskan kegagalan locator, bukan bukti teks hukumnya salah. Rincian ID, halaman PDF, alasan, dan urutan tindakan per target tersedia di `review_queue.jsonl`.

## Artefak

- `run_manifest.json`: preflight, source hash, konfigurasi, commit, dan otorisasi diagnostik.
- `primary_pages.jsonl`: ekstraksi primer per halaman target.
- `ocr_pages.jsonl`: OCR per halaman dan status proses.
- `comparisons.jsonl`: dua baris per unit (baseline dan candidate), teks mentah/normalisasi, koordinat, bukti tata letak, dan kelas.
- `metrics.json`: rekap numerik.
- `validation.json`: hasil terbaru 93 pemeriksaan rekonsiliasi ledger, hash, cakupan, kelas, halaman OCR, antrean, review hold, pemulihan snapshot, audit visual, seluruh snapshot, errata locator, dan kesamaan verified_text dengan teks curated. Konsistensi lulus; gate penerimaan tetap gagal.
- `review_queue.jsonl` dan `review_queue_manifest.json`: seluruh 1.430 ID `needs_review` terkini. Snapshot terbaru `review_queue_after_agreement_p344_pasals612-621_v1.jsonl`; snapshot 1.605 unit dari batch sebelumnya tetap historis, dan riwayat 1.686 unit dipulihkan.
- `source_reviews.jsonl`: 289 review sumber langsung (30 pasal dan 259 penjelasan); memuat teks sebelum/sesudah, hash teks/PDF/gambar, locator awal/final, temuan, dan status single-pass.
- `source_review_method_addenda.jsonl`: satu append-only addendum mengoreksi keterangan metode default pada 44 review lama yang tidak memiliki bukti transkripsi blind; 21 metode batch-spesifik tidak disentuh. Tidak ada klaim second reviewer.
- `source_review_holds.jsonl`: 12 target hold dalam 10 isu locator/cakupan, termasuk Pasal 395 Ayat (5) p.308 dan Pasal 474 Ayat (5) p.323; seluruhnya tetap `needs_review`, dengan hash bukti citra utama/konteks.
- `SNAPSHOT_RECOVERY.md` dan `snapshot_recovery_log.json`: sebab, bukti hash, metode rekonstruksi checkpoint 1.686 unit, serta guard agar snapshot tidak dapat tertimpa.
- `source_review_batches/`: batch transkripsi sumber yang digunakan untuk perubahan kurasi; `README.md` menjelaskan format dan proses registrasi.
- `source_review_images/`: citra halaman sumber yang direferensikan oleh batch dan hold; termasuk p.38–47, p.56, p.58–63, p.65, p.68–71, p.76–78, p.124–125, p.135, p.240, p.245, p.254, p.256–257, p.260–263, p.266–267, p.270–281, p.289–313, p.317, p.319–325, dan p.332. Hash gambar direkonsiliasi dengan ledger, batch, dan hold.
- `scripts/register_source_review_batch.py`: pemeriksaan input batch, sumber, status awal, hash teks, halaman, gambar, dan penulisan ledger/antrean yang dapat diulang.
- `agreement_audit/`: sampel machine-agreement yang dibekukan sebelum visual review, transkripsi visual single-pass, pembandingan, hash, dan laporan.
- `../automation_v2/execution_state.json`: status gate dan jumlah status kurasi saat ini.

Cache gambar/model berada di `plan/` dan diabaikan Git; artefak audit permanen menyimpan locator, hash gambar, konfigurasi, dan hash PDF untuk penelusuran.

## Cara membaca hasil

`comparison_class` menunjukkan tindakan review, bukan status verifikasi. Pada checkpoint terbaru, validator rekonsiliasi mencatat 93/93 pemeriksaan lulus, termasuk hash batch/citra, sepuluh isu source-review hold, pemulihan queue snapshot, errata locator, dan seluruh manifest snapshot. Tiga ratus tujuh puluh tiga review sumber didukung rekaman visual single-pass tanpa second reviewer. Validator kurasi juga lulus struktur dan rekonsiliasi span mentah/review. Gate tidak lulus dan tidak ada indeks aktif atau snapshot hukum efektif.

## Reproduksi

Dari root repository, setelah lingkungan lokal dan cache OCR tersedia:

```powershell
py scripts/validate_full_corpus_audit.py --root .
```

Validator menghasilkan `audit/full_corpus_v1/validation.json`. Hasil `audit_consistency: PASS` hanya berarti artefak dan ledger saling cocok; `rag_acceptance` tetap `NOT_PASSED`. Untuk mereproduksi OCR dan pembandingan diagnostik dari awal, gunakan worktree baru dan prosedur run yang dibekukan; jangan menimpa artefak historis.

Untuk membuat antrean ulang dari artefak diagnostik yang sudah ada, jalankan `py scripts/build_full_corpus_review_queue.py --root .` lalu validator di atas. Untuk mengulang OCR/pembandingan, gunakan worktree baru dan direktori run baru. Gambar audit agreement disimpan lokal di `plan/corpus-run-cache/images/`; hash tersimpan pada selection dan visual-gold manifest.

## Pekerjaan tersisa

1. Analisis dan selesaikan konflik teks/batas dengan bukti PDF; jangan mengubah `needs_review` berdasarkan kelas mesin saja.
2. Perbaiki candidate pada data development. V4 dan full-corpus v1 yang telah dibuka hanya data diagnostik, bukan holdout penerimaan baru.
3. Pilih holdout baru, bekukan transkripsi sumber sebelum OCR, jalankan gate yang sudah dipraregistrasikan, dan catat semua kegagalan.
4. Audit ulang per unit dan rekonsiliasi status. Target rilis tetap 1.758 unit cakupan terminal (`machine_agreement` atau `verified_source`), tanpa konflik/karantina terbuka.
5. Setelah status teks lengkap, periksa keberlakuan versi hukum dan bangun snapshot/indeks aktif secara terpisah.

### Catatan locator terbuka

Halaman sumber p.267 menampilkan Pasal 110 Ayat (1), (2), dan (3). Parser menempatkan teks `Cukup jelas.` pada scope ID Ayat (5), yang tidak cocok dengan label sumber. Unit ini tidak ditandai terverifikasi; detail bukti dan rencana recuration ada di `source_review_holds.jsonl`.

Pada p.310–311, penjelasan Pasal 411 Ayat (3) dan Ayat (4) tercampur di satu target; target frozen Ayat (4) belum ada. Unit gabungan juga tetap `needs_review` sampai recuration menjaga cakupan satu-ke-satu.
