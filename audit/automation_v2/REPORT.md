# Eksekusi ekstraksi dan verifikasi - update 14 Desember 2026

Status: integrasi PyMuPDF/Tesseract, holdout diagnostik V3/V4, diagnostik full-corpus, dan review sumber berbasis citra telah dijalankan. Acceptance gate tetap belum lulus.

## Hasil aktual

- scope_manifest.json membekukan 1.758 target: 624 pasal, 55 butir, 1.079 penjelasan (935 konteks KUHP 2023, 142 konteks KUHP 2026, dua penjelasan umum). Ke-24 penjelasan other_provisions dikecualikan dengan alasan per unit; arsipnya dipertahankan. Ini inventaris, bukan bukti seluruh target sudah dibandingkan.
- Target mencatat ID, sumber, URL resmi sesuai manifest, SHA-256 PDF, halaman, rentang sumber/locator, parent/status kandidat dan relasi. Relasi ambigu tetap ada; inventaris tidak mengesahkan parent yang belum terbukti.
- baseline.json dan evaluation_protocol.json dibekukan sebelum tuning V2/holdout baru. Target pengurangan residual 25% adalah kriteria yang belum diukur, bukan hasil.
- conflict_diagnoses.jsonl memuat semua 40 konflik lama: empat penyebab batas dikonfirmasi visual, 36 konflik teks diberi kelompok kandidat dan status penyebab belum pasti. Belum ada pelimpahan otomatis seluruh konflik ke antrean manual.
- conflict_patterns.json mengelompokkan diff menurut pola berulang serta menghitung unit dan kejadian. Contoh angka/label seperti (l)/(1) tidak diterapkan sebagai substitusi otomatis. Frekuensi bukan bukti teks yang benar.
- Delapan gambar PDF (10-11, 22-23, 64-65, 75-76) telah dilihat. Pasal 20, 64, 201, 234 berakhir pada halaman pertama; halaman berikutnya mulai dengan pasal berikutnya. Rentang ekstra hanya mencakup header/nomor halaman/blank. Bukti gambar dan hash ada pada boundary_visual_reviews.jsonl.
- Aturan trailing_header_prefix_v1 memperbaiki empat rentang tersebut dalam artefak V2. Memerlukan nomor halaman cetak, judul pasal berikutnya yang berurutan, dan tidak ada teks lanjutan di antara keduanya. Tidak memakai daftar nomor pasal khusus; continuation nyata, judul tidak berurutan, atau marker hilang tetap dipertahankan. Before/after dan fragmen yang dikeluarkan ada pada boundary_repairs.jsonl.
- Adapter ekstraksi teks/kata/koordinat langsung PyMuPDF ditulis pada scripts/automation_v2.py. Entry point primary-development hanya menarget 73 halaman development yang sudah pernah dipakai pilot; tidak menyediakan entry point OCR seluruh korpus. Adapter belum berhasil dijalankan karena dependency tidak tersedia.

## Blocker yang benar-benar ditemukan

Python aktif: C:\Users\ardhi\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe. Import pymupdf gagal. Python bundled runtime yang diperiksa juga belum memilikinya.

Pemasangan dijalankan dari root KUHP_RAG_Dataset, termasuk perintah python -m pip yang diminta pengguna. uv gagal mengakses pypi.org karena DNS. pip mengembalikan No matching distribution found, termasuk dengan index PyPI eksplisit; pemeriksaan import tetap gagal. Ini tidak membuktikan PyMuPDF tidak mendukung perangkat pengguna; yang terbukti ialah dependensi belum berhasil tersedia pada runtime ini. installation_attempts.json dan dependency_preflight.json menyimpan rincian hasil.

Jalur primer tidak diganti dengan Poppler, pdfplumber, atau pembaca lain untuk menyebut eksperimen sebagai PyMuPDF versus Tesseract. Tidak ada angka agreement V2, CER/WER V2, atau kelulusan holdout yang diklaim.

## Verifikasi yang telah dijalankan

- 22/22 unit test lulus: 17 sebelumnya dan lima test V2, termasuk aturan header, blank setelah marker, continuation nyata tidak terhapus, judul/marker ambigu menahan perbaikan, pemisahan label struktural dari isi, serta cakupan inventaris/diagnosis.
- Validator persiapan V2 lulus untuk provenance, denominator, reproduksi empat perbaikan dan hash delapan gambar. Ini bukan kelulusan integrasi primer atau kualitas holdout.
- Validator pilot lama tetap lulus; data kurasi, PDF, ledger dan metrik pilot sebelumnya sesuai hash baseline.
- Enam artefak persiapan menghasilkan hash identik pada rerun prepare. Reproduksi pipeline penuh belum diuji.

## Melanjutkan setelah dependensi tersedia

Dari PowerShell perangkat pengguna yang dapat mengakses paket, pada folder repo:

```powershell
python -m pip install --target plan/tools/python pymupdf
python -c "import sys; sys.path.insert(0, 'plan/tools/python'); import pymupdf; print(pymupdf.__version__)"
```

Alternatif jika jaringan perangkat juga terbatas: sediakan wheel resmi yang cocok dengan interpreter/platform, atau path Python yang sudah memiliki PyMuPDF. Model ind dan Tesseract yang sebelumnya berfungsi tidak perlu dipasang ulang.

