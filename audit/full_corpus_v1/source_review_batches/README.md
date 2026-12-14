# Source review batches

Folder ini menyimpan input transkripsi manual yang menjadi dasar perubahan teks dan status `verified_source` di ledger. Batch bersifat append-only: jangan mengubah berkas batch setelah didaftarkan karena `source_reviews.jsonl` menyimpan SHA-256-nya. Untuk errata locator pada review yang sudah terdaftar, jangan edit batch; buat append-only record dengan `scripts/register_source_review_locator_addendum.py` di `../source_review_addenda/`. Errata locator hanya boleh mengubah span, bukan teks atau status.

## Batch yang diregistrasikan

- `pasals_238_241_v1.json`: Pasal 238–241 UU 1/2023, PDF pp.76–78. Pasal 238 dipersempit ke p.76; Pasal 241 mencakup p.77–78.
- `pasals_369_370_371_372_v1.json`: Pasal 369–372 UU 1/2023, PDF pp.124–125. Pasal 369 dipersempit ke p.124; Pasal 372 dipersempit dari scope [125,126] ke p.125.
- `pasal394_and_pasal103_explanations_v1.json`: Pasal 394 pada p.135 dan tiga unit penjelasan Pasal 103 Ayat (2) Huruf b–d pada p.266. OCR `tqiuh` dan `adq'lah` diperiksa terhadap citra; huruf b/c/d Ayat (2) dibedakan dari huruf-huruf Ayat (1) di bagian atas p.266.
- `penjelasan_p267_pasals103-111_v1.json`: 11 unit penjelasan Pasal 103 Ayat (3), Pasal 104–109, Pasal 110 Ayat (1)–(2), dan Pasal 111 pada p.267. Teks Pasal 106 Ayat (2) dibaca dari citra; span Pasal 111 dipersempit ke p.267. Target Ayat (5) Pasal 110 sengaja tidak disertakan karena label sumber adalah Ayat (3); lihat `../source_review_holds.jsonl`.
- `penjelasan_p310-312_pasals412-417_v1.json`: 10 unit penjelasan Pasal 412 beserta Ayat (1)–(4), Pasal 413–416, dan Pasal 417 lintas pp.311–312. Teks Pasal 412 Ayat (2) dan Pasal 415 diperbaiki dari OCR; Pasal 417 direkonstruksi dari bukti kedua halaman. Target Pasal 411 Ayat (3) tidak disertakan karena sumber menunjukkan Ayat (3) dan Ayat (4) sebagai dua unit terpisah, sementara hasil kurasi menggabungkannya dan scope beku tidak punya target Ayat (4); lihat `../source_review_holds.jsonl`.

