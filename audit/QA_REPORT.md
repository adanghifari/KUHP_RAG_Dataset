# Laporan audit ekstraksi awal

**Status:** ekstraksi struktural selesai; verifikasi hukum penuh belum selesai. Angka dihitung dari `audit/extraction_report.json`.

| Pemeriksaan | Hasil |
| --- | --- |
| SHA-256 dan jumlah halaman kedua PDF | Sesuai manifest; 345 + 260 halaman |
| Halaman tanpa teks | 0; ini hanya menunjukkan lapisan teks tersedia |
| Judul pasal UU 1/2023 | Pasal 1–624 ditemukan; 0 nomor hilang, 0 duplikat setelah penanda halaman berulang disaring |
| Butir perubahan KUHP Pasal VII UU 1/2026 | 1–55 ditemukan; 0 nomor hilang |
| Kandidat judul yang diabaikan setelah pemeriksaan urutan | 72; mencakup penanda ulang dan kemungkinan rujukan, seluruhnya tersimpan dalam laporan JSON |
| Kecocokan delapan pasal pilot | 5 rasio teks ternormalisasi 1,0; tiga lainnya: Pasal 487 = 0,9753; Pasal 494 = 0,9591; Pasal 495 = 0,9961 |

Rasio kemiripan di atas **bukan** pengesahan bunyi hukum. Tiga selisih harus diperiksa secara visual sebelum hasil kandidat menggantikan pasal pilot. Perubahan OCR lain di luar delapan pasal belum diaudit visual secara menyeluruh.

## Pekerjaan yang masih diperlukan untuk korpus aktif lengkap

Checklist operasional, berkas keluaran, dan kriteria selesai tiap tahap ada di [NEXT_TASKS.md](../NEXT_TASKS.md).

1. Audit visual pasal yang mengandung angka pidana, rupiah, rujukan silang, dan anomali OCR; simpan koreksi dengan bukti halaman.
2. Hubungkan penjelasan pasal ke pasal batang tubuh dan pisahkan teks norma dari tafsir resmi.
3. Petakan 55 butir perubahan 2026 ke pasal 2023; bedakan perubahan ayat, penjelasan, penghapusan, dan rujukan.
4. Audit status hukum di portal resmi, termasuk putusan yang berpengaruh pada pasal yang akan diaktifkan.
5. Hasilkan snapshot KUHP aktif setelah tiap unit lolos pemeriksaan. Unit yang belum jelas tetap `needs_review`.

Tidak ada fine-tuning atau training yang dijalankan untuk membuat dataset ini.



## Checkpoint hasil Task 1–2 — 13 Desember 2026

| Pemeriksaan | Hasil aktual |
| --- | --- |
| Hash kedua PDF dan seluruh 605 halaman arsip | Lulus |
| Pasal dengan review status dan jejak sumber | 624/624 |
| Teks pasal benar-benar dicocokkan visual | 17/624 |
| Pasal menunggu review visual | 607/624 |
| Judul yang diabaikan | 72/72 visual: 69 judul asli di halaman berikutnya; 3 rujukan silang |
| Selisih pilot 487, 494, 495 | Selesai berdasarkan PDF hlm. 170 dan 172 |
| OCR independen | 365/365 halaman cakupan (UU 2023 seluruhnya, UU 2026 hlm. 52–71) |
| Catatan crosscheck | 760 (624 pasal + 136 halaman penjelasan) |
| Pasal memiliki perbedaan antarmesin OCR | 518/624; 506 dicatat dalam karantina setelah mengecualikan pasal terverifikasi |
| Anchor ayat/huruf kandidat | 597 / 690 |
| Penjelasan 2023 | 116/116 halaman, 936 unit, 624/624 judul pasal |
| Penjelasan 2026 | 20/20 halaman, 167 unit, 55/55 nomor Angka Pasal VII |
| Penjelasan terverifikasi visual | 3/1.103 |
| Pemetaan 2023 ambigu | 37 unit dikarantina |
| Catatan koreksi | 81 (69 pemindahan batas pasal, 2 label Angka penjelasan, 10 koreksi teks pasal) |
| Validator, unit test | PASS, 4/4 tests |

Temuan: ekstraktor awal menerima penanda kelanjutan tidak bertitik hasil OCR sebagai awal 69 pasal. Judul nyata pada halaman berikutnya kemudian dicatat sebagai ignored. Pemeriksaan kedua sisi halaman memastikan batas yang benar; tiga entri sisanya adalah rujukan silang yang harus tetap menjadi isi pasal. Kandidat Pasal 624 sebelumnya mencakup teks pengundangan dan tanda tangan pada hlm. 229; teks terverifikasi berakhir pada hlm. 228. Arsip PDF dan kandidat awal tidak diubah.

