# SCHOLARAI — Sistem Rekomendasi Beasiswa Swasta & BUMN

Sistem Simulasi Rekomendasi Beasiswa Swasta dan BUMN Berbasis **Hybrid Content-Based Filtering dan Text Similarity (TF-IDF)** dengan Manajemen Multi-Role (Mahasiswa & Administrator).

---

## 📌 Identitas Proyek
* **Nama Sistem**: SCHOLARAI
* **Fokus Subjek**: Mahasiswa Politeknik Negeri Semarang (Jurusan Teknik Informatika)
* **Basis Data**: MySQL (`db_simulasi_beasiswa`)

---

## 🚀 Fitur Utama

### 1. Autentikasi & Otorisasi Berbasis Peran (RBAC)
* **Mahasiswa**:
  * Registrasi dan login akun mandiri.
  * Mengelola profil akademik (IPK, Semester, Program Studi, Penghasilan Orang Tua).
  * Menjalankan simulasi rekomendasi beasiswa berbasis hybrid.
  * Melihat riwayat simulasi pribadi (*data isolation*, terlindungi dari akses mahasiswa lain).
  * Membuka kembali detail riwayat simulasi yang pernah dilakukan.
* **Administrator**:
  * Dashboard statistik (Total Beasiswa, Total Mahasiswa Terdaftar, Total Simulasi).
  * Manajemen CRUD Beasiswa lengkap (Tambah, Edit, Hapus, dan Pencarian).
  * Mengelola kriteria persyaratan, kuota semester, nominal bantuan, dan periode.
  * Perubahan data beasiswa langsung tersimpan di MySQL dan aktif pada kalkulasi rekomendasi mahasiswa.

### 2. Algoritma Rekomendasi Hybrid
* **Kriteria Terstruktur (Bobot 60%)**:
  * Evaluasi 4 kondisi: IPK minimum, rentang semester, kesesuaian program studi, dan batas penghasilan orang tua.
* **Text Similarity (Bobot 40%)**:
  * Preprocessing teks esai (pembersihan regex dan *stopword removal* Bahasa Indonesia via **Sastrawi**).
  * Pembobotan kata kunci beasiswa dan esai motivasi mahasiswa menggunakan **TF-IDF Vectorizer** dan **Cosine Similarity**.
* **Formula Skor Hybrid**:
  $$\text{Score Hybrid} = (0.6 \times \text{Match Rate Terstruktur}) + (0.4 \times \text{Score Text Similarity})$$
* **Status Kelayakan**:
  * `Sangat Direkomendasikan` (Skor $\ge 75\%$ dan lolos 4 kriteria terstruktur).
  * `Lolos Syarat Minimum` (Lolos 4 kriteria terstruktur, skor $< 75\%$).
  * `Tidak Lolos Kriteria Minimum` (Tidak memenuhi salah satu atau lebih kriteria terstruktur).

---

## 📁 Struktur Direktori

```text
D:\TA\
│
├── main.py                  # Entry point FastAPI & route mounting
├── database.py              # Koneksi SQLAlchemy & declarative base
├── text_processing.py       # TF-IDF, Cosine Similarity, Sastrawi
├── llm_evaluator.py         # Integrasi evaluator esai AI (Ollama)
│
├── routers/                 # Modular endpoint controllers
│   ├── auth.py              # Login, register, logout, session check
│   ├── mahasiswa.py         # Profil & riwayat simulasi mahasiswa
│   ├── admin.py             # Dashboard statistik & CRUD beasiswa
│   └── simulasi.py          # Kalkulasi rekomendasi hybrid & logging
│
├── models/                  # SQLAlchemy ORM Data Models
│   ├── user.py              # Model akun pengguna & role
│   ├── beasiswa.py          # Model master beasiswa riil
│   └── riwayat.py           # Model riwayat simulasi mahasiswa
│
├── services/                # Business logic layer
│   ├── auth_service.py      # Hashing PBKDF2 & verifikasi session token
│   └── recommendation_service.py # Algoritma hybrid & penyimpanan riwayat
│
├── templates/               # Modular Jinja2 / HTML templates
│   ├── auth/
│   ├── mahasiswa/
│   └── admin/
│
├── static/                  # File statis (CSS, JS, gambar)
├── uploads/beasiswa/        # Direktori berkas/logo beasiswa
├── docs/                    # Dokumentasi audit, spesifikasi & pengujian
├── .env                     # Variabel lingkungan kredensial (terlindungi)
├── .env.example             # Template konfigurasi environment
├── requirements.txt         # Daftar dependensi Python
└── README.md                # Panduan teknis sistem
```

---

## 🛠️ Panduan Instalasi & Menjalankan

### 1. Prasyarat Sistem
* Python 3.10+
* MySQL Server (XAMPP / MySQL Community)
* Basis Data: `db_simulasi_beasiswa`

### 2. Instalasi Dependensi
```bash
pip install -r requirements.txt
```

### 3. Konfigurasi Lingkungan
Pastikan file `.env` telah dikonfigurasi:
```env
DATABASE_URL=mysql+pymysql://root:@localhost/db_simulasi_beasiswa
SECRET_KEY=GANTI_DENGAN_SECRET_RANDOM_MILIK_SENDIRI
```

### 4. Menjalankan Server
```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
Akses sistem melalui browser pada: **`http://127.0.0.1:8000`**

---

## 🔑 Kredensial Akun Bawaan (Uji Coba)

| Role | Username / NIM | Password | Keterangan |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | Akses penuh dashboard admin & CRUD beasiswa |
| **Mahasiswa** | `3.34.24.0.12` | `mhs123` | Akun mahasiswa default (Madania Aldanita) |

---

## 🛡️ Keamanan Sistem
* Password akun mahasiswa dan admin disimpan menggunakan algoritma hashing **PBKDF2-HMAC-SHA256** dengan *salt* acak unik per akun.
* Otorisasi role diperiksa langsung pada tingkat *dependency injection* FastAPI di backend.
* Proteksi Cross-Site Scripting (XSS) diimplementasikan pada rendering frontend menggunakan fungsi sanitasi `escapeHtml()`.