Sesudah import berhasil, checkpoint teknis berikut:

```powershell
python scripts/automation_v2.py primary-development
```

Perintah tersebut baru mengekstrak halaman development. Pekerjaan yang masih harus dilakukan: integrasi geometri dinamis dan coverage halaman penuh; pemeriksaan batas Tesseract yang terpisah; baseline V2 berpasangan; analisis/perbaikan konflik teks serta fallback yang dipilih tanpa kemiripan primer; pembekuan implementasi; pemilihan dan gold holdout baru sebelum membuka comparison; audit agreement baru; penilaian seluruh gate kualitas/efisiensi. Jangan mengartikan ekstraksi development berhasil sebagai pipeline telah lulus.

## Update V3 - 14 Desember 2026

- Dependency lokal PyMuPDF dan Tesseract `ind` tersedia. Primary extraction development berjalan pada 73 halaman. Fresh confirmation OCR selesai pada 30 halaman (24 unit, 0 kegagalan OCR).
- Fresh V3 diagnostic: baseline dan kandidat sama-sama 6 `machine_agreement`, 5 `ordinary_text`, 12 `critical_text`, dan 1 `missing_or_boundary`. Review queue keduanya 18/24; pengurangan 0%, tidak memenuhi ambang 25%. Satu penjelasan UU 1/2026 pada PDF p.59 tidak dapat dinilai karena boundary marker hilang. Untuk 23 unit terukur, hasil diagnostik tidak mencatat false agreements atau missed spans.
- **Kualifikasi penting:** gold set V3 menggunakan `candidate_text` dari ekstraksi PyMuPDF sebagai titik awal dan dikoreksi setelah halaman PDF dilihat. Gold bukan transkripsi independen karakter demi karakter dari gambar sumber, sehingga tidak membuktikan false-agreement rate dan tidak boleh dipakai untuk promosi `machine_agreement`. Rincian di `V3_FRESH_CONFIRMATION_AUDIT.md`.
- Kandidat V3 dan baseline menghasilkan kelas identik pada semua unit holdout; konfirmasi tidak menunjukkan manfaat terukur.
- Dua kegagalan preflight runner dan satu kegagalan render berhenti sebelum metrik. Checksum superseded diarsipkan; run terakhir berhasil setelah perbaikan plumbing. Candidate logic tidak diubah.
- Full-corpus OCR, promosi status kurasi, audit agreement independen 30 unit, dan pembuatan indeks aktif belum dilakukan. Gate tetap `NOT_PASSED`.
- Rekonsiliasi status per 14 Desember dari 1.758 target pada `scope_manifest.json` dan ledger saat ini: 39 `verified_source`, 0 `machine_agreement`, 1.719 `needs_review`. Rinciannya: 36/624 pasal, 0/55 butir perubahan, dan 3/1.079 penjelasan. Angka lama 40/1.718 menghitung satu butir perubahan dari subfield `text_2026_review_status=verified_source`, padahal `review_status` keseluruhan butir masih `needs_review`; angka lama dikoreksi di `execution_state.json`.

## Update V4 - persiapan konfirmasi independen

- Holdout baru telah dipilih page-disjoint dari paparan terdahulu: 24 unit, 31 halaman, enam artikel lintas halaman. Komposisi awal 12/6/6 tidak mungkin dipenuhi setelah seluruh halaman lama dikecualikan; hanya tiga item perubahan tersisa. Komposisi V4 dicatat sebagai 12 artikel, 3 item/segmen perubahan, dan 9 penjelasan. Satu item perubahan sangat panjang (item 55) hanya diwakili segmen halaman 39 pada evaluasi holdout; ini bukan verifikasi item penuh.
- Kriteria penerimaan tidak diubah: false agreement 0, critical miss 0, dan review-queue reduction minimal 25%. Deviasi komposisi membatasi generalisasi V4 khususnya untuk keseluruhan perubahan UU 1/2026.
- Kandidat dan konfigurasi 200 dpi/PSM 6 dibekukan sebelum gold dan OCR. Gambar 31 halaman sumber dirender dan hash-nya dicatat; gold independen belum lengkap. OCR V4, full-corpus processing, promosi status, dan indeks aktif belum dijalankan.

Checkpoint berikut: selesaikan transkripsi independen dari gambar sumber, bekukan gold, jalankan konfirmasi V4, lalu audit sampel agreement terpisah. Tidak ada status kurasi yang dinaikkan.


## Update V4 - hasil konfirmasi independen

