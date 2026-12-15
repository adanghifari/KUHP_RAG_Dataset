# Changelog dataset KUHP RAG

## 2026-12-15 — Pembaruan efek hukum dan snapshot v2 final

- Memasukkan Putusan MK 282/PUU-XXIII/2025 setelah mencocokkan amar pada halaman/salinan resmi: Pasal 240, Penjelasan Pasal 240, dan Pasal 241 tidak mempunyai kekuatan hukum mengikat. Record sumber diberi status non-operative dan catatan terkait pada chunk.
- Menambahkan perkara 439/PUU-XXIV/2026 ke `legal_watchlist`; pada sumber yang diperiksa belum tercatat putusan final.
- Membangun ulang paket: 623 record pasal, 937 record penjelasan, 5 efek hukum, 1.928 chunk. Scope v2 1.759 target berstatus `verified_source`; scope validator dan validator paket PASS.
- Menyelaraskan panduan paket, skema, kartu dataset, status repo, dan audit rilis. Audit full-corpus v1 tetap `rag_acceptance: NOT_PASSED`; review independen kedua belum ada.
- Aplikasi meneruskan `legal_status` ke prompt dan tampilan sumber. Indeks lokal harus dibangun ulang karena hash chunk berubah.

Perubahan yang memengaruhi snapshot aktif dicatat per tanggal. Catatan ini tidak menggantikan manifest/hash dan laporan validator.

## 2026-12-15 — Snapshot RAG v2, checkpoint awal (disupersede addendum)

- Membekukan paket KUHP per 15 Desember 2026: 623 pasal, 937 penjelasan, 4 efek hukum, 1.927 chunk.
- Menambahkan koreksi visual Pasal 477 sebagai overlay yang dapat direproduksi, dengan rujukan hash PDF, citra halaman 166–167, dan lima perubahan lokal. Data curated asal tetap utuh.
- Memperluas validator untuk memeriksa konsistensi ledger koreksi, sumber/citra, artikel, provenance, dan chunk. Hasil: PASS, 24 pemeriksaan.
- Indeks BM25 + multilingual-E5-small dibuat di repo aplikasi pendamping; artefak indeks tidak disimpan atau dilacak di repo dataset.
- Review sumber tetap single-pass; tidak ada second reviewer independen. Snapshot tidak diklaim bebas dari semua kesalahan ekstraksi.

Perubahan format data harus menaikkan versi format di manifest dan menambahkan catatan migrasi sebelum snapshot baru dirilis.
