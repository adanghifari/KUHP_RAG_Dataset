# Pemulihan snapshot antrean — 14 Desember 2026

## Ringkasan

Batch `penjelasan_p267_pasals103-111_v1.json` didaftarkan dengan `queue_snapshot` yang sudah dipakai oleh checkpoint sebelumnya. Pada saat itu, registrar belum menolak nama berkas yang ada; antrean aktif 1.675 unit menimpa path snapshot lama yang sebelumnya berisi 1.686 unit.

## Pemulihan dan bukti

Snapshot 1.686 unit dibangun ulang secara deterministik dari scope 1.758 target yang dibekukan dan baris candidate pada `comparisons.jsonl`. Status awal `verified_source` dan 33 source-review record pertama digunakan untuk merekonstruksi status pada checkpoint tersebut.

Hasilnya:

- Baris antrean hasil rekonstruksi: 1.686.
- SHA-256 antrean hasil rekonstruksi: `23d56760007199e5f6c1e01a55fccc92fa11b8c0bf0f451fd95437cf9b3fe20a`.
- Hash tersebut sama dengan nilai yang tersimpan di keluaran validator sebelum batch p.267.
- Hash source-review prefix 33 record: `8d46051384df8f94db5416a0c192cae383d39667f304ff79352843da107878f7`.
- Snapshot tepat setelah batch p.267 (1.675 unit) disalin ke nama baru `review_queue_after_penjelasan_p267_pasals103-111_v1.jsonl`. Snapshot terbaru setelah batch pp.310–312 berisi 1.665 unit di `review_queue_after_penjelasan_p310-312_pasals412-417_v1.jsonl`.

Isi antrean lama dapat direkonstruksi persis berdasarkan hash. Timestamp asli manifest lama tidak tersimpan dan tidak diklaim pulih; manifest yang dipulihkan menandai dirinya sebagai rekonstruksi dan mencatat metode tersebut. Pemetaan batch terdampak ke snapshot saat ini disimpan dalam `snapshot_recovery_log.json`.

## Perbaikan proses

`register_source_review_batch.py` sekarang memeriksa nama snapshot dan manifest sebelum memutasi ledger. Jika salah satunya sudah ada, proses berhenti. Setiap batch baru harus memilih nama snapshot unik. Validator full-corpus menguji hash snapshot lama, snapshot p.267 yang dipulihkan, manifestnya, serta kesesuaian queue hash dengan manifest checkpoint tersebut; snapshot p.310–312 direkonsiliasi terpisah dengan antrean aktif.

Tidak ada perubahan status kurasi yang dilakukan selama pemulihan ini. Setelah dua batch tambahan, status terkini 93 `verified_source`, 0 `machine_agreement`, dan 1.665 `needs_review`; dua hold tetap terbuka dan penerimaan RAG `NOT_PASSED`.
