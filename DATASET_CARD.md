# Kartu dataset

**Nama:** Dataset RAG KUHP Indonesia, ekstraksi dua UU  
**Tanggal snapshot sumber:** 13 Desember 2026  
**Bahasa:** Indonesia  
**Status:** kandidat ekstraksi; belum seluruhnya diverifikasi secara visual atau dikonsolidasikan secara hukum.

## Asal dan cakupan

- [UU 1/2023, KUHP](https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023): 345 halaman PDF, termasuk batang tubuh dan penjelasan.
- [UU 1/2026, Penyesuaian Pidana](https://peraturan.bpk.go.id/Details/337869/uu-no-1-tahun-2026): 260 halaman PDF; bagian perubahan KUHP dipisahkan dari materi di luar KUHP.
- SHA-256 dan nama berkas sumber tercatat dalam `source_manifest.json`. Kedua PDF disertakan dalam `sources/` agar data dapat dibangun ulang.

## Isi dan format

| Berkas | Unit | Status |
| --- | ---: | --- |
| `data/pages/UU-1-2023.jsonl` | 345 halaman | arsip mentah |
| `data/pages/UU-1-2026.jsonl` | 260 halaman | arsip mentah |
| `data/candidates/kuhp_2023_articles.jsonl` | 624 pasal | `needs_review` |
| `data/candidates/uu_2026_kuhp_amendment_items.jsonl` | 55 butir | `needs_review` |
| `data/rag/candidate_chunks.jsonl` | 815 potongan | `needs_review` |
| `data/rag/verified_pilot_chunks.jsonl` | 8 pasal | pemeriksaan visual pilot terbatas |

Setiap potongan memuat ID sumber, jenis unit, teks, nomor halaman PDF, hash PDF, URL resmi, dan status pemeriksaan. Halaman penjelasan disimpan sebagai unit halaman; ia belum dihubungkan satu per satu dengan pasal yang dijelaskan. Lampiran UU 2026 tetap diarsipkan dalam `data/pages/` meski tidak menjadi potongan KUHP aktif.

## Metode dan pemeriksaan

Teks diambil dari lapisan PDF menggunakan PyMuPDF dengan pengurutan spasial. Nomor judul pasal dengan bentuk OCR seperti `Pasal 4O7`, `Pasa7`, atau `Pasai` dinormalisasi untuk **deteksi struktur saja**. Teks pasal tidak ditulis ulang oleh model dan tidak dianggap benar hanya karena semua nomor ditemukan. Kedelapan pasal pilot dari proyek LLM dipakai sebagai pemeriksaan silang awal; hasilnya tercatat di `audit/extraction_report.json`.

## Penggunaan yang dianjurkan

- Arsip halaman dan kandidat: kurasi, audit, penelitian retrieval, dan pembuatan snapshot hukum berikutnya.
- Delapan pasal pilot: demo RAG terbatas sesuai cakupan pemeriksaan sebelumnya.
- Jangan gunakan 815 kandidat sebagai sumber jawaban hukum final sebelum pemeriksaan teks, pemetaan perubahan, serta status hukumnya selesai.
- Dataset ini bukan dataset Q&A untuk fine-tuning dan tidak memuat data perkara pribadi.

## Batasan penting

OCR PDF diketahui mengandung kesalahan huruf/angka, urutan objek teks dapat berbeda dari urutan baca, dan penanda kelanjutan halaman dapat menyerupai judul pasal. Cakupan 624 judul adalah **cakupan struktur**, bukan bukti semua isi pasal akurat. Butir 2026 masih perlu dipetakan ke versi pasal 2023. Dua PDF saja belum cukup untuk memastikan seluruh pengaruh putusan pengadilan atau perubahan lain pada tanggal penggunaan. Periksa sumber resmi sebelum menaikkan status unit.

