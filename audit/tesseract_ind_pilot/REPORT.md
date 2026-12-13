# Pilot OCR Indonesia — 13 Desember 2026

**Keputusan: pilot selesai, belum konklusif untuk perluasan korpus.** Konfigurasi calibration terpilih: Tesseract `ind`, LSTM (`--oem 1`), **200 dpi / PSM 6**. Pada 72 unit berpasangan, antrean selisih turun dari 47 menjadi 40 (14,9%). Audit agreement dan penyiapan gold memerlukan review tambahan; **penghematan waktu manusia belum terukur**. Holdout yang diperbaiki bersifat deskriptif karena parser diperbaiki setelah holdout dibuka.

Data kurasi utama dan ledger sebelumnya tetap sama dengan baseline: 36/624 pasal 2023 `verified_source`, 588 `needs_review`. Bukti tambahan pilot disimpan terpisah. Tidak ada pembandingan seluruh korpus, snapshot hukum efektif, atau indeks RAG aktif.

## Lingkungan dan provenance

- Branch `experiment/tesseract-ind-pilot`, baseline commit `12a2642f575d386a2224392624c3e1f697806005`.
- Executable ditemukan di `C:\Program Files\Tesseract-OCR\tesseract.exe`, versi `5.5.3.20260724`.
- Model dari pengguna di root proyek induk disalin ke `plan/tools/tessdata/ind.traineddata`. Bahasa `ind` dijalankan lewat `--tessdata-dir`; instalasi sistem tidak perlu diubah.
- SHA-256 model: `1f6596041ffb4cd5094e5f98764db43cfde04edb8f02b988f90ebc1353ac73b8`. `combine_tessdata -l` menunjukkan float LSTM, `int_mode=0`. **Distribusi/commit upstream belum terautentikasi**; tipe float saja tidak membuktikan asal `tessdata_best`.
- Render PNG halaman penuh: Poppler `pdftoppm` 26.11.0, tanpa preprocessing. Koordinat PDF: `pdftotext` 24.04.0 dari MiKTeX. Peringatan akses cache MiKTeX tercatat, tetapi exit 0 dan XML koordinat berhasil dibaca. Versi, hash executable, parameter dan stderr tersedia pada `environment.json` / `tool_provenance.json`.
- Hash PDF sesuai manifest: 2023 `975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0`; 2026 `30093fb70627df6a22327bb58a959502634d4efc110cd931291dd135b6eef389`.
- Model, gambar dan cache ada di `/plan/`, yang diabaikan Git. Teks mentah dan kata/koordinat disertakan dalam audit; TSV/TXT lokal mempunyai hash untuk resume.

## Cakupan dan pemilihan

Seed `20261213`. `selection.json` membekukan 48 unit, masing-masing 24 calibration dan holdout. Tiap split: 16 pasal 2023, 3 butir normatif 2026, 1 butir perubahan penjelasan, dan 4 penjelasan terpisah (2 per sumber). Pasal 487, 494, 495 masuk calibration sebagai regresi temuan lama.

Tiga batch tambahan ×24 dipilih sebelum OCR dalam `extension_selection.json`, dengan batas 120 unit. Hanya batch pertama dijalankan karena pool agreement mencapai 32. Daftar batch yang belum dijalankan bukan bukti review.

| Cakupan aktual | Jumlah |
| --- | ---: |
| Unit unik | 72 |
| Pasal 2023 / butir 2026 / penjelasan terpisah | 46 / 12 / 14 |
| Halaman sumber unik | 73 |
| Rekaman halaman-konfigurasi awal | 180 = 45 × 4 |
| Rekaman tambahan | 30; dua memakai cache konfigurasi awal |
| Halaman-konfigurasi unik / gagal OCR | 208 / 0 |
| Gold awal: bukti lama + transkripsi baru | 30 + 18 = 48 |
| Gold setelah audit agreement tambahan | 58 |
| Keputusan pilot: berbukti visual / karantina | 58 / 14 |

