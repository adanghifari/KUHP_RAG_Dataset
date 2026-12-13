# Eksekusi V2 - checkpoint 13 Desember 2026

Status: persiapan dan perbaikan batas terbatas telah dikerjakan. Integrasi primer PyMuPDF tertahan dependensi; holdout belum dipilih atau dievaluasi. Full-corpus processing belum dijalankan, gerbang belum lulus.

## Hasil aktual

- scope_manifest.json membekukan 1.758 target: 624 pasal, 55 butir, 1.079 penjelasan (935 konteks KUHP 2023, 142 konteks KUHP 2026, dua penjelasan umum). Ke-24 penjelasan other_provisions dikecualikan dengan alasan per unit; arsipnya dipertahankan. Ini inventaris, bukan bukti seluruh target sudah dibandingkan.
- Target mencatat ID, sumber, URL resmi sesuai manifest, SHA-256 PDF, halaman, rentang sumber/locator, parent/status kandidat dan relasi. Relasi ambigu tetap ada; inventaris tidak mengesahkan parent yang belum terbukti.
- baseline.json dan evaluation_protocol.json dibekukan sebelum tuning V2/holdout baru. Target pengurangan residual 25% adalah kriteria yang belum diukur, bukan hasil.
- conflict_diagnoses.jsonl memuat semua 40 konflik lama: empat penyebab batas dikonfirmasi visual, 36 konflik teks diberi kelompok kandidat dan status penyebab belum pasti. Belum ada pelimpahan otomatis seluruh konflik ke antrean manual.
- conflict_patterns.json mengelompokkan diff menurut pola berulang serta menghitung unit dan kejadian. Contoh angka/label seperti (l)/(1) tidak diterapkan sebagai substitusi otomatis. Frekuensi bukan bukti teks yang benar.
- Delapan gambar PDF (10-11, 22-23, 64-65, 75-76) telah dilihat. Pasal 20, 64, 201, 234 berakhir pada halaman pertama; halaman berikutnya mulai dengan pasal berikutnya. Rentang ekstra hanya mencakup header/nomor halaman/blank. Bukti gambar dan hash ada pada boundary_visual_reviews.jsonl.
- Aturan trailing_header_prefix_v1 memperbaiki empat rentang tersebut dalam artefak V2. Memerlukan nomor halaman cetak, judul pasal berikutnya yang berurutan, dan tidak ada teks lanjutan di antara keduanya. Tidak memakai daftar nomor pasal khusus; continuation nyata, judul tidak berurutan, atau marker hilang tetap dipertahankan. Before/after dan fragmen yang dikeluarkan ada pada boundary_repairs.jsonl.
- Adapter ekstraksi teks/kata/koordinat langsung PyMuPDF ditulis pada scripts/automation_v2.py. Entry point primary-development hanya menarget 73 halaman development yang sudah pernah dipakai pilot; tidak menyediakan entry point OCR seluruh korpus. Adapter belum berhasil dijalankan karena dependency tidak tersedia.

## Blocker yang benar-benar ditemukan

Python aktif: C:\Users\ardhi\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe. Import pymupdf gagal. Python bundled runtime yang diperiksa juga belum memilikinya.

Pemasangan dijalankan dari root KUHP_RAG_Dataset, termasuk perintah python -m pip yang diminta pengguna. uv gagal mengakses pypi.org karena DNS. pip mengembalikan No matching distribution found, termasuk dengan index PyPI eksplisit; pemeriksaan import tetap gagal. Ini tidak membuktikan PyMuPDF tidak mendukung perangkat pengguna; yang terbukti ialah dependensi belum berhasil tersedia pada runtime ini. installation_attempts.json dan dependency_preflight.json menyimpan rincian hasil.

Jalur primer tidak diganti dengan Poppler, pdfplumber, atau pembaca lain untuk menyebut eksperimen sebagai PyMuPDF versus Tesseract. Tidak ada angka agreement V2, CER/WER V2, atau kelulusan holdout yang diklaim.

## Verifikasi yang telah dijalankan

- 22/22 unit test lulus: 17 sebelumnya dan lima test V2, termasuk aturan header, blank setelah marker, continuation nyata tidak terhapus, judul/marker ambigu menahan perbaikan, pemisahan label struktural dari isi, serta cakupan inventaris/diagnosis.
- Validator persiapan V2 lulus untuk provenance, denominator, reproduksi empat perbaikan dan hash delapan gambar. Ini bukan kelulusan integrasi primer atau kualitas holdout.
- Validator pilot lama tetap lulus; data kurasi, PDF, ledger dan metrik pilot sebelumnya sesuai hash baseline.
- Enam artefak persiapan menghasilkan hash identik pada rerun prepare. Reproduksi pipeline penuh belum diuji.

## Melanjutkan setelah dependensi tersedia

Dari PowerShell perangkat pengguna yang dapat mengakses paket, pada folder repo:

```powershell
python -m pip install --target plan/tools/python pymupdf
python -c "import sys; sys.path.insert(0, 'plan/tools/python'); import pymupdf; print(pymupdf.__version__)"
```

Alternatif jika jaringan perangkat juga terbatas: sediakan wheel resmi yang cocok dengan interpreter/platform, atau path Python yang sudah memiliki PyMuPDF. Model ind dan Tesseract yang sebelumnya berfungsi tidak perlu dipasang ulang.

Sesudah import berhasil, checkpoint teknis berikut:

```powershell
python scripts/automation_v2.py primary-development
```

Perintah tersebut baru mengekstrak halaman development. Pekerjaan yang masih harus dilakukan: integrasi geometri dinamis dan coverage halaman penuh; pemeriksaan batas Tesseract yang terpisah; baseline V2 berpasangan; analisis/perbaikan konflik teks serta fallback yang dipilih tanpa kemiripan primer; pembekuan implementasi; pemilihan dan gold holdout baru sebelum membuka comparison; audit agreement baru; penilaian seluruh gate kualitas/efisiensi. Jangan mengartikan ekstraksi development berhasil sebagai pipeline telah lulus.

Setelah seluruh gate lulus, minta persetujuan pengguna atas hasil konkret sebelum full-corpus processing. Tidak ada approval penuh yang diasumsikan dari instruksi mengeksekusi rencana V2.
