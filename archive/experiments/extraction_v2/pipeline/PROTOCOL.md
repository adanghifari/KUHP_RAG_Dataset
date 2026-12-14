# Protokol ekstraksi dan verifikasi V2

## 1. Tujuan dan prinsip

Tujuan V2 adalah menghasilkan kandidat dataset hukum yang mempertahankan teks sumber dan urutan tata letak secara dapat dilacak, memisahkan heading buku/bab/bagian/paragraf dari isi pasal tanpa kehilangan teks, membuat kesalahan batas terlihat sebagai anomali dengan bukti halaman, dan memungkinkan pemeriksaan oleh agent pada citra PDF dengan keputusan tercatat.

Prinsip wajib:
- PDF yang terdaftar di source_manifest.json adalah sumber otoritatif untuk bunyi dokumen.
- Jangan menebak karakter yang kabur. Tandai untuk resolusi atau pemeriksaan lebih tinggi.
- Jangan menggunakan LLM untuk menulis ulang atau memperbaiki isi hukum.
- Jangan menghapus baris dari hasil mentah. Turunan boleh memisahkan baris, tetapi harus menyimpan referensi ke baris asal.
- Perubahan V2 tidak menulis ke kurasi lama dan tidak mengubah status RAG lama.
- Status struktur, ketepatan bunyi, mapping, dan keberlakuan hukum adalah hal terpisah.

## 2. Temuan yang memicu V2

Audit pola pada data/candidates/kuhp_2023_articles.jsonl menemukan 167 dari 624 kandidat memiliki baris yang cocok dengan pola heading BUKU, BAB, Bagian, atau Paragraf. Pemeriksaan visual pada UU 1/2023 p.4 mengonfirmasi contoh Pasal 3: Bagian Kedua dan Paragraf 1 ada di PDF sebelum Pasal 4, tetapi ikut tersimpan di teks kandidat Pasal 3. Temuan Pasal 3 adalah satu kasus yang sudah dikonfirmasi; hasil regex lainnya masih antrean triase.

## 3. Tahapan

### A. Bekukan identitas sumber dan baseline

- Baca manifest sumber; cocokkan SHA-256 dan page count dengan kedua PDF lokal.
- Simpan hash script, versi Python/PyMuPDF, hash input legacy, waktu run, ID run, dan parameter.
- Tolak overwrite atas run ID yang sudah ada.
- Tidak menjalankan OCR atau mengubah status dalam tahap ini.

### B. Ekstrak tata letak secara lossless

Untuk setiap halaman, simpan:
- teks asli hasil text layer dalam urutan objek PDF dan urutan visual;
- setiap baris dengan ID deterministik, urutan sumber/visual, bounding box, teks span, nama font, ukuran, dan flag font;
- nomor halaman PDF, label halaman bila ada, dimensi halaman, ID sumber, dan hash sumber;
- hash teks halaman/rekaman untuk mendeteksi perubahan run.

Data ini adalah bukti ekstraksi, bukan teks yang sudah disahkan. Layout disimpan supaya agent dapat menilai apakah teks berada di header/footer, heading, atau isi utama.

### C. Segmentasi konservatif

- Akar pasal hanya kandidat bila label lengkap dan posisi/layout-nya konsisten; label dengan elipsis di batas bawah halaman diperlakukan sebagai continuation cue, bukan otomatis akar pasal baru.
- Label BUKU, BAB, Bagian, dan Paragraf serta judul tepat sesudahnya disimpan sebagai konteks struktur terpisah.
- Baris yang tidak dapat dipastikan sebagai heading tetap menjadi body_candidate dan diberi flag, bukan dihapus.
- Semua baris halaman tetap tersedia di page_layout.jsonl, termasuk header, nomor halaman, penanda, dan footer. Penyaringan kandidat unit hanya bersifat turunan dan tercatat.
- Unit memakai line ID/rentang halaman sebagai provenance. Isi tidak dinormalisasi secara substantif.

### D. Deteksi anomali otomatis

Antrean setidaknya meliputi:
- heading struktur yang ditemukan dalam kandidat teks lama atau kandidat isi baru;
- pasal hilang, ganda, urutan lompat, label tidak yakin, atau label elipsis;
- pasal kosong/terlalu pendek, tanpa halaman/span, atau rentang sumber tidak berurutan;
- teks yang bergeser karena urutan objek berbeda dengan urutan visual;
- potongan header/footer atau nomor halaman yang menempel pada isi;
- karakter/baris dengan indikasi text-layer cacat dan span yang melintasi halaman.

Pola otomatis adalah alat untuk menemukan titik review; bukan keputusan koreksi.

