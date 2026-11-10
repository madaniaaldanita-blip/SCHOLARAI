# Spesifikasi Proyek SCHOLARAI (Final)

## 1. Ringkasan Sistem
SCHOLARAI adalah sistem simulasi rekomendasi beasiswa berbasis web untuk mahasiswa Politeknik Negeri Semarang menggunakan pendekatan **Hybrid Recommendation**:
- **Content-Based Filtering**: Berdasarkan aturan kriteria terstruktur (bobot 60%).
- **Text Similarity**: Berdasarkan kemiripan teks esai motivasi terhadap kata kunci beasiswa menggunakan TF-IDF dan Cosine Similarity (bobot 40%).

Sistem dilengkapi dengan sistem manajemen peran terpadu (Role-Based Access Control) untuk **Mahasiswa** dan **Administrator**.

## 2. Arsitektur & Teknologi
- **Backend Framework**: Python 3.10+, FastAPI, Uvicorn
- **Basis Data**: MySQL (`db_simulasi_beasiswa`), diakses via SQLAlchemy ORM & PyMySQL
- **Pemrosesan Teks**: Sastrawi (Stopword Removal Bahasa Indonesia), Scikit-Learn (`TfidfVectorizer`, `cosine_similarity`)
- **Reviewer AI (Opsional)**: Ollama (`qwen2.5`) dengan penanganan fallback offline
- **Frontend**: HTML5, Tailwind CSS, Vanilla JavaScript SPA
- **Keamanan**: PBKDF2-HMAC-SHA256 Password Hashing, Session Token HMAC, Backend RBAC, dan DOM sanitasi XSS

## 3. Spesifikasi Kriteria & Algoritma

### 3.1 Kriteria Terstruktur (Bobot 60%)
Dievaluasi terhadap 4 kondisi:
1. `layak_ipk`: $IPK_{\text{mhs}} \ge \text{min\_ipk}$
2. `layak_smt`: $\text{min\_semester} \le \text{semester}_{\text{mhs}} \le \text{max\_semester}$
3. `layak_prodi`: $\text{prodi}_{\text{mhs}} \in \text{prodi\_diizinkan}$
4. `layak_ortu`: Jika $\text{max\_penghasilan\_ortu} \ne \text{null}$, maka $\text{penghasilan}_{\text{mhs}} \le \text{max\_penghasilan\_ortu}$. Jika $\text{null}$, kondisi selalu lolos.

$$\text{Match Rate Terstruktur} = \left(\frac{\sum \text{Kriteria Lolos}}{4}\right) \times 100\%$$

### 3.2 Text Similarity (Bobot 40%)
1. Pembersihan teks (lowercasing, pembuangan karakter non a-z, penghapusan stopword Bahasa Indonesia via Sastrawi).
2. Vektorisasi TF-IDF antara draf esai mahasiswa dengan gabungan kata kunci beasiswa.
3. Perhitungan Cosine Similarity menghasilkan skor persentase (0–100%).

### 3.3 Skor Akhir & Penentuan Kelayakan
$$\text{Score Hybrid} = (0.6 \times \text{Match Rate Terstruktur}) + (0.4 \times \text{Score Text Similarity})$$

Label status kelayakan:
- **Sangat Direkomendasikan**: $\text{Score Hybrid} \ge 75\%$ dan $\text{Kriteria Lolos} = 4$.
- **Lolos Syarat Minimum**: $\text{Kriteria Lolos} = 4$ dan $\text{Score Hybrid} < 75\%$.
- **Tidak Lolos Kriteria Minimum**: $\text{Kriteria Lolos} < 4$.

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
