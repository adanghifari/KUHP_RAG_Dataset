# Kartu dataset

**Snapshot hukum:** 15 Desember 2026
**Status:** RAG v2 lulus validasi struktural dan siap diindeks untuk prototipe bersitasi. Bukan sertifikasi akurasi hukum menyeluruh, produksi, atau nasihat hukum otomatis.

Scope recuration berisi 1.759 target terminal berstatus `verified_source`; paket tidak berisi `needs_review` maupun `machine_agreement`. Output meliputi 623 record pasal, 937 record penjelasan, 5 efek hukum, dan 1.928 chunk. Dua pasal utuh yang dibatalkan MK dan lima record Penjelasan Pasal 240 tetap tersimpan dengan status non-operative. Rincian: [audit rilis](audit/recuration_v2/RELEASE_AUDIT_2026-12-15.md), [manifest](data/rag/v2/manifest.json), [skema](data/rag/v2/SCHEMA.md), dan [hasil validator](audit/recuration_v2/rag_snapshot_v2/validation.json).

Satu salah baca Pasal 477 ditemukan setelah status `verified_source`; teks dikoreksi lewat overlay visual berbukti. Review masih single-pass dan pemeriksa independen kedua belum tercatat. Audit full-corpus v1 tetap `rag_acceptance: NOT_PASSED` (177 `needs_review`, 12 hold) untuk scope historisnya; status itu berbeda dari scope recuration v2.

## Asal dan cakupan

- [UU 1/2023, KUHP](https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023): 345 halaman PDF, batang tubuh dan penjelasan.
- [UU 1/2026, Penyesuaian Pidana](https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026): 260 halaman PDF; hanya bagian perubahan KUHP yang masuk snapshot.
- Tiga putusan MK ditinjau: 275/PUU-XXIII/2025, 27/PUU-XXIV/2026, dan 282/PUU-XXIII/2025. Perkara 439/PUU-XXIV/2026 ada di watchlist per 15 Desember 2026.
- Hash dan nama file PDF sumber ada di `source_manifest.json`. Snapshot bukan korpus lengkap semua hukum pidana atau seluruh putusan.

## Isi dan format

| File | Unit | Status |
| --- | ---: | --- |
| `data/rag/v2/chunks.jsonl` | 1.928 chunk | lulus validator; `verified_source`; pertahankan status hukum |
| `data/rag/v2/current_articles.jsonl` | 623 record pasal | dua pasal utuh ditandai tidak mengikat |
| `data/rag/v2/current_explanations.jsonl` | 937 record | lima record Penjelasan Pasal 240 ditandai tidak mengikat |
| `data/rag/v2/legal_effects.jsonl` | 5 efek | tiga putusan MK dan dua penghapusan |
| `data/rag/v2/manifest.json` | 1 file | cakupan, tanggal, hash, jumlah, batas, watchlist |
| `data/rag/v2/validation.json` | 1 file | salinan laporan validator |
| `data/rag/candidate_chunks.jsonl` | artefak lama | bukan snapshot RAG v2 |
| `data/rag/verified_pilot_chunks.jsonl` | pilot lama | cakupan terbatas; bukan korpus penuh |

Untuk embedding gunakan `chunks.jsonl`. Pertahankan `legal_status`, `related_legal_effect_ids`, sitasi, locator, dan provenance. Record `not_in_force_as_of_snapshot` boleh dicari untuk pertanyaan historis/status, tetapi tidak boleh ditampilkan sebagai norma berlaku. Paket tidak menyertakan embedding/vector database; hash chunk ada di manifest.

## Metode dan pemeriksaan

Teks diekstrak dari lapisan PDF menggunakan PyMuPDF dan penataan spasial. Teks sumber tidak ditulis ulang oleh LLM. Builder menerapkan konsolidasi amendemen secara reproduktif dan menguji rentang chunk terhadap teks induk. Validator memeriksa hash, provenance, cakupan, efek hukum, dan overlay koreksi Pasal 477. PASS tidak membuktikan bebas salah baca atau cakupan seluruh perkembangan hukum.

## Penggunaan dan batasan

Gunakan paket untuk prototipe yang menampilkan sumber, tanggal snapshot, `legal_status`, dan catatan putusan. Untuk pertanyaan di luar cakupan atau tanpa bukti cukup, aplikasi harus abstain atau menyebut keterbatasan sumber. Status hukum perlu diperiksa ulang setelah 15 Desember 2026.