### E. Verifikasi langsung oleh agent

Untuk setiap klaster halaman yang masuk antrean:
1. Buka citra halaman sumber terlebih dahulu; catat ID PDF, halaman, hash citra, dan area/line ID yang diperiksa.
2. Identifikasi secara visual heading, nomor pasal, awal/akhir teks, dan teks yang berlanjut ke halaman berikutnya.
3. Saat mengaudit akurasi mesin, transkripsi sumber dibuat sebelum melihat keluaran ekstraktor.
4. Putuskan salah satu: match, corrected_from_source, boundary_issue, unreadable, atau needs_second_review.
5. Simpan teks sebelum/sesudah, line ID, bukti visual, alasan, pemeriksa, waktu, dan hash pada ledger append-only.
6. Unit hanya dapat diberi verified_source jika bunyi serta batasnya terbukti. Bila citra tidak cukup jelas, jangan menebak; tahan dan minta render resolusi lebih tinggi atau second reviewer.

Review dilakukan per halaman/klaster agar satu halaman bisa sekaligus menyelesaikan akhir pasal sebelumnya, heading baru, dan awal pasal berikutnya. Ini menghemat waktu dengan menjaga jejak pemeriksaan.

### F. Pembanding ekstraksi

- OCR Indonesia independen boleh digunakan untuk membuat diff dan prioritas.
- Kesepakatan PyMuPDF dan OCR bukan bukti kebenaran; dua mesin bisa mengulang kegagalan layout yang sama.
- Jangan mengganti angka, negasi, huruf, nomor pasal/ayat, kategori denda, nilai, atau tanda baca substantif secara otomatis.
- Kandidat machine_agreement mensyaratkan holdout baru, disjoint dari development, transkripsi sumber independen, ambang false-agreement dibekukan sebelum hasil dibuka, dan nol pelanggaran aturan kritis. Sampel lama yang sudah dibuka tidak dapat digunakan sebagai holdout baru.

## 4. Format minimum rekaman verifikasi

Satu rekaman ledger minimal berisi:
- review_id, run_id, unit_id, law_id, pdf_pages;
- source_sha256, page_image_sha256, candidate_text_sha256;
- line_ids/bbox yang diperiksa;
- review_method, outcome, reviewer, reviewed_at;
- teks kandidat dan teks sumber/transkripsi yang diperlukan untuk memahami keputusan;
- differences, boundary_decision, reason, second_review_status.

Ledger append-only. Koreksi baru membuat versi/rekaman berikutnya dan merujuk temuan sebelumnya; tidak mengedit riwayat review secara diam-diam.

## 5. Gate dan status

- needs_review: default untuk semua unit baru.
- verified_source: pemeriksaan langsung terhadap citra PDF menyatakan teks dan batas sesuai.
- machine_agreement: hanya setelah prosedur holdout independen lulus dan unit termasuk dalam pool yang protokolnya cakup.
- Gate penuh gagal jika ada false agreement kritis, anomali batas belum selesai, unit cakupan hilang/ganda, source hash mismatch, bukti review tidak lengkap, atau versi hukum belum dipetakan.
- Kelulusan validator konsistensi tidak sama dengan kelulusan ketepatan teks.
- V2 sendiri tidak membuat klaim rag_acceptance=PASS.

## 6. Urutan kerja dan checkpoint

1. Selesaikan ekstraksi layout semua 605 halaman dan bekukan hash run.
2. Periksa apakah segmentasi menghasilkan urutan cakupan yang masuk akal; audit manual halaman awal, transisi BAB/Bagian, batas halaman, dan halaman penjelasan.
3. Proses antrean anomali secara per klaster halaman. Tuntaskan semua anomali structural sebelum membangun chunk RAG.
4. Jalankan pembanding pada hasil beku, klasifikasikan selisih, lalu verifikasi semua selisih substantif terhadap citra.
5. Uji sample blind yang ditetapkan sebelumnya untuk menilai false agreement pada pool yang layak.
6. Rekonsiliasi setiap unit lama ke ID/hasil V2; tidak ada status yang diwariskan hanya karena teks sebelumnya berstatus tertentu.
7. Jalankan validator coverage/provenance dan audit status hukum secara terpisah.
8. Terbitkan data RAG hanya dari versi baru yang seluruh gate-nya lulus.

Setiap checkpoint melaporkan cakupan, jumlah anomali terbuka, unit yang dicocokkan, koreksi, risiko, hash, dan status gate. Tidak boleh melaporkan selesai bila ada unit dalam cakupan yang belum terminal.
