# Laporan kesiapan korpus RAG KUHP — 15 Desember 2026

> **Addendum superseding — 15 Desember 2026.** Bagian ini menggantikan hitungan dan cakupan efek hukum pada laporan awal di bawah. Snapshot v2 final memuat 623 record pasal, 937 record penjelasan, 5 efek hukum (3 putusan MK dan 2 penghapusan), serta 1.928 chunk. Putusan 282/PUU-XXIII/2025 diterapkan; Pasal 240, Penjelasan Pasal 240, dan Pasal 241 ditandai tidak mempunyai kekuatan hukum mengikat. Validator paket: PASS, 24 pemeriksaan, 0 gagal. Scope v2: 1.759 `verified_source`, 0 `needs_review`, 0 mapping ambigu. Full-corpus v1 tetap `audit_consistency: PASS` tetapi `rag_acceptance: NOT_PASSED` (177 `needs_review`, 12 hold) untuk scope historis. Lihat [audit rilis](RELEASE_AUDIT_2026-12-15.md). Angka di bagian laporan awal adalah checkpoint sebelum Putusan 282 diterapkan dan bukan status final.

## Checkpoint awal sebelum addendum

Snapshot data/rag/v2/ berhasil dibangun dan lulus validator paket. Berkas chunks.jsonl dapat langsung digunakan sebagai masukan tahap embedding/vector store pada aplikasi RAG. PASS membuktikan konsistensi sumber, struktur, konsolidasi, provenance, dan cakupan chunk sesuai pemeriksaan yang tercatat; bukan sertifikasi akurasi hukum menyeluruh.

| Keluaran | Jumlah |
| --- | ---: |
| Pasal dalam teks hukum snapshot | 623 |
| Penjelasan berlaku | 937 |
| Catatan dampak hukum | 4 |
| Potongan retrieval | 1.927 |
| Butir perubahan UU 1/2026 terverifikasi | 55 |
| Teks pasal lama yang diganti | 48 |
| Pasal baru | 1 (Pasal 599A) |
| Pasal dihapus | 2 (Pasal 615 dan 616) |
| Penjelasan yang diganti | 4 |
| Dampak Putusan MK | 2 |
| Status record yang diindeks | seluruhnya verified_source |

Chunk terbesar berisi 2.341 karakter. Pasal dipecah pada batas ayat; ayat yang sangat panjang dipecah lagi pada batas huruf yang tercetak. Penjelasan umum yang panjang dibagi di batas paragraf/kalimat. Setiap bagian menyimpan offset dan potongan teks sumber agar kelengkapan dapat diperiksa ulang.

## Proses dan aturan penyusunan

1. Membaca hanya data dalam scope v2 yang sudah verified_source dan bukti review yang masih aktif. Review yang diretrak tidak dipakai.
2. Menggunakan 624 teks pasal 2023 terverifikasi sebagai dasar. Untuk 48 pasal yang diubah, mengambil bunyi pasal utuh dari teks verifikasi UU 1/2026; menambahkan Pasal 599A; mengeluarkan Pasal 615 dan 616.
3. Menyusun kembali penjelasan yang berlaku. Empat teks lama yang diganti tidak dipertahankan sebagai teks aktif; penggantinya ditautkan ke review visual UU 1/2026.
4. Meninggalkan 142 unit amendment_context_only sebagai konteks historis, bukan menyajikannya sebagai penjelasan KUHP efektif. Materi UU 1/2026 di luar KUHP juga tidak dimasukkan.
5. Menambahkan catatan hukum untuk dua putusan yang tercantum pada halaman JDIH BPK UU 1/2023: Putusan 275/PUU-XXIII/2025 terkait Pasal 220 ayat (1), dan Putusan 27/PUU-XXIV/2026 terkait Pasal 237 huruf c.
6. Membentuk chunks.jsonl dengan metadata sitasi: ID record, Pasal/Ayat/Huruf, undang-undang sumber, halaman PDF, SHA-256, URL resmi, status review, dan rujukan bukti.
7. Menyimpan bukti visual tambahan untuk Penjelasan Pasal 622–624 pada PDF p.345. Ketiganya sebelumnya berstatus verified_source namun belum memiliki bukti gambar di ledger review aktif.
8. Setelah uji retrieval menemukan artefak baca pada Pasal 477, mencocokkan teks ke citra PDF p.166–167 pada 300 dpi dan mencatat lima koreksi lokal di audit/recuration_v2/rag_snapshot_v2/manual_visual_corrections.jsonl. Bukti citra, hash, rentang baris, teks hasil koreksi, dan hash teks disimpan dalam ledger serta manual_visual_checks.jsonl. File curated asal tidak diubah; builder menerapkan overlay auditabel.

Teks sumber tidak ditulis ulang oleh model. Normalisasi output hanya merapikan whitespace horizontal/tepi baris untuk memudahkan retrieval. Hash transkripsi sumber dan hash teks indeks disimpan terpisah.

## Validasi yang dijalankan

Validator scripts/validate_rag_snapshot_v2.mjs menghasilkan PASS dengan pemeriksaan:

