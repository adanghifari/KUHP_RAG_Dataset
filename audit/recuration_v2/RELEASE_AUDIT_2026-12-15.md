# Audit status rilis snapshot RAG KUHP v2 — 15 Desember 2026

## Keputusan

**Status: layak diindeks dan digunakan untuk prototipe RAG bersitasi, dengan pembatasan yang tercantum di bawah.** Ini adalah keputusan untuk paket `data/rag/v2` yang dibekukan pada 15 Desember 2026, bukan sertifikasi bebas kesalahan, pendapat hukum, atau persetujuan penggunaan produksi.

## Bukti validasi

| Pemeriksaan | Hasil | Makna |
| --- | --- | --- |
| Scope recuration v2 | PASS: 1.759 target, semuanya `verified_source`; 0 `needs_review`; 0 ambiguitas mapping | Scope snapshot v2 memiliki teks dan pemetaan terminal sesuai ledger/evidence. |
| Paket RAG v2 | PASS: 24 checks, 0 gagal | Hash, provenance, konsolidasi, efek hukum, sitasi, dan cakupan teks chunk konsisten. |
| Snapshot v2 | 623 record pasal; 937 record penjelasan; 5 efek hukum; 1.928 chunk | Hitungan rekaman, bukan klaim bahwa seluruh rekaman sedang operatif. |
| Status legal dalam chunk | 2 pasal utuh + 5 record penjelasan ditandai tidak mengikat; efek parsial/bersyarat ditautkan | Pengguna aplikasi harus meneruskan metadata dan catatan efek hukum. |
| Audit full-corpus v1 | `audit_consistency: PASS`; `rag_acceptance: NOT_PASSED`; 177 `needs_review`; 12 hold | Gerbang lama tetap belum lulus dan tidak boleh dilaporkan sebagai PASS. Queue v1 bukan status langsung snapshot v2. |

Tidak ada `machine_agreement` di paket: 1.759 target dipromosikan sebagai `verified_source` dengan bukti yang diregistrasi. Label agreement tidak dibuat demi mengejar angka.

## Cakupan isi

Snapshot menyusun 624 target pasal sumber, mengganti 48 teks pasal dari UU 1/2026, menambahkan Pasal 599A, mengeluarkan Pasal 615/616 sebagai norma berlaku, dan menggunakan empat penggantian penjelasan. Ada tiga putusan final MK (275/PUU-XXIII/2025, 27/PUU-XXIV/2026, 282/PUU-XXIII/2025) serta dua pemberitahuan penghapusan. Putusan 282 menyatakan Pasal 240, Penjelasan Pasal 240, dan Pasal 241 tidak mempunyai kekuatan hukum mengikat. Bunyi sumber tersebut tetap disimpan hanya dengan status non-operative dan catatan putusan.

Perkara 439/PUU-XXIV/2026, terkait Pasal 2, dicatat sebagai watchlist. Berita resmi MK pada 14 Desember 2026 melaporkan sidang perbaikan permohonan; pada pemeriksaan sumber untuk snapshot ini belum tercatat putusan final. [Halaman putusan MK untuk Putusan 282](https://www.mkri.id/perkara/persidangan/putusan?search=282%2FPUU-XXIII%2F2025), [salinan resmi](https://s.mkri.id/public/content/persidangan/putusan/putusan_mkri_14867_1787904875.pdf), [laporan resmi perkara 439 tanggal 14 Desember 2026](https://www.mkri.id/berita/pemohon-uji-aturan-peradilan-adat-pertegas-kerugian-konstitusional-26342).

## Batas yang belum tertutup

- Review teks yang diregistrasi masih single-pass; pemeriksaan independen kedua belum dilakukan. Salah baca Pasal 477 yang ditemukan setelah status verified-source menunjukkan risiko residual nyata.
- Validasi bukan pembandingan hukum menyeluruh dan cakupan putusan bukan indeks seluruh putusan MK/pengadilan yang mungkin berpengaruh.
- Retrieval hanya menjalani smoke check terbatas, bukan benchmark berlabel emas yang independen.
- UI dan generasi LLM belum mendapat evaluasi kualitas menyeluruh. Metadata hukum harus terus disertakan untuk mencegah teks yang dibatalkan tampil sebagai hukum berlaku.
- Lisensi dataset belum ditetapkan dan JSON Schema machine-readable belum tersedia.
- Status hukum hanya diperiksa untuk tanggal snapshot. Periksa lagi sumber resmi dan bangun ulang paket/indeks sebelum penggunaan pada tanggal berikutnya.

## Reproduksi dan sumber status

- Manifest snapshot: [`data/rag/v2/manifest.json`](../../data/rag/v2/manifest.json)
- Validator snapshot: [`audit/recuration_v2/rag_snapshot_v2/validation.json`](rag_snapshot_v2/validation.json)
- Validator scope: [`audit/recuration_v2/validation.json`](validation.json)
- Ringkasan scope: [`audit/recuration_v2/RAG_READINESS_REPORT_2026-12-15.md`](RAG_READINESS_REPORT_2026-12-15.md)
- Audit lama v1: [`audit/full_corpus_v1/validation_after_local_work_2026-12-15.json`](../full_corpus_v1/validation_after_local_work_2026-12-15.json)
- Builder: [`scripts/build_rag_snapshot_v2.mjs`](../../scripts/build_rag_snapshot_v2.mjs)
- Validator: [`scripts/validate_rag_snapshot_v2.mjs`](../../scripts/validate_rag_snapshot_v2.mjs)

Untuk membangun ulang: `node scripts/build_rag_snapshot_v2.mjs`, kemudian `node scripts/validate_rag_snapshot_v2.mjs`. Setelah hash chunk berubah, bangun ulang indeks aplikasi.