OCR sekunder Windows memanfaatkan citra Poppler 120 dpi serta koordinat kata untuk perbandingan spasial. Bahasa en-US dan pembacaan angka, tata letak, dan tanda baca membatasi kualitas. Perbedaan adalah **indikasi**, bukan bukti kesalahan primer; 506 catatan ditahan agar tidak disajikan sebagai teks sah. Pasal lain tanpa selisih mesin tetap perlu review visual. audit/visual_findings.jsonl mencatat hanya pemeriksaan visual yang benar-benar dilakukan; audit/curation_validation.json memvalidasi integritas dan cakupan, bukan validitas hukum.

Pemetaan penjelasan bersifat kandidat. ID parent 2023 yang valid tidak membuktikan bahwa batas/isi ayat akurat; 37 relasi yang tidak memiliki anchor tepat tetap belum dipetakan. Untuk UU 2026, 142 unit ditautkan ke butir Pasal VII tanpa menentukan operasi perubahan. Pasal 599A dipertahankan sebagai target struktural dengan konteks butir 47, bukan dianggap pasal 2023 yang sudah tersedia. Semua materi di luar KUHP dipisahkan.

**Kesimpulan:** pipeline Task 1–2, pembandingan OCR, pemisahan struktur, dan audit judul/pilot telah dieksekusi. Audit visual menyeluruh dan verifikasi relasi belum selesai. Tidak ada promosi ke indeks aktif. Pada checkpoint Task 1–2, Task 3–5 dan fine-tuning belum dikerjakan.

## Audit pemetaan Task 3 — 13 Desember 2026

Ke-55 butir Pasal VII UU 1/2026 telah dibaca pada citra PDF halaman 9–50. Nomor butir, target, operasi, subunit, dan batas item dicatat dalam `audit/amendment_visual_reviews_2026.jsonl` (55/55 `mapping_review_status=verified_source`). Matriks yang dapat dibangun ulang ada di `data/curated/amendments_2026.jsonl`. Kategori: 41 perubahan pasal/subunit, 4 penambahan ayat, 4 perubahan penjelasan, 2 penghapusan pasal, 1 penghapusan ayat, 2 campuran perubahan/penghapusan, dan 1 penyisipan Pasal 599A. Semua nomor 1–55 terpetakan; tidak ada target ambigu yang perlu ditebak.

Batas item 20 (PDF hlm. 20–22), 44 (32–34), dan 55 (39–50) diperiksa di setiap halaman. Penanda kelanjutan pada kaki halaman menyebabkan beberapa `pdf_pages` kandidat memuat halaman sebelum awal item yang nyata; `source_2026_pdf_pages_visual` menyimpan rentang yang benar. Butir 55 berakhir sebelum BAB IV pada hlm. 50; judul bab dikeluarkan dari teks matriks, sedangkan kandidat sumber awal dibiarkan utuh. Penanda halaman ganda pada awal atau akhir beberapa butir (misalnya 5, 9, 22, dan 48) dikeluarkan hanya dari kolom teks matriks; arsip kandidat awal tetap utuh. Butir 17 memiliki OCR `Pasal 10O`/`ayat(41` meskipun citra menunjukkan Pasal 100/ayat (4). Butir 47 adalah Pasal 599A yang memang belum ada pada UU 2023.

Empat butir penjelasan (4, 39, 42, 43) dicocokkan dengan citra penjelasan UU 2023 hlm. 251, 314, 319, 321 dan UU 2026 hlm. 57, 67, 68. Bunyi unit lama/baru yang diperiksa disimpan dalam `data/curated/explanation_changes_2026.jsonl`. Pasal 48 berubah menjadi “Cukup jelas.”; Pasal 433 ayat (3) mengubah redaksi; Pasal 458 ayat (1) dan Pasal 466 ayat (1) menghilangkan paragraf kedua penjelasan lama. Penjelasan sekitar yang dicetak ulang dalam UU 2026 hanya konteks, tidak otomatis dianggap berubah.

**Batas audit:** 55 operasi dan target terverifikasi visual, dan empat unit penjelasan tersebut telah dicocokkan bunyinya. `text_2026_candidate` untuk 51 butir normatif tetap hasil OCR yang belum diperiksa kata demi kata; 54 teks pasal UU 2023 dalam matriks juga masih `needs_review`. Oleh karena itu semua baris matriks mempertahankan `review_status=needs_review`, meskipun `mapping_review_status=verified_source`. Tidak ada snapshot hukum efektif atau indeks RAG aktif. `verified_source` pada pemetaan hanya menyatakan bahwa target/operasi/batas cocok dengan PDF, bukan bahwa pasal berlaku tanpa pengaruh aturan atau putusan lain.

Validasi: hash dua PDF sesuai manifest; 55 nomor, halaman, hash, subunit, dan empat penjelasan lolos pemeriksaan; 5/5 unit test lulus. Perintah: `python scripts/build_amendments_2026.py` dan `python -m unittest discover -s tests -v`.
