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

## Checkpoint kandidat Task 3 — 13 Desember 2026

`data/curated/amendments_2026.jsonl` berisi 55/55 nomor butir Pasal VII, masing-masing dengan target, jenis operasi kandidat, teks sumber 2023, teks butir 2026, halaman kedua PDF, hash, dan status review. Kategori kandidat: 41 perubahan pasal/subunit, 4 penambahan ayat, 4 perubahan penjelasan, 2 penghapusan pasal, 1 penghapusan ayat, 2 perubahan campuran dengan penghapusan, dan 1 penyisipan Pasal 599A. Seluruh 55 baris `needs_review`; 54 target 2023 yang sudah ada juga `needs_review`. Ini pemetaan struktural dari hasil ekstraksi, belum verifikasi visual bunyi hukum.

Empat butir penjelasan (4, 39, 42, 43) hanya menghubungkan kandidat penjelasan, belum membuktikan teks penjelasan pengganti. Butir 20 dan 44 melintasi tiga halaman; butir 55 melintasi 13 halaman; akhir butir pada halaman 50 diperiksa visual, lalu judul BAB IV dikeluarkan dari matriks kandidat (berkas kandidat asal tetap utuh). Batas dan isi semua butir perlu dicek pada citra PDF, terutama butir lintas halaman. Tidak ada snapshot efektif atau indeks RAG aktif yang dibuat.