- Gold visual independen untuk 24/24 unit selesai dan dibekukan sebelum OCR; hash ada pada holdout_v4_gold_freeze.json. OCR Tesseract bahasa Indonesia selesai pada 31/31 halaman tanpa kegagalan.
- V4 belum lolos: dari 24 unit, 9 machine_agreement, 5 ordinary_text, 9 critical_text, dan 1 missing_or_boundary. Sebanyak 23 unit dapat diukur terhadap gold. Baseline dan kandidat mendapat kelas serta metrik yang sama; antrean review 15/24 pada keduanya, sehingga pengurangannya 0% (ambang 25%). Tidak ada false agreement atau missed error span pada 23 unit terukur.
- Unit UU-1-2023:penjelasan:pasal-413 tak terukur karena pengenal batas halaman cetak tidak terdeteksi dan batas badan teks dinamis tak dapat ditetapkan. Ini kegagalan evaluasi batas, bukan kesimpulan bahwa teks hukumnya berbeda.
- Diagnostik yang terlihat: ekstraksi PyMuPDF pada Pasal 276 dan Penjelasan Pasal 611 mengambil judul bagian/pasal berikutnya; pada Pasal 425 ada label ayat yang terbaca salah serta judul bagian berikutnya. Ini perlu diperbaiki secara umum dan diuji ulang pada holdout baru; jangan mengubah gold agar menyesuaikan kandidat.
- Penjelasan sampel dibaca berdasarkan judul yang dipilih di gambar sumber: Pasal 110 Ayat (1) adalah “Rumah sakit jiwa ...”; Pasal 413 berisi kalimat tentang “keluarga batih”. Teks kohabitasi berada di Pasal 412 dan tidak menjadi teks gold Pasal 413.
- Butir 55 UU 1/2026 hanya diverifikasi untuk segmen yang tampak pada halaman PDF 39, bukan seluruh butir 12 halaman. Deviasi cakupan sudah dicatat di manifest pemilihan.
- Tidak ada status ledger yang dinaikkan. 1.758 target tetap: 39 verified_source, 0 machine_agreement, dan 1.719 needs_review. Full-corpus processing, audit agreement 30 unit, dan acceptance gate belum selesai.
- V4 adalah data diagnostik yang kini terekspos. Perbaikan kandidat berikutnya harus diuji pada development data dan holdout V5 baru yang dibekukan sebelum OCR; V4 tidak boleh dipakai kembali sebagai holdout penerimaan.


## Addendum 14 Desember 2026 — diagnostik full-corpus v1

Sesudah V4 gagal gate, pengguna mengotorisasi diagnostik penuh untuk menyiapkan bukti dan memetakan antrean. Seluruh 1.758 target pada 403 halaman dibandingkan dengan Tesseract `ind`; 0 halaman OCR gagal. Ini **diagnostik tanpa promosi status**, bukan acceptance pass.

Candidate menghasilkan 839 `machine_agreement`, 397 `ordinary_text`, 423 `critical_text`, dan 99 `missing_or_boundary`. Antrean turun 927 ke 919 (8 unit; 0,86%) dibanding baseline, tetap jauh di bawah gate 25%. Dari 1.758 status kurasi, tetap 39 `verified_source`, 0 `machine_agreement`, 1.719 `needs_review`.

Audit berstrata 30 kandidat agreement dibekukan sebelum transkripsi visual. Baseline dan candidate masing-masing mencocokkan kedua mesin ke seluruh 30 transkripsi visual; false agreement teramati 0. Gold adalah single-pass assistant reference, bukan adjudikasi hukum atau second reviewer. Temuan ini tidak mengubah syarat gate.

Laporan lengkap, hash, kode pembanding, dan keterbatasan: [diagnostik full-corpus](../full_corpus_v1/README.md) dan [agreement audit](../full_corpus_v1/agreement_audit/REPORT.md). Status `execution_state.json` diperbarui; langkah penerimaan berikutnya memerlukan perbaikan development dan holdout baru yang belum dilihat.


## Addendum 14 Desember 2026 — rekonsiliasi dan antrean awal (sebelum source review Pasal 100)

Pada snapshot sebelum review sumber Pasal 100, validator `scripts/validate_full_corpus_audit.py` lulus 36/36 pemeriksaan integritas lintas artefak. Validator kurasi `scripts/validate_curated.py` juga lulus, dengan cakupan struktural saja. Tidak satu pun hasil tersebut mengubah status teks atau menyatakan korpus aktif.

Antrean awal pada snapshot tersebut merekam 1.719 ID `needs_review`: 99 boundary, 414 critical difference, 389 ordinary difference, dan 817 kandidat kesepakatan dua mesin yang masih menunggu penerimaan. Setiap baris menyimpan locator halaman, hash sumber, kelas diagnostik, alasan jika ada, dan tindakan lanjutan. Gate RAG tetap `NOT_PASSED`; tidak ada status yang dipromosikan.


## Addendum 14 Desember 2026 — verifikasi sumber Pasal 100

Review langsung pada citra PDF UU 1/2023 p.38–39 memastikan teks penuh dan batas Pasal 100, 101, 103, dan 104. Teks curated diperbaiki dari kandidat PyMuPDF; `raw_text` dipertahankan. Rekaman before/after, hash PDF/gambar/teks, temuan pada kedua mesin, reviewer, dan batas single-review ada di `audit/full_corpus_v1/source_reviews.jsonl`; temuan artikel juga tercatat di `audit/visual_findings.jsonl`. Salinan citra sumber p.38–39 disertakan pada `audit/full_corpus_v1/source_review_images/`. Status unit berubah dari `needs_review` menjadi `verified_source`. Ledger kini 43 verified_source, 0 machine_agreement, 1.715 needs_review.

