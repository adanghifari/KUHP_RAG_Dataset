# Dataset RAG KUHP Indonesia

Ekstraksi lokal dari [UU No. 1 Tahun 2023 tentang KUHP](https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023) dan [UU No. 1 Tahun 2026 tentang Penyesuaian Pidana](https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026). Repositori ini terpisah dari aplikasi LLM dan belum berisi data fine-tuning.

Panduan navigasi file, status audit, dan tahapan kesiapan RAG: [PROJECT_GUIDE.md](PROJECT_GUIDE.md).

## Status

**Dataset belum siap untuk menjadi korpus RAG aktif.** Ekstraksi halaman dan inventaris struktur lengkap, tetapi verifikasi bunyi seluruh target dan status keberlakuan hukumnya belum selesai.

Checkpoint terbaru 14 Desember 2026:

- Diagnostik full-corpus membandingkan 1.758 unit pada 403 halaman; OCR Tesseract `ind` selesai tanpa kegagalan halaman. Run bersifat diagnostik dan tidak mengubah status kurasi.
- Gate penerimaan `machine_agreement` tetap `NOT_PASSED`: antrean diagnostik turun hanya 0,86% (927 menjadi 919), di bawah ambang 25% yang dipraregistrasikan. Tidak ada kandidat `machine_agreement` yang dipromosikan.
- Status scope: 412 `verified_source`, 0 `machine_agreement`, dan 1.346 `needs_review` dari 1.758 unit. Verified mencakup 66 pasal dan 346 penjelasan. Source-review ledger berisi 373 review single-pass (30 pasal, 343 penjelasan); belum ada second reviewer.
- Antrean terbuka: 614 kandidat kesepakatan mesin, 383 selisih kritis, 334 selisih biasa, dan 15 boundary.
- Ada 12 target hold dalam 10 isu locator/cakupan. Hold terbaru: Pasal 474 Ayat (5) menunjuk teks yang tercetak di bawah Pasal 474 Ayat (3) pada p.323; status tetap `needs_review` sampai recuration versioned.
- Sejak checkpoint p.344, 84 unit tambahan diperiksa visual dalam tujuh batch (p.263: 12; p.262: 11; pp.283–284: 12; pp.294–295: 12; pp.297–298: 12; pp.299–301: 12; pp.321–323: 13). Ditemukan salah baca OCR dan locator yang membawa header/label tetangga. Tiga belas locator pada batch terakhir diperbaiki melalui errata append-only; batch dan review asli tetap dipertahankan.
- `validate_full_corpus_audit.py`: 93 pemeriksaan konsistensi lulus; `rag_acceptance` tetap `NOT_PASSED`. `validate_curated.py` lulus pemeriksaan struktur/span saja. Kedua hasil ini tidak menyatakan teks seluruh korpus atau status hukum telah terverifikasi.

Dataset belum siap menjadi korpus RAG aktif. Sisa bunyi hukum, batas unit, pemetaan penjelasan, rekonsiliasi perubahan 2026, audit independen, dan pemeriksaan keberlakuan hukum masih harus diselesaikan. Rencana berurutan ada di `NEXT_TASKS.md`.

Riwayat antrean 1.686 unit yang sempat tertimpa nama snapshot-nya telah direkonstruksi deterministik dan hash isinya cocok dengan hasil validasi sebelumnya. Snapshot pasca-insiden 1.675 unit dipertahankan dengan nama unik; snapshot aktif terbaru berisi 1.346 unit. Snapshot aktif: `audit/full_corpus_v1/review_queue_after_agreement_uu2023_p321-323_pasals466-473_v1.jsonl`. Insiden dan perbaikannya dicatat di `audit/full_corpus_v1/SNAPSHOT_RECOVERY.md`.

Rincian, antrean per-unit, artefak, hash, dan batasan ada pada [indeks audit](audit/INDEX.md) dan [review queue](audit/full_corpus_v1/review_queue_manifest.json), [laporan full-corpus](audit/full_corpus_v1/README.md), dan [laporan audit agreement](audit/full_corpus_v1/agreement_audit/REPORT.md). Perbandingan diagnostik tidak meluluskan promosi otomatis.

## Struktur

