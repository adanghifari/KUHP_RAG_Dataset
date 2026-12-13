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