Gold baru berasal dari pembacaan tampilan PDF oleh assistant, termasuk semua halaman Pasal 622, 85, 473 serta butir/penjelasan terpilih; bukan audit kedua oleh ahli hukum independen. Bukti lama ada di `selection.json.gold_evidence`, transkripsi baru pada `visual_findings.jsonl`. Ledger pilot memuat 27 rekaman koreksi kandidat, termasuk bukti lama yang dipakai kembali: **bukan 27 temuan baru**, dan tidak diterapkan pada kurasi utama.

## Alignment, normalisasi, dan keputusan

Token text layer dipetakan secara eksak ke koordinat PDF menggunakan rentang sumber dan label cetak. Kedua OCR dibaca pada wilayah yang sama; koordinat gambar dikonversi ke poin PDF. Crop tidak dipilih berdasarkan kecocokan OCR. Teks dan koordinat halaman lengkap mempertahankan konteks di luar wilayah, termasuk tetangga dan tata letak yang dikeluarkan.

Filter posisi pilot sekitar 24,5–90% tinggi halaman, kemudian rentang unit, **belum aturan universal**. Empat unit tambahan tidak dapat dipetakan lengkap: Pasal 20 (PDF 10–11), 64 (22–23), 201 (64–65), 234 (75–76). Semuanya dikarantina dan dihitung sebagai kegagalan kedua pipeline; denominator Windows tidak dibuang. Tidak dilakukan penebakan untuk menghapus halaman gagal.

Normalisasi: NFC, line endings, whitespace antartoken, serta sambungan newline setelah tanda hubung kata yang tetap dipertahankan. Tidak menyamakan O/0, l/1, rupiah, negasi, dan/atau, kategori, label rujukan atau tanda baca. Spasi di dalam token seperti `dan/ atau` tetap menjadi diff. Label risiko konservatif bukan putusan bahwa makna hukum berubah.

`comparison_class` terpisah dari `review_status`. Agreement bukan verifikasi visual. `adjudications.jsonl`, `corrections.jsonl`, dan `quarantine.jsonl` menyimpan keputusan pilot dengan gold/halaman/hash/before/after/diff. Empat kegagalan batas dan sepuluh selisih tambahan tanpa transkripsi lengkap tetap dikarantina.

## Calibration dan holdout yang sudah terpapar

CER/WER memakai Levenshtein dibagi karakter/kata gold setelah normalisasi aman. Agregasi berbobot panjang teks; Pasal 622 memberi bobot besar pada calibration. Ini bukan rata-rata akurasi tiap pasal.

| Calibration: 24 gold | CER | WER | Antrean selisih |
| --- | ---: | ---: | ---: |
| Windows en-US 120 dpi | 0,6192% | 2,4735% | 14 |
| ind 200 dpi / PSM 3 | 0,9199% | 3,6093% | 14 |
| **ind 200 dpi / PSM 6** | **0,4510%** | **2,5492%** | **13** |
| ind 300 dpi / PSM 3 | 0,9521% | 3,7355% | 14 |
| ind 300 dpi / PSM 6 | 0,4760% | 2,7007% | 13 |

Pilihan dibekukan di `chosen_config.json`: minimalkan rentang kritis diketahui yang terlewat, lalu CER, lalu WER. Windows mempunyai WER calibration sedikit lebih rendah daripada pilihan ind; ind tidak menang pada semua metrik.

| Holdout terpapar: 24 gold, setelah perbaikan | CER | WER | Antrean selisih |
| --- | ---: | ---: | ---: |
| Windows en-US 120 dpi | 0,6454% | 3,8885% | 16 |
| ind 200 dpi / PSM 6 | 0,3073% | 1,2472% | 13 |

**Penyimpangan protokol:** parser `csv.DictReader` semula memperlakukan token kutip pada TSV sebagai quoted CSV field. Baris berikutnya dapat tertelan; Pasal 478 sempat salah ditandai kosong. Raw TXT/TSV tetap utuh. Parser diperbaiki menjadi `csv.QUOTE_NONE` dan cache diparse ulang tanpa OCR baru. Label risiko juga diperbaiki untuk membaca konteks kategori/Pasal/ayat/huruf sebelum angka Romawi atau huruf rujukan. DPI/PSM dan normalisasi tidak dituning ulang.