```text
README.md, DATASET_CARD.md, NEXT_TASKS.md, EXTRACTION_VERIFICATION.md   status, cakupan, dan alur kerja
source_manifest.json                                                   identitas/hash sumber
sources/                                                                dua PDF sumber

data/pages/                                                            arsip teks mentah per halaman
data/candidates/                                                       kandidat ekstraksi
data/curated/                                                          unit, status review, dan pemetaan
data/rag/                                                              kandidat chunk dan pilot terbatas
data/reference/                                                        referensi pilot

audit/full_corpus_v1/                                                  antrean dan ledger aktif
audit/full_corpus_v1/source_review_batches/                            bukti review visual append-only
audit/full_corpus_v1/csv_comparison_diagnostic_v1/                     diagnostik CSV, bukan status terminal
audit/automation_v2/, audit/tesseract_ind_pilot/                       riwayat diagnostik/pilot yang dipertahankan
audit/INDEX.md, audit/QA_REPORT.md                                     indeks dan ringkasan audit

archive/experiments/extraction_v2/                                     eksperimen segmentasi yang diarsipkan
scripts/                                                                ekstraksi, validasi, dan registrasi review
tests/                                                                  pengujian kode
requirements.txt                                                       dependensi
```

Folder dalam `archive/` adalah bahan eksperimen dan bukan sumber status kurasi aktif.

## Bangun ulang

Gunakan Python 3.12 dan `pip install -r requirements.txt`. Kedua PDF sumber sudah tersedia dalam `sources/`. Program menolak berkas bila SHA-256 atau jumlah halaman tidak sesuai dengan manifest. Jika mengganti PDF dengan salinan dari tautan resmi, periksa hash dan versi dokumennya sebelum membangun ulang dataset.

```powershell
python scripts/build_full_rag_dataset.py --manifest source_manifest.json --source-root sources --output . --pilot data/reference/pilot_articles.jsonl
```

Program memakai lapisan teks PDF PyMuPDF dan pengurutan posisi. Ia **tidak** menulis ulang teks hukum dengan LLM. `raw_text` tersimpan per halaman dan per pasal, sehingga kesalahan dapat dilacak ke PDF. Judul pasal yang salah baca OCR dinormalisasi hanya untuk menemukan batas unit; teks normatifnya tetap belum dikoreksi otomatis.

## Cara menggunakan

Untuk aplikasi hukum saat ini, muat hanya `verified_pilot_chunks.jsonl` dan tampilkan tautan serta halaman sumber. Jika memakai `candidate_chunks.jsonl` untuk eksperimen pencarian, tampilkan status `needs_review` dan jangan menyajikan isi tersebut sebagai kutipan hukum yang telah diverifikasi. UU 1/2026 juga mengatur hal di luar KUHP, sehingga arsip lengkapnya tidak otomatis menjadi korpus KUHP aktif.

Langkah berikutnya adalah memeriksa OCR, menyambungkan penjelasan ke pasal, memetakan setiap operasi perubahan 2026 ke pasal 2023, dan mengecek status resmi terkait sebelum membuat snapshot KUHP aktif yang lebih luas. Urutan kerja dan kriteria selesainya ada di [NEXT_TASKS.md](NEXT_TASKS.md); temuan awal ada di [laporan audit](audit/QA_REPORT.md).



## Kurasi Task 1–2 (13 Desember 2026)

| Keluaran | Jumlah/status |
| --- | --- |
| Pasal 2023 dengan catatan review | 624 (36 verified_source, 588 needs_review) |
| Anchor normatif turunan | 597 ayat, 690 huruf; kandidat, bukan chunk aktif |
| Judul diabaikan | 72/72 diperiksa visual: 69 batas pasal dipindahkan, 3 rujukan |
| Selisih pilot | 487, 494, 495 selesai dicocokkan dengan PDF |
| OCR independen | 407 halaman: 365 halaman audit sebelumnya dan 42 halaman perubahan Pasal VII UU 2026 |
| Penjelasan 2023 | 936 unit (898 parent kandidat, 37 belum terpetakan tepat, 1 umum) |
| Penjelasan 2026 | 167 unit (142 konteks butir Pasal VII, 24 di luar KUHP, 1 umum) |
| Verifikasi teks penjelasan | 3 verified_source, 1.100 needs_review |
| Karantina | 494 pasal 2023 dengan perbedaan OCR belum diputuskan, 54 item 2026 dengan teks lengkap belum diverifikasi, 37 pemetaan penjelasan ambigu |
| Koreksi | 91 catatan 2023 dan 1 catatan teks perubahan 2026, semuanya dengan teks sebelum/sesudah |
| Teks butir normatif UU 2026 | 1/51 terverifikasi visual; 50/51 menunggu audit kata demi kata |