- `penjelasan_uu2026_p069-071_pasals466-473-599A_items53-54_v1.json`: 7 unit pada pp.69–71—Pasal 466 Ayat (4) dan (5), Pasal 473 Ayat (4)–(5), Pasal 599A, serta Angka 53–54. Citra sumber menunjukkan item Pasal 599A sebagai Angka 47; OCR mentah `Angka4T` dipertahankan dan perbedaan dicatat di finding. Target Pasal 466 Ayat (5) p.68 tidak dimasukkan karena locator salah; lihat `../SOURCE_REVIEW_HOLDS.md`.
- `penjelasan_uu2023_p256-263_pasals72-85-92_v1.json`: 7 unit pada pp.256–263—Pasal 72 Ayat (2)–(4), Pasal 73 Ayat (5) fragment-2, Pasal 82 Ayat (2)–(3), dan Pasal 85 Ayat (5) fragment-2. Empat ID lain pada cluster terkait ditahan karena label ayat/span salah atau page marker; lihat `../SOURCE_REVIEW_HOLDS.md`.
- `penjelasan_uu2023_p289-292_pasals258-278_v1.json`: 4 unit pada pp.289–292—Pasal 258 Ayat (2)–(3), Pasal 261 Ayat (2), dan Pasal 278 Ayat (3). Target Pasal 257 Ayat (5) di p.289 ditahan karena label sumber yang ditunjuk adalah Ayat (2); lihat `../SOURCE_REVIEW_HOLDS.md`.
- `penjelasan_uu2023_p313-317_pasals426-428-449_v1.json`: 3 unit—Pasal 426 Ayat (2) dan Pasal 428 Ayat (2) pada p.313, serta Pasal 449 Ayat (2) pada p.317. Teks dan label diverifikasi visual. Target normatif Pasal 426 Ayat (2) tidak ada dalam ledger; text review berstatus `verified_source`, tetapi mapping tetap `needs_review`.
- `penjelasan_uu2023_p240-p270_pasals2-3-127-128_v1.json`: 4 unit pada pp.240 dan 270. Pasal 127 Ayat (2) source-verified, tetapi target normatifnya belum ada; mapping tetap `needs_review`.
- `penjelasan_uu2023_p332_pasals520-521_v1.json`: 3 unit pada p.332; koreksi OCR diverifikasi terhadap gambar dan bukti di-hash.
- `penjelasan_uu2023_p271-281_pasals133-190-196-199_v1.json`: 4 unit pada pp.271, 278, dan 280; span boundary dan koreksi OCR tercatat per unit.
- `penjelasan_uu2023_p296-p307_pasals303-387_v1.json`: 2 unit pada pp.296 dan 307; kutip sumber dan batas unit diverifikasi.
- `penjelasan_uu2023_p245-p254-p319-p325_v1.json`: 4 unit pada pp.245, 254, 319-320, dan 325. Pasal 66 Ayat (2) source-verified, tetapi target normatifnya belum ada. Span Pasal 458 Ayat (3) dipersempit ke p.319; p.320 tersimpan sebagai bukti batas.
- `boundary_p308_pasals392-400_v1.json`: 10 penjelasan Pasal 392–400 pada p.308; koreksi OCR dan batas Pasal 400 dicatat.
- `agreement_p274_pasals148-161_v1.json`: 14 penjelasan “Cukup jelas.” Pasal 148–161 pada p.274, dicocokkan terhadap satu citra halaman.
- `agreement_p275_pasals162-175_v1.json`: 14 penjelasan Pasal 162–175 pada p.275. Pasal 175 dibersihkan dari spillover header/nomor halaman p.276 setelah pemeriksaan citra p.275–276; locator dipersempit ke p.275.
- `agreement_p276_pasals176-186_v1.json`: 11 penjelasan pada p.276; OCR Pasal 180 “Cukup je1as.” dikoreksi dari citra.
- `agreement_p268_pasals112-116_v1.json`: 13 unit pada p.268; Huruf d Pasal 113 dan Huruf g memuat koreksi OCR.
- `agreement_p273_pasals138-147_v1.json`: 13 unit pada p.273; dua penjelasan panjang Pasal 139 dan Pasal 140 Huruf b dicocokkan lengkap.
- `agreement_p330-331_pasals502-518_v1.json`: 22 unit pp.330–331; koreksi teks Pasal 503, 505, 506, 512 Huruf a dan spillover Pasal 508. Pasal 501 tetap di antrean karena unit lengkapnya dimulai p.329.
- `boundary_p338-340_pasals559-579_v1.json`: 23 unit pp.338–340; locator Pasal 567 dan Pasal 579 Ayat (2) dipersempit, Pasal 577 dicocokkan lintas halaman.
- `boundary_p341-343_pasals580-611_v1.json`: 35 unit pp.341–343; locator Pasal 590 dipersempit dan cue Pasal 612 dikeluarkan dari Pasal 611.
- `agreement_p344_pasals612-621_v1.json`: 10 unit p.344; koreksi “ancaman” pada Pasal 613 dan transkripsi Pasal 620.