- hash PDF sumber dan hash seluruh input/keluaran cocok;
- cakupan 623 pasal, 937 penjelasan, dan 4 efek hukum cocok dengan manifest;
- tidak ada Pasal 615/616 pada daftar pasal berlaku; Pasal 599A ada;
- 48 penggantian pasal, satu penyisipan, empat penggantian penjelasan, dua putusan, dan dua penghapusan direkonsiliasi;
- semua ID chunk unik dan semua record retrievable berstatus verified_source;
- rentang karakter chunk menutupi bunyi setiap pasal dan penjelasan secara utuh tanpa celah atau tumpang tindih;
- metadata sitasi dan halaman tersedia untuk semua materi berbasis PDF;
- catatan Putusan MK terpasang pada chunk Pasal 220 dan 237;
- ledger koreksi Pasal 477 cocok dengan hash PDF dan citra sumber, dan koreksi yang sama digunakan pada record pasal serta chunk retrieval.

Hasil tersimpan di audit/recuration_v2/rag_snapshot_v2/validation.json dan salinannya di data/rag/v2/validation.json.

## Sumber resmi dan status waktu

Snapshot bertanggal 15 Desember 2026. JDIH BPK mencatat UU 1/2023 berlaku mulai 2 Januari 2026, status Berlaku, diubah oleh UU 1/2026, serta menampilkan dua putusan uji materi di atas. UU 1/2026 juga mengubah banyak aturan di luar KUHP; bagian tersebut sengaja di luar cakupan dataset ini.

## Batasan yang harus dipertahankan

- Snapshot hanya mencakup KUHP dalam UU 1/2023 setelah amendemen KUHP dalam UU 1/2026. Ia bukan korpus lengkap seluruh delik pidana di Indonesia.
- Dua putusan MK adalah putusan material yang tercatat di halaman BPK yang diperiksa; dataset tidak menjanjikan indeks seluruh putusan atau peraturan yang mungkin relevan.
- PASS menguji provenance, rekonsiliasi dan bentuk paket, bukan akurasi nasihat hukum.
- Review teks terdokumentasi sebagai single-pass; tidak ada second reviewer independen.
- Indeks lokal multilingual-E5-small + BM25 sudah dibuat pada repo aplikasi pendamping, dengan 1.927 chunk dan vektor 384 dimensi. Uji source-only terbatas mencakup pencarian Pasal 477 ayat (1), Pasal 492, perbandingan pencurian/penggelapan, efek Putusan MK terkait Pasal 220, serta abstention untuk pertanyaan sampah di sungai. Ini smoke check, bukan benchmark retrieval menyeluruh.
- UI Gradio dan generasi jawaban oleh LLM tidak dijalankan. Dataset Q&A, fine-tuning, serta evaluasi jawaban hukum masih terpisah dan belum dikerjakan.

## Addendum pemeriksaan retrieval dan koreksi Pasal 477 — 15 Desember 2026

Uji source-only pertama kali menampilkan salah baca pada Pasal 477 meskipun unit dasarnya berstatus `verified_source`. Pemeriksaan visual PDF p.166–167 menemukan dan mengoreksi: `nalkah` → `nafkah`, marker halaman `-t67-` yang tersisip, `dikehendali` → `dikehendaki`, `bersama-sarna` → `bersama-sama`, serta baris terpisah `tidak`/`diketahui` yang digabung dengan spasi. Ledger menyimpan teks sebelum/sesudah, sumber PDF dan citra ber-hash, rentang halaman/baris, reviewer, tanggal, dan hash teks hasil.

Builder menerapkan koreksi hanya jika setiap teks sebelum cocok tepat satu kali, seluruh citra dan sumber cocok dengan hash yang dibekukan, dan hasilnya sama persis dengan `verified_text`. Validator memeriksa lagi ledger, hash, teks pasal, provenance, dan pemakaian pada chunk. Hasil ulang: **PASS**, 623 pasal, 937 penjelasan, 4 efek hukum, 1.927 chunk.

Temuan ini juga menunjukkan bahwa status review satu putaran tidak menjamin tidak ada salah baca lain. Pemeriksaan pencarian yang dijalankan hanya smoke check pada beberapa pertanyaan; tidak ada telaah visual ulang penuh oleh reviewer kedua. Maka snapshot **siap diindeks dan digunakan untuk prototipe RAG dengan sitasi**, tetapi belum dinyatakan bebas dari semua kesalahan ekstraksi atau siap sebagai sumber nasihat hukum otomatis. Uji ini tidak memanggil LLM untuk membuat jawaban dan tidak meluncurkan UI.

## Artefak

- Paket: data/rag/v2/
- Builder: scripts/build_rag_snapshot_v2.mjs
- Validator: scripts/validate_rag_snapshot_v2.mjs
- Validasi overlay sumber: audit/recuration_v2/validation.json
- Validasi snapshot RAG: audit/recuration_v2/rag_snapshot_v2/validation.json
- Bukti p.345: audit/recuration_v2/rag_snapshot_v2/manual_visual_checks.jsonl
- Ledger koreksi Pasal 477: audit/recuration_v2/rag_snapshot_v2/manual_visual_corrections.jsonl
- Citra sumber p.166–167: audit/recuration_v2/evidence_images/UU-1-2023-p166-300dpi.png dan UU-1-2023-p167-300dpi.png
- Skema data: data/rag/v2/SCHEMA.md (referensi manusia; JSON Schema formal belum tersedia)
- Riwayat rilis: CHANGELOG.md
