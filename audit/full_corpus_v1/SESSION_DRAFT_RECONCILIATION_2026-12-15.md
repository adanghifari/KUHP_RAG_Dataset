# Rekonsiliasi Draft Review Sesi 1–4

Tanggal: 2026-12-15 (Asia/Jakarta)
Branch yang diaudit: `verif`
HEAD sebelum laporan ini: `c9b358b`
Cakupan: rekonsiliasi artefak draft terhadap worklist, ledger kurasi saat ini, hash teks sebelum review, dan referensi bukti.
Status dokumen: snapshot rekonsiliasi draft pra-registrasi; bagian di bawah merekam kondisi pada saat snapshot dibuat. Untuk status pendaftaran dan audit terbaru, lihat [REGISTRATION_AUDIT_2026-12-15.md](REGISTRATION_AUDIT_2026-12-15.md).

## Kesimpulan

Keempat worklist terwakili lengkap oleh draft/review report: **1.346 dari 1.346 ID**, tanpa ID hilang atau duplikat. Untuk seluruh 1.346 record, pemeriksaan terhadap snapshot ledger saat ini menemukan:

- record dan jalur ledger cocok;
- hash teks sebelum review cocok dengan teks ledger saat ini;
- status resmi tetap `needs_review`;
- belum ada ID yang masuk `source_reviews.jsonl`.

Artinya, draft tetap kompatibel dengan baseline dan belum mengubah data kurasi. Namun, kumpulan draft **belum siap diregistrasikan penuh** dan **belum berarti korpus siap RAG**.

## Rekap per sesi

| Sesi | Cakupan worklist | Hasil draft | Bukti/kelengkapan | Keputusan rekonsiliasi |
| --- | ---: | ---: | --- | --- |
| 1 | 339 | 339 entri; 318 usulan koreksi teks/scope, 21 usulan cocok tanpa perubahan teks | 443 referensi citra ada dan hash cocok. Field `exact_source_spans` tidak siap pada seluruh 339 entri: 318 bernilai null dan 21 masih placeholder “pending”. | **Tahan registrasi sesi** sampai span sumber terstruktur per unit diselaraskan dan dicek. |
| 2 | 337 | 131 `confirmed_match`, 206 `proposed_correction`, 0 hold | 447 referensi citra ada dan hash cocok. Hanya 137 entri `draft_registration_ready=true`; 200 lainnya belum punya `verified_text` lengkap dan belum siap registrasi. | **137 calon record** dapat masuk paket persetujuan; **200 record** harus dilengkapi transkripsi sumber terlebih dahulu. |
| 3 | 334 | 327 review record dan 7 hold; total ID tepat 334 | Manifest batch berisi citra halaman. Laporan per unit kehilangan referensi `evidence_images` untuk 2 ID: Pasal 187 (pp.276–277) dan Pasal 188 Ayat (1) (p.277). Berkas citra terkait ada dan hash-nya cocok dengan manifest. | Tambahkan referensi bukti melalui addendum/perbaikan terdokumentasi. Pertahankan 7 hold sampai recuration diselesaikan. |
| 4 | 336 | 334 entri siap menurut draft dan 2 hold | 380 referensi citra ada dan hash cocok. Dua hold adalah Penjelasan Pasal 411 Ayat (3) dan Pasal 474 Ayat (5). | 334 calon record menunggu persetujuan koordinator; 2 hold perlu recuration, jangan dipaksa menjadi teks terverifikasi. |

**Jumlah calon record yang secara struktural bisa dipertimbangkan setelah persetujuan draft:** 798 (Sesi 2: 137; Sesi 3: 327; Sesi 4: 334). Angka ini bukan persetujuan kualitas isi dan belum dihitung sebagai status terminal resmi.

**Pekerjaan yang jelas masih menghalangi persiapan registrasi lengkap:** 339 span Sesi 1, 200 transkripsi final Sesi 2, 2 referensi bukti Sesi 3, serta 9 hold Sesi 3–4. Jumlah ini 550 unit/masalah yang terkait langsung dengan kesiapan draft; rincian jenisnya tumpang tindih hanya dalam arti dua referensi bukti adalah masalah provenance pada dua review, bukan dua ID tambahan di luar cakupan.

## Pemeriksaan baseline dan status resmi

Keempat draft dibandingkan menggunakan field ID, jalur ledger, field teks, dan hash baseline yang sesuai dengan format masing-masing sesi. Untuk semua 1.346 record, hash teks kandidat sebelum review cocok dengan record kurasi saat ini; tidak ditemukan perubahan status dari `needs_review` dan tidak ditemukan duplikasi dengan source-review ledger.

Catatan `NEXT_TASKS.md` per 14 Desember 2026 menyatakan status korpus utama: 412 `verified_source`, 0 `machine_agreement`, dan 1.346 `needs_review`. Karena tidak ada batch sesi yang diregistrasikan, status korpus resmi tetap sama. Label kandidat `machine_agreement` tidak dipromosikan.

