# Spesifikasi Proyek SCHOLARAI (Final)

## 1. Ringkasan Sistem
SCHOLARAI adalah sistem simulasi rekomendasi beasiswa berbasis web untuk mahasiswa perguruan tinggi (jenjang **D3, D4, S1, S2, dan S3**) menggunakan pendekatan **Adaptive Hybrid Recommendation**:
- **Content-Based / Rule-Based Filtering**: Evaluasi dinamis terhadap seluruh syarat resmi yang berlaku pada masing-masing beasiswa (bobot 60% jika bersyarat esai, atau 100% jika tanpa syarat esai).
- **Text Similarity**: Berdasarkan kemiripan teks esai motivasi terhadap kata kunci beasiswa menggunakan TF-IDF dan Cosine Similarity (bobot 40% untuk beasiswa bersyarat esai).

Sistem dilengkapi dengan sistem manajemen peran terpadu (Role-Based Access Control) untuk **Mahasiswa** dan **Administrator**.

## 2. Arsitektur & Teknologi
- **Backend Framework**: Python 3.10+, FastAPI, Uvicorn
- **Basis Data**: MySQL (`db_simulasi_beasiswa`), diakses via SQLAlchemy ORM & PyMySQL
- **Pemrosesan Teks**: Sastrawi (Stopword Removal Bahasa Indonesia), Scikit-Learn (`TfidfVectorizer`, `cosine_similarity`)
- **Reviewer AI (Opsional)**: Groq Cloud API (`LLM_PROVIDER=groq`) atau Ollama lokal (`qwen2.5`) dengan penanganan fallback offline
- **Frontend**: HTML5, Tailwind CSS, Vanilla JavaScript SPA
- **Keamanan**: PBKDF2-HMAC-SHA256 Password Hashing, Session Token HMAC, Backend RBAC, dan DOM sanitasi XSS

## 3. Spesifikasi Kriteria & Algoritma

### 3.1 Kriteria Terstruktur (Adaptif sesuai Syarat Resmi)
Dievaluasi secara dinamis berdasarkan kriteria yang berlaku pada tiap beasiswa (IPK minimum termasuk perbedaan PTN/PTS, rentang semester aktif, jenjang pendidikan `D3/D4/S1/S2/S3`, jenis PT `PTN/PTS`, batas usia maksimum, bebas beasiswa lain, SKTM/prasejahtera, keaktifan organisasi, sertifikat prestasi, kesediaan ikatan dinas, dan kepemilikan proposal penelitian).

$$\text{Match Rate Terstruktur} = \left(\frac{\text{Jumlah Syarat Terpenuhi}}{\text{Total Syarat Berlaku}}\right) \times 100\%$$

### 3.2 Text Similarity (Bobot 40%)
1. Pembersihan teks (lowercasing, pembuangan karakter non a-z, penghapusan stopword Bahasa Indonesia via Sastrawi).
2. Vektorisasi TF-IDF antara draf esai mahasiswa dengan gabungan kata kunci beasiswa.
3. Perhitungan Cosine Similarity menghasilkan skor persentase (0–100%).

### 3.3 Skor Akhir, Pengurutan & Penentuan Kelayakan
- Untuk beasiswa dengan `wajib_esai = true`:
  $$\text{Score Hybrid} = (0.6 \times \text{Match Rate Terstruktur}) + (0.4 \times \text{Score Text Similarity})$$
- Untuk beasiswa dengan `wajib_esai = false`:
  $$\text{Score Hybrid} = \text{Match Rate Terstruktur}$$

Peringkat hasil simulasi diurutkan berdasarkan terpenuhinya seluruh syarat (`100%`), jumlah syarat terbanyak yang terpenuhi, persentase kecocokan terstruktur, dan skor akhir.

Label status kelayakan:
- **Sangat Direkomendasikan**: $\text{Score Hybrid} \ge 75\%$ dan seluruh syarat terstruktur terpenuhi (`100%`).
- **Direkomendasikan / Lolos Syarat Minimum**: Seluruh syarat terstruktur terpenuhi (`100%`) dan $\text{Score Hybrid} < 75\%$.
- **Belum Memenuhi Semua Syarat**: Terdapat syarat terstruktur yang belum terpenuhi (`< 100%`).

## 4. Peran dan Hak Akses (RBAC)

### 4.1 Mahasiswa
- Registrasi mandiri dan login menggunakan NIM/username.
- Mengelola data profil akademik pribadi.
- Menjalankan simulasi rekomendasi beasiswa.
- Melihat dan membuka kembali riwayat simulasi miliknya (*data isolation*).
- Logout.

### 4.2 Administrator
- Login akun khusus administrator.
- Dashboard statistik (total beasiswa, mahasiswa, simulasi).
- Master data CRUD beasiswa (Tambah, Edit, Hapus dengan konfirmasi, Detail, Pencarian).
- Pengelolaan kriteria persyaratan, kuota semester, nominal bantuan, dan periode.
- Logout.

## 5. Spesifikasi Endpoint API Modular
- `GET /`: Menyajikan halaman antarmuka SPA [index.html](file:///d:/TA/index.html).
- `GET /api/beasiswa`: Endpoint publik daftar beasiswa aktif.
- **Autentikasi (`/api/auth`)**:
  - `POST /login`: Autentikasi user & pengembalian session token.
  - `POST /register`: Pendaftaran akun mahasiswa baru.
  - `GET /me`: Data profil akun yang sedang login.
  - `POST /logout`: Penghapusan session cookie.
- **Simulasi (`/api/simulasi-rekomendasi`)**:
  - `POST /`: Kalkulasi hybrid dan logging riwayat ber-`user_id`.
- **Mahasiswa (`/api/mahasiswa`)**:
  - `GET /profil`: Pengambilan profil mahasiswa.
  - `PUT /profil`: Pembaruan profil mahasiswa.
  - `GET /riwayat`: Daftar riwayat simulasi akun sendiri.
  - `GET /riwayat/{id}`: Detail hasil lengkap riwayat simulasi.
- **Admin (`/api/admin`)**:
  - `GET /stats`: Metrik data statistik sistem.
  - `GET /beasiswa`: Daftar beasiswa dengan query pencarian `?q=`.
  - `POST /beasiswa`: Pembuatan master beasiswa baru.
  - `GET /beasiswa/{id}`: Detail satu beasiswa.
  - `PUT /beasiswa/{id}`: Pembaruan master beasiswa.
  - `DELETE /beasiswa/{id}`: Penghapusan beasiswa.
  - `GET /riwayat`: Log pemantauan seluruh simulasi mahasiswa.