Hasil sebelumnya diarsipkan di `parser_v1_exposed/`, beserta bukti pilihan asli; perubahan/hash dijelaskan di `parser_repair.json` dan `chosen_config_revalidated.json`. Karena holdout sudah dibuka, hasil akhirnya **deskriptif**, bukan konfirmasi pada holdout yang masih murni. Konfirmasi baru yang belum dilihat diperlukan sebelum perluasan.

## Deteksi dan penyebab selisih

| Cakupan rentang token primer → gold | Windows | ind terpilih |
| --- | ---: | ---: |
| Calibration terdeteksi / diketahui | 159 / 161 | 161 / 161 |
| Holdout terpapar terdeteksi / diketahui | 29 / 34 | 34 / 34 |
| Rentang berlabel kritis terlewat: calibration / holdout | 2 / 5 | 0 / 0 |

Ini diagnostic **overlap rentang token**, bukan recall setiap field hukum secara independen. Rentang termasuk ejaan dan spasi dalam token, bukan hanya kesalahan substantif. Windows melewatkan `I` versus huruf `l` pada rujukan Pasal 622 serta beberapa `dan/ atau` versus `dan/atau`; seluruh konteks ada di `metrics.json`. Ind menandai kelima rentang diketahui dari kasus regresi Pasal 487, 494, 495. Perubahan angka/negasi buatan hanya fixture test, bukan observasi nyata.

Pada 58 unit dengan gold: 32 keduanya cocok, 14 hanya primer berbeda, 10 keduanya berbeda, 2 hanya sekunder berbeda. Dua unit merupakan selisih akibat sekunder saja; sepuluh lainnya juga masih mengandung kesalahan sekunder. Angka ini per unit, bukan per karakter.

`format_only` akhir **0**: rekonstruksi spasial sudah membuat whitespace kedua jalur seragam dalam banyak kasus. Ini tidak membuktikan semua selisih lama adalah format. Pada 46 pasal yang sama: Windows lama menandai 35, Windows dengan geometri/normalisasi baru memerlukan review 32, ind memerlukan 26 (termasuk kegagalan batas). Penurunan bersih 35 → 32 belum berarti tiga false positive telah dibuktikan. Angka seluruh korpus 518/624 tidak menjadi denominator pilot.

## Audit agreement dan biaya

Dari pool 32 dipilih 30 dengan seed/aturan beku pada `agreement_selection.json`, sebelum membaca sepuluh kasus baru. Semua sepuluh agreement baru diikutkan, ditambah 20 dengan bukti visual sebelumnya melalui strata yang tersedia. Hasil: **0 false agreement ditemukan / 30 diperiksa**. Komposisi: 20 unit 2023, 10 unit 2026; 11 teks ≥200 karakter, 5 `Cukup jelas.`, **0 lintas halaman**. Kasus lintas halaman tidak terwakili pada sampel agreement; kasus panjang yang berbeda ditangani melalui gold atau karantina.

Ini bukan 30 kasus baru yang independen atau sampel acak populasi seluruh korpus, dan bukan jaminan tingkat kesalahan nol. `agreement_sample.jsonl` membedakan bukti lama dan review baru.

| Antrean pada ID yang sama | Windows | ind |
| --- | ---: | ---: |
| Calibration | 14 / 24 | 13 / 24 |
| Holdout terpapar | 16 / 24 | 13 / 24 |
| Tambahan | 17 / 24 | 14 / 24 |
| Total selisih + kegagalan batas | **47 / 72** | **40 / 72** |
| Union antrean dengan 30 ID audit yang sama | 71 / 72 | 70 / 72 |