**data/curated/normative_units.jsonl** dan **data/curated/explanations.jsonl** bukan indeks aktif. verified_source hanya berarti teks telah dicocokkan dengan PDF versi sumber, bukan status hukum efektif. Anchor ayat/huruf masih kandidat dan menggunakan rentang sumber pasal induk. candidate_mapped berarti ID parent ada, tetapi hubungan belum disahkan secara visual. amendment_context_only berarti parent adalah butir perubahan 2026; target pasal/ayat yang tercetak belum dikonsolidasikan. Karena OCR pembanding berbahasa Inggris (en-US), kesamaan dan selisih bersifat diagnostik; tidak membuktikan kebenaran salah satu OCR.

### Berkas tambahan

| File | Fungsi |
| --- | --- |
| audit/visual_findings.jsonl | Keputusan visual yang menjadi input reproduktif |
| audit/reviews.jsonl | Status setiap pasal, 72 judul, pilot dan halaman/relasi penjelasan |
| audit/corrections.jsonl | Sebelum/sesudah, halaman, alasan, hash, pemeriksa, tanggal |
| audit/quarantine.jsonl | Item berisiko yang ditahan sampai adjudikasi |
| audit/secondary_ocr_pages.jsonl | OCR independen dari citra PDF; termasuk koordinat kata |
| audit/ocr_crosscheck.jsonl | Selisih OCR per pasal dan per halaman penjelasan |
| audit/secondary_ocr_amendment_pages_2026.jsonl | OCR independen 42 halaman Pasal VII UU 2026 |
| audit/amendment_ocr_crosscheck_2026.jsonl | Selisih OCR per halaman dan risiko per butir perubahan |
| audit/amendment_text_visual_findings_2026.jsonl | Bunyi butir 2026 yang dicocokkan visual |
| audit/amendment_text_corrections_2026.jsonl | Teks kandidat dan teks terverifikasi sebelum/sesudah koreksi |
| audit/curation_validation.json | Ringkasan statistik dan hasil validator |

### Bangun ulang kurasi

Dari root repository, dengan arsip halaman dan audit/secondary_ocr_pages.jsonl yang tersedia:

    python scripts/audit_ocr.py
    python scripts/build_explanations.py
    python scripts/crosscheck_ocr.py
    python scripts/build_amendments_2026.py
    python scripts/crosscheck_amendment_ocr.py
    python scripts/validate_curated.py
    python -m unittest discover -s tests -v

Script kurasi hanya menggunakan pustaka standar Python dan tidak mengubah PDF, ekstraksi awal, kandidat RAG, maupun pilot. Untuk membuat ulang OCR independen pada Windows dengan Windows OCR en-US dan Poppler tersedia:

    New-Item -ItemType Directory -Force plan/rendered | Out-Null
    pdftoppm -f 1 -l 345 -r 120 -png "sources/UU Nomor 1 Tahun 2023.pdf" "plan/rendered/all2023"
    pdftoppm -f 52 -l 71 -r 120 -png "sources/UU Nomor 1 Tahun 2026.pdf" "plan/rendered/all2026"
    powershell.exe -NoProfile -File scripts/secondary_ocr.ps1

Untuk membangun ulang OCR pembanding 42 halaman Pasal VII UU 2026, gunakan direktori render terpisah agar tidak mencampur halaman dengan keluaran sebelumnya:

    New-Item -ItemType Directory -Force plan/rendered-amendments | Out-Null
    pdftoppm -f 9 -l 50 -r 120 -png "sources/UU Nomor 1 Tahun 2026.pdf" "plan/rendered-amendments/all2026"
    powershell.exe -NoProfile -File scripts/secondary_ocr.ps1 -InputDir plan/rendered-amendments -Output audit/secondary_ocr_amendment_pages_2026.jsonl
    python scripts/crosscheck_amendment_ocr.py

Gambar hasil render disimpan lokal. OCR sekunder dipakai untuk menentukan prioritas review; tidak diterapkan sebagai koreksi otomatis. Lanjutkan review visual dengan menambah bukti ke audit/visual_findings.jsonl atau audit/amendment_text_visual_findings_2026.jsonl, lalu jalankan ulang seluruh pipeline. Task 1, 2, 4, dan 5 belum selesai; pemetaan struktural Task 3 telah selesai. Fine-tuning belum dikerjakan.

## Audit pemetaan Task 3 (13 Desember 2026)

`data/curated/amendments_2026.jsonl` memuat 55/55 butir Pasal VII dengan target, operasi dan subunit yang telah dicocokkan visual pada PDF. `audit/amendment_visual_reviews_2026.jsonl` menyimpan jejak halaman 9–50 per butir. Empat bunyi penjelasan yang berubah tersedia di `data/curated/explanation_changes_2026.jsonl` setelah perbandingan kedua PDF. Bangun ulang matriks dari root repository:

    python scripts/build_amendments_2026.py
    python -m unittest discover -s tests -v

