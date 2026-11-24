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

Perubahan utama: Djarum/BCA/KSE/Unggulan dibatasi ke D4; BCA IPK 3.30 dan nominal Rp 3,5 jt/semester;
KIPK hanya semester 1, tanpa IPK minimum, ambang penghasilan di bawah UMP Jawa Tengah (Rp 2.327.386);
Unggulan IPK 2.75.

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
  struktur (IPK 3.20 < 3.30) sehingga berstatus Tidak Lolos dan diurutkan setelah kandidat 4/4.
  Umpan balik AI terisi.
- **Uji Coba 3 (D3 TI, IPK 3.40, smt 4, gaji Rp 3 jt, esai ekonomi/komunitas):**
  #1 GenBI 74.24 (Lolos Syarat Minimum); BCA 75.00, KSE 51.47, Djarum 48.42 tertahan di struktur 75%
  karena jenjang D3 tidak diizinkan. Mengonfirmasi bahwa gerbang kriteria tetap bekerja setelah koreksi.

**Kesimpulan:** filter jenjang, semester, dan penghasilan bereaksi sesuai data resmi; skoring adaptif membuat
BCA (tanpa esai) unggul di profil D4 yang memenuhi semua syarat, sementara urutan gate-first mencegah kandidat
Tidak Lolos tampil di atas kandidat yang lolos; Ollama tetap berfungsi (umpan balik terisi) dengan respons 10–12 detik.
**Status**: **PASS**.
