# Panduan konteks repositori KUHP RAG

Panduan ini menunjukkan **file mana yang memuat informasi apa** dan mana yang menjadi rujukan snapshot RAG saat ini.

**Status snapshot:** 15 Desember 2026. RAG v2 lulus validator untuk indexing prototipe: 623 record pasal, 937 record penjelasan, 5 efek hukum, 1.928 chunk. Dua pasal utuh dan lima unit Penjelasan Pasal 240 ditandai tidak mengikat. Cakupan putusan terbatas; pemeriksa independen kedua belum dilakukan.

## Mulai dari sini

| Jika ingin tahu… | Baca… | Gunanya |
| --- | --- | --- |
| Ringkasan proyek, struktur, dan cara membangun ekstraksi | [README.md](README.md) | Gambaran umum repositori dan perintah yang tersedia. |
| Apa langkah aplikasi berikutnya | [NEXT_TASKS.md](NEXT_TASKS.md) | Indeks lokal sudah dibuat; langkah aktif adalah benchmark retrieval, uji alur aplikasi, dan evaluasi jawaban. |
| Cakupan, isi, batasan, dan status yang boleh diklaim | [DATASET_CARD.md](DATASET_CARD.md) | Kartu dataset; bukan pengganti ledger per unit. |
| Metode ekstraksi/verifikasi dan aturan pemberian status | [EXTRACTION_VERIFICATION.md](EXTRACTION_VERIFICATION.md) | Protokol pembanding, review visual, status, serta bukti yang wajib dicatat. |
| Identitas dan hash PDF sumber | [source_manifest.json](source_manifest.json) | Nama sumber, jumlah halaman, hash, tanggal snapshot yang dicatat, dan URL resmi. |
| Penjelasan audit lama/baru dan lokasi artefak | [audit/INDEX.md](audit/INDEX.md) | Indeks laporan, ledger, antrean, pilot, dan arsip. |
| Snapshot RAG v2 siap diindeks | [data/rag/v2/README.md](data/rag/v2/README.md) | Panduan pemakaian, [skema](data/rag/v2/SCHEMA.md), batasan dan langkah build lokal. |
| Laporan validasi snapshot RAG | [audit/recuration_v2/rag_snapshot_v2/validation.json](audit/recuration_v2/rag_snapshot_v2/validation.json) | PASS untuk hash, konsolidasi, provenance dan cakupan chunk. |
| Kondisi antrean full-corpus historis | [audit/full_corpus_v1/README.md](audit/full_corpus_v1/README.md) | Ringkasan run diagnostik, status, holds, bukti, dan batasannya. |
| Apakah artefak audit saling cocok | [audit/full_corpus_v1/validation.json](audit/full_corpus_v1/validation.json) | Hasil pemeriksaan konsistensi artefak. `PASS` di sini bukan kelulusan RAG. |

## Peta folder

| Lokasi | Isi | Cara memperlakukannya |
| --- | --- | --- |
| `sources/` | Dua PDF sumber yang disertakan di repo. | Bunyi sumber primer. Pastikan hash dan halaman cocok dengan `source_manifest.json`; jangan mengganti diam-diam. |
| `data/pages/` | Ekstraksi teks per halaman. | Turunan yang memudahkan pencarian dan penelusuran; bila ada konflik, periksa PDF. |
| `data/candidates/` | Hasil ekstraksi kandidat, termasuk Pasal 1–624 UU 1/2023 dan 55 butir perubahan UU 1/2026. | Kandidat kerja, bukan otomatis teks benar atau siap dikutip. |
| `data/curated/` | Unit dan matriks kurasi sumber. | Input audit/build; bukan berkas yang dimuat langsung oleh aplikasi. Snapshot aktif yang tervalidasi ada di `data/rag/v2/`. |
| `data/rag/v2/` | Snapshot terkonsolidasi: 623 record pasal, 937 record penjelasan, 5 efek hukum, 1.928 chunk. | Lulus validator untuk indexing prototipe; periksa `legal_status`, manifest, dan audit rilis. |
| `data/reference/` | Artikel pilot untuk pembandingan awal. | Referensi terbatas, bukan korpus final. |
| `audit/full_corpus_v1/` | Ledger, batch, antrean dan hasil audit versi 1. | Provenance dan antrean historis; queue-nya bukan antrean task aktif untuk snapshot v2. |
| `audit/automation_v2/` | Scope beku dan eksperimen pembanding/holdout terdahulu. | Bukti diagnostik historis; tidak memberikan status terminal pada unit. |
| `audit/tesseract_ind_pilot/` | Pilot OCR bahasa Indonesia terbatas. | Pilot/diagnostik saja; jangan gabungkan angkanya dengan status kurasi utama. |
| `audit/` (file akar) | Laporan Task awal, koreksi, quarantine, temuan visual, dan indeks. | Riwayat tahap ekstraksi/kurasi dan bukti lama. `audit/INDEX.md` menjelaskan keterbatasannya. |
| `archive/experiments/extraction_v2/` | Kode, keluaran, dan audit eksperimen ekstraksi V2. | Arsip nonaktif, bukan sumber status atau corpus RAG. Hash perpindahan ada di `MIGRATION_MANIFEST.json`. |
| `scripts/` | Ekstraksi, pembandingan, antrean, registrasi review, dan validator. | Gunakan hanya skrip yang sesuai dengan langkah di `NEXT_TASKS.md`; beberapa skrip membuat artefak baru. |
| `tests/` | Pemeriksaan kode dan perilaku skrip. | Tidak membuktikan kebenaran hukum teks atau status berlakunya pasal. |
| `plan/` | Perangkat lokal/cache yang diabaikan Git. | Bukan dataset kanonis dan bukan bukti review. Jangan menghapus sumber library yang diperlukan skrip lokal. |

