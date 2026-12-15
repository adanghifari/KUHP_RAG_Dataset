# Panduan verifikasi hasil ekstraksi PDF KUHP

> **Catatan status:** isi dokumen ini mencatat protokol dan checkpoint diagnostik `full_corpus_v1` pada 13–14 Desember 2026. Status queue dan rencana di bawahnya adalah historis, bukan langkah aktif setelah snapshot RAG v2. Untuk snapshot saat ini, gunakan [PROJECT_GUIDE.md](PROJECT_GUIDE.md), [paket v2](data/rag/v2/README.md), dan [NEXT_TASKS.md](NEXT_TASKS.md). Koreksi Pasal 477 terkini ada di `audit/recuration_v2/rag_snapshot_v2/manual_visual_corrections.jsonl`.

Dokumen ini menetapkan alur untuk memeriksa teks dua PDF sumber sebelum dipakai sebagai korpus RAG. Metode utama membandingkan text layer PyMuPDF dengan OCR Tesseract `ind` pada gambar halaman; setiap selisih bermakna dan sampel hasil sama ditelusuri ke citra PDF. Kesamaan mesin bukan bukti bahwa teks pasti benar.

**Status terbaru 14 Desember 2026:** diagnostik full-corpus mencakup 1.758 unit pada 403 halaman tanpa kegagalan OCR. Perbandingan hanya mengurangi antrean 0,86% (927 menjadi 919), di bawah gate pra-evaluasi 25%; `machine_agreement` tetap kandidat triase dan tidak ada promosi.

Status target: 412 `verified_source`, 0 `machine_agreement`, 1.346 `needs_review`. Source-review ledger berisi 373 review single-pass (30 pasal, 343 penjelasan), tanpa second reviewer. Antrean: 614 kandidat agreement, 383 critical, 334 ordinary, 15 boundary. Terdapat 12 target hold dalam 10 isu locator/cakupan.

Setelah checkpoint p.344, 84 unit tambahan diverifikasi per halaman/klaster sampai pp.321–323. Pemeriksaan mendeteksi salah baca OCR dan spillover; 13 locator di batch pp.321–323 sempat memakai nomor baris OCR, lalu dikoreksi melalui errata locator append-only yang mempertahankan batch asli. Pasal 85 Ayat (6) tetap ditahan karena isi berada di p.261 sedangkan scope beku menunjuk p.262. Hold Pasal 474 Ayat (5) juga masih terbuka untuk recuration.


## Checkpoint dan keputusan metode — 14 Desember 2026

Saat ini scope 1.758 target memuat 412 `verified_source`, 0 `machine_agreement`, dan 1.346 `needs_review`. Verifikasi visual langsung berjumlah 373 unit single-pass (30 pasal dan 343 penjelasan). Gate mesin yang dipraregistrasikan gagal: pengurangan antrean hanya 0,86% dibanding syarat 25%; 614 kandidat agreement tetap nonterminal.

Untuk penyelesaian yang hemat biaya, gunakan dua mesin hanya untuk menyiapkan diff/prioritas. Kelompokkan semua unit berdasarkan halaman PDF, buka satu citra per halaman/klaster, dan validasi seluruh heading, teks, angka, tanda baca, serta batas unit sekaligus. Ini menghindari ekstraksi ulang 403 halaman dan pembukaan PDF per unit. OCR baru hanya dijalankan ulang jika berkas gambar atau hasil terdahulu bermasalah. Hasil yang tidak lulus gate tetap harus dilihat terhadap PDF dan diregistrasikan sebagai `verified_source`.

Jangan mengubah gate 25% setelah run terbuka. Jika ingin menggunakan `machine_agreement`, protokol baru harus dibekukan sebelum run dengan gold independen, holdout baru, ambang false-agreement, dan aturan berhenti yang eksplisit. V3/V4/full-corpus dan gold 30 unit yang telah dibuka bukan holdout penerimaan.

Pekerjaan belum berhenti pada bunyi teks: ada 15 boundary, 12 target hold, 37 relasi penjelasan 2023 `needs_review` (tujuh di antaranya teksnya sudah verified), serta status versi hukum yang belum ditetapkan. Kelulusan RAG mensyaratkan semua mapping, cakupan, versi, dan referensi sumber selesai selain status teks terminal. Rincian urutan kerja dan exit criteria ada di `NEXT_TASKS.md`.