Antrean awal 1.719 unit disimpan sebagai `review_queue_pre_visual_adjudication_v1.jsonl`, dan snapshot pasca-Pasal 100 berisi 1.718 unit dipertahankan; snapshot pasca-Pasal 100/103/104 berisi 1.716 unit dipertahankan; antrean terkini berisi 1.715 unit. Validator integritas lulus 41/41 pemeriksaan dan validator kurasi lulus struktural. Pembaruan ini verifikasi sumber unit-per-unit, bukan kelulusan gate machine-agreement.


Pasal 101 juga telah direview dari PDF p.38. Teks benar menyebut “10 (sepuluh)” dan artikel berakhir di p.38; p.39 memuat Pasal 102, bukan kelanjutan Pasal 101. Locator curated dipersempit dari halaman [38,39] menjadi [38]; span hasil ekstraksi sebelumnya tetap pada `raw_source_spans`, sedangkan `source_spans` sekarang menunjuk baris 37–41 di p.38. Before/after dan alasan dicatat di `audit/corrections.jsonl` serta `audit/full_corpus_v1/source_reviews.jsonl`.


## Addendum 14 Desember 2026 — verifikasi sumber Pasal 105, 106, dan 110

Tiga pasal tambahan dicocokkan langsung terhadap citra PDF UU 1/2023: Pasal 105 pada p.39–40, Pasal 106 pada p.40, dan Pasal 110 pada p.40–41. Untuk Pasal 110, p.40 menampilkan ayat (1)–(2) serta penanda kelanjutan ayat (3); p.41 menyelesaikan ayat (3) sebelum Pasal 111. Koreksi mencakup label ayat, salah-baca huruf, spasi, tanda baca, serta ejaan yang dapat dipastikan dari gambar. `raw_text` dan `raw_source_spans` dipertahankan; teks curated dan `source_spans` mengacu ke bunyi yang terlihat.

Bukti disimpan pada `audit/full_corpus_v1/source_reviews.jsonl`, `audit/corrections.jsonl`, `audit/visual_findings.jsonl`, dan citra halaman p.38–41 di `audit/full_corpus_v1/source_review_images/`. Rekaman memuat hash PDF, gambar, teks sebelum/sesudah, halaman, alasan, dan status reviewer. Ketiga review ini single-pass assistant; second reviewer belum dilakukan. Snapshot antrean 1.714 sebelum batch serta 1.712 sesudah batch disimpan dengan manifest hash.

Status seluruh target kini 46 `verified_source`, 0 `machine_agreement`, dan 1.712 `needs_review`. Kelas antrean nonterminal: 99 boundary, 408 critical, 388 ordinary, dan 817 agreement yang masih menunggu gate. Validator integritas lulus 44/44; validator kurasi lulus secara struktural saja. Acceptance RAG tetap `NOT_PASSED`: gate queue reduction 25% tidak tercapai oleh run diagnostik. Tidak ada unit yang dinaikkan ke `machine_agreement` berdasarkan kesepakatan mesin.


## Addendum 14 Desember 2026 — verifikasi sumber Pasal 112 dan 113

Pada citra p.41, Pasal 112 mengonfirmasi “7 (tujuh)” dan berakhir setelah kalimat tentang diversi; heading “Paragraf 2 / Tindakan” bukan bagian teks pasal. Pasal 113 diverifikasi lintas halaman: p.41 memuat ayat (1)–(2), sedangkan p.42 memuat ayat (3). Heading “Paragraf 3 / Pidana” setelah ayat (3) dikeluarkan dari teks Pasal 113. `raw_text` dan `raw_source_spans` dipertahankan, sementara teks curated dan `source_spans` hanya menunjuk bunyi pasal.

Rekaman before/after, locator, hash teks/PDF/gambar, dan alasan tercatat di source-review, correction, dan visual-finding ledgers. Review single-pass ini belum memiliki second reviewer. Snapshot setelah batch memuat 1.710 unit; validator memeriksa teks review persis sama dengan teks curated serta integritas snapshot.

Status kini 48 `verified_source`, 0 `machine_agreement`, dan 1.710 `needs_review`: 99 boundary, 406 critical, 388 ordinary, dan 817 kandidat agreement. Konsistensi lulus 46/46 pemeriksaan, validator kurasi lulus struktural saja, dan gate RAG tetap `NOT_PASSED`.


## Addendum 14 Desember 2026 — verifikasi sumber Pasal 114–116

Pasal 114, 115, dan 116 dicocokkan ke citra p.42 yang sama. Review mengonfirmasi tanda baca daftar dan susunan subbutir pada Pasal 115; karakter pengganti dari OCR tidak masuk ke teks final. Locator dipersempit ke baris bunyi masing-masing pasal, dengan teks mentah tetap disimpan.

Teks sebelum/sesudah, alasan, halaman, hash PDF dan gambar tercatat pada tiga ledger audit. Ini review single-pass; second reviewer belum dilakukan. Antrean sebelum dan sesudah batch disimpan sebagai `review_queue_after_pasal112_113_v1.jsonl` (1.710 unit) dan `review_queue_after_pasal114_116_v1.jsonl` (1.707 unit).

