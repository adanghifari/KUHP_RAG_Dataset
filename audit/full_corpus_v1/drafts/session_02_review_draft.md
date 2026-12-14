# Draft hasil review sumber — Sesi 2

**Draft saja:** belum didaftarkan dan tidak mengubah ledger atau antrean. Pemeriksaan teks sumber ini bukan penilaian keberlakuan hukum atau kesiapan RAG.

## Cakupan dan bukti

- Worklist: audit/full_corpus_v1/work_assignments_4_sessions_v1/session_02.jsonl; 337 ID; SHA-256 cocok dengan manifest: c6b881e47b3f44c342a00b28e5eb9d7732fdde976d638d48cfbae64d10979508.
- PDF sumber SHA-256: 975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0; checkout aktif experiment/tesseract-ind-pilot pada 1745c3a588966dce86b5d166ebbb25139e43eea8, sama dengan ref lokal origin/main. Branch lokal bernama main tertinggal 11 commit dan tidak dipakai.
- Queue SHA-256 saat draft: 83a5929755c85e40912c2e3e521f5af0cdcfe1c7b2091fdd1459bb851f27500c; snapshot baru tidak dibuat.
- Citra bukti tersedia dan di-hash: 122 halaman.
- Hasil: {'proposed_correction': 206, 'confirmed_match': 131, 'hold_unresolved': 0, 'pending_visual_review': 0}.
- Citra dipakai sebagai bukti; OCR hanya sebagai locator. JSON memuat teks sebelum, hash teks, locator, hash citra, dan diff per unit.

## Hold / belum tuntas

Tidak ada lagi unit berstatus `hold_unresolved` atau `pending_visual_review`. Record lain yang belum memiliki transkripsi/bukti lengkap tetap belum siap registrasi.


## Rincian per unit