Retrieval belum melewati benchmark menyeluruh; UI dan jawaban LLM belum dievaluasi lengkap. Review masih single-pass dan pemeriksa independen kedua belum ada. Validator memeriksa konsistensi data dan provenance, bukan kebenaran nasihat hukum. Dataset belum dilisensikan; bedakan lisensi kode, teks turunan, dan PDF sumber sebelum redistribusi.

## Riwayat kurasi Task 1–2 — checkpoint historis, digantikan snapshot v2

> Seluruh bagian historis di bawah mencatat keadaan sebelum snapshot v2. Angka dan statusnya bukan status korpus RAG aktif per 15 Desember 2026. Rujukan aktif adalah bagian awal kartu ini dan manifest v2.

- data/curated/normative_units.jsonl: 1.911 unit (624 pasal, 597 anchor ayat, 690 anchor huruf); 36 teks pasal terverifikasi terhadap sumber dan 588 masih perlu review.
- data/curated/explanations.jsonl: 1.103 unit penjelasan; 936 dari UU 1/2023 (898 parent kandidat, 37 ambigu, 1 umum) dan 167 dari UU 1/2026 (142 dalam konteks butir KUHP Pasal VII, 24 di luar KUHP, 1 umum). Tiga teks penjelasan telah dicocokkan visual dengan sumber.
- Seluruh 624 pasal dan 136 halaman penjelasan memiliki crosscheck OCR dari 365 halaman PDF. Sebanyak 42 halaman perubahan Pasal VII UU 1/2026 juga memiliki OCR pembanding; total cakupan 407 halaman. Mesin OCR en-US merupakan alat diagnostik; hasil tidak dipromosikan otomatis.
- 72 judul yang diabaikan dan tiga selisih pilot telah diputuskan secara visual. Terdapat 91 koreksi 2023 dan 1 koreksi butir 2026 berbukti; 494 catatan perbedaan OCR pasal, 54 item 2026 dengan teks lengkap belum terverifikasi, dan 37 relasi penjelasan belum diputuskan berada di karantina.
- verified_source tidak menyatakan teks berlaku saat ini. Tidak ada snapshot hukum efektif, tidak ada indeks aktif baru, dan tidak ada data fine-tuning.

## Riwayat audit Task 3 — checkpoint historis 13 Desember 2026

Semua 55 target, operasi, subunit, dan batas butir Pasal VII UU 1/2026 dicocokkan dengan citra PDF halaman 9–50. Catatan per butir ada di `audit/amendment_visual_reviews_2026.jsonl`. Empat bunyi penjelasan yang berubah dibandingkan dengan citra kedua PDF. Teks lengkap butir normatif 1 telah dicocokkan visual pada halaman 9–10; 50 butir normatif lain dan 54 pasal lama dalam matriks masih perlu audit teks. Task 4 masih perlu mengecek status hukum. Tidak ada indeks aktif baru yang dibuat.

## Riwayat pilot pembanding Indonesia — 13 Desember 2026

Pilot mencakup 72 unit unik dari 73 halaman: 46 pasal 2023, 12 butir 2026 dan 14 penjelasan terpisah. Empat konfigurasi calibration diuji; pilihan 200 dpi/PSM 6, ind/LSTM. Antrean selisih pada ID yang sama turun dari 47 menjadi 40 (14,9%), sebelum biaya audit agreement. Union antrean dan 30 ID audit yang sama mencakup 71 unit pada Windows versus 70 pada ind. Durasi review tidak tercatat; penghematan waktu belum terbukti.

Sampel 30 agreement memakai 20 bukti visual sebelumnya dan 10 review baru; tidak ditemukan false agreement, tetapi tanpa kasus lintas halaman dan bukan sampel representatif seluruh korpus. Ledger pilot memuat 58 unit berbukti visual dan 14 karantina, termasuk 4 kegagalan alignment. Status kurasi utama tidak diubah atau dijumlahkan dengan hasil pilot.

Holdout sudah dibuka sebelum perbaikan parser TSV tanda kutip; hasil yang diperbaiki deskriptif dan memerlukan konfirmasi baru sebelum perluasan. Model float ind diberikan pengguna dan dicatat hash-nya; asal commit upstream belum terautentikasi. Hasil membandingkan pipeline Windows en-US 120 dpi dengan ind 200 dpi, bukan efek bahasa murni. Rincian metode, gold, metrik, batasan dan reproduksi: [laporan pilot](audit/tesseract_ind_pilot/REPORT.md).
