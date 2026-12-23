# Laporan Pengujian Sistem SCHOLARAI

Tanggal Pengujian: 10 November 2026  
Lingkungan: Windows (Python 3.10), MySQL XAMPP (`db_simulasi_beasiswa`)

---

## 1. Uji Modul Pemrosesan Teks (TF-IDF & Sastrawi)
- **Modul**: `text_processing.py`
- **Fungsi diuji**: `hitung_text_similarity`
- **Input uji**: 
  - Esai: *"Saya mahasiswa yang memiliki jiwa kepemimpinan dan aktif organisasi"*
  - Keywords: `['kepemimpinan', 'organisasi', 'prestasi']`
- **Hasil**: Skor similarity `31.88%`.
- **Status**: **PASS (Berhasil)**.

---

## 2. Uji Baseline Endpoint POST `/api/simulasi-rekomendasi`
- **Metode**: POST JSON
- **Payload Uji**:
  ```json
  {
    "nama": "Madania Aldanita",
    "nim": "3.34.24.0.12",
    "ipk": 3.45,
    "semester": 4,
    "prodi": "D3 Teknik Informatika",
    "penghasilan_ortu": 3500000,
    "draf_esai": "Saya mahasiswa aktif D3 Teknik Informatika yang memiliki jiwa kepemimpinan dan minat tinggi di bidang pengembangan perangkat lunak."
  }
  ```
- **Status HTTP**: 200 OK (Waktu respons: 8.01 detik).
- **Temuan**:
  - Peringkat 1 diperoleh Beasiswa Djarum Plus (Score Hybrid: 71.37%).
  - Aturan terstruktur (4 kriteria) dan similarity esai terhitung dengan rumus 60:40.
  - Fallback Ollama terpanggil dengan aman.
  - Field `nominal_bantuan` dan `periode` belum ada di dictionary output.
- **Status**: **PASS dengan catatan field missing**.

---

## 3. Uji Verifikasi Pasca Perbaikan Field Output
- **Target**: Memastikan `nominal_bantuan` dan `periode` terkirim pada setiap item rekomendasi.
- **Status HTTP**: 200 OK (Waktu respons: 8.16 detik).
- **Hasil Peringkat & Validasi Field**:
  1. **Beasiswa Djarum Plus**: `Rp 700.000,-/bulan` | `1 Tahun` | Score: 71.37% (Status: Lolos Syarat Minimum)
  2. **Beasiswa Bank Indonesia (GenBI)**: `Rp 1.000.000,-/bulan` | `1 Tahun` | Score: 60.00% (Status: Lolos Syarat Minimum)
  3. **Beasiswa BCA Finance**: `Bantuan UKT + Tunjangan` | `1 Tahun` | Score: 60.00% (Status: Lolos Syarat Minimum)
  4. **Beasiswa Karya Salemba Empat (KSE)**: `Rp 750.000,-/bulan` | `1 Tahun` | Score: 60.00% (Status: Lolos Syarat Minimum)
  5. **KIP Kuliah (KIPK)**: `Rp 950.000,-/bulan + UKT` | `Selama Studi` | Score: 60.00% (Status: Lolos Syarat Minimum)
  6. **Beasiswa Tanoto Foundation**: `Tunjangan Bulanan + UKT` | `Selama Studi` | Score: 45.00% (Status: Tidak Lolos Kriteria Minimum)
  7. **Beasiswa Unggulan**: `Rp 9.000.000,-/semester` | `Selama Studi` | Score: 45.00% (Status: Tidak Lolos Kriteria Minimum)
- **Status**: **PASS (Sempurna)**.

---

## 4. Uji Pengiriman Frontend & Proteksi Sanitasi XSS
- **Target**: Memastikan route `GET /` melayani frontend dengan fungsi `escapeHtml()` dan penanganan error aktif.
- **Metode**: HTTP GET `/` via TestClient
- **Hasil**:
  - Status HTTP: 200 OK.
  - Teks fungsi `escapeHtml` dan validasi status server terverifikasi ada dalam HTML yang dilayani.
- **Status**: **PASS (Berhasil)**.

---

## 5. Uji Integrasi Konfigurasi Lingkungan (.env) & SQLAlchemy
- **Target**: Memastikan `database.py` berhasil membaca URL koneksi dari variabel lingkungan `.env` dan melayani session database.
- **Hasil**:
  - Konfigurasi `DATABASE_URL` terdeteksi aktif (`True`).
  - Pembacaan query `SELECT count(*)` ke tabel `beasiswa` mengembalikan 7 baris.
  - Pengujian ulang endpoint POST rekomendasi sukses 200 OK dengan waktu respons 7.84 detik.
- **Status**: **PASS (Berhasil)**.

---

## 6. Uji Arsitektur Modular & Otorisasi Peran (RBAC Multi-Role)
- **Target**: Memvalidasi seluruh alur sistem baru sesuai Spesifikasi Final.
- **Hasil Skenario**:
  1. `GET /`: Status 200 OK, halaman antarmuka SPA terlayani dengan komponen navigasi peran.
  2. `GET /api/beasiswa`: Status 200 OK, mengembalikan 7 beasiswa publik.
  3. `POST /api/auth/login` (Admin): Status 200 OK, mengembalikan token dengan role `admin`.
  4. `POST /api/auth/login` (Mahasiswa): Status 200 OK, mengembalikan token dengan role `mahasiswa`.
  5. `GET /api/admin/stats` (Akses Admin): Status 200 OK, total beasiswa (7), total mahasiswa (1), total simulasi tercatat.
  6. `GET /api/admin/stats` (Akses Mahasiswa): Status 403 Forbidden (**Proteksi RBAC Terbukti Bekerja**).
  7. `POST /api/simulasi-rekomendasi` (Mahasiswa): Status 200 OK, menghitung skor hybrid dan otomatis mencatat ke `riwayat_simulasi` ber-`user_id`.
  8. `GET /api/mahasiswa/riwayat`: Status 200 OK, hanya menampilkan riwayat milik mahasiswa bersangkutan (*data isolation*).
  9. `GET /api/mahasiswa/riwayat/{id}`: Status 200 OK, data detail rekomendasi hybrid tersajikan lengkap.
  10. **Admin CRUD Beasiswa**: Uji Tambah (ID 8 dibuat), Edit nominal bantuan, dan Hapus berhasil tanpa error. Data kembali ke 7 beasiswa asli.
- **Status**: **PASS (100% Sempurna)**.

---

## 7. Uji Verifikasi Frontend Auth, Cookie HttpOnly, dan Proteksi Client Guard
- **Target**: Memastikan frontend browser mengirimkan cookie `scholarai_token` secara otomatis ke endpoint terproteksi (`/api/admin/stats`, `/api/admin/beasiswa`, `/api/mahasiswa/riwayat`), serta verifikasi proteksi RBAC dan status error 401/403.
- **Metode**: Eksekusi live request dengan cookie session terhadap server aktif Uvicorn (`http://127.0.0.1:8000`).
- **Hasil Pengujian**:
  1. `POST /api/auth/login` (Admin): **HTTP 200 OK**, menerima cookie session HttpOnly `scholarai_token` dengan `path=/`.
  2. `GET /api/admin/stats` (dengan Cookie Admin): **HTTP 200 OK**, data berhasil dimuat: `{"total_beasiswa": 7, "total_mahasiswa": 1, "total_simulasi": 2}`.
  3. `GET /api/admin/beasiswa` (dengan Cookie Admin): **HTTP 200 OK**, mengembalikan seluruh 7 master beasiswa aktif tanpa error.
  4. `POST /api/auth/login` (Mahasiswa): **HTTP 200 OK**, menerima cookie session mahasiswa.
  5. `GET /api/mahasiswa/riwayat` (dengan Cookie Mahasiswa): **HTTP 200 OK**, riwayat simulasi mahasiswa berhasil dimuat.
  6. `GET /api/admin/stats` (dengan Cookie Mahasiswa): **HTTP 403 Forbidden** (Role terbukti dicegah dari dashboard admin).
  7. `GET /api/admin/stats` (Tanpa Login / Tanpa Cookie): **HTTP 401 Unauthorized** (Frontend menampilkan pesan edukatif sesuai ketentuan).
- **Status**: **PASS (100% Sempurna)**.

---

## 8. Uji Ulang Pasca Validasi Kata Kunci dan Stemming (17 November 2026)

**Catatan:** angka similarity pada bagian 1–7 merupakan baseline sebelum validasi kata kunci. Setelah kata kunci
disesuaikan dengan halaman resmi penyelenggara dan preprocessing ditambah stemming Sastrawi, skor terkini mengikuti
bagian ini. Rincian per profil tersedia di `docs/KEYWORDS_VALIDATION.md`.