### Errata locator setelah batch diregistrasikan

Batch sumber dan baris `source_reviews.jsonl` tidak diedit setelah registrasi. Bila review teksnya benar tetapi nomor baris locator keliru, buat errata locator append-only di `audit/full_corpus_v1/source_review_addenda/`, daftarkan dengan `scripts/register_source_review_locator_addendum.py`, dan simpan rekonsiliasinya di `source_review_locator_addenda.jsonl`. Errata hanya boleh mengubah `source_spans`; teks dan status harus tetap sama. Jalankan kedua validator setelah registrasi.

## 1. Tujuan dan batas pekerjaan

- Hasil akhir: teks kandidat yang lengkap, dapat dilacak ke PDF/halaman/hash, memiliki status verifikasi yang jujur, dan daftar selisih yang sudah diputuskan atau dikarantina.
- Tahap ini memeriksa **ketepatan bunyi terhadap PDF sumber**, bukan apakah pasal masih berlaku. Penentuan versi hukum efektif dan indeks RAG aktif tetap pekerjaan Task 4–5 dalam `NEXT_TASKS.md`.
- Tidak ada pelatihan model atau fine-tuning dalam proses ini.

| Sumber | Bagian yang menjadi sasaran verifikasi KUHP | Bagian lain |
| --- | --- | --- |
| UU 1/2023, 345 halaman PDF | Batang tubuh Pasal 1–624 dan penjelasannya | Sampul, pengundangan, serta unsur tata letak dicatat sebagai arsip/bukan bunyi pasal. |
| UU 1/2026, 260 halaman PDF | Pasal VII: 55 butir perubahan, terdiri dari 51 butir normatif dan 4 butir perubahan penjelasan; penjelasan terkait | Ketentuan tentang UU lain tetap diarsipkan, tidak otomatis menjadi korpus KUHP. |

Halaman yang tercantum pada berkas kurasi adalah **nomor halaman PDF**, bukan selalu nomor halaman cetak. Cakupan sumber dan SHA-256 wajib mengikuti `source_manifest.json`. Jangan mengganti PDF sumber diam-diam; jika hash berubah, hasil pembanding dan verifikasi harus dievaluasi ulang.

### Kondisi awal yang sudah ada (13 Desember 2026)

- PyMuPDF (`fitz`) sudah dipakai untuk ekstraksi awal text layer. Arsip per halaman ada di `data/pages/`, 624 pasal 2023 di `data/curated/normative_units.jsonl`, dan 55 butir perubahan di `data/curated/amendments_2026.jsonl`.
- 36/624 teks pasal 2023 sudah `verified_source` lewat pemeriksaan visual; 588 masih `needs_review`. Satu dari 51 teks butir normatif 2026 terverifikasi visual; 50 belum.
- Windows OCR **en-US** atas gambar halaman sudah menjadi pembanding diagnostik. Catatan awal menemukan selisih pada 518/624 pasal 2023; setelah mengecualikan pasal yang telah diperiksa visual, 494 catatan selisih masih dikarantina. Pada 42 halaman Pasal VII 2026 terdapat 537 selisih halaman; angka ini mencakup tata letak, kepala/kaki halaman, dan butir yang berbagi halaman. Angka-angka tersebut **bukan jumlah kesalahan hukum yang sudah terbukti**.
- Pemetaan target/operasi seluruh 55 butir 2026 telah diaudit secara struktural. Bunyi yang belum diperiksa dan status hukum efektif belum boleh dianggap terverifikasi.

## 2. Mengapa pembanding harus independen

PyMuPDF mengambil teks yang sudah ada di PDF. `pypdf`, `pdfplumber`, dan pembaca text layer lain berguna untuk memeriksa urutan/batas teks, tetapi **bukan saksi independen atas huruf yang tercetak pada gambar**: kesalahan OCR yang tersimpan di text layer bisa dibaca sama oleh semuanya. Untuk pembanding utama, render halaman PDF menjadi gambar, lalu jalankan OCR baru atas gambar itu.