Status seluruh target: 51 `verified_source`, 0 `machine_agreement`, 1.707 `needs_review`; kelas review 99 boundary, 406 critical, 385 ordinary, 817 agreement menunggu gate. Validator konsistensi terbaru lulus 47/47, validator kurasi lulus struktural saja, dan acceptance RAG tetap `NOT_PASSED`.


## Addendum 14 Desember 2026 — verifikasi sumber Pasal 118, 120, dan 121

Pasal 118 diverifikasi dari p.43. Pasal 120 diverifikasi lintas p.43–44; pemeriksaan mencakup daftar a–l, huruf l, tanda baca, `dan/atau`, batas 2 (dua) tahun, nomor ayat, serta lanjutan ayat (3). Pasal 121 diverifikasi dari p.44, termasuk angka 7, 15, dan 20 tahun serta kategori denda. Teks final dan `source_spans` hanya mencakup isi pasal; teks mentah sebelumnya dipertahankan.

Bukti visual p.43–44 tersimpan bersama hash, teks sebelum/sesudah, dan alasan pada ledger audit. Review single-pass; second reviewer belum dilakukan. Snapshot sebelum batch memuat 1.707 unit, sesudah batch 1.704.

Pada checkpoint tersebut status seluruh target adalah 54 `verified_source`, 0 `machine_agreement`, 1.704 `needs_review`: 99 boundary, 404 critical, 384 ordinary, dan 817 kandidat agreement. Konsistensi lulus 48/48 pemeriksaan; validator kurasi lulus struktural saja. Gate penerimaan RAG tetap `NOT_PASSED`.


## Checkpoint sebelumnya — verifikasi sumber Pasal 238–241

Citra sumber UU 1/2023 pp.76–78 ditinjau untuk menyelesaikan empat antrean `missing_or_boundary`. Pasal 238 dipastikan selesai pada p.76; penanda ‘Pasal 239 ...’ di bagian bawah hanya petunjuk sambungan. Pasal 239 dan 240 lengkap pada p.77. Pasal 241 berlanjut dari p.77 ke p.78; teks p.78 dimulai pada ayat (2) dan berakhir sebelum Paragraf 3/Pasal 242. Teks curated, locator aktual, hash gambar/PDF, teks sebelum/sesudah, dan temuan direkam; teks mentah dipertahankan.

Batch `pasals_238_241_v1.json` disimpan di `audit/full_corpus_v1/source_review_batches/` dan diproses dengan `scripts/register_source_review_batch.py`. Empat perubahan berstatus `verified_source`, single-pass; second reviewer belum dilakukan. Antrean turun dari 1.698 menjadi 1.694. Status seluruh target kini 64 `verified_source`, 0 `machine_agreement`, dan 1.694 `needs_review`: 95 boundary, 398 critical, 384 ordinary, serta 817 kandidat agreement. Validator rekonsiliasi lulus 51/51 dan validator kurasi lulus struktural saja. Gate machine-agreement tetap `NOT_PASSED`; tidak ada promosi otomatis.


## Addendum 14 Desember 2026 — verifikasi sumber Pasal 369–372

Empat antrean `missing_or_boundary` dicocokkan dengan citra PDF UU 1/2023 pp.124–125. Pasal 369 lengkap pada p.124; ‘Pasal 21 ayat (1)’ dipastikan, sementara ‘Bagian Ketiga ...’ adalah penanda sambungan. Pasal 370 dan 371 lengkap pada p.125 dan heading Bagian sesudahnya dikeluarkan. Pasal 372 lengkap pada p.125; pemeriksaan zoom mengonfirmasi kata ‘mengumumkan’ pada huruf b yang hilang di text layer. Pasal 372 berakhir sebelum penanda BAB X, sehingga halaman aktual dipersempit dari [125,126] menjadi [125]. Teks mentah dipertahankan.

Batch `pasals_369_370_371_372_v1.json`, citra sumber, koreksi, locator, dan hash tersimpan di audit. Keempat perubahan berstatus `verified_source`, single-pass; second reviewer belum dilakukan. Antrean turun dari 1.694 menjadi 1.690. Status seluruh target kini 68 `verified_source`, 0 `machine_agreement`, dan 1.690 `needs_review`: 91 boundary, 398 critical, 384 ordinary, dan 817 kandidat agreement. Validator rekonsiliasi lulus 52/52; validator kurasi lulus struktural saja. Gate machine-agreement tetap `NOT_PASSED`.


## Checkpoint lanjutan — review sumber p.135, p.266, dan p.267

Batch sumber berikutnya memverifikasi Pasal 394 serta tiga penjelasan Pasal 103 pada p.266, lalu 11 unit penjelasan pada p.267. Source-review ledger kini berisi 44 rekaman single-pass (30 pasal dan 14 penjelasan). Status seluruh scope: 83 `verified_source`, 0 `machine_agreement`, dan 1.675 `needs_review`; antrean berisi 87 boundary, 398 critical, 382 ordinary, dan 808 kandidat agreement.

Pasal 110 Ayat (5) tidak dinaikkan statusnya karena PDF p.267 menampilkan Ayat (3). Konflik ID/locator dicatat dengan hash citra dan tetap berada di antrean. Validator full-corpus lulus 57/57 pemeriksaan; validator kurasi lulus struktur serta rekonsiliasi span/teks sumber. Gate tetap `NOT_PASSED`, jadi kandidat agreement belum dipromosikan.