- **P1 — profil uji laporan:** peringkat #1 Beasiswa Djarum Plus, skor hybrid 64.41 (Lolos Syarat Minimum).
  Similarity turun dari 28.42 menjadi 11.03 karena kata kunci "pengembangan perangkat lunak" dihapus (tidak bersumber
  dari halaman resmi).
- **P2 — esai kesulitan ekonomi:** peringkat #1 KIP Kuliah, skor hybrid 79.58 (Sangat Direkomendasikan),
  sebelumnya 71.10 (Lolos Syarat Minimum). Stemming menyamakan bentuk berimbuhan pada esai dan kata kunci.
- **P3 — prestasi dan kontribusi:** peringkat #1 Beasiswa Tanoto Foundation, skor 75.41 (Sangat Direkomendasikan),
  menggeser Beasiswa Unggulan (sebelumnya #1 dengan 72.75).
- **P4 — esai generik:** similarity 0.00 dan skor 60.00 (Lolos Syarat Minimum) pada semua kandidat 4/4;
  esai generik tetap tidak memperoleh status tertinggi.
- **P5 — IPK marginal:** peringkat #1 KIP Kuliah 62.28 (Lolos Syarat Minimum); kandidat dengan kriteria 3/4
  tidak dapat naik status meskipun skor cukup.

**Status**: **PASS** — sistem berjalan normal meskipun layanan Ollama nonaktif.

---

## 9. Uji Ulang Pasca Koreksi Kriteria Beasiswa (23 November 2026)

**Latar:** audit terhadap sumber resmi menemukan ketidaksesuaian jenjang, semester, IPK, dan batas penghasilan
pada enam beasiswa. Rincian sumber dan kutipan ada di `docs/CRITERIA_SOURCE.md`. Tanoto TELADAN dikeluarkan
karena hanya untuk 10 kampus mitra (Polines tidak termasuk), sehingga dataset menjadi 6 beasiswa.

Perubahan utama: Djarum/BCA/KSE/Unggulan dibatasi ke D4; BCA menggunakan IPK 3,30 untuk PTN dan 3,50 untuk PTS/Polines, sehingga master data Polines memakai 3,50; nominal BCA Rp 3,5 jt/semester;
KIPK hanya semester 1, tanpa IPK minimum, ambang penghasilan di bawah UMP Jawa Tengah (Rp 2.327.386);
Unggulan IPK 2,75.

**Audit lanjutan (23 November 2026, sore):** seluruh angka dicek ulang ke halaman resmi. Plafon penghasilan
**GenBI (Rp 5 jt)** dan **KSE (Rp 4 jt)** dihapus karena tidak tercantum di sumber resmi — keduanya hanya
mensyaratkan bukti prasejahtera/SKTM. GenBI disetel minimal semester 3 dengan masa bantuan maksimal 4 semester;
KSE mengikuti masa studi s.d. semester 8; nominal KIPK mengikuti rentang resmi Rp 800.000–1.400.000/bln;
nominal Unggulan memakai komponen resmi (biaya pendidikan + hidup + buku, maks. 8 semester).

**Skoring adaptif (commit 11c22a5):** beasiswa tanpa syarat esai (BCA Finance dan KIP Kuliah) dinilai
**100% rule-based** tanpa komponen TF-IDF; beasiswa bersyarat esai tetap hybrid 60:40. Urutan hasil kini
mendahulukan kandidat yang lolos 4/4 kriteria, baru diurutkan berdasarkan skor.

**Catatan:** seluruh angka pada bagian 1–8 dihitung dengan kriteria lama dan tidak dapat dibandingkan langsung
dengan bagian ini. Angka berikut diambil dari eksekusi nyata fungsi rekomendasi dengan master data terbaru
terhadap profil tersimpan di riwayat #35–#37.

- **Uji Coba 1 (D4 TI, IPK 3.60, smt 4, gaji Rp 3 jt, esai kepemimpinan/teknologi):**
  #1 BCA Finance 100.00 (Sangat Direkomendasikan, 100% rule-based tanpa esai), #2 Djarum Plus 72.67,
  #3 KSE 61.56, #4 GenBI 61.44; keempatnya lolos 4/4 kriteria.
- **Uji Coba 2 (D4 TI, IPK 3.20, smt 4, gaji Rp 4,5 jt, esai sosial/ekonomi):**
  #1 GenBI 80.84 (Sangat Direkomendasikan), #2 KSE 67.92, #3 Djarum 61.41; BCA 75.00 tetapi hanya 75%
  struktur (IPK 3.20 < 3.50 untuk PTS/Polines) sehingga berstatus Tidak Lolos dan diurutkan setelah kandidat 4/4.
  Umpan balik AI terisi.
- **Uji Coba 3 (D3 TI, IPK 3.40, smt 4, gaji Rp 3 jt, esai ekonomi/komunitas):**
  #1 GenBI 74.24 (Lolos Syarat Minimum); BCA 50.00, KSE 51.47, Djarum 48.42 tertahan di struktur 50–75%
  karena jenjang D3 tidak diizinkan; BCA juga tidak memenuhi IPK 3.50. Mengonfirmasi bahwa gerbang kriteria tetap bekerja setelah koreksi.

**Kesimpulan:** filter jenjang, semester, dan penghasilan bereaksi sesuai data resmi; skoring adaptif membuat
BCA (tanpa esai) unggul di profil D4 yang memenuhi semua syarat, sementara urutan gate-first mencegah kandidat
Tidak Lolos tampil di atas kandidat yang lolos; Ollama tetap berfungsi (umpan balik terisi) dengan respons 10–12 detik.
**Status**: **PASS**.

---

## 10. Uji Sensitivitas Bobot Esai (25 November 2026)

**Tujuan:** menguji apakah perubahan bobot esai mengubah peringkat dan status rekomendasi secara material.

**Metode:**
- Menggunakan fungsi `proses_rekomendasi_hybrid` dengan master data terbaru.
- Profil uji diambil dari riwayat simulasi #35–#37 tanpa menggunakan nama atau NIM.
- Bobot esai divariasikan: 0,30; 0,40; 0,50; 0,60; dan 0,70.
- Bobot terstruktur dihitung sebagai `1 - bobot esai`.
- Ollama dinonaktifkan selama pengukuran agar hanya komponen skor yang diuji.
- Bobot produksi tidak diubah; setelah pengujian konstanta kembali ke 0,60 terstruktur dan 0,40 esai.
- KIP Kuliah tidak masuk perhitungan karena ditandai sebagai referensi calon mahasiswa; setiap profil menghasilkan 5 kandidat.
- Master data BCA Finance untuk Polines menggunakan ambang IPK PTS 3,50.

Keterangan singkat: **Sangat** = Sangat Direkomendasikan; **Lolos** = Lolos Syarat Minimum;
**Tidak Lolos** = Tidak Lolos Kriteria Minimum.

| Profil | Bobot esai | Peringkat 1 | Peringkat 2 | Peringkat 3 |
|---|---:|---|---|---|
| #35 | 0,30 | BCA 100,00 (Sangat) | Djarum 79,50 (Sangat) | KSE 71,17 (Lolos) |
| #35 | 0,40 | BCA 100,00 (Sangat) | Djarum 72,67 (Lolos) | KSE 61,56 (Lolos) |
| #35 | 0,50 | BCA 100,00 (Sangat) | Djarum 65,84 (Lolos) | KSE 51,95 (Lolos) |
| #35 | 0,60 | BCA 100,00 (Sangat) | Djarum 59,01 (Lolos) | KSE 42,35 (Lolos) |
| #35 | 0,70 | BCA 100,00 (Sangat) | Djarum 52,18 (Lolos) | KSE 32,74 (Lolos) |
| #36 | 0,30 | GenBI 85,63 (Sangat) | KSE 75,94 (Sangat) | Djarum 71,06 (Lolos) |
| #36 | 0,40 | GenBI 80,84 (Sangat) | KSE 67,92 (Lolos) | Djarum 61,41 (Lolos) |
| #36 | 0,50 | GenBI 76,05 (Sangat) | KSE 59,89 (Lolos) | Djarum 51,76 (Lolos) |
| #36 | 0,60 | GenBI 71,26 (Lolos) | KSE 51,87 (Lolos) | Djarum 42,11 (Lolos) |
| #36 | 0,70 | GenBI 66,47 (Lolos) | KSE 43,85 (Lolos) | Djarum 32,46 (Lolos) |
| #37 | 0,30 | GenBI 80,68 (Sangat) | KSE 57,35 (Tidak Lolos) | Djarum 55,06 (Tidak Lolos) |
| #37 | 0,40 | GenBI 74,24 (Lolos) | KSE 51,47 (Tidak Lolos) | BCA 50,00 (Tidak Lolos) |
| #37 | 0,50 | GenBI 67,80 (Lolos) | BCA 50,00 (Tidak Lolos) | KSE 45,59 (Tidak Lolos) |
| #37 | 0,60 | GenBI 61,35 (Lolos) | BCA 50,00 (Tidak Lolos) | KSE 39,70 (Tidak Lolos) |
| #37 | 0,70 | GenBI 54,91 (Lolos) | BCA 50,00 (Tidak Lolos) | KSE 33,82 (Tidak Lolos) |

**Temuan:**
1. **Peringkat pertama stabil pada 15/15 eksekusi.** Profil #35 selalu dipimpin BCA, sedangkan #36 dan #37 selalu dipimpin GenBI.
2. **Urutan tiga besar tetap pada 13/15 eksekusi.** Pada profil #37, Djarum menempati peringkat ketiga saat bobot 0,30; BCA masuk pada 0,40; lalu BCA naik ke peringkat kedua sejak 0,50.
3. **Status lebih sensitif daripada peringkat.** Djarum pada #35 berubah dari Sangat ke Lolos mulai bobot 0,40; GenBI pada #36 berubah dari Sangat ke Lolos mulai bobot 0,60; GenBI pada #37 berubah dari Sangat ke Lolos mulai bobot 0,40.
4. **Skor 100% rule-based mendominasi ketika beasiswa non-esai memenuhi semua kriteria.** Karena BCA selalu bernilai 100 pada profil #35, bobot esai tidak dapat menggeser BCA dari peringkat pertama.
5. Perubahan status terjadi karena skor melintasi ambang tetap 75. Label status lebih peka terhadap bobot dibandingkan urutan rekomendasi.

**Kesimpulan:** pada tiga profil uji, peringkat pertama stabil terhadap bobot esai 0,30–0,70, tetapi urutan tiga besar dan status tidak sepenuhnya stabil. Bobot 60:40 tetap digunakan sebagai baseline desain, bukan bobot yang terbukti optimal. Pengujian ini hanya mengukur ketahanan fungsi terhadap perubahan parameter; belum mengukur akurasi prediksi penerimaan beasiswa karena profil uji bersifat sintetis dan tidak tersedia data pendaftar dengan label lolos/tidak lolos.

**Status**: **PASS sebagai uji sensitivitas fungsional, dengan keterbatasan validasi prediktif**.

---

## 11. Audit Konten, Fallback, dan Kegagalan API (25 November 2026)

**Tujuan:** memastikan aplikasi tidak menampilkan data contoh, skor lokal, status pendaftaran rekaan, atau klaim yang tidak didukung ketika server bermasalah.

**Hasil pengamatan:**

1. **Master data dan sasaran simulasi**
   - Katalog publik memuat 6 program; 5 program berlaku untuk simulasi mahasiswa aktif.
   - BCA Finance memakai IPK 3,50 untuk PTS/Polines dan menampilkan rincian PTN 3,30 serta PTS/Polines 3,50.
   - KIP Kuliah tetap tampil sebagai referensi calon mahasiswa, tetapi tidak masuk peringkat mahasiswa aktif.
   - Formulir tambah beasiswa tidak lagi memiliki nilai kriteria, nominal, periode, prodi, atau kata kunci bawaan yang mengarang data.

2. **Katalog publik tanpa fallback palsu**
   - Kegagalan jaringan, HTTP 500, JSON tidak valid, array kosong, dan record dengan field rusak diuji.
   - Kegagalan menampilkan state `error` atau `empty`, jumlah 0, serta tidak menampilkan record statis pengganti.
   - Setelah fetch asli dipulihkan, katalog kembali `ready` dengan 6 record server.

3. **Panel admin tanpa data lama**
   - `/api/admin/stats`, `/api/admin/beasiswa`, dan `/api/admin/riwayat` diuji pada kegagalan jaringan, HTTP 500, JSON tidak valid, dan bentuk respons rusak.
   - Statistik berubah menjadi `—`; tabel beasiswa dan riwayat menampilkan pesan gagal, bukan data contoh atau baris kosong.
   - Setelah pemulihan, statistik menampilkan 6 beasiswa, 1 akun mahasiswa, dan 36 riwayat; tabel kembali memuat data server.

4. **Validasi respons simulasi**
   - Dua belas skenario diuji: nominal/periode kosong, detail evaluasi hilang, skor di luar rentang, skor berupa teks, status tidak valid, metode kosong, nama/penyelenggara kosong, ID tidak valid, similarity tidak sesuai mode esai, dan hasil kosong.
   - Respons rusak menyembunyikan hasil lama dan menampilkan error; tidak ada skor fallback lokal.
   - Nominal atau periode yang tidak tersedia tampil sebagai `Belum dicatat`, bukan `Bantuan UKT` atau `1 Tahun`.
   - Smoke test akhir untuk admin, katalog, dan simulasi lulus 9/9 pemeriksaan.

5. **Klaim antarmuka**
   - Bobot 60:40 diberi label parameter awal desain, bukan bobot optimal.
   - TF-IDF dijelaskan sebagai kemiripan leksikal, bukan AI atau prediksi kelolosan.
   - Status pendaftaran diberi label `Tidak Dipantau`.
   - Landing page menegaskan sistem bukan portal pendaftaran resmi dan tidak menjamin penerimaan.
   - Pemeriksaan DOM tidak menemukan frasa `beasiswa mitra`, `7+`, `Rekomendasi tepat sasaran`, `esai dianalisis AI`, `mahasiswa berprestasi`, atau `ribuan peluang`.

6. **Pemeriksaan visual dan kebersihan data uji**
   - Hero, full-page landing, serta panel admin diperiksa melalui browser; tidak ada overflow horizontal atau gambar rusak pada pemeriksaan visual.
   - Dua riwayat sintetis `UJI-01` dibuat selama audit dihapus berdasarkan ID dan NIM yang diverifikasi; riwayat asli tidak dihapus.
   - Sintaks JavaScript pada `index.html` dan `landing.html`, serta sintaks Python pada file backend yang diubah, lulus pemeriksaan.

**Status**: **PASS untuk audit konten dan perilaku kegagalan frontend**. Audit ini bukan bukti akurasi prediksi penerimaan beasiswa.

---

## 12. Uji Fitur "Akun Saya", Sinkronisasi Sesi Beranda–Aplikasi, Profil, Ubah Password, dan Riwayat (26 November 2026)

- **Target**: Memvalidasi implementasi menu **Akun Saya**, ketahanan sesi cookie antara Beranda (`/`) dan Aplikasi (`/app`), validasi profil mahasiswa (termasuk prodi umum), ubah password (`POST /api/auth/change-password`), serta *data isolation* riwayat simulasi.
- **Cakupan Pengujian Terotomasi (`tests/test_akun_saya.py` & `tests/test_security_sqli.py`)** dengan database SQLite terisolasi & uji keamanan input:
  1. **Pemeriksaan elemen antarmuka**: `GET /` memuat `#landingAccountWrap`, `handleLandingLogout`, `checkLandingSession`; `GET /app` memuat `#tab-btn-akun`, `#tab-content-akun`, `#accountDropdownMenu`, `handleLogout`, `handleProfilSubmit`, `handleChangePasswordSubmit`, `loadMahasiswaRiwayat`, dan `#riwayatDetailModal`.
  2. **Persistensi sesi & Logout**: Login menghasilkan cookie `scholarai_token`; mengakses `GET /` (Beranda) mempertahankan sesi (`GET /api/auth/me` tetap `200 OK`, `authenticated: true`); `POST /api/auth/logout` menghapus cookie dan `GET /api/auth/me` mengembalikan `401 Unauthorized`.
  3. **Profil Akademik Mahasiswa & RBAC**: Role `admin` ditolak `403` pada `/api/mahasiswa/profil`; input tidak valid (`ipk: 4.5`, `semester: 0`, `prodi` kosong) ditolak `400`; penyimpanan `PUT /api/mahasiswa/profil` dengan prodi umum `"S1 Sistem Informasi"` dan `nim` tersinkronisasi ke `GET /api/mahasiswa/profil`.
  4. **Ubah Password & Data Isolation Riwayat**: Password lama salah ditolak `400`, password lemah ditolak `400`, perubahan password valid berhasil `200` (password lama gagal `401`, password baru berhasil `200`); riwayat simulasi mahasiswa A dapat dibuka oleh A (`200`), sedangkan mahasiswa B mendapat `total: 0` dan `403 Forbidden` saat mengakses ID riwayat A.
  - **Hasil Unit Test (`unittest`)**: **8/8 PASS** (`Ran 8 tests in 1.899s — OK`).
- **Pemeriksaan Sintaks & Live Server (Uvicorn + MySQL `db_simulasi_beasiswa`)**:
  - `node --check` pada blok `<script>` `landing.html` dan `index.html`: **PASS (`JS SYNTAX OK`)**.
  - `python -m py_compile routers/auth.py routers/mahasiswa.py tests/test_akun_saya.py`: **PASS**.
  - Uji live HTTP cookie terhadap server Uvicorn (`127.0.0.1:8000`): `POST /api/auth/login` (`200`) -> `GET /` (`200`) -> `GET /api/auth/me` (`200`, `3.34.24.0.12`) -> `GET /app` (`200`) -> `GET /api/mahasiswa/profil` (`200`) -> `GET /api/mahasiswa/riwayat` (`200`, 4 riwayat) -> `POST /api/auth/logout` (`200`) -> `GET /api/auth/me` (`401`).
  - **Catatan batas pengujian**: Otomasi browser Chrome DevTools tidak dapat tersambung karena Chrome remote debugging tidak aktif (`DevToolsActivePort` tidak ditemukan); pengujian end-to-end dilakukan melalui `TestClient`, probe HTTP cookie langsung ke server live, dan validasi sintaks JS.
- **Status**: **PASS**.

---

## 13. Uji Audit Menyeluruh Kesesuaian Aturan Web Resmi (26 November 2026)

- **Target**: Memastikan seluruh kriteria, status esai (`wajib_esai`), IPK PTN/PTS, dan cakupan program studi pada 6 beasiswa 100% sesuai sumber resmi penyelenggara tanpa asumsi pihak ketiga.
- **Perubahan yang Diuji**:
  1. **Djarum Beasiswa Plus**: `wajib_esai = False`, `keywords_esai = ""`, `prodi_diizinkan = "Semua Program Studi (D4/S1)"` (sesuai berkas regulasi resmi `djarumbeasiswaplus.org`).
  2. **Beasiswa BCA Finance**: `min_ipk = 3.30` untuk kategori PTN (Polines), `prodi_diizinkan = "Semua Program Studi (D4/S1)"`.
  3. **GenBI & KIP Kuliah**: `prodi_diizinkan = "Semua Program Studi (D3/D4/S1)"`.
  4. **KSE & Beasiswa Unggulan**: `prodi_diizinkan = "Semua Program Studi (D4/S1)"`, `wajib_esai = True`.
  5. **Evaluasi Jenjang & Prodi Umum (`_check_layak_prodi`)**: Diuji dengan skenario mahasiswa **D4 Akuntansi Manajerial** (IPK `3.35`, smt `4`) dan **D3 Akuntansi** (IPK `3.60`, smt `4`).
- **Hasil Pengujian (`python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`)**:
  - `test_official_rules_prodi_jenjang_djarum_and_bca`: **PASS** — Mahasiswa D4 non-TI (IPK `3.35`, smt `4`) lolos Djarum (`wajib_esai = False`, `100.0%`) dan BCA Finance (`100.0%`); mahasiswa D3 hanya lolos `prodi_ok` pada GenBI dan ditolak pada Djarum/BCA/KSE/Unggulan.
  - Total suite: **9/9 PASS** (`Ran 9 tests in 1.703s — OK`).
  - Validasi sintaks (`py_compile` & `node --check`) serta konsistensi 6 baris master di MySQL & SQLite: **PASS**.
- **Status**: **PASS**.

---

## 14. Uji Kriteria Resmi Tambahan: Bebas Beasiswa Lain, SKTM, Organisasi & Penghasilan Opsional (26 November 2026)

- **Target**: Memastikan syarat resmi baru benar-benar memengaruhi skor & status kelayakan secara akurat sesuai aturan tiap penyelenggara, serta tidak memaksa input penghasilan bila beasiswa tidak menetapkan plafon angka.
- **Skenario Pengujian (`tests/test_akun_saya.py` + `tests/test_security_sqli.py`)**:
  1. **D4 non-TI dengan SKTM + Aktif Organisasi + Bebas Beasiswa Lain** (`penghasilan_ortu = 0` / opsional): Djarum Plus (`5/5`, `100%`) dan BCA Finance (`5/5`, `100%`) lolos semua kriteria.
  2. **Tanpa SKTM & Tidak Aktif Organisasi**: KSE/GenBI/BCA gagal di syarat SKTM (`ekonomi_ok = False`), Djarum gagal di organisasi (`organisasi_ok = False`), sedangkan Beasiswa Unggulan tetap `100%` terstruktur (`4/4`) karena tidak mensyaratkan SKTM maupun organisasi.
  3. **Sedang Menerima Beasiswa Lain (`sedang_terima_beasiswa_lain = True`)**: Seluruh 5 beasiswa aktif gagal di `bebas_beasiswa_ok` dan berstatus `Tidak Lolos Kriteria Minimum`.
  4. **Mahasiswa D3 Akuntansi**: Hanya lolos `prodi_ok` pada GenBI dan tertahan pada 4 beasiswa khusus D4/S1.
- **Hasil Pengujian**:
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **9/9 PASS** (`OK`).
  - `py_compile` semua file Python yang diubah & `node --check` pada JS `index.html`: **PASS**.
- **Status**: **PASS**.

---

## 15. Uji Konsistensi Akhir Setelah Penghapusan Input Penghasilan Ortu di UI (26 November 2026)

- **Target**: Memastikan penghapusan input `mhs_gaji` & `profilGaji` di `index.html` serta pembaruan `landing.html` tidak meninggalkan referensi DOM/JS rusak dan seluruh tes API serta live server tetap lulus.
- **Hasil Pengujian**:
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **9/9 PASS** (`OK`).
  - `node --check` pada `<script>` `index.html` & `landing.html`: **PASS**.
  - Probe HTTP live ke `http://127.0.0.1:8000/app` & `/`: input `mhs_gaji`/`profilGaji` terkonfirmasi sudah tidak ada di HTML, sementara 3 pilihan status resmi (`mhs_terima_beasiswa_lain`, `mhs_punya_sktm`, `mhs_aktif_organisasi`) dan 6 program master tetap aktif normal.
- **Status**: **PASS**.

---

## 16. Uji Kualifikasi Resmi Lanjutan: Jenis PT (PTN/PTS), IPK PTN vs PTS, Batas Usia, & Sertifikat Prestasi (26 November 2026)

- **Target**: Memvalidasi penerapan 4 kolom/kualifikasi resmi baru (`min_ipk_pts`, `max_usia`, `jenis_pt_diizinkan`, `wajib_sertifikat_prestasi`) pada backend, database MySQL + SQLite, frontend SPA, dan modul admin CRUD.
- **Skenario Pengujian (`tests/test_akun_saya.py` + `tests/test_security_sqli.py`)**:
  1. **PTN (`IPK 3.35`) vs PTS (`IPK 3.35`)**: BCA Finance meloloskan mahasiswa PTN (`>= 3.30`), tetapi menolak mahasiswa PTS (`< 3.50`); KSE menolak mahasiswa PTS (`jenis_pt_diizinkan = PTN`).
  2. **Batas Usia GenBI & Beasiswa Unggulan**: GenBI menolak mahasiswa D3 berusia `23` tahun (`batas 22 thn untuk D3`) dan meloloskan mahasiswa D4 berusia `23` tahun; Beasiswa Unggulan menolak kandidat berusia `23` tahun (`> 22 thn`).
  3. **Sertifikat Prestasi & Status Administratif**: Beasiswa Unggulan menolak kandidat tanpa sertifikat prestasi nasional/internasional (`prestasi_ok = False`), KSE/GenBI/BCA menolak kandidat tanpa SKTM, Djarum menolak kandidat tanpa keaktifan organisasi, dan seluruh beasiswa aktif menolak mahasiswa yang sedang menerima beasiswa lain.
- **Hasil Pengujian Pasca-Edit Akhir**:
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **9/9 PASS** (`Ran 9 tests in 1.798s — OK`).
  - `python -m py_compile models/beasiswa.py main.py routers/admin.py routers/simulasi.py services/recommendation_service.py seed_real_data.py tests/test_akun_saya.py`: **PASS** (exit code `0`).
  - `node --check` pada `<script>` `index.html` & `landing.html`: **PASS** (`JS SYNTAX OK`).
  - Sinkronisasi database: MySQL `db_simulasi_beasiswa` (`6` baris) & SQLite `scholarai.db` (`6` baris) terverifikasi identik dengan 4 kolom baru.
  - Probe HTTP server live (`http://127.0.0.1:8000/app` & `http://127.0.0.1:8000/api/beasiswa`): kedua endpoint mengembalikan `200 OK`; seluruh ID UI baru (`mhs_jenis_pt`, `mhs_usia`, `mhs_punya_sertifikat_prestasi`, `chkPt`, `chkUsia`, `chkPrestasi`, `modalMinIpkPts`, `modalMaxUsia`, `modalJenisPt`, `modalWajibPrestasi`) lengkap dan seluruh 6 program API memancarkan atribut `min_ipk_pts`, `max_usia`, `jenis_pt_diizinkan`, `wajib_sertifikat_prestasi` sesuai aturan resmi.
- **Status**: **PASS**.

---

## 17. Uji Ekspansi 12 Beasiswa BUMN & Swasta, Ikatan Dinas, Status Rekomendasi & Transparansi Perhitungan (28 November 2026)

- **Target**: Memvalidasi penambahan 6 beasiswa BUMN & Swasta resmi (total `12` master data), kualifikasi baru `wajib_ikatan_dinas` + aturan `S1 Non-Vokasi` & batas semester D3 Sobat Bumi, label status baru (`Sangat Direkomendasikan` / `Beasiswa Direkomendasikan` / `Tidak Direkomendasikan`), serta penjelasan transparan alasan & rumus perhitungan di API dan UI.
- **Skenario Pengujian (`tests/test_akun_saya.py` + `tests/test_security_sqli.py`)**:
  1. **D3 Akuntansi Smt 4 (Usia 23)**: Pertamina Sobat Bumi membatasi `max_semester_dipakai = 4` (sesuai aturan D3), DataPrint berstatus `Beasiswa Direkomendasikan` (`100%`), GenBI gagal di `usia_ok` (`max_usia = 22`), sementara Bakti BCA (`S1 Non-Vokasi`) & program khusus D4/S1 tertahan pada `prodi_ok` dengan alasan transparan.
  2. **S1 Non-Vokasi Smt 3 (Usia 20, PTN, SKTM, Organisasi, tanpa ikatan dinas)**: Bakti BCA lolos `prodi_ok` & `semester_ok` (`Beasiswa Direkomendasikan`), BSI Scholarship Inspirasi (`wajib_esai = False`) mencapai `Sangat Direkomendasikan` (`100%`), sementara BRILiaN BRI tertahan pada `ikatan_dinas_ok = False` dan semester.
  3. **D4 Smt 5 (IPK 3.40, Usia 21, Aktif Organisasi, Bersedia Ikatan Dinas)**: BRILiaN BRI (`ikatan_dinas_ok = True`) dan CIMB Niaga (`#KejarMimpi`) mencapai `match_rate_terstruktur = 100.0%`, sedangkan Bakti BCA tertahan di jenjang `S1 Non-Vokasi`.
  4. **Double Funding**: Seluruh 11 program mahasiswa aktif berstatus `Tidak Direkomendasikan` dan menyertakan rincian syarat tidak cocok pada `alasan_ringkas`.
- **Hasil Pengujian Pasca-Edit Akhir**:
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **9/9 PASS** (`Ran 9 tests in 34.240s — OK`).
  - `python -m py_compile models/beasiswa.py main.py routers/admin.py routers/simulasi.py services/recommendation_service.py seed_real_data.py tests/test_akun_saya.py`: **PASS** (exit code `0`).
  - `node --check` pada `<script>` `index.html` & `landing.html`: **PASS** (`JS SYNTAX OK`).
  - Sinkronisasi database non-destruktif: MySQL `db_simulasi_beasiswa` (`12` baris) & SQLite `scholarai.db` (`12` baris) identik.
  - Probe HTTP server live (`http://127.0.0.1:8000/app` & `http://127.0.0.1:8000/api/beasiswa`): kedua endpoint mengembalikan `200 OK`, seluruh ID UI transparansi & input baru (`mhs_ikatan_dinas`, `chkIkatanDinas`, `resTopTransparencyBox`, `resTopAlasanRingkas`, `resTopRumus`, `modalWajibIkatanDinas`) lengkap, dan `GET /api/beasiswa` mengembalikan `12` program resmi.
- **Status**: **PASS**.

---

## 18. Uji Sinkronisasi Otomatis Non-Destruktif untuk Database Lama 7 Baris (2 Desember 2026)

- **Target**: Memastikan perangkat yang melakukan `git pull` dari versi lama (sudah memiliki 6 atau 7 baris tabel `beasiswa`, termasuk Tanoto Foundation) otomatis mendapatkan 6 beasiswa BUMN & Swasta terbaru serta kriteria resminya saat startup server tanpa perlu hapus database manual.
- **Hasil Pengujian (`test_sync_default_beasiswa_upgrades_legacy_7_row_db`)**:
  - Database SQLite terisolasi diisi 6 data lama (`wajib_esai=True`) + `Beasiswa Tanoto Foundation` (`7` baris).
  - Pemanggilan `main.sync_default_beasiswa_non_destructive(legacy_db)` otomatis menambahkan 6 program baru (`BRILiaN Scholarship Program (BSP)`, `Pertamina Sobat Bumi`, `BSI Scholarship`, `Bakti BCA`, `CIMB Niaga`, `DataPrint`), memperbarui `Beasiswa Djarum Plus` ke `wajib_esai = False`, dan menandai `Beasiswa Tanoto Foundation` `untuk_mahasiswa_aktif = False`.
  - Suite lengkap (`python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`): **10/10 PASS** (`Ran 10 tests in 33.936s — OK`); `py_compile`: **PASS**.
- **Status**: **PASS**.

---

## 19. Uji Dual-Mode AI Evaluator: Cloud API (Groq & Gemini) + Fallback Ollama Lokal (4 Desember 2026)

- **Target**: Memvalidasi fungsi `evaluasi_esai_ollama` di `llm_evaluator.py` agar mendukung konfigurasi Cloud LLM (Groq & Gemini via `.env`) saat di-*hosting* maupun Ollama lokal saat offline, lengkap dengan *graceful fallback*.
- **Skenario Pengujian (`test_llm_evaluator_supports_groq_gemini_and_ollama_fallback`, HTTP di-mock)**:
  1. Draf esai kosong -> langsung mengembalikan pesan ajakan tanpa memanggil jaringan.
  2. `LLM_API_KEY` kosong -> memanggil endpoint lokal Ollama `localhost:11434/api/generate`.
  3. `LLM_PROVIDER=groq` + `LLM_API_KEY` -> mengirim header `Authorization: Bearer ...` ke `api.groq.com/openai/v1/chat/completions` dan mem-parsing respon.
  4. `LLM_API_KEY` diawali `AIza...` (auto-deteksi Gemini) -> mengirim header `x-goog-api-key` ke endpoint `generativelanguage.googleapis.com` dan mem-parsing kandidat teks.
  5. Simulasi error jaringan -> mengembalikan pesan fallback aman tanpa exception.
- **Hasil Pengujian Pasca-Edit Akhir**:
  - Uji live `llm_evaluator.evaluasi_esai_ollama(...)` terhadap **Groq API (`openai/gpt-oss-20b`)**: **PASS** — model `llama-3.1-8b-instant` sebelumnya tidak tersedia (`404 model_not_found`), sehingga default model Groq diperbarui ke `openai/gpt-oss-20b` dan langsung menghasilkan ulasan esai Bahasa Indonesia yang baik dalam < 2 detik.
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **11/11 PASS** (`Ran 11 tests in 3.333s — OK`).
  - `python -m py_compile llm_evaluator.py tests/test_akun_saya.py`: **PASS** (exit code `0`).
- **Status**: **PASS**.

---

## 20. Uji Sinkronisasi Pasca `git pull` (`d0a694a`) — 12 Beasiswa BUMN/Swasta & Proposal Penelitian (7 Desember 2026)

- **Target**: Memastikan seluruh perubahan hasil `git pull` (`ee3a8c2..d0a694a`, termasuk `wajib_proposal_penelitian`, TF-IDF tema `ringkasan_proposal`, dan 12 beasiswa BUMN/Swasta D3–S3) berjalan konsisten dengan basis data lokal, unit test, sintaks JS, dan 13 halaman diagram.
- **Hasil Pengujian Pasca-Edit**:
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` (terhubung langsung ke MySQL `db_simulasi_beasiswa` setelah juga lulus di SQLite fallback): **11/11 PASS** (`Ran 11 tests in 5.538s — OK`), termasuk pengujian adaptif `wajib_proposal_penelitian` pada **Yayasan Dana Darma Pancasila (DDP)** dan **Dexa Award Science Scholarship (DASS)** serta sinkronisasi 12 program aktif.
  - `python -m py_compile main.py models/beasiswa.py routers/admin.py routers/simulasi.py services/recommendation_service.py tests/test_akun_saya.py`: **PASS** (`exit code 0`).
  - `node --check` terhadap ekstrak skrip inline [index.html](file:///d:/TA/index.html) (`140.794` byte): **PASS** (`exit code 0`).
  - `main.seed_database()` lokal: menyinkronkan `12` program beasiswa aktif pada SQLite (`scholarai.db`).
  - Validasi 13 halaman [SCHOLARAI_Diagrams.drawio](file:///d:/TA/docs/diagrams/SCHOLARAI_Diagrams.drawio) (`verify_drawio.py` & `check_waypoints.py`): **PASS** (`bad_edges=0`, `overlaps=0`, `waypoint_hits=0`).
- **Status**: **PASS**.

---

## 21. Uji Pasca-Perbaikan Audit Bagian Madania (13 Desember 2026)

- **Target**: Memastikan perbaikan kode bagian Madania (`index.html`, `landing.html`, `main.py`, `services/recommendation_service.py`, `seed_real_data.py`) tidak merusak alur aplikasi dan berjalan baik pada MySQL XAMPP (`db_simulasi_beasiswa`).
- **Hasil Pengujian**:
  - `python -m py_compile main.py seed_real_data.py services/recommendation_service.py`: **PASS** (`exit code 0`).
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` (terhubung ke MySQL `db_simulasi_beasiswa`): **11/11 PASS** (`Ran 11 tests in 1.925s — OK`).
  - Uji interaktif browser langsung untuk perubahan tombol `simulasikanBeasiswa(bswId)` dan modal semester `1–14` belum dijalankan pada sesi ini.
- **Status**: **PASS** (terbatas pada *py_compile* dan 11 unit test backend/UI statis).

---

## 22. Verifikasi Generator Mockup UI/UX FigCraft & Preview PNG (13 Desember 2026)

- **Target**: Memastikan skrip generator `docs/ui-ux/figcraft/build_scholarai_mockups.py` menghasilkan dokumen native `.figcraft` dan 7 preview PNG (Design System, Bagian Madania M1–M3, Bagian Salma S1–S3) secara bersih tanpa tabrakan teks.
- **Hasil Verifikasi**:
  - `python d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py`: **PASS** (`EXIT:0`, `1032` perintah FigCraft selaras `landing.html` & `index.html`, `7` PNG di `docs/ui-ux/figcraft/previews/`).
  - `python -m py_compile d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py`: **PASS** (`exit code 0`).
  - Pemeriksaan visual seluruh `7` PNG (`00_Design_System`, `M1–M3`, `S1–S3`): **PASS**.
- **Status**: **PASS**.

---

## 23. Verifikasi Pembangunan Desain Live Figma — Bagian Madania (13 Desember 2026)

- **Target**: Membangun Design System (`SCHOLARAI Tokens` + komponen reusable) dan layar bagian Madania (`M1`, `M2`, `M3A`, `M3B`) langsung di Figma (`https://www.figma.com/design/0dS1ZiRvdorDswljhhd3Rl`) selaras dengan `index.html`.
- **Hasil Verifikasi**:
  - `create_new_file` + `use_figma` pada `3` halaman (`0:1`, `2:4`, `2:5`, batas maksimal Starter plan = `3` halaman): **PASS** (`3:18`, `6:4`, `6:214`, `6:284`, `6:414`).
  - `get_screenshot` visual check:
    - `00_Design_System_SCHOLARAI` (`3:18`): **PASS**
    - `M1_Simulasi_dan_Hasil_Hybrid` (`6:4`, setelah perbaikan lebar 11-item checklist): **PASS**
    - `M2_Modal_Detail_Katalog` (`6:214`, setelah perbaikan bullet auto-height): **PASS**
    - `M3A_Akun_Saya` (`6:284`, setelah perbaikan transparansi banner): **PASS**
    - `M3B_Panel_Admin_CRUD` (`6:414`): perbaikan kotak syarat (`7:9`, `height: 109`) berhasil diterapkan lewat `use_figma`, namun pengambilan screenshot ulang terhenti oleh batas kuota tool call MCP pada Figma Starter plan.
- **Status**: **PASS** (`M3B` terverifikasi via node output `height: 109`, screenshot ulang belum diambil karena limit Starter plan).

---

## 24. Verifikasi Paket UI/UX Khusus Bagian Madania — Export `.fig`, PDF & PNG (13 Desember 2026)

- **Target**: Memastikan `docs/ui-ux/figcraft/build_scholarai_mockups.py` menghasilkan paket UI/UX **khusus bagian Madania (`madaniaaldanita-blip`)** secara terpisah (`00 - Design System` + 5 frame: `M1`, `M2A`, `M2B`, `M3A`, `M3B`) beserta file siap import Figma (`SCHOLARAI_Madania.fig`), PDF, dan preview PNG tanpa clipping maupun duplikasi tata letak.
- **Hasil Verifikasi**:
  - `python -m py_compile d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py`: **PASS** (`exit code 0`).
  - `python d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py`: **PASS** (`exit code 0`, `1091` perintah FigCraft).
  - File output yang dihasilkan di `docs/ui-ux/figcraft/previews/`:
    - `00_Design_System_SCHOLARAI.png` (`484.693` byte) — visual check **PASS**
    - `M1_Hasil_Simulasi_Hybrid_Breakdown.png` (`469.374` byte) — visual check **PASS**
    - `M2A_Cari_Beasiswa_Katalog.png` (`282.042` byte) — visual check **PASS**
    - `M2B_Detail_Katalog_Modal.png` (`281.149` byte) — visual check **PASS**
    - `M3A_Akun_Saya_dan_Dropdown.png` (`241.136` byte, pasca-perbaikan z-order dropdown di atas card `Ubah Password`) — visual check **PASS**
    - `M3B_Panel_Admin_CRUD_dan_Log.png` (`477.055` byte) — visual check **PASS**
    - `SCHOLARAI_Madania.fig` (`99.036` byte)
    - `SCHOLARAI_Madania_All_Pages.pdf` (`244.521` byte)
- **Status**: **PASS**.

---

## 25. Verifikasi Video Penjelasan Sistem & Pemutar Interaktif Bimbingan (13 Desember 2026)

- **Target**: Memastikan `docs/SCHOLARAI_Video_Penjelasan_Bimbingan.mp4` dan `docs/SCHOLARAI_Video_Player_Bimbingan.html` tergenerasi utuh tanpa kerusakan frame maupun pemotongan teks.
- **Hasil Verifikasi**:
  - Render script (`build_explainer.py`): **PASS** (`Command exited with code 0`).
  - `cv2.VideoCapture` check pada `docs/SCHOLARAI_Video_Penjelasan_Bimbingan.mp4`: **PASS** (`opened: True`, `2800` frame, `20.0 fps`, `1920x1080`, `103.772.122` byte, durasi `140.0` detik).
  - Pemutar interaktif `docs/SCHOLARAI_Video_Player_Bimbingan.html`: tercipta utuh (`34.425` byte) dengan dukungan Web Speech API `id-ID` dan 6 Q&A dosen.
  - Pemeriksaan visual sample frame (`video_frame_sample.png`, Bab 09): **PASS** (seluruh naskah narasi, kartu, dan alur terlihat rapi tanpa clipping).
- **Status**: **PASS**.

---

## 26. Verifikasi Video Penjelasan Lengkap 14 Bab Bersuara Indonesia (13 Desember 2026)

- **Target**: Memastikan `docs/SCHOLARAI_Video_Penjelasan_Lengkap_Bersuara.mp4` memuat seluruh 14 bab teknis secara mendalam dengan audio narasi Bahasa Indonesia yang valid serta pembaruan `docs/SCHOLARAI_Video_Player_Bimbingan.html`.
- **Hasil Verifikasi**:
  - Sintesis audio 14 bab (`edge-tts`, `id-ID-GadisNeural`): **PASS** (`bab01.mp3` s.d. `bab14.mp3` selesai tanpa error).
  - Penggabungan `ffmpeg` H.264 + AAC ke `docs/SCHOLARAI_Video_Penjelasan_Lengkap_Bersuara.mp4`: **PASS** (`54.443.877` byte).
  - Inspeksi stream `ffmpeg -i`: **PASS** (`Duration: 00:24:27.81`, `Video: h264 yuv420p 1920x1080 24 fps`, `Audio: aac 44100 Hz mono 119 kb/s`).
  - Pembaruan `docs/SCHOLARAI_Video_Player_Bimbingan.html` (`52.346` byte) & `docs/SCHOLARAI_NotebookLM_Master_Brief.md` (`22.282` byte): **PASS**.
  - Pemeriksaan visual sample frame Bab 13 (`video_v2_sample.png`): **PASS** (semua kartu, kotak kode/rumus, alur eksekusi, poin hafalan, dan naskah terbaca jelas; hanya ujung huruf `S)` pada pill judul kanan `PENJELASAN KE DOSEN (RINGKAS)` sedikit mepet tepi kanan pill tanpa mengganggu konten penjelasan).
- **Status**: **PASS**.

---

## 27. Verifikasi Dokumen Word Panduan Belajar Bimbingan (14 Desember 2026)

- **Target**: Memastikan `docs/Panduan_Belajar_Bimbingan_SCHOLARAI.docx` tersusun utuh dan dapat dibuka oleh library `python-docx`.
- **Hasil Verifikasi**:
  - Skrip pembentuk `build_word_guide.py`: **PASS** (`exit code 0`, `49.286` byte).
  - Pembacaan struktur lewat `docx.Document()`: **PASS** (`61` paragraf, `17` tabel, `1` section).
- **Status**: **PASS**.

---

## 28. Uji Pasca `git pull` (`e341e51`, 14 Desember 2026)

- **Target**: Memastikan perubahan dari `origin/main` (`e341e51`: `index.html`, `landing.html`, `main.py`, `routers/admin.py`, `services/email_service.py`) terintegrasi aman tanpa konflik terhadap file kerja lokal.
- **Hasil Pengujian**:
  - `git pull --ff-only origin main`: **PASS** (`Updating 4df0f51..e341e51`).
  - `python -m py_compile main.py routers/admin.py services/email_service.py`: **PASS** (`exit code 0`).
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **11/11 PASS** (`Ran 11 tests in 2.371s — OK`, menggunakan fallback SQLite karena layanan MySQL belum dinyalakan pada sesi ini).
- **Status**: **PASS**.

---

## 29. Verifikasi PDF Lampiran Log Bimbingan 14 Desember 2026

- **Target**: Memastikan `docs/Lampiran_Bimbingan_SCHOLARAI_14Des2026.pdf` siap diunggah ke portal log bimbingan dengan ukuran `<= 2 MB` serta tata letak rapi.
- **Hasil Verifikasi**:
  - Skrip `build_bimbingan_pdf.py`: **PASS** (`exit code 0`, `4` halaman, `1.015.986` byte / `992.2 KB`).
  - Pemeriksaan visual halaman 1 & 3 (`pdf_p1.png`, `pdf_p3.png`): **PASS**.
- **Status**: **PASS**.

---

## 30. Evaluasi 4 Metode (*Ablation Study*) & Metrik Kinerja Python (Kontribusi Madania, 14 Desember 2026)

- **Target**: Menjalankan eksperimen Python pada dataset uji terkontrol (`40` profil x `12` beasiswa = `480` pasangan; `82` positif, `398` negatif) untuk membandingkan *Rule-Based Filtering Only*, *TF-IDF Cosine Only*, *Hybrid 1 (Filtering-First 60:40)*, dan *Hybrid 2 (Cosine-First 40:60)* menggunakan basis data SQLite terisolasi.
- **Perintah Pengujian**:
  - `python d:\TA\evaluation\build_dataset.py`
  - `python d:\TA\evaluation\evaluate_methods.py`
  - `python d:\TA\evaluation\plot_charts.py`
- **Hasil Pengujian (`evaluation/evaluation_results.json`)**:
  - **Rule-Based Filtering Only**: `TP=82, FP=18, TN=380, FN=0` | `Accuracy=96.25%`, `Precision=82.00%`, `Recall=100.00%`, `F1=90.11%` | `P@3=67.71%`, `R@3=88.49%` | `MAE=14.95`, `RMSE=20.30` | `Lat=1.44 ms` | `Div=12/12`.
  - **TF-IDF Cosine Similarity Only**: `TP=63, FP=50, TN=348, FN=19` | `Accuracy=85.62%`, `Precision=55.75%`, `Recall=76.83%`, `F1=64.62%` | `P@3=56.25%`, `R@3=73.65%` | `MAE=46.93`, `RMSE=51.19` | `Lat=65.25 ms` | `Div=11/12`.
  - **Hybrid 1 (Filtering-First 60:40, Terkalibrasi TF-IDF>=20% / Skor>=68%)**: `TP=77, FP=0, TN=398, FN=5` | **`Accuracy=98.96%`**, **`Precision=100.00%`**, `Recall=93.90%`, **`F1=96.86%`** | **`P@3=68.75%`**, **`R@3=89.53%`**, `MRR=1.0000` | **`MAE=5.69`**, **`RMSE=10.32`** | `Lat=16.44 ms` | **`Div=12/12` (`Entropy=0.9608`)**.
  - **Hybrid 1 Ketat Produksi (`>=75%` / *Sangat Direkomendasikan*)**: `TP=56, FP=0, TN=398, FN=26` | `Accuracy=94.58%`, `Precision=100.00%`, `Recall=68.29%`, `F1=81.16%`.
  - **Hybrid 2 (Cosine-First 40:60)**: `TP=63, FP=0, TN=398, FN=19` | `Accuracy=96.04%`, `Precision=100.00%`, `Recall=76.83%`, `F1=86.90%` | `P@3=60.42%`, `R@3=78.59%` | `MAE=22.65`, `RMSE=27.44` | `Lat=31.10 ms` | `Div=11/12`.
- **Status**: **PASS**.

---

## 31. Verifikasi Penghilangan Angka `(>= 75%)` pada Pesan Saran (`services/recommendation_service.py`, 14 Desember 2026)

- **Target**: Memastikan penghapusan teks `(>= 75%)` pada `alasan_ringkas` (`services/recommendation_service.py` baris `368`) tidak memengaruhi logika rekomendasi maupun keamanan aplikasi.
- **Perintah Pengujian**:
  - `python -m py_compile services/recommendation_service.py`
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`
  - Verifikasi langsung `alasan_ringkas` untuk kasus `5/5` syarat dengan `draf_esai=""` pada Pertamina Sobat Bumi.
- **Hasil Pengujian**:
  - `python -m py_compile d:\TA\services\recommendation_service.py`: **PASS**.
  - Simulasi langsung kasus `5/5` syarat pada Pertamina Sobat Bumi (`draf_esai=""`): **PASS** (`alasan_ringkas` kini berbunyi `"Lengkapi atau sesuaikan draf esai dengan tema beasiswa untuk meningkatkan skor kesesuaian rekomendasi."` tanpa angka `75%`).
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **`11/11` PASS** (`Ran 11 tests in 2.493s — OK`).
- **Status**: **PASS**.

---

## 32. Uji Pasca-Pull `cc662b6`, Revisi Web Madania (`REV-M1..M3`), & Re-Run Evaluasi 4 Metode (`REV-M4`, 21 Desember 2026)

- **Target**: Memverifikasi integrasi commit `cc662b6` (`salma12-blip`), penerapan revisi UI Tab Simulasi bagian Madania (`index.html`), serta sinkronisasi angka eksperimen 4 metode pasca pemisahan `ringkasan_proposal` dari `teks_untuk_tf_idf` (`services/recommendation_service.py:331`).
- **Perintah & Hasil Pengujian**:
  - `python -m py_compile main.py llm_evaluator.py routers/mahasiswa.py services/recommendation_service.py`: **PASS** (`exit code 0`).
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` (pada SQLite fallback karena MySQL lokal belum menyala): **`11/11` PASS** (`Ran 11 tests in 2.511s — OK`).
  - `python d:\TA\evaluation\evaluate_methods.py` & `python d:\TA\evaluation\plot_charts.py`: **PASS** (`480` pasangan uji). Pembaruan angka pasca-`cc662b6`:
    - **Hybrid 1 (Filtering-First 60:40)**: `TP=77, FP=0, TN=398, FN=5` | `Accuracy=98.96%`, `Precision=100.00%`, `Recall=93.90%`, `F1=96.86%` | `P@3=68.75%`, `R@3=89.53%`, `MRR=1.0000` | `MAE=5.79`, `RMSE=10.48` | `Lat=17.48 ms` (`P95=22.76 ms`) | `Div=12/12`.
    - **Hybrid 1 Ketat Produksi (`>=75%`)**: `TP=55, FP=0, TN=398, FN=27` | `Accuracy=94.38%`, `Precision=100.00%`, `Recall=67.07%`, `F1=80.29%`.
  - Pemeriksaan lanjutan pasca-penyeragaman rasio `X/Y` pada `#resTopTerstruktur`, Detail Riwayat, dan Log Riwayat Admin (`index.html`):
    - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **`11/11` PASS** (SQLite fallback).
    - Pemeriksaan sintaks JS via `node --check` belum dijalankan karena `node.exe` tidak terinstal di lingkungan lokal saat ini.
- **Status**: **PASS** (backend & evaluasi Python 100% lulus; uji klik browser menunggu penggabungan tugas Salma `REV-S1..S4`).

---

## 33. Uji TF-IDF-Guided AI Coaching, Fallback Offline Terstruktur, & Upgrade UI Hasil Simulasi (21 Desember 2026)

- **Target**: Memastikan penambahan deteksi gap kata kunci Sastrawi (`analisis_kata_kunci_esai`), penyuntikan fokus TF-IDF ke prompt AI & fallback offline (`llm_evaluator.py`), serta pembaruan tampilan hasil simulasi (`index.html`) berjalan tanpa regresi pada aturan kelayakan maupun unit test.
- **Hasil Pengujian**:
  - `python -m py_compile text_processing.py llm_evaluator.py services/recommendation_service.py`: **PASS** (`exit code 0`).
  - Uji fungsi `analisis_kata_kunci_esai()` + `_offline_tfidf_feedback()` dengan esai contoh `"Saya memimpin organisasi mahasiswa..."`: **PASS** — kata `"memimpin"` terdeteksi cocok dengan kata kunci `"kepemimpinan"` dan kata kunci kosong (`"energi"`) otomatis masuk ke saran perbaikan terstruktur.
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` (mencakup asersi baru `kata_kunci_cocok`, `kata_kunci_saran`, `keselarasan_tema`; berjalan pada SQLite fallback): **11/11 PASS** (`Ran 11 tests in 1.743s — OK`).
  - Pemeriksaan ID elemen DOM baru pada `index.html`: **PASS** (`MISSING_DOM_IDS: []`).
- **Catatan**: Pengujian visual & fungsional dilanjutkan secara live via Chrome E2E (`25d16e08-1c27-4554-ace0-6b51069d1727`) dan verifikasi ulang Playwright headless terhadap `http://127.0.0.1:8000/app` (lihat bagian 34).
- **Status**: **PASS**.

---

## 34. Audit E2E Live Browser & Perbaikan 5 Temuan UI (21 Desember 2026)

- **Target**: Memvalidasi seluruh alur web terbaru di browser nyata (`1440x900`) — login mahasiswa, simulasi layak + wajib esai (`D3`/`D4`), chip TF-IDF, kartu ulasan AI terstruktur, modal `Detail Riwayat`, peringatan IPK rendah (`0/12` layak), `Logout`, serta `Panel Admin` (navbar 6 tab & tabel `Log Riwayat Simulasi Mahasiswa`).
- **Temuan Putaran 1 (Live Chrome E2E) & Perbaikan (`index.html`)**:
  1. Heading markdown `**Sudah Baik**` dkk. dari respons AI Cloud tampil mentah (karena urutan regex `.replace(/^[-*•]\s*/, '')` sebelum `.replace(/\*\*/g, '')`) -> diperbaiki di `renderAiFeedbackHtml()` + `formatMarkdownSafe()` (sanitasi `escapeHtml()` dulu baru `<strong>...</strong>`).
  2. Badge sumber AI selalu bertuliskan `TF-IDF Guided` -> dijadikan dinamis (`#resTopAiSourceBadge`: `AI Cloud + TF-IDF` / `Fallback TF-IDF Lokal` / `Info Evaluasi`).
  3. Kartu `PERINGKAT #1` pada `#resultsSummaryStrip` memotong rasio `(5/5)` -> dipisah menjadi `#sumTopName` (`truncate`) dan pill `#sumTopRatio` (`shrink-0`).
  4. Hasil simulasi lama tetap muncul setelah logout -> `setUserLoggedOut()` kini me-reset `currentSimulationResult` dan menampilkan `#resultsEmptyState`.
  5. Nilai input IPK sempat memuat float panjang (`3.450000047683716`) dan navbar Admin 6 tab membungkus 2 baris -> diformat `toFixed(2)` (`#mhs_ipk`, `#profilIpk`, detail riwayat) serta `.tab-btn` desktop diberi `whitespace-nowrap`.
- **Hasil Verifikasi Ulang Akhir**:
  - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`: **`11/11` PASS** (`Ran 11 tests in 1.783s — OK`, SQLite fallback).
  - **Playwright E2E (`1440x900`, `http://127.0.0.1:8000/app`):** **PASS**
    - `SIM_IPK_VAL: '3.45'` | `PROF_IPK_VAL: '3.45'`.
    - Peringkat #1 `Beasiswa Pertamina Sobat Bumi`: `5/5`, `#resultsSummaryStrip` menampilkan pill `5/5` utuh, `#resTopTfidfTopicsBox` tampil (`3/7 Fokus Terdeteksi` dengan chip hijau & kuning).
    - `#resTopAiFeedback`: **`3` kartu HTML berwarna terstruktur** (*Sudah Baik*, *Bagian yang Perlu Diubah*, *Saran Kalimat Pengganti*), **`AI_BADGE: AI Cloud + TF-IDF`**, **`HAS_RAW_STARS: False`** *(kemunculan `%` tunggal hanya di kalimat contoh `"15%"` dari saran esai AI, bukan skor sistem)*.
    - `Logout`: `#resultsContainer` tersembunyi & `#resultsEmptyState` tampil kembali.
    - `Panel Admin`: seluruh **6 tab navbar desktop tampil 1 baris** (`h: 28px`), header kolom log `SYARAT TERPENUHI`, isi baris memakai format `X/Y syarat` tanpa `%`.
    - `PAGE_ERRORS: []` *(hanya 401 awal `/api/auth/me` sebelum login dan 404 resource non-kritis)*; seluruh baris riwayat uji `Madania Uji*` dibersihkan dari `scholarai.db` (`CLEANED_TEST_ROWS: 4` + `1`).
- **Sisa Di Luar Bagian Madania**: Item `REV-S1..S4` milik Salma (`landing.html`, tombol `KIP/Afirmasi`, visibilitas proposal `S1` DASS, Tab TF-IDF) belum diubah sesuai pembagian tugas di `docs/RENCANA_REVISI_MADANIA_SALMA.md`.
- **Status**: **PASS**.

---

## 35. Re-Run Pipeline Evaluasi 4 Metode & Regenerasi Dokumen Bab IV pasca `7d797bc` (2026-12-23)

- **Latar Belakang**: Setelah `git pull` (`7d797bc`) mengubah syarat jenjang `Dexa Award Science Scholarship (DASS)` di `main.py` menjadi `S2`, profil uji `MHS-16`, `MHS-17`, dan `MHS-25` di `evaluation/build_dataset.py` disinkronkan ke `S2`.
- **Perintah & Hasil Eksekusi**:
  1. `python d:\TA\evaluation\build_dataset.py`: **PASS** — `40 profil, 480 pasangan uji (Positif=79, Negatif=401)`.
  2. `python d:\TA\evaluation\evaluate_methods.py`: **PASS** (`exit code 0`) — Ringkasan metrik terbaru:
     - `Rule-Based Filtering Only`: `TP=79, FP=18, TN=383, FN=0 | Acc=96.25% | Prec=81.44% | Rec=100.00% | Spec=95.51% | F1=89.77% | P@3=66.67% | R@3=88.12% | P@5=50.32% | R@5=99.46% | MRR=1.0000 | MAE=14.30 | RMSE=19.52 | Lat=1.71ms (P95=2.48ms) | Div=12/12 (100.0%) | Entropy=0.9615`
     - `TF-IDF Cosine Similarity Only`: `TP=61, FP=52, TN=349, FN=18 | Acc=85.42% | Prec=53.98% | Rec=77.22% | Spec=87.03% | F1=63.54% | P@3=55.91% | R@3=73.87% | P@5=42.58% | R@5=90.48% | MRR=0.9366 | MAE=45.62 | RMSE=50.19 | Lat=72.28ms (P95=276.14ms) | Div=11/12 (91.67%) | Entropy=0.9403`
     - `Hybrid 1 (Filtering-First 60:40)`: `TP=75, FP=0, TN=401, FN=4 | Acc=99.17% | Prec=100.00% | Rec=94.94% | Spec=100.00% | F1=97.40% | P@3=67.74% | R@3=89.19% | P@5=50.32% | R@5=99.46% | MRR=1.0000 | MAE=5.79 | RMSE=10.48 | Lat=21.98ms (P95=29.27ms) | Div=12/12 (100.0%) | Entropy=0.9644`
     - `Hybrid 2 (Cosine-First 40:60)`: `TP=61, FP=0, TN=401, FN=18 | Acc=96.25% | Prec=100.00% | Rec=77.22% | Spec=100.00% | F1=87.14% | P@3=59.14% | R@3=77.90% | P@5=46.45% | R@5=94.95% | MRR=0.9382 | MAE=22.17 | RMSE=27.09 | Lat=37.15ms (P95=49.78ms) | Div=11/12 (91.67%) | Entropy=0.8843`
     - Kalibrasi `Hybrid 1`: Ketat Produksi (`>=75%`, `TP=54, FP=0, TN=401, FN=25, Acc=94.79%, Prec=100.00%, Rec=68.35%, F1=81.20%`); Terkalibrasi (`>=68%`, `TP=75, FP=0, TN=401, FN=4, Acc=99.17%, Prec=100.00%, Rec=94.94%, F1=97.40%`); Longgar (`>=60%`, `TP=79, FP=18, TN=383, FN=0, Acc=96.25%, Prec=81.44%, Rec=100.00%, F1=89.77%`).
  3. `python d:\TA\evaluation\plot_charts.py`: **PASS** — 3 grafik PNG (`chart_01`, `chart_02`, `chart_03`) di `evaluation/charts/` diperbarui.
  4. `python d:\TA\evaluation\build_bab4_docx.py`: **PASS** — `docs/Dokumentasi_Evaluasi_Madania_Bab_IV.docx` ter-generate (`379,596 bytes`).
- **Status**: **PASS**.