Pilihan awal: **Tesseract OCR dengan model bahasa Indonesia `ind`**, melalui CLI atau pembungkus Python. Model `ind.traineddata` harus tersedia dan versinya dicatat. OCR Windows en-US yang sudah ada tetap dapat menjadi sinyal ketiga, tidak menggantikan model Indonesia. Dokumentasi resmi: [pypdf tentang PDF hasil OCR](https://pypdf.readthedocs.io/en/stable/user/extract-text.html), [data bahasa Tesseract](https://tesseract-ocr.github.io/tessdoc/Data-Files.html), dan [panduan kualitas gambar Tesseract](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html).

Proses lokal tidak memerlukan API berbayar. Biayanya terutama waktu komputasi, penyimpanan gambar sementara, dan pemeriksaan visual. Jangan mengasumsikan Tesseract otomatis lebih benar; lakukan pilot dan bandingkan dengan pasal yang sudah memiliki transkripsi visual.

## 3. Unit pembandingan dan cakupan

1. **Inventaris sumber.** Periksa hash PDF, jumlah halaman (345 dan 260), jumlah pasal 2023 (1–624 tepat sekali), nomor butir Pasal VII 2026 (1–55 tepat sekali), serta halaman dan ID unit. Simpan daftar halaman kosong/gagal OCR.
2. **OCR gambar.** Render halaman yang relevan, mulai dari pilot. Uji resolusi 200 dan 300 dpi pada sampel; pilih yang memberi hasil lebih baik tanpa menebak. Tesseract merekomendasikan gambar sekitar 300 dpi atau lebih. Proses per halaman/batch agar gambar besar tidak harus disimpan seluruhnya sekaligus. Simpan hash gambar atau parameter render, versi alat, bahasa, dan teks OCR.
3. **Penyelarasan.** Kaitkan teks OCR dengan `law_id`, nomor halaman PDF, dan batas pasal/butir yang sudah tercatat. Butir lintas halaman harus digabung menurut urutan cetak. Kepala halaman, nomor halaman, `SK No`, dan penanda kelanjutan hanya boleh dikeluarkan dengan aturan yang terdokumentasi; simpan teks mentahnya sebagai bukti.
4. **Pembandingan per unit.** Bandingkan Pasal 1–624 dan 55 butir 2026; buat diff token/karakter dengan potongan konteks dan halaman. Jangan hanya membandingkan seluruh halaman, karena satu halaman dapat berisi beberapa pasal. Penjelasan dibandingkan sebagai unit terpisah sesuai Task 2.
5. **Keputusan.** Selisih bermakna diperiksa pada gambar PDF. Hasil sama masuk pemeriksaan sampel. Setiap unit mendapat status, alasan, serta rujukan bukti.

Pada tahap KUHP, OCR baru wajib mencakup seluruh halaman yang menopang unit KUHP tersebut, termasuk bagian penjelasan yang akan dipakai. UU 1/2026 di luar perubahan KUHP tetap terarsip; jangan mengklaim seluruh 260 halamannya telah diverifikasi bila hanya halaman terkait KUHP yang diproses.

## 4. Aturan membandingkan teks

Simpan **tiga bentuk**: teks mentah PyMuPDF, teks mentah OCR independen, dan bentuk normalisasi khusus perbandingan. Normalisasi tidak boleh menimpa arsip sumber.

Normalisasi yang boleh dipakai untuk mengurangi selisih palsu:

- Samakan Unicode yang setara dan spasi berulang; gabungkan baris paragraf yang terpotong tata letak.
- Tangani pemenggalan kata di akhir baris hanya bila aturan dan posisi sumber jelas; simpan bentuk mentah sebelum digabung.
- Pisahkan kepala/kaki halaman dengan aturan posisi/penanda yang teruji, bukan hanya karena sebuah baris terlihat aneh.

**Jangan** menormalkan perbedaan berikut hingga dianggap sama: angka, `Rp`, kategori denda, nomor Pasal/ayat/huruf, `tidak`, `bukan`, `kecuali`, `tanpa`, `dan/atau`, tanda kurung penomoran, atau kata yang berbeda satu huruf. Perbedaan tanda baca yang dapat mengubah makna juga perlu ditampilkan. Selisih spasi saja dapat diberi kelas `format_only`, tetapi teks mentah dan jejak diff tetap disimpan.

Kelas hasil yang diusulkan:

| Kelas | Contoh | Tindakan |
| --- | --- | --- |
| `missing_or_boundary` | Ayat/pasal hilang, teks pasal berikutnya ikut masuk | Periksa visual; tahan unit dan unit tetangga. |
| `critical_text` | Angka, denda, negasi, rujukan, huruf, atau kata substantif berbeda | Periksa visual; jangan pilih salah satu OCR otomatis. |
| `ordinary_text` | Kata/tanda baca lain berbeda | Periksa visual sebelum dikutip sebagai bunyi pasti. |
| `format_only` | Spasi atau pergantian baris tanpa perubahan token penting | Catat aturan dan bukti; tetap masuk sampel pemeriksaan. |
| `machine_agreement` | Hasil sama setelah normalisasi aman | Belum `verified_source`; masuk kerangka sampel dan pemeriksaan struktur. |

Prioritas pemeriksaan: teks pidana/sanksi dan angka, negasi, rujukan silang, batas ayat/huruf, perubahan 2026, artikel panjang/lintas halaman, lalu selisih lain. Satu perubahan 2026 yang mencetak ulang seluruh pasal harus dicek sebagai **butir lengkap**, sementara operasi yang mengubah subunit dicatat terpisah untuk snapshot nanti.

## 5. Sampel dari hasil yang sama

Memeriksa **hanya** hasil yang berbeda dapat melewatkan kesalahan yang disepakati dua mesin. Karena itu ambil sampel visual yang dapat direproduksi dari `machine_agreement`:

- Lakukan pilot pada pasal yang sudah memiliki bukti visual (`audit/visual_findings.jsonl`) dan butir 2026 yang sudah terverifikasi. Ukur apakah pembanding menemukan kesalahan OCR yang telah diketahui, termasuk salah baca angka/huruf dan kontaminasi kaki halaman.
- Setelah pilot, ambil sampel acak dengan *seed* yang dicatat, dibagi menurut sumber (2023/2026), panjang teks, satu/lintas halaman, dan ada/tidaknya angka atau negasi. Mulai dengan **minimal 30 unit yang tampak sama**; tingkatkan sampel jika ada kesalahan bermakna atau jika kelompok penting kurang terwakili. Ukuran akhir dan alasan pemilihannya harus dicatat sebelum melihat isi sampel.
- Jika sampel menemukan satu kesalahan substantif yang lolos dari diff, perbaiki aturan/OCR dan ulangi pembandingan. Jangan menyebut kelompok `machine_agreement` sebagai sudah terbukti bebas kesalahan. Nol kesalahan pada sampel juga bukan jaminan nol kesalahan pada seluruh korpus.
- Laporkan jumlah kandidat, jumlah yang berbeda, jumlah `format_only`, jumlah yang diperiksa visual, ukuran sampel hasil sama, dan kesalahan yang lolos. Penghematan kerja baru dapat dihitung dari jumlah review visual **setelah** selisih palsu disaring.

## 6. Status dan aturan promosi

Implementasi pilot memisahkan **`comparison_class`** (termasuk `machine_agreement` dan `format_only`) dari **`review_status`** (`needs_review`, `verified_source`, `quarantined`). `scripts/validate_tesseract_pilot.py` memeriksa pemisahan dan bukti visualnya. `machine_agreement` bukan nilai `review_status` kurasi utama; skema utama tetap berlaku. Tabel berikut menjelaskan makna konseptual hasil pembandingan/review, bukan daftar satu enum status.

| Status teks | Arti | Boleh diklaim |
| --- | --- | --- |
| `needs_review` | Kandidat belum selesai dibandingkan/diputuskan | Teks kandidat saja. |
| `machine_agreement` | Dua jalur independen setuju setelah normalisasi aman; belum diperiksa visual per unit | Kesepakatan mesin, bukan teks terverifikasi visual. |
| `verified_source` | Teks dan batas unit dicocokkan dengan tampilan PDF; bukti halaman dan pemeriksa ada | Bunyi cocok dengan PDF sumber tersebut. |
| `quarantined` | Selisih/batas gagal diputuskan atau bukti kurang | Tidak boleh digunakan sebagai kutipan hukum aktif. |

Koreksi hanya boleh berasal dari pemeriksaan gambar PDF atau sumber resmi yang jelas, bukan dari pilihan mayoritas mesin/LLM.
### Status akhir yang diminta untuk dataset rilis

Skema pilot saat ini memisahkan `comparison_class` dari `review_status`; pertahankan kedua jejak itu agar audit lama tetap dapat dibaca. Untuk korpus rilis, simpan juga satu field eksplisit `text_verification_status`:

- `machine_agreement`: teks PyMuPDF dan OCR Tesseract `ind` cocok setelah normalisasi aman, dan batch/kelompok cakupannya telah lulus holdout baru serta audit agreement yang ditetapkan sebelumnya. Status ini menghemat review manual per unit; status ini tidak berarti unit tersebut dibaca visual satu per satu.
- `verified_source`: selisih, batas unit, atau sampel yang diperiksa telah dicocokkan dengan citra PDF dan teks finalnya memiliki bukti halaman/hash.

Setiap unit dalam cakupan rilis harus berakhir pada salah satu dari dua nilai tersebut. `needs_review` dan `quarantined` hanya status kerja sementara; tidak boleh tersisa di korpus siap pakai. Jika sampel agreement gagal, batch terkait tidak dinaikkan statusnya sampai aturan pembanding diperbaiki dan dievaluasi lagi pada holdout baru. Status teks tetap terpisah dari penentuan keberlakuan hukum. Simpan `before`, `after`, `unit_id`, `law_id`, `pdf_pages`, SHA-256 PDF, alasan, tanggal, pemeriksa, dan hasil diff. Perubahan tidak boleh menghapus teks kandidat/mentah. Artefak `machine_agreement` juga **belum** menyatakan status hukum efektif; aturan indeks aktif harus diputuskan secara eksplisit pada Task 4–5 dan ditampilkan jujur ke pengguna aplikasi.

## 7. Artefak yang harus ada

| Artefak | Isi/kondisi |
| --- | --- |
| `source_manifest.json`, `data/pages/*.jsonl` | Sudah ada; sumber, halaman, hash, teks mentah. |
| `audit/secondary_ocr_pages.jsonl`, `audit/secondary_ocr_amendment_pages_2026.jsonl` | Sudah ada; OCR Windows en-US untuk diagnosis awal. |
| `audit/visual_findings.jsonl`, `audit/amendment_text_visual_findings_2026.jsonl` | Sudah ada; keputusan visual yang sudah dilakukan. |
| `audit/quarantine.jsonl`, `audit/corrections.jsonl`, `audit/amendment_text_corrections_2026.jsonl` | Sudah ada; karantina dan riwayat koreksi. |
| **OCR Indonesia pilot** | `audit/tesseract_ind_pilot/pages.jsonl`, `extension_pages.jsonl`: halaman/konfigurasi, hash PDF/gambar/model, teks, kata/koordinat, durasi, dan status proses. |
| **Diff per unit pilot** | `audit/tesseract_ind_pilot/{calibration,holdout,extension}_unit_diffs.jsonl`: kedua teks mentah/ternormalisasi, batas koordinat, diff, kelas risiko, dan status awal. |
| **Sampel dan keputusan pilot** | `selection.json`, `extension_selection.json`, `agreement_selection.json`, `agreement_sample.jsonl`, `visual_findings.jsonl`, `adjudications.jsonl`, `corrections.jsonl`, `quarantine.jsonl` di folder audit pilot. Ledger terpisah agar baseline kurasi utama tetap beku. |
| **Laporan pilot** | `audit/tesseract_ind_pilot/REPORT.md`, `metrics.json`, `validation.json`, `reproducibility.json`: hasil aktual dan keterbatasan. |

Skrip pilot tersedia: `scripts/run_tesseract_pilot.py` (persiapan/preflight), `execute_tesseract_pilot.py` (render/OCR), `compare_tesseract_units.py` (alignment/diff), `extend_tesseract_pilot.py` (batch tambahan terbatas), `summarize_tesseract_pilot.py` (metrik/keputusan), dan `validate_tesseract_pilot.py`. Perintah aktual dan prasyarat lokal ada pada laporan pilot. Skrip kurasi utama tetap terpisah.

## 8. Urutan implementasi dan pemeriksaan

1. Bekukan baseline: catat branch/commit, hash PDF, jumlah unit, dan status review saat ini. Kerjakan pada branch terpisah; jangan mengganti berkas `verified_source` lama hanya karena OCR baru berbeda.
2. Pastikan Tesseract dan model `ind` tersedia. Catat versi, lokasi model, parameter render, dan hasil pilot resolusi. Jika model tidak tersedia, hentikan klaim OCR Indonesia; Windows en-US hanya diagnostik sementara.
3. Bangun OCR per halaman dan pencocokan ke batas pasal/butir. Uji pada halaman yang memiliki pasal pendek, pasal panjang/lintas halaman, teks 2026 yang dicetak ulang, penghapusan, dan penjelasan.
4. Jalankan pilot terhadap temuan visual yang sudah ada. Tinjau contoh *false agreement* dan *false difference*; sesuaikan normalisasi sebelum menjalankan seluruh korpus.
5. Jalankan pembandingan penuh untuk unit dalam cakupan. Semua kegagalan OCR, halaman hilang, batas ambigu, dan selisih belum diputuskan masuk karantina. Jangan menebak isi dari konteks hukum.
6. Periksa selisih visual menurut prioritas; lakukan sampel hasil sama. Catat semua keputusan dengan bukti dan bangun ulang berkas kurasi secara deterministik.
7. Jalankan validator dan unit test; audit ulang daftar unit yang naik status. Perbarui `NEXT_TASKS.md`, `README.md`, `DATASET_CARD.md`, dan `audit/QA_REPORT.md` dengan angka aktual, metode, keterbatasan, serta pekerjaan tersisa.

Pemeriksaan: `python scripts/validate_curated.py`, `python scripts/validate_tesseract_pilot.py`, dan `python -m unittest discover -s tests -v` dari root repo. Validator pilot memeriksa hash, cakupan pembandingan, sampel, dan bukti keputusan; semua pemeriksaan tetap bukan pengesahan status hukum atau jaminan akurasi seluruh korpus.

## 9. Kriteria selesai untuk tahap verifikasi ekstraksi

- Semua 624 pasal 2023, 55 butir Pasal VII 2026, dan unit penjelasan dalam cakupan mempunyai rekaman pembandingan. Keluaran rilis memberi setiap unit tepat satu `text_verification_status`: `machine_agreement` (setelah gate kelompok lulus) atau `verified_source`. Tidak ada unit dalam cakupan yang tersisa `needs_review`/`quarantined`, dan tidak ada ID atau halaman sumber hilang tanpa catatan kegagalan.
- Setiap selisih bermakna sudah diputuskan dari gambar PDF atau dikarantina; setiap koreksi memiliki teks sebelum/sesudah dan bukti halaman/hash. Selisih `format_only` tetap tercatat.
- Sampel dari hasil yang sama telah dipilih secara dapat direproduksi dan hasilnya dilaporkan. Jika ditemukan kesalahan yang lolos, aturan diperbaiki dan pembandingan diulang sebelum status dinaikkan.
- `machine_agreement` dan `verified_source` dibedakan dalam data, validator, dokumentasi, dan tampilan aplikasi. Tidak ada promosi otomatis ke `verified_source` hanya karena dua mesin setuju.
- Tidak ada unit karantina masuk indeks aktif. Pembuatan snapshot hukum efektif tetap menunggu pemeriksaan status/versi pada Task 4.

**Catatan keputusan:** pendekatan ini mengurangi *jumlah unit yang perlu dibaca manual* jika pembanding cukup baik dan selisih format tersaring. Besar penghematan belum dapat dijanjikan dari angka pembanding en-US saat ini; ukur melalui pilot OCR bahasa Indonesia terlebih dahulu.


## Checkpoint diagnostik full-corpus v1 — 14 Desember 2026

- Pembandingan diagnostik mencakup 1.758 target (624 pasal, 55 butir perubahan, 1.079 penjelasan) pada 403 halaman. Tidak ada kegagalan OCR. Detail run, konfigurasi, hash sumber, dan tabel kelas ada di `audit/full_corpus_v1/`.
- Candidate: 839 `machine_agreement`, 397 `ordinary_text`, 423 `critical_text`, 99 `missing_or_boundary`. Antrean 919/1.758 versus baseline 927/1.758; penurunan 0,86%, sehingga gate pra-evaluasi 25% tetap gagal.
- Sampel agreement dipilih sebelum visual review, 30 unit/30 halaman berstrata. Kedua mesin cocok dengan transkripsi visual single-pass pada 30/30 sampel; false agreement yang teramati 0. Ini diagnostik saja, bukan tingkat kesalahan populasi atau pengesahan hukum.
- Saat diagnostik full-corpus dijalankan, ledger memiliki 39 `verified_source`, 0 `machine_agreement`, dan 1.719 `needs_review`. Setelah run, 29 pasal diverifikasi langsung ke citra PDF: 100–101 p.38; 103–104 p.39; 105–106 p.39–40; 110 p.40–41; 112–113 p.41–42; 114–116 p.42; 118 p.43; 120 p.43–44; 121 p.44; 123, 125–126 p.45; 127–129 p.46; 238–241 p.76–78; dan 369–372 p.124–125. Status kini 68 `verified_source`, 0 `machine_agreement`, dan 1.690 `needs_review`. Locator batas yang terbukti salah dipersempit agar hanya mencakup teks pasal; `comparison_class` tetap bukan status terminal dan semua review masih single-pass.
- Holdout V4 dan full-corpus v1 kini sudah terekspos sebagai diagnostik. Setiap acceptance berikutnya harus memakai holdout baru yang dibekukan sebelum OCR.
- Artefak dan reproduksi: `audit/full_corpus_v1/README.md`, `audit/full_corpus_v1/agreement_audit/REPORT.md`, `scripts/run_full_corpus_diagnostic_v1.py`, `scripts/freeze_visual_gold.py`, dan `scripts/compare_visual_gold.py`.

## Update review sumber — 14 Desember 2026

Pada checkpoint pp.310–312, lima batch pasca-run telah memuat 54 review unit: 30 pasal dan 24 penjelasan. Batch p.267 memeriksa 11 unit pada satu halaman; batch p.310–312 memeriksa 10 unit penjelasan menggunakan tiga halaman. Koreksi mencakup OCR kata, tanda baca/rujukan silang, batas lintas halaman, dan pelepasan teks yang berasal dari unit tetangga. Semua perubahan mempertahankan teks sebelum review, span awal, span final, hash sumber/gambar, dan temuan. Review masih single-pass.

Target `UU-1-2023:penjelasan:pasal-110:ayat-5` ditahan karena PDF menampilkan Ayat (3), bukan Ayat (5). Target `UU-1-2023:penjelasan:pasal-411:ayat-3` juga ditahan: teksnya mencakup Ayat (3) dan Ayat (4), sementara scope beku tidak memiliki target Ayat (4). Detail dua hold ada di `source_review_holds.jsonl`; keduanya tidak diubah statusnya. Pada checkpoint tersebut status scope 93 `verified_source`, 0 `machine_agreement`, 1.665 `needs_review`; antrean berisi 77 boundary, 398 critical, 382 ordinary, dan 808 kandidat agreement.

Validator full-corpus lulus 58/58 pemeriksaan integritas dan validator kurasi lulus struktur/span. Ini belum berarti gate penerimaan lulus: `rag_acceptance` tetap `NOT_PASSED`, tidak ada target berstatus `machine_agreement`, dan semua review sumber masih single-pass. Snapshot 1.686 unit yang sempat tertimpa nama berkas telah direkonstruksi dengan hash yang cocok; pada saat itu snapshot aktif berisi 1.665 unit. Rincian di `audit/full_corpus_v1/SNAPSHOT_RECOVERY.md`.


## Checkpoint historis — review sumber pp.69–71 (14 Desember 2026)

Satu batch berisi 7 unit UU 1/2026 diverifikasi terhadap citra sumber pp.69–71: Pasal 466 Ayat (4) dan (5), Pasal 473 Ayat (4) dan (5), Pasal 599A, serta Angka 53 dan 54. Semua status diperbarui melalui registrar setelah hash PDF, citra, teks sebelum review, scope, dan span lolos pemeriksaan. Batch memakai single-pass visual comparison setelah teks kandidat terlihat; bukan transkripsi independen. Pada Pasal 599A, citra menunjukkan `Angka 47`; string OCR mentah `Angka4T` tetap dipertahankan dan temuan ini didokumentasikan.

Pasal 466 Ayat (5) frozen pada p.68 **tidak** dipromosikan: citra 400 dpi menunjukkan `Cukup jelas.` berada setelah Ayat (3), lalu ada cue `Ayat (4) ...`. Target tersebut ditahan `needs_review` sampai recuration merekonsiliasi unit Ayat (3), frozen ID, dan unit lanjutan di p.69.

Setelah batch ini: 126 `verified_source`, 0 `machine_agreement`, 1.632 `needs_review`; 87 review sumber single-pass; 5 target hold; validator full-corpus 65/65 dan validator curated struktural lulus. Acceptance tetap `NOT_PASSED`. Rincian ada di batch `penjelasan_uu2026_p069-071_pasals466-473-599A_items53-54_v1.json`, `source_review_holds.jsonl`, dan snapshot queue yang dirujuk `audit/full_corpus_v1/README.md`.


## Checkpoint historis — review sumber pp.256–263 (14 Desember 2026)

Batch tujuh unit diverifikasi pada p.256 (Pasal 72 Ayat (2)–(4)), p.257 (Pasal 73 Ayat (5) fragment-2), p.260 (Pasal 82 Ayat (2)–(3)), dan p.261 (Pasal 85 Ayat (5) fragment-2). Perbaikan bunyi mencakup `1 (satu) pidana`, `dijalani`, dan `harus`; setiap perubahan mempertahankan teks sebelum review, source span, hash PDF/gambar, dan temuan.

Empat frozen target ditahan setelah citra menunjukkan locator berbeda: Pasal 73 Ayat (5) p.257 menunjuk Ayat (3); Pasal 85 Ayat (5) p.261 menunjuk isi Ayat (3); Pasal 85 Ayat (6) p.262 menunjuk teks header halaman, sedangkan sumber p.262 dimulai dengan Ayat (7); dan Pasal 92 Ayat (5) p.263 menunjuk isi Ayat (3). Semua tetap `needs_review`; recuration satu-ke-satu wajib sebelum status terminal.

Checkpoint ini: 133 `verified_source`, 0 `machine_agreement`, 1.625 `needs_review`; 94 source-review record single-pass; 9 target hold pada 7 isu; 39 boundary, 398 critical, 382 ordinary, dan 806 kandidat agreement. Validator full-corpus 65/65 dan curated structural/span `PASS`; gate RAG `NOT_PASSED`. Detail ada pada batch `penjelasan_uu2023_p256-263_pasals72-85-92_v1.json`, `SOURCE_REVIEW_HOLDS.md`, dan snapshot aktif terbaru.


## Update review sumber pp.289–292 — 14 Desember 2026

Batch empat unit diverifikasi pada p.289 (Pasal 258 Ayat (2)–(3)), p.290 (Pasal 261 Ayat (2)), dan p.292 (Pasal 278 Ayat (3)). Citra menegaskan bunyi, label ayat, dan batas sebelum unit berikutnya.

Frozen target Pasal 257 Ayat (5) p.289 ditahan karena baris sumber yang ditunjuk berlabel Ayat (2), lalu diikuti Ayat (3) dan Ayat (4); statusnya tetap `needs_review` sampai recuration menentukan hubungan dengan halaman sebelumnya dan manifest beku.

Checkpoint setelah batch p289–292: 137 `verified_source`, 0 `machine_agreement`, 1.621 `needs_review`; 98 source-review record single-pass; 10 target hold pada 8 isu; 35 boundary, 398 critical, 382 ordinary, dan 806 kandidat agreement. Validator full-corpus 65/65 dan curated structural/span `PASS`; gate RAG `NOT_PASSED`. Batch: `penjelasan_uu2023_p289-292_pasals258-278_v1.json`.

## Checkpoint historis — review sumber pp.313 dan 317 (14 Desember 2026)

Tiga unit diverifikasi: Pasal 426 Ayat (2) dan Pasal 428 Ayat (2) pada p.313, serta Pasal 449 Ayat (2) pada p.317. Bukti berupa citra 200 dpi, SHA-256 PDF/gambar/teks, span sumber, teks sebelum/sesudah, temuan, dan snapshot antrean dicatat pada `audit/full_corpus_v1/source_review_batches/penjelasan_uu2023_p313-317_pasals426-428-449_v1.json` dan ledger terkait. Review ini single-pass.

Citra p.313 jelas menunjukkan label Ayat (2) dan teks Pasal 426 “Cukup jelas.” Namun unit normatif `UU-1-2023:pasal-426:ayat-2` belum ada di `normative_units.jsonl`; teks penjelasan telah berstatus `verified_source`, tetapi `mapping_status` tetap `needs_review` dan unit ini belum boleh masuk indeks RAG.

Checkpoint kini: 140 `verified_source`, 0 `machine_agreement`, 1.618 `needs_review`; 101 source-review record single-pass; 10 target hold pada 8 isu; 32 boundary, 398 critical, 382 ordinary, dan 806 kandidat agreement. Validator full-corpus lulus 65 pemeriksaan dan curated structural/span `PASS`; gate RAG tetap `NOT_PASSED`. Snapshot terbaru tercatat di `audit/full_corpus_v1/README.md`.
