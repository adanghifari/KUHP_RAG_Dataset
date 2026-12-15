# Audit Integrasi Draft Sesi 1–4

Tanggal audit: 2026-12-15 (Asia/Jakarta)

Branch integrasi: `verif`
Tujuan: mencatat integrasi artefak review sesi; dokumen ini bukan registrasi batch dan bukan pernyataan bahwa korpus sudah siap dipakai RAG.

## Riwayat integrasi

| Sesi | Commit sumber | Merge commit pada `verif` | Hasil |
|---|---|---|---|
| 1 | `f57481b` | `b1c48b4` (PR #6) | Sudah berada dalam ancestry `verif`. |
| 2 | `e19dd56` | `eb074fb` (PR #7) | Sudah berada dalam ancestry `verif`. |
| 3 | `19a2a85` | `6c2e659` | Draft Sesi 3 digabung ke `verif`. |
| 4 | `7829eb1` | `74c4571` | Draft lengkap Sesi 4 digabung ke `verif`. |

Urutan dua merge terbaru adalah Sesi 3 kemudian Sesi 4. Push terakhir ke `origin/verif` terkonfirmasi pada `74c4571cb08bf208055038ec97741686abb60447`. Branch sumber tetap tersedia di remote.

## Pemeriksaan Sesi 3

- Worklist memuat 334 ID; laporan draft berisi 334 ID unik dan cocok seluruhnya dengan worklist.
- SHA-256 worklist cocok: `92b199c18f4906c0038b4a0db8b87ce5f604149023ef521d8234e3fc5303c78e`.
- SHA-256 PDF UU 1/2023 cocok dengan PDF sumber di repositori.
- Draft mencatat 327 transkripsi ditinjau dan 7 unit `hold_recuration_required`; status batch `coordinator_review_required_not_registered`.
- Audit integrasi menemukan `evidence_images` kosong untuk dua baris: `UU-1-2023:penjelasan:pasal-187` dan `UU-1-2023:penjelasan:pasal-188:ayat-1`. Citra PDF halaman 276–277 ada di manifest batch, tetapi tautan bukti per unit perlu ditambahkan melalui addendum atau perbaikan draft sebelum registrasi.

## Pemeriksaan Sesi 4

- Worklist dan draft sama-sama berisi 336 ID; seluruh ID unik dan berurutan cocok.
- 334 transkripsi lengkap diusulkan berstatus `verified_source` setelah persetujuan koordinator; 2 unit tetap hold; 0 ID pending.
- 85 citra bukti 200 dpi cocok dengan hash manifest dan seluruh bukti yang diminta unit terhubung.
- Final integrity check memperbaiki tiga referensi gambar `null` pada ordinal 47, 68, dan 69 dengan referensi dari manifest dan citra yang hash-nya cocok. Teks serta disposition review tidak diubah.

## Batas status setelah merge

- Merge ini hanya mengumpulkan artefak draft review pada branch integrasi.
- Tidak ada `data/curated/*.jsonl`, `review_queue.jsonl`, batch terdaftar, atau status resmi yang diubah oleh integrasi Sesi 3 dan 4.
- Label kandidat `machine_agreement` tidak dipromosikan. Usulan `verified_source` belum menjadi status resmi sampai coordinator menyetujui dan batch didaftarkan melalui prosedur proyek.
- Holds Sesi 3 dan Sesi 4 serta tindak lanjut tautan bukti Sesi 3 harus diselesaikan sebelum klaim kesiapan korpus RAG.