Setiap batch menyimpan hash teks sebelum perubahan, teks hasil transkripsi, halaman/line locator, halaman scope semula, halaman sumber aktual, hash PDF, hash citra PNG, dan temuan. Citra 200 dpi disimpan di `../source_review_images/`; halaman p.68 UU 1/2026 disimpan pada 400 dpi untuk pemeriksaan locator.

Snapshot antrean setiap batch harus memakai nama baru yang belum ada. `register_source_review_batch.py` sekarang menolak nama snapshot atau manifest yang sudah ada sebelum mengubah ledger. Satu batch p.267 memakai ulang nama snapshot 1.686 unit; riwayat itu direkonstruksi dengan hash queue yang cocok dan dicatat pada `../SNAPSHOT_RECOVERY.md`. Jangan mengedit batch yang sudah diregistrasikan; catat koreksi provenance dalam addendum terpisah.

## Registrasi dan validasi

Dari root repository, batch yang belum pernah diterapkan didaftarkan dengan:

```powershell
python scripts/register_source_review_batch.py --root . --batch audit/full_corpus_v1/source_review_batches/<batch>.json
python scripts/validate_full_corpus_audit.py --root .
python scripts/validate_curated.py
```


## Iterasi terbaru — 14 Desember 2026

- `agreement_uu2023_p263_pasals87-92_v1.json`: 12 penjelasan; koreksi OCR “Harla” menjadi “Harta”.
- `agreement_uu2023_p262_pasals85-86_v1.json`: 11 penjelasan; Pasal 85 Ayat (6) tidak direview karena sumber aslinya p.261, di luar scope beku.
- `agreement_uu2023_p283-284_pasals221-232_v1.json`: 12 penjelasan; Pasal 221 dipersempit ke p.283 setelah p.284 terbukti hanya header/marker dan Pasal 222.
- `agreement_uu2023_p294-295_pasals291-302_v1.json`: 12 penjelasan; Pasal 291 dipersempit ke p.294, OCR Pasal 292/294/297/300/302 dibetulkan.
- `agreement_uu2023_p297-298_pasals318-327_v1.json`: 12 penjelasan; Pasal 318 dipersempit ke p.297 dan OCR Pasal 318/323/325 dibetulkan.
- `agreement_uu2023_p299-301_pasals336-342_v1.json`: 12 penjelasan; Pasal 336 Huruf d dan Pasal 342 Ayat (1) dipersempit dari spillover halaman.
- `agreement_uu2023_p321-323_pasals466-473_v1.json`: 13 penjelasan. Pemeriksaan validator menemukan locator baris batch memakai urutan OCR, bukan nomor baris PyMuPDF. Errata 13 span ada di `../source_review_addenda/locator_lines_321-322_erratum_v1.json` dan `../source_review_locator_addenda.jsonl`; batch sumber asli tidak diubah.


Registrar memeriksa hash PDF dan citra, keanggotaan scope beku, status awal, hash teks sebelum perubahan, serta keterkaitan halaman dan span. Ia menolak batch duplikat atau stale; mempertahankan `raw_text`/`raw_source_spans`; memperbarui teks curated, status, halaman dan `source_spans`; lalu menambah source-review, correction, visual-finding, antrean terkini, manifest, dan snapshot antrean. Tidak ada promosi `machine_agreement`.

Semua batch hingga checkpoint 14 Desember terbaru mencatat 373 review sumber (30 pasal, 343 penjelasan). Review di batch ini single-pass oleh assistant visual; `second_reviewer` bernilai `not_performed`. `verified_source` merekam kecocokan teks dengan PDF versi sumber, bukan tinjauan hukum atas keberlakuan norma. Validator kurasi menguji struktur/span dan menerapkan errata locator append-only, sedangkan validator full-corpus (93 pemeriksaan) menguji rekonsiliasi/hash serta addenda; keduanya tidak menggantikan review independen atau acceptance gate.