## Rujukan kanonis dan cara membaca status

1. **Snapshot yang dimuat ke aplikasi:** `data/rag/v2/chunks.jsonl`; manifest dan validasi pasangannya menjelaskan versi, input, cakupan, serta bukti.
2. **Bunyi sumber primer:** PDF di `sources/` dengan identitas/hash di `source_manifest.json`. JSONL halaman adalah ekstraksi untuk navigasi, bukan pengganti PDF.
3. **Data dan bukti kurasi:** `data/curated/`, `audit/recuration_v2/`, dan batch/ledger di `audit/full_corpus_v1/`. Ini adalah provenance dan riwayat audit; antrean v1 bukan task aktif untuk snapshot v2.
4. **Validasi snapshot:** `audit/recuration_v2/rag_snapshot_v2/validation.json` dan salinan `data/rag/v2/validation.json`. PASS membuktikan pemeriksaan yang tercantum di validator, bukan pendapat hukum atau cakupan semua perkembangan hukum.

Bedakan tiga hal berikut:

| Field/hasil | Makna | Bukan berarti |
| --- | --- | --- |
| `candidate_class` / `comparison_class` | Prioritas atau kelas hasil pembandingan mesin. | Bukan status verifikasi final. `machine_agreement` pada kelas saat ini masih kandidat. |
| `review_status` seperti `needs_review` atau `verified_source` | Status kerja/teks pada unit curated sesuai ledger. | `verified_source` tidak membuktikan status hukum masih berlaku. |
| `rag_acceptance` | Gerbang penerimaan korpus dalam hasil audit. | `audit_consistency: PASS` tidak sama dengan `rag_acceptance: PASS`. |

**Jangan mengedit ledger curated atau batch terdaftar langsung.** Siapkan bukti dalam batch baru dan gunakan `scripts/register_source_review_batch.py`. Batch terdaftar immutable. Koreksi locator setelah registrasi menggunakan append-only locator addendum; addendum locator tidak boleh mengubah teks atau status.

## Status audit historis — checkpoint 14 Desember, disupersede oleh snapshot v2

Angka berikut adalah checkpoint audit sebelum penyelesaian snapshot RAG v2 dan tidak lagi menunjukkan status terbaru. Snapshot yang boleh dipakai ada di data/rag/v2/. Pada checkpoint historis itu, scope audit mencakup **1.758 target**: 624 artikel, 55 butir perubahan, dan 1.079 unit penjelasan. Statusnya:

- 412 `verified_source`
- 0 `machine_agreement`
- 1.346 `needs_review`
- Antrean: 15 `missing_or_boundary`, 383 `critical_text`, 334 `ordinary_text`, 614 kandidat kelas `machine_agreement`.
- Terdapat 12 target hold dalam 10 isu struktur/locator.
- Ledger memiliki 373 review sumber single-pass; belum ada second reviewer untuk rekaman tersebut.
- Validator audit melaporkan konsistensi lulus, tetapi `rag_acceptance` masih `NOT_PASSED`.

Angka ini berasal dari checkpoint yang tercatat pada 14 Desember 2026. Jika antrean atau ledger berubah, validasi ulang dan perbarui tanggal/status di dokumen ringkasan sebelum mengutip angka baru. Jangan menjumlahkan hasil pilot atau snapshot queue historis ke angka status aktif.

## Arsip pembagian review empat sesi (antrean historis; tidak mewakili status snapshot v2)

Snapshot antrean yang dibagi adalah `review_queue.jsonl` dengan SHA-256 `83a5929755c85e40912c2e3e521f5af0cdcfe1c7b2091fdd1459bb851f27500c`. Empat berkas worklist dan hash masing-masing tersimpan di [manifest pembagian](audit/full_corpus_v1/work_assignments_4_sessions_v1/manifest.json). Daftar ID per sesi adalah sumber penugasan yang tetap; antrean aktif akan berubah setelah review didaftarkan.

