# Sumber dan Validasi Kriteria Beasiswa

Diperbarui: 4 Desember 2026

Dokumen ini mencatat asal setiap kriteria terstruktur (IPK, semester, prodi, batas penghasilan) dan status syarat esai (`wajib_esai`) yang dipakai mesin rekomendasi. Prinsip audit 23–28 Nov 2026: **angka dan syarat yang dihitung sistem harus tertera di sumber resmi penyelenggara. Bila situs resmi tidak menetapkan angka atau syarat esai, kriteria disimpan tanpa batas (`null`) / tanpa esai (`wajib_esai = false`) — bukan diganti angka proksi atau asumsi pihak ketiga.**

## Kriteria Aktif (15 Program Master Resmi — D3/D4/S1/S2/S3)

| Beasiswa | Kategori | Kampus & Prodi | Semester | IPK min | Usia maks | Ekonomi | Bebas Beasiswa | Organisasi | Sertifikat | Ikatan Dinas | Wajib Esai |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Djarum Beasiswa Plus | Swasta | PTN/PTS, D4/S1 | 4 | 3.00 | - | Tidak dibatasi | Ya | Ya | Tidak | Tidak | Tidak (`false`) |
| Bank Indonesia (GenBI) | Lembaga/Bank Sentral | PTN/PTS, D3/D4/S1 | 3–8 | 3.00 | 22 (D3) / 23 (D4/S1) | SKTM (`wajib_sktm=true`) | Ya | Tidak | Tidak | Tidak | Ya (Motivation Letter) |
| BCA Finance Peduli | Swasta | PTN/PTS, D4/S1 | 4–6 | 3.30 (PTN) / 3.50 (PTS) | - | SKTM (`wajib_sktm=true`) | Ya | Tidak | Tidak | Tidak | Tidak (`false`) |
| Karya Salemba Empat (KSE) | Swasta/Yayasan | Khusus PTN mitra, D4/S1 | 2–8 | 3.00 | - | SKTM (`wajib_sktm=true`) | Ya | Tidak | Tidak | Tidak | Ya (Esai & Vlog) |
| KIP Kuliah | Pemerintah | PTN/PTS, D3/D4/S1 (calon mhs) | 1 | - | - | Di bawah UMP + SKTM/DTSEN | Ya | Tidak | Tidak | Tidak | Tidak (`false`) |
| Beasiswa Unggulan | Pemerintah | PTN/PTS, D4/S1/S2/S3 | 1–3 | 2.75 (D4/S1) / 3.00 (S2/S3) | 22 (S1) / 33 (S2) / 47 (S3) | Tidak dibatasi | Ya | Tidak | Ya (`true`) | Tidak | Ya (Esai, UKBI & Rencana Studi) |
| BRILiaN Scholarship Program (BSP) | BUMN (Bank BRI) | PTN/PTS, D4/S1 | 5–7 | 3.25 | 22 | Tidak dibatasi | Ya | Tidak | Tidak | Ya (`true`) | Ya (Ide Inovasi) |
| Beasiswa Pertamina Sobat Bumi | BUMN (Pertamina) | PTN/PTS mitra, D3/D4/S1 | 2–4 (D3) / 2–6 (D4/S1) | 3.00 | - | Tidak dibatasi | Ya | Ya | Tidak | Tidak | Ya (Motivation Letter & Karya Tulis) |
| Beasiswa BSI Scholarship (Inspirasi) | BUMN Syariah | Khusus PTN mitra, D4/S1 | 2–3 | 3.00 | - | SKTM (`wajib_sktm=true`) | Ya | Tidak | Tidak | Tidak | Tidak (`false`) |
| Beasiswa Bakti BCA | Swasta (BCA) | Khusus PTN, S1 Non-Vokasi | 3 | 3.00 | 21 | Tidak dibatasi | Ya | Ya | Tidak | Tidak | Ya (Esai Motivasi) |
| Beasiswa CIMB Niaga (#KejarMimpi) | Swasta (CIMB Niaga) | PTN/PTS, D4/S1 | 5 | 3.25 | 22 | Tidak dibatasi | Ya | Ya | Tidak | Tidak | Ya (Esai Motivasi) |
| Beasiswa DataPrint | Swasta (CSR) | PTN/PTS, D3/D4/S1 | 1–8 | - | - | Tidak dibatasi | Ya | Ya | Tidak | Tidak | Ya (Esai/Video) |
| Beasiswa LPDP (Reguler S2/S3) | Pemerintah (Kemenkeu) | PTN/PTS, S2/S3 (calon mhs baru) | 1–10 | 3.00 (S2) / 3.25 (S3) | 35 (S2) / 40 (S3) | Tidak dibatasi | Ya | Tidak | Tidak | Tidak | Ya (Esai & TOEFL/IELTS) |
| Beasiswa Pendidikan Indonesia (BPI) | Pemerintah (Kemendikdasmen & LPDP) | PTN/PTS, S1/S2/S3 (ber-LoA / jalur guru-dosen) | 1–3 | 3.00 (S1/S2) / 3.25 (S3) | 30 (S1) / 40 (S2) / 51 (S3) | Tidak dibatasi | Ya | Tidak | Tidak | Tidak | Ya (Esai & Rencana Studi) |
| Beasiswa Komdigi (S2 Dalam Negeri) | Pemerintah (Komdigi) | PTN/PTS mitra, Bidang TIK/Siber/Komunikasi (S2) | 1–4 | 2.90 (TIK/Siber) / 3.00 (Komunikasi) | 35 (Umum) / 37 (PNS) / 42 (3T) | Tidak dibatasi | Ya | Tidak | Tidak | Tidak | Ya (Esai & Pengalaman Kerja 2 Thn) |

Catatan: sistem mengevaluasi seluruh kriteria terstruktur di atas secara dinamis sesuai syarat resmi tiap program. Syarat spesifik kampus mitra (mis. daftar perguruan tinggi mitra Djarum/BI/KSE, SKS minimal, dan UKBI) tetap dijelaskan pada ringkasan syarat resmi.

## Kutipan Sumber Resmi

### KIP Kuliah
- Sasaran: "siswa SMA atau sederajat yang akan lulus pada tahun berjalan atau lulus 2 (dua) tahun sebelumnya".
- Ekonomi: "terdaftar dalam DTSEN Desil 1–4" atau memiliki KIP/KKS/PKH; "pendapatan kotor gabungan orang tua/wali dalam satu bulan di bawah Upah Minimum Provinsi (UMP) domisili asal mahasiswa".
- Tidak ada IPK minimum (pendaftar adalah calon mahasiswa).
- Bantuan: biaya pendidikan + "biaya hidup sebesar Rp 800.000 s.d. Rp 1.400.000 / bulan".
- Sumber: https://kip-kuliah.kemdiktisaintek.go.id/panduan

### Djarum Beasiswa Plus
- "Sedang menempuh pendidikan Strata 1/Diploma 4 di semester IV, dari semua disiplin ilmu."
- "IPK minimum 3.00 pada semester III, serta dapat mempertahankan IPK minimum 3.00 hingga akhir semester IV."
- Berkas regulasi resmi: pas foto 4x6, KTM, KTP, transkrip nilai s.d. smt III, sertifikat organisasi/prestasi, surat keterangan bebas beasiswa lain — **tidak tercantum syarat unggah dokumen esai** di halaman regulasi resmi (`wajib_esai = false`).
- Benefit pengumuman 2026/2027: Rp 1.000.000/bulan.
- Tidak ada syarat penghasilan orang tua.
- Sumber: https://djarumbeasiswaplus.org/our-program/regulation-djarum-beasiswa-plus

### BCA Finance Peduli 2026
- Jenjang S-1/Diploma-4, semester 4–6.
- "IPK minimum 3,30" (PTN), "IPK minimum 3,50" (PTS).
- Bantuan Rp 3.500.000 per semester; periode 16 Mei – 21 Juni 2026.
- SKTM disyaratkan; tidak ada ambang penghasilan berupa angka.
- Sumber: https://bcafinance.co.id/Pendaftaran-Beasiswa-BCA-Finance-Peduli-2026-Dibuka

### Karya Salemba Empat (KSE)
- "Mahasiswa S1 aktif yang telah menempuh minimal tahun ke 1 (masuk semester 2). Program ini tidak untuk S2, S3, atau Diploma (D3)."
- Program Reguler: "tunjangan biaya hidup untuk mahasiswa S1 aktif (min. semester 2) yang berasal dari keluarga prasejahtera."
- Uang saku Rp 750.000/bulan selama 1 tahun dan dapat diperpanjang.
- Tidak ada plafon penghasilan berupa angka di situs resmi; digunakan bukti prasejahtera/SKTM.
- Sumber: https://kse.or.id/beasiswa/

### Tanoto Foundation TELADAN
- "Terdaftar sebagai mahasiswa reguler (S1) semester pertama di salah satu dari 10 perguruan tinggi mitra."
- Kampus mitra: IPB, ITB, UB, Undip, UGM, Unhas, UI, Unmul, Unri, USU.
- Politeknik Negeri Semarang tidak termasuk, sehingga beasiswa ini dikeluarkan dari dataset.
- Sumber: https://www.tanotofoundation.org/teladan-2027/

### Beasiswa Unggulan (Kemendikdasmen)
- Jenjang S1/D4, termasuk mahasiswa on-going.
- "IPK minimal 2,75 (on-going)".
- Mahasiswa baru/on-going: "Maksimal usia 22 tahun bagi mahasiswa baru atau maksimal semester 3."
- Komponen pembiayaan resmi: "biaya pendidikan, buku, penelitian, biaya hidup, tiket pesawat, dokumen perjalanan, asuransi"; durasi "maksimal 8 semester".
- Sumber: https://beasiswaunggulan.kemendikdasmen.go.id/faq/

### Bank Indonesia (GenBI)
- Situs resmi hanya menyebut beasiswa untuk "mahasiswa S1 di PTN & PTS serta pelajar SMK terpilih": https://www.generasibaruindonesia.com/beasiswa
- Ketentuan rinci 2026/2027 (materi sosialisasi BI yang dipublikasikan kampus penerima): mahasiswa aktif semester ganjil TA 2026/2027, **minimal semester 3** dan **diutamakan semester 4 ke atas** atau sedang menyusun tugas akhir; **IPK minimal 3,00**; usia **maksimal 23 tahun (S1/D4) dan 22 tahun (D3)**; **diutamakan berasal dari keluarga pra-sejahtera dengan SKTM**; penerima menerima bantuan **maksimal 4 semester**; nominal **Rp 1.000.000/bulan**.
- Tidak ada plafon penghasilan berupa angka, sehingga kolom batas penghasilan dikosongkan.
- Contoh publikasi: https://kemahasiswaan.untidar.ac.id (informasi Beasiswa Bank Indonesia 2026/2027)

### BRILiaN Scholarship Program (Bank BRI — BUMN)
- Mahasiswa aktif D4/S1 semester 5–7, IPK minimum 3,25, usia maksimal 22 tahun.
- Wajib bersedia mengikuti perjanjian ikatan dinas / rekrutmen awal BFLP BRI setelah lulus (`wajib_ikatan_dinas = true`), bebas beasiswa lain, dan mengumpulkan ide inovasi (`wajib_esai = true`).
- Sumber: https://e-recruitment.bri.co.id/

### Beasiswa Pertamina Sobat Bumi (BUMN)
- Mahasiswa aktif kampus/politeknik mitra Pertamina Foundation: D3 (semester 2–4) dan D4/S1 (semester 2–6), IPK minimal 3,00, aktif organisasi/sosial/lingkungan, bebas beasiswa lain, melampirkan Motivation Letter & karya tulis tema energi/lingkungan.
- Sumber: https://pfseries.pertaminafoundation.org/

### Beasiswa BSI Scholarship Inspirasi (BUMN Syariah)
- Mahasiswa aktif tahun kedua (semester 2–3) D4/S1 di PTN mitra, IPK minimal 3,00, keluarga prasejahtera dengan SKTM terbaru, bebas beasiswa lain, seleksi berbasis berkas & pembinaan (tanpa syarat unggah esai wajib: `wajib_esai = false`).
- Sumber: https://bsischolarship.id/

### Beasiswa Bakti BCA (Swasta)
- Khusus mahasiswa aktif S1 (Non-Vokasi) semester 3 PTN seluruh Indonesia, usia maksimal 21 tahun, IPK minimal 3,00 (Bantuan Finansial) / 3,25 (Prestasi Akademis), aktif organisasi, bebas beasiswa lain, mengisi borang esai motivasi.
- Sumber: https://bca.id/beasiswabaktibca

### Beasiswa CIMB Niaga (#KejarMimpi — Swasta)
- Mahasiswa aktif D4/S1 semester 5 PTN/PTS seluruh Indonesia, IPK minimal 3,25, usia maksimal 22 tahun, aktif berorganisasi, bebas beasiswa sejenis, mengisi esai/motivasi pendaftaran.
- Sumber: https://www.cimbniaga.co.id/id/kejar-mimpi/beasiswa

### Beasiswa DataPrint (Swasta)
- Mahasiswa aktif D3/D4/S1 PTN/PTS seluruh Indonesia (semester 1–8), tanpa batas IPK minimum kaku (`0.00`), aktif organisasi, tidak menerima beasiswa perusahaan swasta lain, wajib esai/video esai & kupon produk.
- Sumber: https://beasiswadataprint.com/

## Representasi Data yang Perlu Dijelaskan

1. **Batas semester atas** hanya diisi bila resmi menyebut. GenBI hanya menetapkan "minimal semester 3" dan KSE "minimal semester 2"; karena kolom basis data memerlukan batas, dipakai **8 semester** (masa studi normal S1/D4). Untuk mahasiswa D3 semester 7–8 tidak relevan karena masa studinya 6 semester.
2. **KIP Kuliah — angka UMP**: situs resmi menyebut "di bawah UMP domisili asal". Nilai Rp 2.327.386,07 adalah **UMP Jawa Tengah 2026** (SK Gubernur), sesuai domisili Polines di Semarang. Ini bukan ambang nasional; mahasiswa dari provinsi lain memakai UMP provinsinya.
3. **DTSEN Desil 1–4** mengikuti ketentuan pendaftaran KIP Kuliah; desil tidak dihitung sistem, hanya ditampilkan sebagai syarat.
4. **Beasiswa Unggulan — batas semester 3** berasal dari ketentuan resmi mahasiswa baru/on-going; mahasiswa semester 4 ke atas tidak lagi memenuhi syarat jalur on-going.
5. **GenBI jenjang D3**: materi BI 2026/2027 menetapkan batas usia 22 tahun untuk D3, sehingga D3 tetap dicantumkan. Sebagian kampus mitra hanya membuka kuota untuk S1/D4, tergantung perjanjian kerja sama.

## Dampak pada Data Uji & Pembaruan 26 November 2026

- Mahasiswa **D3 aktif** hanya dapat menjangkau **GenBI**; Djarum, BCA, KSE, dan Unggulan mensyaratkan D4/S1 (`_check_layak_prodi` di `services/recommendation_service.py` mengevaluasi jenjang sekaligus memperluas dukungan ke semua prodi di jenjang tersebut, bukan lagi khusus Teknik Informatika saja).
- Karena GenBI dan KSE tidak memiliki plafon penghasilan angka, input penghasilan hanya menjadi gerbang otomatis pada **KIP Kuliah** (ambang UMP). Pada beasiswa lain, syarat prasejahtera dinilai manual melalui SKTM.
- **Audit 26 November 2026:**
  1. **Djarum Plus** disetel `wajib_esai = false` dan `keywords_esai = ""` karena halaman regulasi resmi `djarumbeasiswaplus.org` tidak mencantumkan syarat dokumen esai (sebelumnya hanya bersumber dari blog pihak ketiga).
  2. **BCA Finance** dikoreksi ke `min_ipk = 3.30` untuk Polines sebagai **PTN** (bukan `3.50` PTS).
  3. **Cakupan Prodi** seluruh master beasiswa diselaraskan dengan web resmi (*Semua Program Studi (D4/S1)* atau *(D3/D4/S1)*).
  4. **Catatan penting kemitraan kampus:** Djarum, GenBI, dan KSE mensyaratkan status perguruan tinggi mitra pada periode berjalan; hasil simulasi mengasumsikan kampus/prodi pengguna termasuk dalam mitra periode aktif.