Validator `validation.json` yang sudah ada adalah snapshot sebelum draft sesi diintegrasikan. Laporan ini tidak menganggap snapshot itu memvalidasi draft baru. Validator penerimaan penuh belum dijalankan sebagai bagian rekonsiliasi ini.

## Rincian tindak lanjut

1. **Sesi 1 — locator/span:** petakan setiap unit ke span baris PyMuPDF pada halaman sumber yang sudah diperiksa. Jangan mengarang rentang baris dari teks usulan. Pertahankan citra dan hash yang sudah ada; bila teks extraction tidak cukup untuk locator, gunakan span halaman yang dibenarkan prosedur validator atau lakukan pemeriksaan ulang halaman.
2. **Sesi 2 — 200 teks final:** lengkapi transkripsi utuh untuk setiap entri yang belum punya `verified_text`, termasuk batas unit, nomor ayat/huruf, angka, negasi, tanda baca bermakna, dan halaman lanjutan. `corrections` berupa diff saja tidak cukup untuk registrasi.
3. **Sesi 3 — referensi bukti:** tambahkan bukti manifest p.276 dan p.277 ke record Pasal 187; tambahkan bukti manifest p.277 ke Pasal 188 Ayat (1). Jangan mengubah teks atau disposition review saat memperbaiki metadata bukti.
4. **Sesi 3–4 — hold/recuration:** selesaikan 7 hold Sesi 3 dan 2 hold Sesi 4 dengan recuration versioned, alias/supersession dan rekonsiliasi cakupan bila diperlukan. Jangan mendaftarkan held unit sebagai `verified_source`.
5. **Persetujuan dan registrasi:** setelah perbaikan di atas, hasilkan paket batch yang memakai schema registrar proyek. Tampilkan ringkasan dan daftar pengecualian untuk persetujuan koordinator. **Jangan jalankan registrar atau mengubah ledger/queue sebelum persetujuan eksplisit atas paket batch.**
6. Setelah persetujuan dan registrasi batch yang valid, jalankan validator audit/curated sesuai README batch, buat antrean snapshot baru dengan nama belum terpakai, lalu rekonsiliasi jumlah status baru. Ini tetap belum menutup second-pass audit, pemetaan penjelasan, status hukum, dan retrieval evaluation yang diwajibkan untuk kesiapan RAG.

## Batas audit ini

Pemeriksaan ini menilai kelengkapan struktur, cakupan ID, status baseline, hash teks awal, dan sebagian referensi/hash bukti. Ini **tidak** merupakan pemeriksaan ulang visual independen terhadap seluruh 1.346 teks, tidak menetapkan keberlakuan hukum, tidak memvalidasi semua span terhadap isi halaman, dan tidak menyatakan semua proposed transcription benar. Kualitas substantif tetap harus melalui persetujuan dan prosedur verifikasi sumber yang terdokumentasi.

## Addendum bukti Sesi 3 — 2026-12-15

Tautan citra per unit yang hilang untuk Pasal 187 dan Pasal 188 Ayat (1) kini dicatat secara append-only di [EVIDENCE_REFERENCE_ADDENDUM_2026-12-15.md](source_review_drafts/session_03_2026-12-14_v1/EVIDENCE_REFERENCE_ADDENDUM_2026-12-15.md). Citra p.276 dan p.277 ditemukan dan hash-nya cocok dengan manifest batch. File draft asal tidak diubah; referensi harus digabungkan saat serialisasi batch.

## Penyusunan paket kandidat — 2026-12-15

Dibuat empat JSON kandidat terpisah di folder `registration_candidates/` dengan total 798 ID unik: Sesi 2 (137), Sesi 3 (327), Sesi 4 UU 1/2023 (169), dan Sesi 4 UU 1/2026 (165). Sesi 4 dipisah karena satu batch registrar hanya dapat menunjuk satu PDF/hash sumber.

Saat membangun kandidat, ditemukan 12 review Sesi 4 UU 1/2023 yang mencantumkan halaman konteks tambahan pada `image_pages`. Paket turunan menyelaraskan field itu dengan `verified_pdf_pages` sesuai kontrak registrar; citra konteks tetap ada di manifest batch. Draft sumber, teks, span, dan curated ledger tidak diubah.

Preflight struktural paket kandidat mencatat: 798 ID unik; semua teks dan span kandidat terisi; span berada pada halaman yang dinyatakan terverifikasi; semua halaman yang diwajibkan punya citra di manifest; seluruh citra pada kandidat ditemukan dan hash cocok; tidak ada nama snapshot/manifest antrean yang bertabrakan. Ini adalah pemeriksaan pra-registrasi yang terbatas, bukan validator resmi atau audit visual ulang.

Belum ada registrar maupun validator proyek yang dijalankan. Semua paket tetap `DRAFT_NOT_APPROVED_NOT_REGISTERED`; status resmi 1.346 `needs_review` tidak berubah. Persetujuan koordinator atas isi dan paket diperlukan sebelum registrasi.