Saat registrasi batch p.267, nama snapshot lama untuk antrean 1.686 unit terpakai ulang. Isinya direkonstruksi dari scope dan comparison beku; SHA-256 hasilnya cocok dengan nilai validasi pra-insiden. Snapshot baru 1.675 unit kini memakai nama unik, dan registrar menolak collision sebelum mutasi ledger. Rincian ada di `audit/full_corpus_v1/SNAPSHOT_RECOVERY.md`.

## Checkpoint historis — review sumber pp.310–312

Satu batch berisi 10 unit penjelasan Pasal 412–417 ditinjau dari tiga citra sumber pp.310–312. Review memastikan teks Pasal 412 Ayat (2) merujuk “Pasal 411 ayat (2)”, memperbaiki OCR pada definisi Pasal 415, dan menyatukan kelanjutan Pasal 417 lintas halaman dengan batas yang tepat. Target Pasal 411 Ayat (3) tidak diregistrasikan karena citra menunjukkan Ayat (3) dan Ayat (4) sebagai dua unit terpisah, tetapi scope hanya menyediakan satu unit gabungan; konflik masuk hold ledger.

Pada checkpoint pp.310–312, source-review ledger berisi 54 rekaman single-pass: 30 pasal dan 24 penjelasan. Status saat itu 93 `verified_source`, 0 `machine_agreement`, dan 1.665 `needs_review`; queue classes 77 boundary, 398 critical, 382 ordinary, dan 808 kandidat agreement. Dua hold struktur/locator tetap `needs_review`. Validator full-corpus saat itu lulus 58/58, validator kurasi lulus struktur/span, tetapi acceptance tetap `NOT_PASSED` dan second reviewer belum dilakukan.


## Checkpoint historis — review sumber pp.69–71 (14 Desember 2026)

Batch baru memeriksa 7 unit UU 1/2026 pada pp.69–71 dan meregistrasikannya sebagai `verified_source`: Pasal 466 Ayat (4), Ayat (5) fragment-2, Pasal 473 Ayat (4)–(5), Pasal 599A, Angka 53, dan Angka 54. Label sumber Angka 47 di Pasal 599A cocok secara visual; string OCR `Angka4T` tetap dipertahankan sebagai data asal. Pasal 466 Ayat (5) pada p.68 ditahan karena teks `Cukup jelas.` berada di bawah Ayat (3), kemudian ada cue Ayat (4).

Status 1.758 target: 126 `verified_source`, 0 `machine_agreement`, 1.632 `needs_review`. Queue: 806 kandidat agreement, 398 critical, 382 ordinary, 46 boundary. Source-review ledger memuat 87 record single-pass (30 pasal, 57 penjelasan). Lima target hold dalam empat isu locator/cakupan tetap `needs_review`. Full-corpus validator lulus 65/65 dan curated validator lulus struktur/span; gate acceptance tetap `NOT_PASSED` dan tidak ada second reviewer. Snapshot terbaru dan hashes terdaftar pada `audit/full_corpus_v1/README.md`.


## Checkpoint historis — review sumber pp.256–263 (14 Desember 2026)

Batch tujuh unit diverifikasi melalui citra UU 1/2023 pp.256–257, 260, dan 261. Teks Pasal 72 Ayat (2)–(4), Pasal 73 Ayat (5) fragment-2, Pasal 82 Ayat (2)–(3), dan Pasal 85 Ayat (5) fragment-2 cocok setelah koreksi OCR yang tercatat di batch. Empat frozen target lain (Pasal 73 Ayat (5), Pasal 85 Ayat (5), Pasal 85 Ayat (6), dan Pasal 92 Ayat (5)) tetap `needs_review` karena peta ayat/span salah; buktinya ada di source-review hold ledger.

Status saat ini 133 `verified_source`, 0 `machine_agreement`, 1.625 `needs_review`; queue 806 agreement, 398 critical, 382 ordinary, dan 39 boundary. Source-review ledger memuat 94 single-pass record. Sembilan target hold dalam tujuh isu locator/cakupan masih terbuka. Validator full-corpus 65/65 dan curated structural/span lulus; acceptance tetap `NOT_PASSED`. Addendum metode membetulkan 44 default review yang tidak terbukti blind; 21 keterangan khusus batch tetap.


## Checkpoint terbaru — review sumber pp.289–292 (14 Desember 2026)

Empat unit UU 1/2023—Pasal 258 Ayat (2)–(3), Pasal 261 Ayat (2), dan Pasal 278 Ayat (3)—diverifikasi ke tiga citra sumber dan diregistrasikan. Pasal 257 Ayat (5) p.289 ditahan karena garis sumber yang ditunjuk berlabel Ayat (2); tidak dilakukan relabel diam-diam.

Ledger kini memuat 137 `verified_source`, 0 `machine_agreement`, 1.621 `needs_review`; queue berisi 806 agreement, 398 critical, 382 ordinary, dan 35 boundary. Source-review ledger memuat 98 single-pass record. Sepuluh target hold dalam delapan isu tetap terbuka. Validator full-corpus 65/65 dan curated structural/span lulus, sementara acceptance tetap `NOT_PASSED`.