Pengurangan antrean: `1 − 40/47 = 14,9%`. Union tidak menggandakan unit audit yang sudah berbeda pada Windows. Audit dipilih dari agreement ind; baris union hanya transparansi biaya pada ID yang sama, **bukan simulasi sampling Windows independen**. Gold seluruh 48 unit awal juga memerlukan review; keseluruhan pilot mempunyai 58 unit berbukti visual dan 14 tertahan. Beban pilot tidak dapat diubah menjadi klaim efisiensi produksi.

Total durasi proses OCR unik **899,60 detik**, render tercatat **124,95 detik**. Wall time pool awal **448,00 detik**, dua worker, di luar ekstraksi bbox/penyiapan gold/review. Durasi proses bukan waktu manusia dan tidak dijumlahkan dengan wall time. Wall time asli tambahan serta durasi review tidak tercatat. Artefak audit sekitar 17 MB pada checkpoint; gambar/model/cache terpisah dan diabaikan Git. Windows 120 dpi en-US versus ind 200 dpi adalah **perbandingan pipeline**, bukan efek bahasa saja.

## Validasi dan reproduksi

Validator utama dan pilot lulus; **17 test lulus**. Cakupan test mencakup token kritis, kutip TSV, cache rusak, kegagalan render yang tersimpan/dapat dicoba ulang, tetangga unit, false agreement sintetis, provenance dan larangan promosi otomatis. Sembilan artefak comparison/metrik/keputusan menghasilkan hash identik pada rebuild memakai cache. Bukti: `validation.json`, `resume_check.json`, `reproducibility.json`.

Dari root `KUHP_RAG_Dataset`, dengan Poppler di PATH dan model lokal tersedia; jangan jalankan `--prepare` lagi karena snapshot sudah beku:

```powershell
# Preflight dan satu halaman uji
python scripts/execute_tesseract_pilot.py --tesseract "C:\Program Files\Tesseract-OCR\tesseract.exe" --tessdata "plan/tools/tessdata" --smoke-only
# Reproduksi OCR dan comparison dari cache yang diverifikasi
python scripts/execute_tesseract_pilot.py --tesseract "C:\Program Files\Tesseract-OCR\tesseract.exe" --tessdata "plan/tools/tessdata"
python scripts/compare_tesseract_units.py --split calibration
python scripts/compare_tesseract_units.py --split holdout
python scripts/extend_tesseract_pilot.py
python scripts/summarize_tesseract_pilot.py
python scripts/validate_curated.py
python scripts/validate_tesseract_pilot.py
python -m unittest discover -s tests -v
```

Raw OCR dapat dihitung ulang; gold dan keputusan visual tidak dibuat otomatis dari mesin. `ocr_run.json` mempertahankan wall time run awal; rerun dicatat di `ocr_run_latest.json`. Pada perangkat lain, sesuaikan executable/model; jika hash berbeda gunakan output eksperimen terpisah. Bukti asli tetap tersedia. `dependency_checkpoint.md` menyimpan kondisi blocked sebelum model tersedia.

## Keputusan perluasan

| Gerbang | Hasil |
| --- | --- |
| Cakupan/provenance dan kegagalan tercatat | Lulus untuk 72 unit |
| Rentang kritis diketahui terlewat pada hasil diperbaiki | 0, tetapi holdout sudah terpapar |
| Agreement minimal 30 | Terpenuhi; hanya 10 baru, tanpa lintas halaman |
| Efisiensi setelah audit / durasi manusia | Antrean berkurang; waktu belum terbukti |
| Validator, test, rebuild, tanpa promosi otomatis | Lulus |
| Konfirmasi belum dilihat setelah perbaikan | **Belum** |

Berikutnya: bekukan perbaikan, siapkan konfirmasi baru yang belum dilihat dengan kasus lintas halaman/angka/negasi dan gold sebelum comparison, catat durasi review nyata, serta telusuri asal model upstream. Tinjau empat kegagalan alignment dan uji kembali jika aturan berubah. Setelah hasil konfirmasi ditinjau dan perluasan disetujui, baru proses seluruh 624 pasal, 55 butir dan penjelasan KUHP terkait. Verifikasi penuh Task 1-2 tetap terbuka.
