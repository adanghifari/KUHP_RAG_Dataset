# Dataset RAG KUHP Indonesia

Ekstraksi lokal dari [UU No. 1 Tahun 2023 tentang KUHP](https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023) dan [UU No. 1 Tahun 2026 tentang Penyesuaian Pidana](https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026). Repositori ini terpisah dari aplikasi LLM dan belum berisi data fine-tuning.

## Status

**Ekstraksi lengkap secara struktural; kurasi hukum penuh belum selesai.** Arsip mencakup 345/345 halaman UU 2023 dan 260/260 halaman UU 2026. Kandidat Pasal 1–624 UU 2023 terdeteksi tanpa nomor terlewat. Bagian perubahan KUHP dalam Pasal VII UU 2026 dipecah menjadi 55 butir. Semua teks hasil ekstraksi otomatis masih berstatus `needs_review` karena lapisan teks PDF mengandung salah baca OCR. Lihat [laporan audit](audit/QA_REPORT.md).

`data/rag/verified_pilot_chunks.jsonl` memuat delapan pasal yang sebelumnya dibandingkan dengan tampilan PDF; hanya berkas pilot ini yang layak digunakan untuk demo jawaban terbatas dengan catatan cakupannya. `data/rag/candidate_chunks.jsonl` menyediakan 815 unit untuk kurasi dan uji retrieval, **belum layak menjadi sumber jawaban hukum tanpa review**. Unit kandidat terdiri dari 624 pasal 2023, 55 butir perubahan 2026, dan 136 halaman penjelasan dari kedua UU. Lampiran UU 2026 di luar KUHP tetap tersedia dalam arsip halaman.

## Struktur

```text
source_manifest.json                    identitas, hash, URL dan jumlah halaman PDF
sources/                                PDF lokal, tidak ikut Git
scripts/build_full_rag_dataset.py       ekstraksi deterministik
data/pages/                             605 halaman lengkap, teks mentah + provenance
data/candidates/                        624 pasal 2023 dan 55 butir perubahan 2026
data/reference/pilot_articles.jsonl     delapan pasal pilot sebagai pembanding
data/rag/candidate_chunks.jsonl         kandidat RAG, seluruhnya needs_review
data/rag/verified_pilot_chunks.jsonl    indeks kecil yang sudah dicek visual
audit/extraction_report.json            cakupan halaman/pasal, anomali, perbandingan pilot
audit/QA_REPORT.md                      ringkasan kualitas dan pekerjaan tersisa
NEXT_TASKS.md                           daftar tugas dan kriteria selesai untuk korpus aktif
DATASET_CARD.md                         asal, kegunaan dan batasan dataset
```

## Bangun ulang

Gunakan Python 3.12 dan `pip install -r requirements.txt`. Unduh PDF dari tautan resmi di atas ke `sources/` dengan nama yang tercantum dalam manifest. Program menolak berkas bila SHA-256 atau jumlah halaman tidak sesuai. Salinan PDF dari proyek lokal tersedia pada mesin pembuat dataset tetapi sengaja tidak dimasukkan ke Git.

```powershell
python scripts/build_full_rag_dataset.py --manifest source_manifest.json --source-root sources --output . --pilot data/reference/pilot_articles.jsonl
```

Program memakai lapisan teks PDF PyMuPDF dan pengurutan posisi. Ia **tidak** menulis ulang teks hukum dengan LLM. `raw_text` tersimpan per halaman dan per pasal, sehingga kesalahan dapat dilacak ke PDF. Judul pasal yang salah baca OCR dinormalisasi hanya untuk menemukan batas unit; teks normatifnya tetap belum dikoreksi otomatis.

## Cara menggunakan

Untuk aplikasi hukum saat ini, muat hanya `verified_pilot_chunks.jsonl` dan tampilkan tautan serta halaman sumber. Jika memakai `candidate_chunks.jsonl` untuk eksperimen pencarian, tampilkan status `needs_review` dan jangan menyajikan isi tersebut sebagai kutipan hukum yang telah diverifikasi. UU 1/2026 juga mengatur hal di luar KUHP, sehingga arsip lengkapnya tidak otomatis menjadi korpus KUHP aktif.

Langkah berikutnya adalah memeriksa OCR, menyambungkan penjelasan ke pasal, memetakan setiap operasi perubahan 2026 ke pasal 2023, dan mengecek status resmi terkait sebelum membuat snapshot KUHP aktif yang lebih luas. Urutan kerja dan kriteria selesainya ada di [NEXT_TASKS.md](NEXT_TASKS.md); temuan awal ada di [laporan audit](audit/QA_REPORT.md).