## Checkpoint terbaru — review sumber pp.313 dan 317 (14 Desember 2026)

Batch `penjelasan_uu2023_p313-317_pasals426-428-449_v1.json` memverifikasi tiga unit melalui citra sumber p.313 dan p.317: Pasal 426 Ayat (2), Pasal 428 Ayat (2), dan Pasal 449 Ayat (2). Batch mencatat hash PDF/citra/teks, span, temuan per unit, dan snapshot antrean. Proses ini single-pass; tidak ada second reviewer.

P.313 secara visual menunjukkan Pasal 426 Ayat (2) diikuti “Cukup jelas.” Teks penjelasan kini `verified_source`, tetapi unit normatif `UU-1-2023:pasal-426:ayat-2` tidak ada di `normative_units.jsonl`; pemetaan tetap `needs_review`. Ini adalah blocker RAG tersendiri dan tidak disamarkan sebagai hasil verifikasi teks.

Status scope kini 140 `verified_source`, 0 `machine_agreement`, dan 1.618 `needs_review`. Source-review ledger berisi 101 record single-pass (30 pasal, 71 penjelasan). Queue: 32 boundary, 398 critical, 382 ordinary, dan 806 kandidat agreement. Sepuluh target hold pada delapan isu tetap terbuka. Validator full-corpus lulus 65/65 rekonsiliasi; curated validator lulus struktur/span. Gate RAG tetap `NOT_PASSED`.


## Addendum 14 Desember 2026 — verifikasi p.245, p.254, pp.319-320, p.325, dan hold p.323

Batch `penjelasan_uu2023_p245-p254-p319-p325_v1.json` menambahkan empat source review dari citra PDF dan meregistrasikan hash, teks sebelum/sesudah, span, temuan, serta snapshot antrean. Pasal 21 Ayat (1) Huruf b dikoreksi terhadap teks visual; Pasal 66 Ayat (2), Pasal 458 Ayat (3), dan Pasal 479 Ayat (2) cocok dengan sumber. Target Pasal 66 Ayat (2) tetap memiliki gap mapping normatif. Pada Pasal 458 Ayat (3), span teks dipersempit ke p.319 dan p.320 menjadi bukti batas.

Pemeriksaan p.322-323 menahan `UU-1-2023:penjelasan:pasal-474:ayat-5`: source p.323 menunjukkan target locator di bawah Pasal 474 Ayat (3), bukan Ayat (5). Status tidak berubah; hold menyimpan hash gambar utama dan gambar konteks, yang kini diperiksa oleh validator full-corpus.

Checkpoint: 157 `verified_source`, 0 `machine_agreement`, 1.601 `needs_review`; 118 source-review record single-pass (30 pasal, 88 penjelasan). Antrean 15 boundary, 398 critical, 382 ordinary, 806 agreement candidate. Ada 12 target hold dalam 10 isu. Full-corpus validator lulus 65 pemeriksaan konsistensi; curated validator lulus struktur/span; `rag_acceptance` tetap `NOT_PASSED`. Tujuh penjelasan yang teksnya telah source-verified masih memiliki `mapping_status=needs_review`. Tidak ada promosi machine-agreement.


## Addendum terbaru — review sumber klaster pp.322–323 (14 Desember 2026)

Dua batch baru memeriksa enam unit penjelasan UU 1/2023 pada citra pp.322–323: Pasal 473 Ayat (5)–(8), Ayat (11), dan Pasal 474 Ayat (2). Pasal 473 Ayat (6) dikoreksi dari tanda kutip lurus ke tanda kutip keriting yang terlihat pada sumber. Batch menyimpan before/after, span, hash PDF/citra/teks, dan snapshot antrean; seluruh review single-pass.

Status scope: 163 `verified_source`, 0 `machine_agreement`, 1.595 `needs_review`; source-review ledger 124 unit (30 pasal, 94 penjelasan). Queue: 15 boundary, 398 critical, 381 ordinary, 801 kandidat agreement. Hold Pasal 474 Ayat (5) tetap needs_review karena label locator tidak cocok dengan sumber dan memerlukan recuration versioned. Validator full-corpus lulus 75 pemeriksaan konsistensi; validator curated lulus struktural/span; `rag_acceptance` tetap `NOT_PASSED`.

Artefak baru: audit/full_corpus_v1/source_review_batches/boundary_p323_pasal474_ayat2_v1.json, audit/full_corpus_v1/source_review_batches/boundary_p323_pasal473_ayats5-8_11_v1.json, dan snapshot aktif audit/full_corpus_v1/review_queue_after_boundary_p323_pasal473_ayats5-8_11_v1.jsonl.


## Checkpoint lanjutan — verifikasi visual p.308 dan pp.274–276 (14 Desember 2026)

Tiga batch berbasis pemeriksaan citra sumber menambahkan 38 review UU 1/2023: 10 unit penjelasan Pasal 392–400 pada p.308, 14 unit Pasal 148–161 pada p.274, dan 14 unit Pasal 162–175 pada p.275. Semua unit yang didaftarkan dicocokkan pada teks lengkap, label, tanda baca, dan batas terhadap judul berikutnya. Review single-pass; tidak ada second reviewer.