| # | unit_id | halaman PDF | hasil | koreksi / temuan |
|---:|---|---:|---|---|
| 1 | UU-1-2023:pasal-392 | 134 | proposed_correction | text: (21 -> (2) |
| 2 | UU-1-2023:pasal-393 | 134, 135 | proposed_correction | text: (21 -> (2) |
| 3 | UU-1-2023:pasal-395 | 135, 136 | proposed_correction | text: (21) -> (2); text: kategori M -> kategori VI; text: keterangaa -> keterangan |
| 4 | UU-1-2023:pasal-396 | 136 | confirmed_match | Teks dan batas cocok pada citra. |
| 5 | UU-1-2023:pasal-397 | 136 | confirmed_match | Teks dan batas cocok pada citra. |
| 6 | UU-1-2023:pasal-398 | 136, 137 | proposed_correction | text: (21 -> (2) |
| 7 | UU-1-2023:pasal-399 | 137 | confirmed_match | Teks dan batas cocok pada citra. |
| 8 | UU-1-2023:pasal-400 | 137, 138 | proposed_correction | text: BAB XIV/footer spill -> remove; pdf_pages: [137, 138] -> [137] |
| 9 | UU-1-2023:pasal-401 | 138 | confirmed_match | Teks dan batas cocok pada citra. |
| 10 | UU-1-2023:pasal-402 | 138 | proposed_correction | text: (21 -> (2); text: (l) -> (1) |
| 11 | UU-1-2023:pasal-403 | 138 | confirmed_match | Teks dan batas cocok pada citra. |
| 12 | UU-1-2023:pasal-404 | 138, 139 | proposed_correction | text: footer OCR after sentence -> remove; pdf_pages: [138, 139] -> [138] |
| 13 | UU-1-2023:pasal-405 | 139 | proposed_correction | text: following BAB/Bagian heading -> remove |
| 14 | UU-1-2023:pasal-406 | 139 | confirmed_match | Teks dan batas cocok pada citra. |
| 15 | UU-1-2023:pasal-407 | 139, 140 | proposed_correction | text: ayat label/order scrambled -> place (2) before its paragraph |
| 16 | UU-1-2023:pasal-408 | 140 | confirmed_match | Teks dan batas cocok pada citra. |
| 17 | UU-1-2023:pasal-409 | 140 | confirmed_match | Teks dan batas cocok pada citra. |
| 18 | UU-1-2023:pasal-410 | 140 | proposed_correction | text: (21 -> (2); text: (l) -> (1); text: Pasal 4O9 -> Pasal 409 |
| 19 | UU-1-2023:pasal-411 | 140, 141 | proposed_correction | text: (21 -> (2); text: (l2l -> (2); text: lagi -> bagi |
| 20 | UU-1-2023:pasal-412 | 141 | proposed_correction | text: (21 -> (2); text: Orang Ttra -> Orang Tua; text: ayat(21 -> ayat (2) |
| 21 | UU-1-2023:pasal-413 | 141, 142 | proposed_correction | text: heading spill -> remove |
| 22 | UU-1-2023:pasal-414 | 142 | proposed_correction | text: memalsa -> memaksa |
| 23 | UU-1-2023:pasal-415 | 142 | proposed_correction | text: seseor�rng -> seseorang |
| 24 | UU-1-2023:pasal-416 | 142, 143 | proposed_correction | text: (l) -> (1); text: (121 -> (2); text: footer -> remove |
| 25 | UU-1-2023:pasal-417 | 143 | proposed_correction | text: hadiah menyalahgunakan -> hadiah, menyalahgunakan; text: full sentence transcribed from p.143 -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 26 | UU-1-2023:pasal-418 | 143 | proposed_correction | text: (21 -> (2); text: heading spill -> remove |
| 27 | UU-1-2023:pasal-419 | 143, 144 | confirmed_match | Teks dan batas cocok pada citra. |
| 28 | UU-1-2023:pasal-420 | 144 | confirmed_match | Teks dan batas cocok pada citra. |
| 29 | UU-1-2023:pasal-421 | 144 | proposed_correction | text: l/3 -> 1/3 |
| 30 | UU-1-2023:pasal-422 | 144 | confirmed_match | Teks dan batas cocok pada citra. |
| 31 | UU-1-2023:pasal-423 | 144 | proposed_correction | text: section heading -> remove |
| 32 | UU-1-2023:pasal-424 | 144, 145 | proposed_correction | text: (21) -> (2); text: (41 -> (4); text: heading spill -> remove |
| 33 | UU-1-2023:pasal-425 | 145, 146 | proposed_correction | text: misplaced (2) label -> move before corresponding paragraph |
| 34 | UU-1-2023:pasal-426 | 146 | proposed_correction | text: OCR izin/ayat marker -> restore printed wording/label |
| 35 | UU-1-2023:pasal-427 | 146 | proposed_correction | text: BAB XVI spill -> remove |
| 36 | UU-1-2023:pasal-428 | 146, 147 | proposed_correction | text: (21 -> (2); text: ayal -> ayat; text: footer -> remove |
| 37 | UU-1-2023:pasal-429 | 147 | proposed_correction | text: tqjuh -> tujuh; text: (21 -> (2); text: I /3 -> 1/3 |
| 38 | UU-1-2023:pasal-430 | 147, 148 | proposed_correction | text: (l) -> (1) |
| 39 | UU-1-2023:pasal-431 | 148 | confirmed_match | Teks dan batas cocok pada citra. |
| 40 | UU-1-2023:pasal-432 | 148 | proposed_correction | text: BAB XVII spill -> remove |
| 41 | UU-1-2023:pasal-433 | 148, 149 | proposed_correction | text: I (satu) -> 1 (satu); text: Bagian heading -> remove |
| 42 | UU-1-2023:pasal-434 | 149 | proposed_correction | text: (l) -> (1); text: broken spacing -> normalize |
| 43 | UU-1-2023:pasal-435 | 149, 150 | proposed_correction | text: Iitnah/frtnah -> fitnah; text: heading -> remove |
| 44 | UU-1-2023:pasal-436 | 150 | proposed_correction | text: heading spill -> remove |
| 45 | UU-1-2023:pasal-437 | 150 | proposed_correction | text: (21 -> (2); text: litnah -> fitnah; text: heading -> remove |
| 46 | UU-1-2023:pasal-438 | 150, 151 | proposed_correction | text: footer/header OCR -> remove |
| 47 | UU-1-2023:pasal-439 | 151 | proposed_correction | text: (41 -> (4); text: heading -> remove |
| 48 | UU-1-2023:pasal-440 | 151 | proposed_correction | text: sebagairnana -> sebagaimana |
| 49 | UU-1-2023:pasal-441 | 151, 152 | proposed_correction | text: I /3 -> 1/3; text: heading -> remove |
| 50 | UU-1-2023:pasal-442 | 152 | proposed_correction | text: BAB XVIII spill -> remove |
| 51 | UU-1-2023:pasal-443 | 152 | confirmed_match | Teks dan batas cocok pada citra. |
| 52 | UU-1-2023:pasal-444 | 152 | proposed_correction | text: (21 -> (2) |
| 53 | UU-1-2023:pasal-445 | 152, 153 | proposed_correction | text: footer/header spill -> remove |
| 54 | UU-1-2023:pasal-446 | 153 | proposed_correction | text: (21 -> (2); text: (41 -> (4); text: tqjuh -> tujuh |
| 55 | UU-1-2023:pasal-447 | 153, 154 | confirmed_match | Teks dan batas cocok pada citra. |
| 56 | UU-1-2023:pasal-448 | 154 | proposed_correction | text: ancarnan -> ancaman; text: (21 -> (2) |
| 57 | UU-1-2023:pasal-449 | 154, 155 | proposed_correction | text: missing mengakibatkan in Huruf b -> insert; text: (21 -> (2) |
| 58 | UU-1-2023:pasal-450 | 155 | proposed_correction | text: menempatlan -> menempatkan |
| 59 | UU-1-2023:pasal-451 | 155 | proposed_correction | text: following section headings -> remove |
| 60 | UU-1-2023:pasal-452 | 155, 156 | proposed_correction | text: footer/heading -> remove; text: (21 -> (2) |
| 61 | UU-1-2023:pasal-453 | 156 | proposed_correction | text: (l) -> (1); text: (21 -> (2); text: tqluh -> tujuh |
| 62 | UU-1-2023:pasal-454 | 156, 157 | proposed_correction | text: Orang T.ra -> Orang Tua; text: persetql'uan -> persetujuan; text: tqiuh -> tujuh |
| 63 | UU-1-2023:pasal-455 | 157 | proposed_correction | text: (l) -> (1); text: (21 -> (2); text: dimalsud -> dimaksud |
| 64 | UU-1-2023:pasal-456 | 157, 158 | proposed_correction | text: footer/BAB XX spill -> remove |
| 65 | UU-1-2023:pasal-457 | 158 | proposed_correction | text: BAB XXI spill -> remove |
| 66 | UU-1-2023:pasal-458 | 158, 159 | proposed_correction | text: footer/heading -> remove; text: (21 -> (2); text: broken fraction -> 1/3 |
| 67 | UU-1-2023:pasal-459 | 159 | proposed_correction | text: 2O -> 20 |
| 68 | UU-1-2023:pasal-460 | 159 | proposed_correction | text: tqluh -> tujuh; text: (21 -> (2) |
| 69 | UU-1-2023:pasal-461 | 159, 160 | proposed_correction | text: footer -160- -> remove |
| 70 | UU-1-2023:pasal-462 | 160 | proposed_correction | text: sarErna -> sarana |
| 71 | UU-1-2023:pasal-463 | 160 | proposed_correction | text: (21 -> (2); text: kedamratan -> kedaruratan |
| 72 | UU-1-2023:pasal-464 | 160, 161 | proposed_correction | text: persetqjuan -> persetujuan; text: duplicate (1) before Ayat (2) -> remove |
| 73 | UU-1-2023:pasal-465 | 161 | proposed_correction | text: BAB/Bagian/Pasal 466 cue -> remove; text: l/3 -> 1/3 |
| 74 | UU-1-2023:pasal-466 | 161, 162 | proposed_correction | text: (21 -> (2); text: (l) -> (1); text: tqjuh -> tujuh |
| 75 | UU-1-2023:pasal-467 | 162 | proposed_correction | text: (21 -> (2); text: tqjuh -> tujuh |
| 76 | UU-1-2023:pasal-468 | 162 | proposed_correction | text: (l) -> (1); text: (21 -> (2); text: restore missing Ayat (2) opening from p.162 -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 77 | UU-1-2023:pasal-469 | 162 | proposed_correction | text: Ayat (2) scrambled -> restore source wording/order from p.162 |
| 78 | UU-1-2023:pasal-470 | 162, 163 | proposed_correction | text: footer/page marker -> remove |
| 79 | UU-1-2023:pasal-471 | 163 | proposed_correction | text: (l) -> (1); text: 47O -> 470; text: (21 -> (2); text: sslagaimana -> sebagaimana |
| 80 | UU-1-2023:pasal-472 | 163 | proposed_correction | text: masing masing -> masing-masing; text: heading -> remove |
| 81 | UU-1-2023:pasal-473 | 163, 164, 165 | proposed_correction | text: missing menyalahgunakan/menggerakkannya in Huruf d -> lihat finding; transkripsi koreksi lengkap diperlukan; text: Ayat (4)-(9) OCR order needs full transcription -> lihat finding; transkripsi koreksi lengkap diperlukan; text: BAB XXIII spill -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 82 | UU-1-2023:pasal-474 | 165, 166 | confirmed_match | Teks dan batas cocok pada citra. |
| 83 | UU-1-2023:pasal-477 | 166, 167 | confirmed_match | Teks dan batas cocok pada citra. |
| 84 | UU-1-2023:pasal-479 | 167, 168 | confirmed_match | Teks dan batas cocok pada citra. |
| 85 | UU-1-2023:pasal-480 | 168 | confirmed_match | Teks dan batas cocok pada citra. |
| 86 | UU-1-2023:pasal-481 | 168, 169 | proposed_correction | text: PasaT479 -> Pasal 479; text: BAB XXV -> remove |
| 87 | UU-1-2023:pasal-482 | 169 | proposed_correction | text: (l) -> (1); text: (21 -> (2) |
| 88 | UU-1-2023:pasal-483 | 169, 170 | proposed_correction | text: ancarnan -> ancaman; text: sebag'an -> sebagian; text: (21 -> (2) |
| 89 | UU-1-2023:pasal-488 | 171 | confirmed_match | Teks dan batas cocok pada citra. |
| 90 | UU-1-2023:pasal-489 | 171 | proposed_correction | text: Da1am -> Dalam; text: Pasa1 -> Pasal |
| 91 | UU-1-2023:pasal-490 | 171 | proposed_correction | text: bagr -> bagi |
| 92 | UU-1-2023:pasal-491 | 171, 172 | proposed_correction | text: ayat labels malformed -> restore; text: BAB XXVII spill -> remove |
| 93 | UU-1-2023:pasal-496 | 173 | proposed_correction | text: I (satu) -> 1 (satu) |
| 94 | UU-1-2023:pasal-497 | 173 | confirmed_match | Teks dan batas cocok pada citra. |
| 95 | UU-1-2023:pasal-498 | 173 | confirmed_match | Teks dan batas cocok pada citra. |
| 96 | UU-1-2023:pasal-499 | 173, 174 | proposed_correction | text: missing menenggelamkan, in Huruf b -> insert; text: Kapa1 -> Kapal |
| 97 | UU-1-2023:pasal-500 | 174 | confirmed_match | Teks dan batas cocok pada citra. |
| 98 | UU-1-2023:pasal-501 | 174 | confirmed_match | Teks dan batas cocok pada citra. |
| 99 | UU-1-2023:pasal-502 | 174, 175 | proposed_correction | text: menggunalan -> menggunakan |
| 100 | UU-1-2023:pasal-503 | 175 | proposed_correction | text: (21 -> (2); text: tqfuh -> tujuh |
| 101 | UU-1-2023:pasal-504 | 175, 176 | confirmed_match | Teks dan batas cocok pada citra. |
| 102 | UU-1-2023:pasal-505 | 176 | confirmed_match | Teks dan batas cocok pada citra. |
| 103 | UU-1-2023:pasal-506 | 176 | proposed_correction | text: mengr:ntungkan -> menguntungkan; text: or�rng -> orang |
| 104 | UU-1-2023:pasal-507 | 176 | proposed_correction | text: missing memengaruhi after perseroan, -> insert |
| 105 | UU-1-2023:pasal-508 | 176 | confirmed_match | Teks dan batas cocok pada citra. |
| 106 | UU-1-2023:pasal-509 | 176, 177 | proposed_correction | text: footer/page marker -> remove |
| 107 | UU-1-2023:pasal-510 | 177 | proposed_correction | text: bagr -> bagi; text: BAB XXVIII spill -> remove |
| 108 | UU-1-2023:pasal-511 | 177, 178 | proposed_correction | text: duplicate partial c. tidak at page break -> remove; text: I (satu) -> 1 (satu) |
| 109 | UU-1-2023:pasal-512 | 178 | confirmed_match | Teks dan batas cocok pada citra. |
| 110 | UU-1-2023:pasal-513 | 178 | confirmed_match | Teks dan batas cocok pada citra. |
| 111 | UU-1-2023:pasal-514 | 178, 179 | confirmed_match | Teks dan batas cocok pada citra. |
| 112 | UU-1-2023:pasal-515 | 179 | proposed_correction | text: kreditumya -> krediturnya; text: heading -> remove |
| 113 | UU-1-2023:pasal-516 | 179, 180 | proposed_correction | text: footer/page number/next-unit cue -> remove; text: unit spans pp.179-180 -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 114 | UU-1-2023:pasal-517 | 180 | proposed_correction | text: dimalsud -> dimaksud |
| 115 | UU-1-2023:pasal-518 | 180 | proposed_correction | text: Bagian heading -> remove |
| 116 | UU-1-2023:pasal-519 | 180, 181 | proposed_correction | text: persetqiuan -> persetujuan; text: menyetqjui -> menyetujui; text: Bagran -> Bagian |
| 117 | UU-1-2023:pasal-520 | 181, 182 | proposed_correction | text: (21 -> (2); text: Bab XXIX/Bagian spill -> remove |
| 118 | UU-1-2023:pasal-521 | 182 | proposed_correction | text: section heading spill -> remove; text: preserve printed phrase Barang yang gedung atau seluruhnya milik orang -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 119 | UU-1-2023:pasal-522 | 182 | proposed_correction | text: pa-ling -> paling |
| 120 | UU-1-2023:pasal-523 | 182, 183 | proposed_correction | text: restore menghancurkan atau membuat tidak dapat dipakai -> lihat finding; transkripsi koreksi lengkap diperlukan; text: do not add absent merusak -> lihat finding; transkripsi koreksi lengkap diperlukan; pdf_pages: [182, 183] -> [182] |
| 121 | UU-1-2023:pasal-524 | 183 | confirmed_match | Teks dan batas cocok pada citra. |
| 122 | UU-1-2023:pasal-525 | 183 | proposed_correction | text: missing menghancurkan after secara melawan hukum -> insert |
| 123 | UU-1-2023:pasal-526 | 183 | proposed_correction | text: BAB XXX/Bagian Kesatu spill -> remove |
| 124 | UU-1-2023:pasal-527 | 183 | confirmed_match | Teks dan batas cocok pada citra. |
| 125 | UU-1-2023:pasal-528 | 183, 184 | proposed_correction | text: (21 -> (2); text: (l) -> (1); text: tqfuh -> tujuh; text: footer -> remove |
| 126 | UU-1-2023:pasal-529 | 184 | confirmed_match | Teks dan batas cocok pada citra. |
| 127 | UU-1-2023:pasal-530 | 184 | proposed_correction | text: frsik -> fisik; text: orzrng -> orang |
| 128 | UU-1-2023:pasal-531 | 184, 185 | proposed_correction | text: footer OCR -> remove; text: (21 -> (2) |
| 129 | UU-1-2023:pasal-532 | 185 | proposed_correction | text: (21 -> (2) in both occurrences |
| 130 | UU-1-2023:pasal-533 | 185, 186 | proposed_correction | text: kmbaga -> Lembaga; text: I(satu) -> 1 (satu); text: extraneous atau before memperlihatkan -> remove |
| 131 | UU-1-2023:pasal-534 | 186 | confirmed_match | Teks dan batas cocok pada citra. |
| 132 | UU-1-2023:pasal-535 | 186 | proposed_correction | text: atari -> atau |
| 133 | UU-1-2023:pasal-536 | 186, 187 | proposed_correction | text: malformed list label -> b. |
| 134 | UU-1-2023:pasal-537 | 187 | confirmed_match | Teks dan batas cocok pada citra. |
| 135 | UU-1-2023:pasal-538 | 187 | confirmed_match | Teks dan batas cocok pada citra. |
| 136 | UU-1-2023:pasal-539 | 187, 188 | proposed_correction | text: (21 -> (2); text: footer -> remove; pdf_pages: [187, 188] -> [187] |
| 137 | UU-1-2023:pasal-540 | 188 | proposed_correction | text: I(satu) -> 1 (satu) |
| 138 | UU-1-2023:pasal-541 | 188 | proposed_correction | text: BAB XXXI/Bagian spill -> remove |
| 139 | UU-1-2023:pasal-542 | 188 | confirmed_match | Teks dan batas cocok pada citra. |
| 140 | UU-1-2023:pasal-543 | 188, 189 | proposed_correction | text: (21 -> (2) |
| 141 | UU-1-2023:pasal-544 | 189 | proposed_correction | text: 2O -> 20 |
| 142 | UU-1-2023:pasal-545 | 189 | proposed_correction | text: Nalhoda -> Nakhoda |
| 143 | UU-1-2023:pasal-546 | 189, 190 | proposed_correction | text: (21 -> (2) |
| 144 | UU-1-2023:pasal-547 | 190 | confirmed_match | Teks dan batas cocok pada citra. |
| 145 | UU-1-2023:pasal-548 | 190 | proposed_correction | text: Bagian heading spill -> remove |
| 146 | UU-1-2023:pasal-549 | 190 | confirmed_match | Teks dan batas cocok pada citra. |
| 147 | UU-1-2023:pasal-550 | 190 | confirmed_match | Teks dan batas cocok pada citra. |
| 148 | UU-1-2023:pasal-551 | 190, 191 | proposed_correction | text: sebenarnyajika -> sebenarnya jika; text: malformed b label -> b. |
| 149 | UU-1-2023:pasal-552 | 191 | proposed_correction | text: Bagian Ketiga/Ikpal spill -> remove |
| 150 | UU-1-2023:pasal-553 | 191, 192 | proposed_correction | text: lkpal -> Kapal; text: (21 -> (2); text: footer -> remove |
| 151 | UU-1-2023:pasal-554 | 192 | proposed_correction | text: restore (1)/(2) labels -> lihat finding; transkripsi koreksi lengkap diperlukan; text: tqiuh -> tujuh |
| 152 | UU-1-2023:pasal-555 | 192 | confirmed_match | Teks dan batas cocok pada citra. |
| 153 | UU-1-2023:pasal-556 | 192, 193 | proposed_correction | text: (21 -> (2); text: tedadi -> terjadi |
| 154 | UU-1-2023:pasal-557 | 193 | proposed_correction | text: Bagian Keempat heading -> remove |
| 155 | UU-1-2023:pasal-558 | 193 | proposed_correction | text: cara:. a. -> dengan cara: a. |
| 156 | UU-1-2023:pasal-559 | 193 | confirmed_match | Teks dan batas cocok pada citra. |
| 157 | UU-1-2023:pasal-560 | 193, 194 | proposed_correction | text: footer -> remove; pdf_pages: [193, 194] -> [193] |
| 158 | UU-1-2023:pasal-561 | 194 | confirmed_match | Teks dan batas cocok pada citra. |
| 159 | UU-1-2023:pasal-562 | 194 | proposed_correction | text: (l) -> (1) |
| 160 | UU-1-2023:pasal-563 | 194 | confirmed_match | Teks dan batas cocok pada citra. |
| 161 | UU-1-2023:pasal-564 | 194, 195 | proposed_correction | text: terpalsa -> terpaksa; text: footer -> remove; pdf_pages: [194, 195] -> [194] |
| 162 | UU-1-2023:pasal-565 | 195 | confirmed_match | Teks dan batas cocok pada citra. |
| 163 | UU-1-2023:pasal-566 | 195 | proposed_correction | text: I(satu) -> 1 (satu) |
| 164 | UU-1-2023:pasal-567 | 195 | confirmed_match | Teks dan batas cocok pada citra. |
| 165 | UU-1-2023:pasal-568 | 195 | proposed_correction | text: kategori IIL -> kategori II. |
| 166 | UU-1-2023:pasal-569 | 195, 196 | proposed_correction | text: (21 -> (2); text: kategori IL -> kategori II; text: footer/Bagian spill -> remove |
| 167 | UU-1-2023:pasal-570 | 196 | proposed_correction | text: yErng -> yang; text: heading -> remove |
| 168 | UU-1-2023:pasal-571 | 196 | proposed_correction | text: I(satu) -> 1 (satu) |
| 169 | UU-1-2023:pasal-572 | 196, 197 | proposed_correction | text: Bagian Ketujuh spill -> remove; pdf_pages: [196, 197] -> [196] |
| 170 | UU-1-2023:pasal-573 | 197 | confirmed_match | Teks dan batas cocok pada citra. |
| 171 | UU-1-2023:pasal-574 | 197 | proposed_correction | text: (21 -> (2); text: pernndang-undangan -> perundang-undangan; text: BAB XXXII spill -> remove |
| 172 | UU-1-2023:pasal-575 | 197, 198 | proposed_correction | text: tqiuh -> tujuh; text: footer -> remove |
| 173 | UU-1-2023:pasal-576 | 198 | proposed_correction | text: (21 -> (2) |
| 174 | UU-1-2023:pasal-577 | 198, 199 | proposed_correction | text: (l) -> (1); text: l2l -> (2); text: tqiuh -> tujuh |
| 175 | UU-1-2023:pasal-578 | 199 | proposed_correction | text: (21 -> (2); text: (41 -> (4); text: heading -> remove |
| 176 | UU-1-2023:pasal-579 | 199, 200 | proposed_correction | text: missing mengendalikan after menguasai atau -> insert; text: (21 -> (2) |
| 177 | UU-1-2023:pasal-580 | 200 | proposed_correction | text: (21 -> (2); text: restore pidana in pidana penjara seumur hidup -> lihat finding; transkripsi koreksi lengkap diperlukan; text: heading -> remove |
| 178 | UU-1-2023:pasal-581 | 200 | confirmed_match | Teks dan batas cocok pada citra. |
| 179 | UU-1-2023:pasal-582 | 200, 201 | confirmed_match | Teks dan batas cocok pada citra. |
| 180 | UU-1-2023:pasal-583 | 201 | confirmed_match | Teks dan batas cocok pada citra. |
| 181 | UU-1-2023:pasal-584 | 201 | confirmed_match | Teks dan batas cocok pada citra. |
| 182 | UU-1-2023:pasal-585 | 201 | confirmed_match | Teks dan batas cocok pada citra. |
| 183 | UU-1-2023:pasal-586 | 201, 202 | confirmed_match | Teks dan batas cocok pada citra. |
| 184 | UU-1-2023:pasal-587 | 202 | proposed_correction | text: yang dapat menghancurkan atau mengakibatkan kerusakan -> lihat finding; transkripsi koreksi lengkap diperlukan; text: y�rng -> yang |
| 185 | UU-1-2023:pasal-588 | 202 | proposed_correction | text: restore ayat labels (1)/(2) -> lihat finding; transkripsi koreksi lengkap diperlukan; text: I /3 -> 1/3 |
| 186 | UU-1-2023:pasal-589 | 202, 203 | proposed_correction | text: (21 -> (2); text: p.203 spill -> remove; pdf_pages: [202, 203] -> [202] |
| 187 | UU-1-2023:pasal-590 | 203 | proposed_correction | text: (l) -> (1); text: BAB XXXII heading -> remove |
| 188 | UU-1-2023:pasal-591 | 203, 204 | proposed_correction | text: footer/header cue -> remove |
| 189 | UU-1-2023:pasal-592 | 204 | proposed_correction | text: (21 -> (2) |
| 190 | UU-1-2023:pasal-593 | 204 | proposed_correction | text: Bagian Kedua heading -> remove |
| 191 | UU-1-2023:pasal-594 | 204, 205 | proposed_correction | text: orang yEmg -> orang yang; text: labels -> a./b. |
| 192 | UU-1-2023:pasal-595 | 205 | confirmed_match | Teks dan batas cocok pada citra. |
| 193 | UU-1-2023:pasal-596 | 205 | proposed_correction | text: BAB XXXIV heading -> remove |
| 194 | UU-1-2023:pasal-597 | 205, 206 | proposed_correction | text: (21 -> (2); text: footer/headings -> remove |
| 195 | UU-1-2023:pasal-598 | 206 | proposed_correction | text: sslagian -> sebagian |
| 196 | UU-1-2023:pasal-599 | 206, 207 | proposed_correction | text: b"gian -> bagian; text: penghila.ngan -> penghilangan; text: Bagian heading -> remove |
| 197 | UU-1-2023:pasal-600 | 207, 208 | proposed_correction | text: orErng -> orang; text: mengalibatkan -> mengakibatkan; text: Pasal 601 cue -> remove; pdf_pages: [207, 208] -> [207] |
| 198 | UU-1-2023:pasal-601 | 208 | confirmed_match | Teks dan batas cocok pada citra. |
| 199 | UU-1-2023:pasal-602 | 208 | confirmed_match | Teks dan batas cocok pada citra. |
| 200 | UU-1-2023:pasal-603 | 208, 209 | proposed_correction | text: menrgikan -> merugikan; text: Pasal 604 cue -> remove; pdf_pages: [208, 209] -> [208] |
| 201 | UU-1-2023:pasal-604 | 209 | confirmed_match | Teks dan batas cocok pada citra. |
| 202 | UU-1-2023:pasal-605 | 209 | proposed_correction | text: Ayat (1)/(2) order damaged -> lihat finding; transkripsi koreksi lengkap diperlukan; text: restore full list and Ayat (2) from pp.209-210 -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 203 | UU-1-2023:pasal-606 | 209, 210 | proposed_correction | text: append complete Ayat (2) visible p.210 -> lihat finding; transkripsi koreksi lengkap diperlukan; text: candidate incomplete -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 204 | UU-1-2023:pasal-607 | 210, 211 | proposed_correction | Transkripsi lengkap ayat (1)-(3), daftar a-c/a-z; (21 menjadi (2), pe{udian menjadi perjudian; locator isi diperketat. |
| 205 | UU-1-2023:pasal-608 | 211, 212 | proposed_correction | text: Bagian Kelima heading -> remove; pdf_pages: [211, 212] -> [211] |
| 206 | UU-1-2023:pasal-609 | 212, 213 | proposed_correction | text: (21 -> (2); text: tqjuh -> tujuh; text: dirnaksud -> dimaksud; pdf_pages: [212, 213] -> [212] |
| 207 | UU-1-2023:pasal-610 | 213, 214 | proposed_correction | text: Pasal 611 cue -> remove; text: target ends p.213 -> lihat finding; transkripsi koreksi lengkap diperlukan; pdf_pages: [213, 214] -> [213] |
| 208 | UU-1-2023:pasal-611 | 214 | proposed_correction | text: Bagian Keenam heading -> remove |
| 209 | UU-1-2023:pasal-612 | 214 | proposed_correction | text: BAB XXXVI heading -> remove |
| 210 | UU-1-2023:pasal-613 | 214 | proposed_correction | text: heading spill -> remove; text: target ends p.214 -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 211 | UU-1-2023:pasal-614 | 214, 215 | proposed_correction | text: selunrh -> seluruh; text: malformed b/c/d labels -> b./c./d. |
| 212 | UU-1-2023:pasal-615 | 215, 216 | proposed_correction | text: (21 -> (2); text: footer -> remove |
| 213 | UU-1-2023:pasal-616 | 216 | confirmed_match | Teks dan batas cocok pada citra. |
| 214 | UU-1-2023:pasal-617 | 216 | confirmed_match | Teks dan batas cocok pada citra. |
| 215 | UU-1-2023:pasal-618 | 216 | confirmed_match | Teks dan batas cocok pada citra. |
| 216 | UU-1-2023:pasal-619 | 216, 217 | proposed_correction | text: Pasal 620 cue -> remove; pdf_pages: [216, 217] -> [216] |
| 217 | UU-1-2023:pasal-620 | 217 | confirmed_match | Teks dan batas cocok pada citra. |
| 218 | UU-1-2023:pasal-621 | 217 | confirmed_match | Teks dan batas cocok pada citra. |
| 219 | UU-1-2023:pasal-622 | 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228 | proposed_correction | Transkripsi lengkap ayat (1)-(21); pulihkan kata/frasa hilang, rujukan angka/ayat, urutan teks, dan buang sampah OCR. Lihat verified_text dan corrections di JSON. |
| 220 | UU-1-2023:penjelasan:umum | 230, 231, 232, 233, 234, 235, 236, 237, 238, 239 | proposed_correction | Transkripsi lengkap pengantar, daftar perubahan 1-10, Buku Kesatu 1-11, Buku Kedua 1-6, dan penutup; kata/frasa hilang, istilah asing, OCR, urutan teks, dan artefak halaman dikoreksi. Lihat verified_text dan corrections di JSON. |
| 221 | UU-1-2023:penjelasan:pasal-1:ayat-1 | 239 | proposed_correction | text: menenhrkan -> menentukan; text: merupa.kan -> merupakan; text: dilalrukan -> dilakukan |
| 222 | UU-1-2023:penjelasan:pasal-1:ayat-2 | 240 | proposed_correction | text: closing quote in “analogi” -> restore |
| 223 | UU-1-2023:penjelasan:pasal-2:ayat-1 | 240 | proposed_correction | text: masyarakaf -> masyarakat; text: melalrukan -> melakukan; text: tidak tertr:lis -> tidak tertulis |
| 224 | UU-1-2023:penjelasan:pasal-2:ayat-3 | 240 | confirmed_match | Teks dan batas cocok pada citra. |
| 225 | UU-1-2023:penjelasan:pasal-3:ayat-1 | 240 | confirmed_match | Teks dan batas cocok pada citra. |
| 226 | UU-1-2023:penjelasan:pasal-3:ayat-4 | 241 | confirmed_match | Teks dan batas cocok pada citra. |
| 227 | UU-1-2023:penjelasan:pasal-3:ayat-5 | 241 | confirmed_match | Teks dan batas cocok pada citra. |
| 228 | UU-1-2023:penjelasan:pasal-3:ayat-6 | 241 | confirmed_match | Teks dan batas cocok pada citra. |
| 229 | UU-1-2023:penjelasan:pasal-3:ayat-7 | 241 | proposed_correction | text: anczunan/ancarnan -> ancaman |
| 230 | UU-1-2023:penjelasan:pasal-4:huruf-a | 241 | confirmed_match | Teks dan batas cocok pada citra. |
| 231 | UU-1-2023:penjelasan:pasal-4:huruf-b | 241 | confirmed_match | Teks dan batas cocok pada citra. |
| 232 | UU-1-2023:penjelasan:pasal-4:huruf-c | 241 | confirmed_match | Teks dan batas cocok pada citra. |
| 233 | UU-1-2023:penjelasan:pasal-5 | 241, 242 | proposed_correction | text: yErng -> yang; text: pa.da -> pada; text: negara,.oleh -> negara, oleh; text: dilalnrkan -> dilakukan |
| 234 | UU-1-2023:penjelasan:pasal-6 | 242 | proposed_correction | text: mengandr:ng -> mengandung; text: intemasional -> internasional; text: misaleya -> misalnya |
| 235 | UU-1-2023:penjelasan:pasal-7 | 242 | proposed_correction | text: restore phrase visible p.242 beginning warga negara dari negara lain t -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 236 | UU-1-2023:penjelasan:pasal-8 | 242 | confirmed_match | Teks dan batas cocok pada citra. |
| 237 | UU-1-2023:penjelasan:pasal-9 | 242, 243 | proposed_correction | text: remove footer/adjacent Pasal 10 cue -> lihat finding; transkripsi koreksi lengkap diperlukan; text: target complete p.242 -> lihat finding; transkripsi koreksi lengkap diperlukan; pdf_pages: [242, 243] -> [242] |
| 238 | UU-1-2023:penjelasan:pasal-10 | 243 | proposed_correction | text: beke{anya -> bekerjanya; text: menyemprrnakan -> menyempurnakan |
| 239 | UU-1-2023:penjelasan:pasal-11 | 243 | proposed_correction | text: {isik -> fisik |
| 240 | UU-1-2023:penjelasan:pasal-12 | 243 | confirmed_match | Teks dan batas cocok pada citra. |
| 241 | UU-1-2023:penjelasan:pasal-13:ayat-1 | 243 | proposed_correction | text: dlfatutri -> dijatuhi |
| 242 | UU-1-2023:penjelasan:pasal-13:ayat-2 | 243 | confirmed_match | Teks dan batas cocok pada citra. |
| 243 | UU-1-2023:penjelasan:pasal-13:ayat-3 | 243 | confirmed_match | Teks dan batas cocok pada citra. |
| 244 | UU-1-2023:penjelasan:pasal-13:ayat-4 | 243 | confirmed_match | Teks dan batas cocok pada citra. |
| 245 | UU-1-2023:penjelasan:pasal-13:ayat-5 | 243 | confirmed_match | Teks dan batas cocok pada citra. |
| 246 | UU-1-2023:penjelasan:pasal-14 | 243 | confirmed_match | Teks dan batas cocok pada citra. |
| 247 | UU-1-2023:penjelasan:pasal-15:ayat-1 | 244 | proposed_correction | text: diljatuhi -> dijatuhi |
| 248 | UU-1-2023:penjelasan:pasal-15:ayat-2 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 249 | UU-1-2023:penjelasan:pasal-15:ayat-3 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 250 | UU-1-2023:penjelasan:pasal-15:ayat-4 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 251 | UU-1-2023:penjelasan:pasal-15:ayat-5 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 252 | UU-1-2023:penjelasan:pasal-16 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 253 | UU-1-2023:penjelasan:pasal-17 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 254 | UU-1-2023:penjelasan:pasal-18 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 255 | UU-1-2023:penjelasan:pasal-19 | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 256 | UU-1-2023:penjelasan:pasal-20:huruf-a | 244 | confirmed_match | Teks dan batas cocok pada citra. |
| 257 | UU-1-2023:penjelasan:pasal-20:huruf-b | 245 | proposed_correction | text: remote antrol -> remote control; text: disr.rruh -> disuruh |
| 258 | UU-1-2023:penjelasan:pasal-20:huruf-c | 245 | proposed_correction | text: turut serla -> turut serta; text: melalrukan -> melakukan; text: OCR sar... -> sama |
| 259 | UU-1-2023:penjelasan:pasal-20:huruf-d | 245 | proposed_correction | text: menggerald<an -> menggerakkan |
| 260 | UU-1-2023:penjelasan:pasal-21:ayat-1:huruf-a | 245 | proposed_correction | text: dilalrukan -> dilakukan |
| 261 | UU-1-2023:penjelasan:pasal-21:ayat-2 | 245 | confirmed_match | Teks dan batas cocok pada citra. |
| 262 | UU-1-2023:penjelasan:pasal-21:ayat-3 | 245, 246 | proposed_correction | text: remove Ayat (4)/footer spill -> lihat finding; transkripsi koreksi lengkap diperlukan; text: Ayat (3) ends p.245 -> lihat finding; transkripsi koreksi lengkap diperlukan; pdf_pages: [245, 246] -> [245] |
| 263 | UU-1-2023:penjelasan:pasal-21:ayat-5 | 246 | confirmed_match | Teks dan batas cocok pada citra. |
| 264 | UU-1-2023:penjelasan:pasal-22 | 246 | proposed_correction | text: meng.lami -> mengalami |
| 265 | UU-1-2023:penjelasan:pasal-23 | 246 | confirmed_match | Teks dan batas cocok pada citra. |
| 266 | UU-1-2023:penjelasan:pasal-24 | 246 | confirmed_match | Teks dan batas cocok pada citra. |
| 267 | UU-1-2023:penjelasan:pasal-25:ayat-1 | 246 | confirmed_match | Teks dan batas cocok pada citra. |
| 268 | UU-1-2023:penjelasan:pasal-25:ayat-2 | 246 | confirmed_match | Teks dan batas cocok pada citra. |
| 269 | UU-1-2023:penjelasan:pasal-25:ayat-3 | 246 | proposed_correction | text: remove Ayat (4) definition spill -> lihat finding; transkripsi koreksi lengkap diperlukan; text: separate unit -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 270 | UU-1-2023:penjelasan:pasal-26 | 246 | confirmed_match | Teks dan batas cocok pada citra. |
| 271 | UU-1-2023:penjelasan:pasal-27 | 246 | confirmed_match | Teks dan batas cocok pada citra. |
| 272 | UU-1-2023:penjelasan:pasal-28 | 246, 247 | proposed_correction | text: remove page-marker spill -> lihat finding; transkripsi koreksi lengkap diperlukan; text: target complete p.246 -> lihat finding; transkripsi koreksi lengkap diperlukan; pdf_pages: [246, 247] -> [246] |
| 273 | UU-1-2023:penjelasan:pasal-29 | 247 | confirmed_match | Teks dan batas cocok pada citra. |
| 274 | UU-1-2023:penjelasan:pasal-30 | 247 | confirmed_match | Teks dan batas cocok pada citra. |
| 275 | UU-1-2023:penjelasan:pasal-31 | 247 | confirmed_match | Teks dan batas cocok pada citra. |
| 276 | UU-1-2023:penjelasan:pasal-32 | 247 | proposed_correction | text: ketenhran -> ketentuan; text: bersilat -> bersifat |
| 277 | UU-1-2023:penjelasan:pasal-33 | 247 | proposed_correction | text: daruraf -> darurat; text: arftara -> antara; text: piJihan -> pilihan |
| 278 | UU-1-2023:penjelasan:pasal-34 | 247 | proposed_correction | text: ancarnan -> ancaman |
| 279 | UU-1-2023:penjelasan:pasal-35 | 247 | confirmed_match | Teks dan batas cocok pada citra. |
| 280 | UU-1-2023:penjelasan:pasal-36:ayat-1 | 248 | proposed_correction | text: kesalaha:r -> kesalahan |
| 281 | UU-1-2023:penjelasan:pasal-36:ayat-2 | 248 | proposed_correction | text: se'rap -> setiap; text: harrs -> harus; text: yaog -> yang; text: restore quoted list as printed p.248 -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 282 | UU-1-2023:penjelasan:pasal-37 | 248 | proposed_correction | text: pertanggungiawaban -> pertanggungjawaban; text: strbt liabilitgl -> strict liability |
| 283 | UU-1-2023:penjelasan:pasal-37:huruf-a | 248 | proposed_correction | text: pertanggungiawaban -> pertanggungjawaban; text: stnct liabilitgl -> strict liability |
| 284 | UU-1-2023:penjelasan:pasal-37:huruf-b | 248 | proposed_correction | text: pertanggungiawaban -> pertanggungjawaban; text: ubaious liabilitgl -> vicarious liability |
| 285 | UU-1-2023:penjelasan:pasal-38 | 248, 249 | proposed_correction | Transkripsi lengkap; anxiety, dan down syndrome, yang, menginsafi dikoreksi; artefak header dibuang; locator p.249 menjadi baris 4-10. |
| 286 | UU-1-2023:penjelasan:pasal-39 | 249 | confirmed_match | Teks dan batas cocok pada citra. |
| 287 | UU-1-2023:penjelasan:pasal-40 | 249 | proposed_correction | text: unhrk -> untuk; text: pertanggungiawabkan -> dipertanggungjawabkan; text: pen�rng�uxan -> penanganan; text: ketenhran -> ketentuan |
| 288 | UU-1-2023:penjelasan:pasal-41:huruf-a | 249 | confirmed_match | Teks dan batas cocok pada citra. |
| 289 | UU-1-2023:penjelasan:pasal-41:huruf-b | 249 | confirmed_match | Teks dan batas cocok pada citra. |
| 290 | UU-1-2023:penjelasan:pasal-42 | 250 | confirmed_match | Teks dan batas cocok pada citra. |
| 291 | UU-1-2023:penjelasan:pasal-42:huruf-a | 250 | proposed_correction | text: normalize quotations to printed source -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 292 | UU-1-2023:penjelasan:pasal-42:huruf-b | 250 | proposed_correction | text: restore after truncated pertim...: full source paragraph is given in J -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 293 | UU-1-2023:penjelasan:pasal-43 | 250 | confirmed_match | Teks dan batas cocok pada citra. |
| 294 | UU-1-2023:penjelasan:pasal-44 | 250 | confirmed_match | Teks dan batas cocok pada citra. |
| 295 | UU-1-2023:penjelasan:pasal-45 | 250 | confirmed_match | Teks dan batas cocok pada citra. |
| 296 | UU-1-2023:penjelasan:pasal-46 | 250, 251 | proposed_correction | text: kepuhrsan -> keputusan; text: pengawaszrn -> pengawasan; text: menJruruh -> menyuruh; text: remove duplicated berkedudukan/footer spill -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 297 | UU-1-2023:penjelasan:pasal-47 | 251 | proposed_correction | text: kebijalen/kebijalran -> kebijakan; text: hanrs -> harus |
| 298 | UU-1-2023:penjelasan:pasal-48 | 251 | proposed_correction | text: terdapa.t -> terdapat |
| 299 | UU-1-2023:penjelasan:pasal-49 | 251 | confirmed_match | Teks dan batas cocok pada citra. |
| 300 | UU-1-2023:penjelasan:pasal-50 | 251 | proposed_correction | text: orurng -> orang; text: dapa.t -> dapat; text: seor�rng -> seorang; text: kar5rawan -> karyawan |
| 301 | UU-1-2023:penjelasan:pasal-51 | 251 | confirmed_match | Teks dan batas cocok pada citra. |
| 302 | UU-1-2023:penjelasan:pasal-52 | 252 | confirmed_match | Teks dan batas cocok pada citra. |
| 303 | UU-1-2023:penjelasan:pasal-53:ayat-1 | 252 | confirmed_match | Teks dan batas cocok pada citra. |
| 304 | UU-1-2023:penjelasan:pasal-53:ayat-2 | 252 | proposed_correction | text: restore omitted Ketidaksempurnaan opening and missing mengutamakan in  -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 305 | UU-1-2023:penjelasan:pasal-54:ayat-1 | 252 | proposed_correction | text: dljatuhkan -> dijatuhkan; text: limitatii -> limitatif |
| 306 | UU-1-2023:penjelasan:pasal-54:ayat-2 | 252 | proposed_correction | text: reclterlijlce pardon -> rechterlijke pardon; text: restore judicial pardon -> lihat finding; transkripsi koreksi lengkap diperlukan; text: seseorzrng -> seseorang |
| 307 | UU-1-2023:penjelasan:pasal-55 | 252, 253 | proposed_correction | text: remove footer/banner spill -> lihat finding; transkripsi koreksi lengkap diperlukan; text: target complete p.252 -> lihat finding; transkripsi koreksi lengkap diperlukan; pdf_pages: [252, 253] -> [252] |
| 308 | UU-1-2023:penjelasan:pasal-56 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 309 | UU-1-2023:penjelasan:pasal-57 | 253 | proposed_correction | text: melalrukan -> melakukan; text: tqluan -> tujuan |
| 310 | UU-1-2023:penjelasan:pasal-58 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 311 | UU-1-2023:penjelasan:pasal-59 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 312 | UU-1-2023:penjelasan:pasal-60 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 313 | UU-1-2023:penjelasan:pasal-61 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 314 | UU-1-2023:penjelasan:pasal-62 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 315 | UU-1-2023:penjelasan:pasal-63 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 316 | UU-1-2023:penjelasan:pasal-64 | 253 | confirmed_match | Teks dan batas cocok pada citra. |
| 317 | UU-1-2023:penjelasan:pasal-65:ayat-1 | 253, 254 | proposed_correction | text: candidate truncates -> lihat finding; transkripsi koreksi lengkap diperlukan; text: restore complete source text pp.253-254 -> lihat finding; transkripsi koreksi lengkap diperlukan |
| 318 | UU-1-2023:penjelasan:pasal-65:ayat-2 | 254 | confirmed_match | Teks dan batas cocok pada citra. |
| 319 | UU-1-2023:penjelasan:pasal-66:ayat-1:huruf-a | 254 | confirmed_match | Teks dan batas cocok pada citra. |
| 320 | UU-1-2023:penjelasan:pasal-66:ayat-1:huruf-b | 254 | confirmed_match | Teks dan batas cocok pada citra. |
| 321 | UU-1-2023:penjelasan:pasal-66:ayat-1:huruf-c | 254 | confirmed_match | Teks dan batas cocok pada citra. |
| 322 | UU-1-2023:penjelasan:pasal-66:ayat-1:huruf-d | 254 | proposed_correction | text: sebegeimana -> sebagaimana |
| 323 | UU-1-2023:penjelasan:pasal-66:ayat-1:huruf-e | 254 | confirmed_match | Teks dan batas cocok pada citra. |
| 324 | UU-1-2023:penjelasan:pasal-66:ayat-1:huruf-f | 254 | confirmed_match | Teks dan batas cocok pada citra. |
| 325 | UU-1-2023:penjelasan:pasal-66:ayat-3 | 255 | confirmed_match | Teks dan batas cocok pada citra. |
| 326 | UU-1-2023:penjelasan:pasal-66:ayat-4 | 255 | confirmed_match | Teks dan batas cocok pada citra. |
| 327 | UU-1-2023:penjelasan:pasal-66:ayat-5 | 255 | confirmed_match | Teks dan batas cocok pada citra. |
| 328 | UU-1-2023:penjelasan:pasal-67 | 255 | proposed_correction | text: seulnur -> seumur |
| 329 | UU-1-2023:penjelasan:pasal-68 | 255 | confirmed_match | Teks dan batas cocok pada citra. |
| 330 | UU-1-2023:penjelasan:pasal-69:ayat-1 | 255 | proposed_correction | text: penrbahan -> perubahan |
| 331 | UU-1-2023:penjelasan:pasal-69:ayat-2 | 255 | confirmed_match | Teks dan batas cocok pada citra. |
| 332 | UU-1-2023:penjelasan:pasal-70 | 255 | confirmed_match | Teks dan batas cocok pada citra. |
| 333 | UU-1-2023:penjelasan:pasal-71:ayat-1 | 255, 256 | proposed_correction | text: pemmusan -> perumusan; text: menjatuhrkan -> menjatuhkan; text: remove footer -> lihat finding; transkripsi koreksi lengkap diperlukan; text: unit ends p.255 -> lihat finding; transkripsi koreksi lengkap diperlukan; pdf_pages: [255, 256] -> [255] |
| 334 | UU-1-2023:penjelasan:pasal-71:ayat-2 | 256 | confirmed_match | Teks dan batas cocok pada citra. |
| 335 | UU-1-2023:penjelasan:pasal-71:ayat-3 | 256 | confirmed_match | Teks dan batas cocok pada citra. |
| 336 | UU-1-2023:penjelasan:pasal-71:ayat-4 | 256 | confirmed_match | Teks dan batas cocok pada citra. |
| 337 | UU-1-2023:penjelasan:pasal-72:ayat-1 | 256 | proposed_correction | text: I (satu) -> 1 (satu) |

Record koreksi tanpa verified_text lengkap belum siap registrasi batch. JSON menyimpan rincian locator dan bukti per ID.


## Pembaruan Pasal 622 - 14 Desember 2026

- Teks lengkap: `verified_text` untuk `UU-1-2023:pasal-622` di [session_02_review_draft.json](session_02_review_draft.json).
- Citra pp.217-228 diperiksa; 21 ayat, 29 huruf pada ayat (1), dan enumerasi ayat lanjutan lengkap.
- `verified_text`, `verified_pdf_pages`, `verified_source_spans`, dan catatan koreksi telah diisi pada draft JSON. Locator merujuk nomor baris `raw_text` data/pages.
- Hasil draft: `proposed_correction`; usulan `verified_source` menunggu persetujuan koordinator. Single-pass, tanpa reviewer kedua. Ledger, antrean, dan batch terdaftar tidak diubah.


## Pembaruan Penjelasan Umum - 14 Desember 2026

- Teks lengkap: `verified_text` untuk `UU-1-2023:penjelasan:umum` di [session_02_review_draft.json](session_02_review_draft.json).
- Citra pp.230-239 diperiksa; daftar perubahan 1-10, Buku Kesatu angka 1-11, Buku Kedua angka 1-6, dan penutup lengkap. Penjelasan Pasal 1 tidak ikut masuk.
- `verified_text`, `verified_pdf_pages`, `verified_source_spans`, dan catatan koreksi telah diisi pada draft JSON. Locator menggunakan nomor baris `raw_text` data/pages.
- Hasil draft: `proposed_correction`; usulan `verified_source` menunggu persetujuan koordinator. Single-pass, tanpa reviewer kedua. Ledger, antrean, dan batch terdaftar tidak diubah.


## Pembaruan Pasal 607 - 14 Desember 2026

- Teks lengkap: [pasal_607_corrected.txt](pasal_607_corrected.txt).
- Citra pp.210-211 diperiksa; ayat (1) huruf a-c, ayat (2) huruf a-z, dan ayat (3) lengkap. Dua kesalahan OCR dikoreksi; ancaman pidana dan rujukan cocok dengan sumber.
- Locator raw_text diperketat ke p.210 baris 13-44 dan p.211 baris 8-33. `verified_text` dan catatan koreksi telah diisi.
- Hold transkripsi diselesaikan di draft sebagai `proposed_correction`; usulan `verified_source` menunggu persetujuan koordinator. Single-pass tanpa reviewer kedua. Ledger, antrean, dan batch terdaftar tidak diubah.

## Pembaruan Penjelasan Pasal 38 - 14 Desember 2026

- Transkripsi lengkap tersimpan pada `verified_text` untuk `UU-1-2023:penjelasan:pasal-38` di [session_02_review_draft.json](session_02_review_draft.json).
- Huruf a-b dan kedua paragraf lanjutan dicocokkan dengan citra pp.248-249. Istilah anxiety, down syndrome, yang, dan menginsafi diperbaiki; artefak header/nomor halaman dibuang.
- Locator raw_text: p.248 baris 37-42 dan p.249 baris 4-10; Penjelasan Pasal 39 dikecualikan. Hold transkripsi diselesaikan sebagai `proposed_correction`; single-pass tanpa reviewer kedua.

## Status draft setelah koreksi empat unit

Pasal 607, Pasal 622, Penjelasan Umum, dan Penjelasan Pasal 38 sudah memiliki transkripsi lengkap, bukti halaman, locator, serta catatan koreksi. Keempatnya berstatus `proposed_correction` dalam draft.

| Hasil review | Jumlah |
|---|---:|
| `proposed_correction` | 206 |
| `confirmed_match` | 131 |
| `hold_unresolved` | 0 |
| `pending_visual_review` | 0 |
| **Total** | **337** |

Kesiapan per unit: 137 record bertanda `draft_registration_ready: true`; 200 record belum siap. Jumlah ini mencatat kelengkapan draft, bukan persetujuan registrasi atau status ledger.

Tidak ada lagi hold atau pending visual review. Batch seluruh sesi tetap belum siap didaftarkan karena 200 record lain belum lengkap. Ledger, antrean, dan batch terdaftar tidak diubah.
