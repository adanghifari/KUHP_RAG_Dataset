# Indeks artefak audit

Repositori menyimpan artefak berdasarkan tahap. Snapshot RAG v2 di `data/rag/v2/` lulus validator untuk indexing prototipe. `full_corpus_v1` menyimpan provenance/gate historis yang tetap `rag_acceptance: NOT_PASSED` (177 needs_review, 12 hold); antreannya bukan status langsung snapshot v2. Gunakan `audit/recuration_v2/RELEASE_AUDIT_2026-12-15.md` untuk status rilis dan `data/rag/v2/manifest.json` untuk jumlah kanonis. Artefak lama dipertahankan untuk audit.

| Lokasi | Isi | Status sekarang |
| --- | --- | --- |
| `recuration_v2/RELEASE_AUDIT_2026-12-15.md` | Keputusan rilis, pass/fail v2, batas audit, dan perbedaan status v1/v2 | Rujukan ringkas status dataset yang berlaku untuk snapshot 15 Desember 2026 |
| `QA_REPORT.md` | Ekstraksi awal dan kurasi Task 1–3 | Catatan sumber historis; baca bersama checkpoint di bawah |
| `tesseract_ind_pilot/` | Pilot OCR bahasa Indonesia pada 72 unit/73 halaman | Diagnostik terbatas; tidak mengubah status utama |
| `automation_v2/REPORT.md` | Perkembangan V2–V4, holdout dan status acceptance | V4 gagal gate; cek addendum 14 Desember |
| `full_corpus_v1/README.md` | Run diagnostik 1.758 unit pada 403 halaman | Selesai diagnostik; gate belum lulus dan tidak ada promosi |
| `archive/experiments/extraction_v2/README.md` | Kode, data, dan audit eksperimen segmentasi V2 yang dipindahkan dari tiga lokasi | Tidak memasok status aktif; 48 file dipindahkan dengan hash tercatat; path output runner diarahkan ke arsip |
| `full_corpus_v1/agreement_audit/REPORT.md` | Sampel agreement 30 unit dan hasil visual | 30/30 cocok teramati; sampel assistant single-pass, bukan bukti seluruh korpus |
| `full_corpus_v1/validation.json` | Rekonsiliasi 93 pemeriksaan hash, ID, status, kelas, antrean, holds, recovery, sampel, snapshot, locator addenda, dan span | Konsistensi lulus; acceptance tetap belum lulus |
| `full_corpus_v1/work_assignments_4_sessions_v1/` | Manifest dan empat daftar ID immutable untuk membagi snapshot 1.346 `needs_review` menjadi 339/337/334/336 unit; hash antrean sumber tercatat | Penugasan awal tanpa perubahan status; buat versi baru bila queue berubah setelah gate/review |
| `full_corpus_v1/review_queue.jsonl` | Antrean historis pada checkpoint 14 Desember: 1.346 unit `needs_review` | Bukan antrean aktif setelah snapshot RAG v2; angka hanya konteks audit lama |
| `full_corpus_v1/csv_comparison_diagnostic_v1/REPORT.md` | Pembandingan diagnostik tiga CSV terhadap unit aktif | 288/558 Pasal 2023 exact; 6/55 atau 16/55 Pasal VII 2026 bergantung field alignment; gabungan duplikat; tidak mengubah status; queue tetap 1.346 |
| `full_corpus_v1/csv_comparison_diagnostic_v1/inputs/` | Salinan CSV masukan dengan hash SHA-256 | Input pemeriksaan tersimpan; asal metode ekstraksi belum diketahui |
| `full_corpus_v1/source_reviews.jsonl` | Bukti verifikasi sumber langsung per unit setelah run diagnostik | 373 review: 30 pasal, 343 penjelasan; before/after, halaman, hash teks/PDF/gambar; single-pass |
| `full_corpus_v1/source_review_method_addenda.jsonl` | Addendum provenance untuk metode review sumber | Mengoreksi 44 default yang tidak terbukti blind; 21 metode batch-spesifik tidak diubah |
| `full_corpus_v1/source_review_locator_addenda.jsonl` | Errata locator append-only untuk review yang batch sumbernya sudah terdaftar | 13 span baris diperbaiki; tidak mengubah teks/status atau batch asli |
| `full_corpus_v1/source_review_addenda/locator_lines_321-322_erratum_v1.json` | Input errata locator p.321-322 | Provenance dari nomor baris OCR ke baris PyMuPDF raw_text; diperiksa validator |
| `full_corpus_v1/source_review_holds.jsonl` | Konflik locator/struktur yang harus tetap terbuka sampai recuration | 12 target dalam 10 isu, termasuk Pasal 474 Ayat (5) p.323; hash citra utama/konteks dan alasan tercatat |
| `full_corpus_v1/SNAPSHOT_RECOVERY.md` | Catatan pemulihan snapshot 1.686 unit setelah nama berkas tertimpa | SHA-256 hasil rekonstruksi cocok dengan validasi sebelumnya |
| `full_corpus_v1/source_review_batches/agreement_uu2023_p321-323_pasals466-473_v1.json` | Batch terbaru: 13 penjelasan Pasal 466-473 pada pp.321-323 | Teks/status dipertahankan; 13 locator baris dikoreksi via addendum append-only |
| `full_corpus_v1/review_queue_after_agreement_uu2023_p321-323_pasals466-473_v1.jsonl` | Snapshot checkpoint setelah batch pp.321-323 | 1.346 needs_review pada checkpoint tersebut; bukan queue aktif v2 |
| `full_corpus_v1/source_review_batches/agreement_p344_pasals612-621_v1.json` | Batch sumber terbaru: Pasal 612–621 UU 1/2023 pada p.344 | 10 unit single-pass; p.345 tidak memiliki unit antrean dan Pasal 622–624 sudah memiliki bukti visual terdahulu |
| `full_corpus_v1/source_review_batches/agreement_p275_pasals162-175_v1.json` | Batch sumber terbaru: Pasal 162–175 UU 1/2023 pada p.275 | 14 unit single-pass; koreksi spillover Pasal 175 dan penyempitan locator ke p.275 |
| `full_corpus_v1/source_review_batches/boundary_p323_pasal473_ayats5-8_11_v1.json` | Batch sebelumnya untuk enam unit penjelasan pada klaster pp.322–323 | Satu koreksi tanda kutip; single-pass; hold Pasal 474 Ayat (5) tetap terbuka |
| `full_corpus_v1/source_review_batches/` | Batch transkripsi sumber yang menjadi dasar perubahan ledger | Setiap batch menyimpan teks hasil review, hash awal yang diharapkan, locator, dan temuan |
| `full_corpus_v1/source_review_images/` | Citra PDF yang disimpan untuk review sumber langsung | p.38–47, p.56, p.58–63, p.65, p.68–71, p.76–78, p.124–125, p.135, p.240, p.245, p.254, p.256–257, p.260–263, p.266–267, p.270–281, p.283–284, p.289–290, p.292, p.294–313, p.317, p.319–325, p.332, p.338–344; hash gambar direkonsiliasi |
| `full_corpus_v1/review_queue_pre_visual_adjudication_v1.jsonl` | Snapshot awal 1.719 unit sebelum verifikasi Pasal 100 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal100_v1.jsonl` | Snapshot 1.718 unit sebelum verifikasi Pasal 103–104 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal100_103_104_v1.jsonl` | Snapshot 1.716 unit sebelum verifikasi Pasal 101 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal101_v1.jsonl` | Snapshot 1.715 unit sebelum verifikasi Pasal 105 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal105_v1.jsonl` | Snapshot 1.714 unit sebelum verifikasi Pasal 106 dan 110 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal106_110_v1.jsonl` | Snapshot 1.712 unit sebelum review Pasal 112–113 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal112_113_v1.jsonl` | Snapshot 1.710 unit sebelum review Pasal 114–116 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal114_116_v1.jsonl` | Snapshot 1.707 unit sebelum review Pasal 118, 120, dan 121 | Dipertahankan sebagai rekaman historis |
| `full_corpus_v1/review_queue_after_pasal118_120_121_v1.jsonl` | Snapshot historis setelah review Pasal 118, 120, dan 121; 1.704 unit | Hash dan manifest terkait dipertahankan |
| `full_corpus_v1/review_queue_after_pasal123_125_126_127_128_129_v1.jsonl` | Snapshot setelah enam review sumber Pasal 123 dan 125–129; 1.698 unit | Hash dan manifest terkait dipertahankan |
| `full_corpus_v1/review_queue_after_pasals238_239_240_241_v1.jsonl` | Snapshot historis setelah review sumber Pasal 238–241; 1.694 unit | Hash dan manifest terkait dipertahankan |
| `full_corpus_v1/review_queue_after_pasals369_370_371_372_v1.jsonl` | Snapshot sebelum review Pasal 394 dan penjelasan p.266; 1.690 unit | Hash dan manifest historis dipertahankan |
| `full_corpus_v1/review_queue_after_pasal394_and_pasal103_explanations_v1.jsonl` | Snapshot historis 1.686 unit sebelum batch p.267 | Direkonstruksi deterministik; hash sama dengan nilai validasi pra-insiden |
| `full_corpus_v1/review_queue_after_penjelasan_p267_pasals103-111_v1.jsonl` | Snapshot 1.675 unit setelah review p.267 | Nama unik; hash dan manifest historis direkonsiliasi |
| `full_corpus_v1/review_queue_after_penjelasan_p310-312_pasals412-417_v1.jsonl` | Snapshot historis 1.665 unit setelah review pp.310–312 | Nama unik; manifest/hash tetap direkonsiliasi |
| `full_corpus_v1/review_queue_after_penjelasan_uu2026_p069-071_pasals466-473-599A_items53-54_v1.jsonl` | Snapshot historis 1.632 unit setelah review pp.69–71 | Nama unik; manifest/hash tetap direkonsiliasi |
| `full_corpus_v1/review_queue_after_penjelasan_uu2023_p256-263_pasals72-85-92_v1.jsonl` | Snapshot historis 1.625 unit setelah review pp.256–263 | Nama unik; manifest/hash tetap direkonsiliasi |
| `full_corpus_v1/review_queue_after_penjelasan_uu2023_p289-292_pasals258-278_v1.jsonl` | Snapshot historis 1.621 unit setelah review pp.289–292 | Nama unik; manifest/hash cocok dengan antrean pada checkpoint tersebut |
| `full_corpus_v1/review_queue_after_penjelasan_uu2023_p313-317_pasals426-428-449_v1.jsonl` | Snapshot historis 1.605 unit setelah review pp.313 dan 317 | Nama unik; manifest/hash dipertahankan |
| `full_corpus_v1/review_queue_after_agreement_p344_pasals612-621_v1.jsonl` | Snapshot historis 1.430 unit setelah review Pasal 612–621 pada p.344 | Nama unik; manifest/hash historis dipertahankan |
| `full_corpus_v1/review_queue_after_agreement_p275_pasals162-175_v1.jsonl` | Snapshot historis 1.557 unit setelah review Pasal 162–175 pada p.275 | Nama unik; manifest/hash dipertahankan |
| `full_corpus_v1/review_queue_after_boundary_p323_pasal473_ayats5-8_11_v1.jsonl` | Snapshot historis 1.595 unit setelah enam review sumber pada klaster pp.322–323 | Nama unik; manifest/hash cocok dengan checkpoint tersebut |
| `scripts/build_full_corpus_review_queue.py` | Generator antrean dari scope, ledger, dan comparison beku | Tidak mengubah status kurasi |
| `scripts/validate_full_corpus_audit.py` | Validator rekonsiliasi yang dapat dijalankan ulang, termasuk semua snapshot | Tidak mengubah status kurasi |
| `scripts/register_source_review_batch.py` | Validasi provenance dan registrasi review sumber ke ledger | Menolak batch stale/duplikat; tidak mempromosikan machine-agreement |
| `scripts/register_source_review_locator_addendum.py` | Registrasi errata locator untuk batch yang immutable | Mengubah span saja; teks/status tetap dan ledger errata append-only |
| `scripts/compare_csv_comparison_diagnostic_v1.py` | Pembandingan CSV per unit dengan normalisasi konservatif | Read-only terhadap ledger/status; membuat ringkasan, hash teks, dan hasil per unit |
| `full_corpus_v1/run_manifest.json` | Hash sumber, cakupan, config dan status run | Preflight/run tercatat; status promotion false |
| `automation_v2/execution_state.json` | Ringkasan status eksperimen automation_v2 | Status hanya berlaku untuk eksperimen tersebut, bukan snapshot RAG aktif |

Sebelum menggunakan data, periksa status ledger di `data/curated/`, `NEXT_TASKS.md`, dan laporan full-corpus. `comparison_class` tidak sama dengan `review_status`.