| Sesi | Unit | Halaman PDF utama | ID pertama → terakhir | Worklist |
| --- | ---: | --- | --- | --- |
| 1 | 339 | UU 1/2023: 4–133 | `UU-1-2023:pasal-5` → `UU-1-2023:pasal-391` | [session_01.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_01.jsonl) |
| 2 | 337 | UU 1/2023: 134–256 | `UU-1-2023:pasal-392` → `UU-1-2023:penjelasan:pasal-72:ayat-1` | [session_02.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_02.jsonl) |
| 3 | 334 | UU 1/2023: 257–309 | `UU-1-2023:penjelasan:pasal-72:ayat-5` → `UU-1-2023:penjelasan:pasal-406:huruf-b` | [session_03.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_03.jsonl) |
| 4 | 336 | UU 1/2023: 310–337 (171 unit) **dan** UU 1/2026: 9–71 (165 unit) | `UU-1-2023:penjelasan:pasal-407` → `UU-1-2026:penjelasan:pasal-VII:item-55:pasal-622` | [session_04.jsonl](audit/full_corpus_v1/work_assignments_4_sessions_v1/session_04.jsonl) |
| **Total** | **1.346** | Dua PDF | 1.346 ID unik; tanpa ID hilang/ganda | [manifest.json](audit/full_corpus_v1/work_assignments_4_sessions_v1/manifest.json) |

Pembagian dibuat berdasarkan urutan dokumen, halaman PDF utama (`min(pdf_pages)`), lalu ID natural; unit pada dokumen dan halaman utama yang sama tidak dipisah. Sebuah unit boleh mencantumkan halaman lanjutan yang bertumpang-tindih dengan batas sesi; seluruh `pdf_pages` tetap menjadi milik unit di worklist-nya. **Gunakan ID di worklist, bukan rentang halaman/nomor baris queue saja.** Pembagian seimbang menurut jumlah unit, bukan jaminan durasi sama karena panjang dan kompleksitas unit berbeda.

### Cara mengerjakan satu sesi

1. Ambil hanya ID dari worklist sesi. `candidate_class`, `reason`, `priority`, `pdf_pages`, `input_record`, dan `source_sha256` membantu triase; bukan keputusan otomatis.
2. Buka PDF sumber yang sesuai dan periksa seluruh unit pada halaman/klaster itu terhadap citra halaman. Cocokkan judul/nomor, ayat/huruf, bunyi lengkap, angka, negasi, tanda baca bermakna, awal/akhir teks, spillover halaman, dan parent/mapping yang relevan.
3. Bila teks dan batas cocok dengan PDF, rekam bukti dan transkripsi di batch baru. Bila label/ID scope tidak cocok dengan halaman, **jangan** memaksa teks ke ID yang salah; tandai untuk recuration versioned dan pertahankan hold sampai ID/alias/coverage direkonsiliasi.
4. Batch harus memuat bukti PDF/halaman/citra/hash, teks sebelum/sesudah, span, alasan, tanggal, dan pemeriksa sesuai schema registrar. Jangan mengedit batch setelah diregistrasikan.
5. Daftarkan batch lewat `py scripts/register_source_review_batch.py --root . --batch audit/full_corpus_v1/source_review_batches/<batch_baru>.json`, lalu jalankan validator yang diwajibkan di README batch dan periksa status queue baru. Nama snapshot baru harus unik.
6. Catat progres sesi terpisah dari worklist immutable. Worklist tidak menandai unit selesai; status selesai harus tercermin dalam ledger curated, `source_reviews.jsonl`, queue terbaru, dan hasil validasi.

Worklist dibuat dari snapshot sebelum sesi dimulai. Bila ada gate baru yang secara sah mengubah status `machine_agreement`, jangan hapus ID atau ubah worklist ini diam-diam. Buat versi assignment baru dari queue yang telah divalidasi, simpan hash/relasi ke versi lama, lalu umumkan perubahan pembagian agar tidak ada review ganda/terlewat.

## Status RAG saat ini dan pekerjaan lanjutan

Snapshot korpus v2 sudah dibangun dan lulus validator. Gunakan hanya `data/rag/v2/chunks.jsonl` sebagai input retrieval yang disiapkan dalam repo ini. Daftar review empat sesi, antrean full-corpus, dan gerbang sebelum v2 di bawahnya adalah catatan historis.

Indeks lokal BM25 + multilingual-E5-small sudah dibuat di repo aplikasi pendamping; indeks itu tidak disimpan dalam repo dataset. Pekerjaan aktif adalah benchmark retrieval dengan label emas, uji UI source-only, integrasi generasi LLM secara bertahap, serta pemeriksaan jawaban dan abstention. Review sumber snapshot masih single-pass; satu salah baca Pasal 477 ditemukan lalu dikoreksi dengan overlay berbukti. Status dan langkah aktif ada di [NEXT_TASKS.md](NEXT_TASKS.md).

## Aturan aman untuk perubahan

- Jangan menimpa PDF sumber, scope manifest beku, ledger historis, batch terdaftar, gold, atau snapshot antrean lama.
- Simpan perubahan sebagai versi baru atau addendum append-only sesuai jenis artefak; catat hash dan alasan.
- Jangan mengubah status karena hasil “terlihat masuk akal”, kecocokan dua mesin tanpa gate, atau jawaban model.
- Bila tidak dapat membuktikan teks, identitas unit, batas, parent, atau versi dari bukti sumber, biarkan `needs_review`/hold dan catat sebabnya.
- Setelah setiap batch, validasi konsistensi dan laporkan jumlah baru dengan tanggal. Status konsistensi bukan penilaian hukum.