`mapping_review_status=verified_source` hanya berlaku untuk target, operasi, subunit, dan batas butir. Satu butir normatif mempunyai `text_2026_verified` setelah audit visual; 50 butir normatif lain masih menunggu. Ke-55 baris tetap `review_status=needs_review` karena bunyi lama, seluruh item, atau status hukum efektif belum selesai diperiksa. Pasal 599A adalah sisipan, tanpa teks lama pada 2023. Jangan memuat matriks sebagai snapshot KUHP efektif atau indeks RAG aktif. Sisa audit teks ada pada Task 1; pemeriksaan status hukum dan konsolidasi versi ada pada Task 4.

## Pilot Tesseract Indonesia

Pilot telah dieksekusi pada branch `experiment/tesseract-ind-pilot`: 48 unit awal dan 24 unit tambahan, mencakup 73 halaman sumber. Tesseract `ind`, LSTM, 200 dpi, PSM 6 dipilih dari empat konfigurasi calibration. Pada 72 unit berpasangan, antrean selisih turun dari 47 menjadi 40 (14,9%); setelah memasukkan 30 ID sampel audit yang sama, cakupan review menjadi 71 versus 70 unit. Ini belum membuktikan penghematan waktu manusia.

Sampel agreement 30 unit memakai 20 transkripsi visual sebelumnya dan 10 pemeriksaan baru; tidak ditemukan false agreement pada sampel tersebut. Empat kegagalan batas dan 10 selisih tambahan tetap dikarantina. Bukti visual pilot tersedia untuk 58 unit, terpisah dari status korpus utama. Hash data kurasi baseline tetap utuh; jumlah global tetap 36/624 pasal 2023 terverifikasi.

Bug parsing TSV tanda kutip diperbaiki setelah holdout terbuka. Hasil holdout yang diperbaiki bersifat deskriptif; konfirmasi baru yang belum dilihat dan pencatatan durasi review diperlukan sebelum perluasan korpus. Lihat [laporan pilot](audit/tesseract_ind_pilot/REPORT.md), [metrik](audit/tesseract_ind_pilot/metrics.json), dan [validasi](audit/tesseract_ind_pilot/validation.json). Task 1-2 tetap terbuka.

Perintah dari root repo, memakai instalasi yang ditemukan pada perangkat ini:

```powershell
python scripts/execute_tesseract_pilot.py --tesseract "C:\Program Files\Tesseract-OCR\tesseract.exe" --tessdata "plan/tools/tessdata"
python scripts/compare_tesseract_units.py --split calibration
python scripts/compare_tesseract_units.py --split holdout
python scripts/extend_tesseract_pilot.py
python scripts/summarize_tesseract_pilot.py
python scripts/validate_tesseract_pilot.py
python -m unittest discover -s tests -v
```

`run_tesseract_pilot.py` adalah entry point persiapan/preflight; `execute_tesseract_pilot.py` menjalankan OCR. Model lokal, gambar, dan cache berada di `plan/`, yang diabaikan Git. Ledger gold dan sampel visual adalah bukti audit yang harus tetap tersedia; menjalankan ulang OCR tidak membuat transkripsi visual secara otomatis. Asal commit upstream model yang diberikan pengguna belum terautentikasi; SHA-256 dan tipe float LSTM tercatat.

## Eksekusi otomatisasi V2

Cakupan V2 dibekukan pada 1.758 target: 624 pasal, 55 butir dan 1.079 unit penjelasan termasuk dua penjelasan umum. Ke-24 unit penjelasan other_provisions dikecualikan dengan alasan. Ini inventaris, bukan hasil pembandingan seluruh korpus.

Seluruh 40 konflik pilot memiliki kelompok kandidat diagnosis; empat rentang header tambahan dikonfirmasi pada delapan halaman dan diperbaiki dalam artefak pengembangan menggunakan aturan umum. Sebanyak 36 konflik teks masih memerlukan analisis penyebab. Konflik tidak langsung dilimpahkan ke manual. Kurasi utama tidak diubah.

Adapter primer PyMuPDF langsung telah ditulis, tetapi integrasi dan evaluasi belum berjalan: modul belum tersedia dan pemasangan uv/pip dari root repo gagal. Validator persiapan serta 22 unit test lulus; ini tidak meluluskan pipeline V2. Holdout belum dipilih/dievaluasi dan full-corpus processing belum dijalankan. Lihat [checkpoint V2](audit/automation_v2/REPORT.md).
