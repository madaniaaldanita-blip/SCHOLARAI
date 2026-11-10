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