Pemeriksaan p.275–276 menemukan kasus yang membuktikan bahwa agreement dua ekstraksi saja tidak cukup: teks Pasal 175 di ledger tercampur header/nomor halaman p.276, meskipun candidate diagnostik tergolong agreement. PDF menunjukkan Pasal 175 hanya “Cukup jelas.” pada p.275 dan p.276 dimulai Pasal 176. Teks Pasal 175 dikoreksi dan locator dipersempit ke p.275; spillover tidak dipertahankan sebagai isi hukum.

Status scope terbaru: 201 `verified_source`, 0 `machine_agreement`, dan 1.557 `needs_review`. Source-review ledger memuat 162 record (30 pasal, 132 penjelasan). Queue: 15 boundary, 396 critical, 381 ordinary, dan 765 kandidat agreement. Dua belas target hold dalam 10 isu tetap terbuka. Validator full-corpus lulus 75 pemeriksaan konsistensi dan melaporkan `rag_acceptance: NOT_PASSED`; validator curated lulus struktur/span saja. Tidak ada promosi machine-agreement. Snapshot antrean terbaru: `audit/full_corpus_v1/review_queue_after_agreement_p275_pasals162-175_v1.jsonl`.


## Checkpoint terbaru — pemeriksaan klaster pp.268–344 (14 Desember 2026)

Tujuh batch lanjutan setelah checkpoint p.275 menambahkan 127 verifikasi visual: Pasal 176–186 p.276 (11), Pasal 112–116 p.268 (13), Pasal 138–147 p.273 (13), Pasal 502–518 pp.330–331 (22), Pasal 559–579 pp.338–340 (23), Pasal 580–611 pp.341–343 (35), dan Pasal 612–621 p.344 (10). Bersama 38 unit sejak checkpoint pp.322–323, jumlah tambahan setelah checkpoint itu 165.

Review menemukan beberapa teks yang tetap salah walau hasil dua ekstraksi masuk kelas agreement: “Cukup je1as.” pada Pasal 180, salah baca kata pada Pasal 508, 567, dan 590, serta header/nomor halaman yang tercampur ke Pasal 508, 567, dan Pasal 579 Ayat (2). Cue Pasal 612 yang mengikuti Pasal 611 juga dikeluarkan dari teks unit. Locator dipersempit hanya setelah halaman tetangga diperiksa. P.345 tidak menyisakan unit antrean; Pasal 622–624 telah memiliki visual findings terdahulu.

Status scope: 328 `verified_source`, 0 `machine_agreement`, 1.430 `needs_review` dari 1.758. Source-review ledger berisi 289 single-pass records (30 pasal, 259 penjelasan). Queue: 15 boundary, 386 critical, 356 ordinary, dan 673 kandidat agreement. Dua belas target hold dalam 10 isu masih terbuka. Validator full-corpus lulus 75 pemeriksaan konsistensi; `rag_acceptance` tetap `NOT_PASSED`. Curated validator lulus pemeriksaan struktural/span saja. Tidak ada status `machine_agreement` yang dipromosikan. Snapshot aktif: `audit/full_corpus_v1/review_queue_after_agreement_p344_pasals612-621_v1.jsonl`.


## Checkpoint akhir iterasi: verifikasi sumber p.262-323 (14 Desember 2026)

Tujuh batch pemeriksaan visual menambahkan 84 unit penjelasan dari UU 1/2023: p.263 (12), p.262 (11), pp.283-284 (12), pp.294-295 (12), pp.297-298 (12), pp.299-301 (12), dan pp.321-323 (13). Pemeriksaan citra menemukan salah baca OCR dan spillover judul/header/marker; koreksi teks dan penyempitan span disimpan melalui batch terpisah. Satu target, Pasal 85 Ayat (6), tetap `needs_review` karena lokator scope beku menunjuk p.262 sementara bunyi terlihat di p.261.

Pada batch terakhir, validasi menemukan 13 span baris memakai urutan OCR alih-alih nomor baris PyMuPDF. Batch dan ledger sumber tidak diedit; 13 koreksi locator dicatat secara append-only di `audit/full_corpus_v1/source_review_addenda/locator_lines_321-322_erratum_v1.json` dan `source_review_locator_addenda.jsonl`. Validator curated kembali lulus pemeriksaan struktur/span setelah menerapkan addenda.

Checkpoint scope: 412 `verified_source`, 0 `machine_agreement`, dan 1.346 `needs_review` dari 1.758 unit. Ledger memuat 373 review single-pass (30 pasal, 343 penjelasan), belum ada second reviewer. Queue terbuka: 15 boundary, 383 critical, 334 ordinary, 614 kandidat agreement. Terdapat 12 target hold pada 10 isu. Validator full-corpus lulus 93 pemeriksaan konsistensi; `rag_acceptance` tetap `NOT_PASSED`, sebab pengurangan antrean diagnostik 0,86% masih di bawah gate 25%. Tidak ada promosi `machine_agreement`; dataset belum siap menjadi snapshot RAG aktif.
