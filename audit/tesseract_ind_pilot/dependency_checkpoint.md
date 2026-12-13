# Pilot Tesseract Indonesia — checkpoint persiapan

Tanggal: 13 Desember 2026. Status: BLOCKED pada dependency preflight; eksperimen OCR belum dijalankan.

## Hasil aktual

- Branch kerja: experiment/tesseract-ind-pilot, baseline commit 12a2642f575d386a2224392624c3e1f697806005.
- SHA-256 kedua PDF dan seluruh halaman arsip cocok. pdfinfo mengonfirmasi 345 dan 260 halaman.
- Baseline artefak dibekukan dalam baseline.json. Kandidat, hasil kurasi, ledger visual dan karantina lama tidak berubah.
- Sampel dibekukan sebelum OCR dengan seed 20261213 dalam selection.json: 48 unit unik, 24 calibration dan 24 holdout.
- Tiap split: 16 pasal 2023, 3 butir normatif 2026, 1 butir perubahan penjelasan 2026, 2 penjelasan dari masing-masing sumber.
- Sampel menggunakan 45 halaman unik. Kasus lintas halaman termasuk Pasal 622, 85 dan 473. Pasal 487, 494, 495 berada pada calibration.
- 30 unit memakai bukti visual yang sudah ada; 18 unit masih memerlukan transkripsi lengkap sebelum CER/WER bisa dihitung. Sampel mengutamakan cakupan dan kasus terverifikasi yang tersedia; bukan sampel representatif populasi.
- Pemeriksaan prasyarat mencatat ocr_executed=false. Tidak ada perubahan status verified_source/machine_agreement atau promosi dataset.

## Blocker teramati

Tesseract tidak tersedia di PATH dan tidak ditemukan dalam pencarian tesseract.exe serta ind.traineddata pada C:/Program Files, C:/Users/ardhi/AppData/Local/Programs, C:/Users/ardhi/.codex, D:/workspace dan C:/Users/ardhi/AppData/Local/hermes. Pencarian ini tidak mencakup seluruh perangkat.

Percobaan akses model resmi:

    curl.exe -I -L --max-time 20 https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/ind.traineddata

menghasilkan: curl (6) Could not resolve host: raw.githubusercontent.com.

Ini kegagalan resolusi jaringan shell, bukan hasil pengujian OCR atau penolakan persetujuan pengguna. Versi executable dan hash model belum bisa diperiksa. preflight.json mencatat tiga dependensi yang belum tersedia.

## Verifikasi yang sudah dijalankan

- python -m unittest discover -s tests -v: 9/9 passed (5 test existing dan 4 test persiapan pilot).
- Validator kurasi existing: PASS structural validation.
- Hash seluruh input yang dibekukan masih identik sesudah persiapan.
- Test baru menguji sampel/disjoint split dan bukti gold, penolakan overwrite baseline beku, executable hilang, dan executable tanpa bahasa ind.

Test ini memeriksa persiapan dan penanganan kegagalan. Test belum memeriksa akurasi OCR, diff baru, alignment baru, atau promosi machine_agreement karena bagian eksperimen tersebut belum diimplementasikan/dijalankan.

## Melanjutkan dari checkpoint

Diperlukan lokasi executable Tesseract yang dapat dijalankan dan direktori berisi ind.traineddata; model harus berasal dari tessdata_best dengan versi/commit yang dapat ditelusuri. Keduanya dapat ditempatkan dalam plan/tools/ agar lokal dan diabaikan Git. Jika sudah ada instalasi lain, cukup gunakan path yang tepat.

Pemeriksaan ulang yang sudah tersedia:

    python scripts/run_tesseract_pilot.py --tesseract "<lokasi tesseract.exe>" --tessdata "<direktori ind.traineddata>"

Command ini hanya preflight. Exit code 2 berarti dependensi belum lengkap. Keberhasilan dependency check masih memerlukan smoke test OCR.

Pekerjaan berikutnya setelah blocker terbuka: lengkapi 18 transkripsi visual, implementasikan runner OCR/TSV dan alignment, jalankan empat konfigurasi pada calibration, bekukan pilihan, evaluasi holdout, kemudian sampling agreement sesuai plan. Laporan ini tidak menyatakan pilot selesai.

## Hasil eksperimen

| Ukuran | Status |
| --- | --- |
| OCR ind 200/300 dpi | Belum dijalankan |
| CER/WER calibration dan holdout | Belum tersedia |
| Selisih format yang berhasil disaring | Belum diukur |
| Kesalahan substantif yang lolos | Belum diukur |
| Sampel agreement | Belum dapat dipilih |
| Pengurangan antrean review | Belum diukur |
| Penghematan waktu | Belum diukur |

Tidak ada keputusan kelulusan/perluasan korpus penuh pada checkpoint ini.
