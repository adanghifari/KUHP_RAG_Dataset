# Calon Batch Registrasi Sesi 2–4

Semua JSON di folder ini adalah paket kandidat untuk persetujuan koordinator; belum didaftarkan.

| Paket | Unit | Cakupan |
| --- | ---: | --- |
| Sesi 2 parsial | 137 | Record yang transkripsi dan buktinya dinyatakan siap pada draft |
| Sesi 3 parsial | 327 | Review siap; tujuh hold dikecualikan; referensi bukti mengikuti addendum |
| Sesi 4 UU 1/2023 | 169 | Record siap untuk sumber UU 1/2023; dua hold dikecualikan |
| Sesi 4 UU 1/2026 | 165 | Record siap untuk sumber UU 1/2026 |

Total: 798 ID unik. Sesi 4 dipisah menurut PDF sumber karena registrar menerima satu PDF dan satu SHA-256 sumber per batch.

Belum termasuk:
- Sesi 1: 339 record; span sumber terstruktur belum disiapkan pada draft.
- Sesi 2: 200 record; transkripsi final belum lengkap.
- Sesi 3: 7 hold.
- Sesi 4: 2 hold.

Paket turunan Sesi 4 UU 1/2023 menormalkan field image_pages pada 12 record agar sama dengan verified_pdf_pages sesuai kontrak registrar. Semua citra konteks tetap tercatat pada daftar images batch dan hash-nya diperiksa.

Sebelum registrar dijalankan, koordinator harus menyetujui isi batch dan snapshot antrean yang akan dibuat. Paket ini tidak mengubah curated ledger, source-review ledger, antrean, maupun status. Tidak ada validator atau registrar yang dijalankan saat paket kandidat dibuat. Pemeriksaan pembuatan mengecek count, ID unik, teks/span terisi, halaman bukti, hash citra, dan nama snapshot yang belum terpakai; itu bukan audit visual baru.
