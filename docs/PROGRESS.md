# Catatan Progres Proyek SCHOLARAI

Dokumen ini mencatat setiap tahapan pekerjaan, status implementasi, dan pengujian.

---

## [2026-11-09] Audit Awal Proyek
- Dilakukan audit menyeluruh terhadap arsitektur, basis data, modul TF-IDF, dan frontend.
- Dikonfirmasi 7 data beasiswa aktif di MySQL (`db_simulasi_beasiswa`).
- Ditemukan ketidaksesuaian: respons simulasi belum mengirim `nominal_bantuan` dan `periode` ke frontend.
- Layanan Ollama lokal terdeteksi belum aktif / timeout.
- Hasil audit didokumentasikan di `docs/PROJECT_AUDIT.md`.

---

## [2026-11-10] Pengujian Baseline POST Rekomendasi
- Dijalankan pengujian langsung ke endpoint `POST /api/simulasi-rekomendasi`.
- Terverifikasi HTTP 200 OK dengan pemrosesan hybrid (60% kriteria terstruktur + 40% TF-IDF similarity).
- Terverifikasi fallback aman evaluator AI ketika Ollama offline (tidak menyebabkan API crash).
- Terkonfirmasi bahwa field `nominal_bantuan` dan `periode` bernilai `None/Missing` pada respons JSON.

---

## [2026-11-10] Sinkronisasi Field Riil ke Output Rekomendasi
- **File diubah**: `main.py` (baris 70–71).
- **Perubahan**: Menambahkan `nominal_bantuan` dan `periode` dari row database `bsw` ke dictionary `hasil_rekomendasi`.
- **Pengujian ulang**: Endpoint `POST /api/simulasi-rekomendasi` dieksekusi ulang.
- **Hasil**: Ketujuh beasiswa kini sukses memuat nominal bantuan dan periode yang benar, badge di frontend terisi lengkap (tidak ada lagi tanda `-`).
- Laporan pengujian lengkap dicatat pada `docs/TESTING_REPORT.md`.

---

## [2026-11-10] Standarisasi Panduan Proyek (GEMINI.md)
- Ditambahkan file acuan `GEMINI.md` dan `docs/PROJECT_SPEC.md` sesuai instruksi pengembangan proyek SCHOLARAI.

---

## [2026-11-10] Sanitasi DOM Frontend & Pembuatan requirements.txt
- **File diubah**: `index.html` dan `requirements.txt`.
- **Perubahan Frontend**:
  - Menambahkan fungsi proteksi XSS `escapeHtml()` untuk menyaring output teks esai, nama beasiswa, dan umpan balik AI sebelum dimasukkan ke DOM.
  - Menambahkan validasi `res.ok` pada fetch API dengan pesan error informatif jika terjadi kegagalan server.
  - Menambahkan fallback tampilan jika daftar rekomendasi kosong.
- **Standarisasi Dependensi**: Membuat `requirements.txt` yang memuat pustaka utama (FastAPI, Uvicorn, SQLAlchemy, PyMySQL, scikit-learn, Sastrawi, requests, pydantic).
- **Pengujian**: Verifikasi route `GET /` berhasil menghasilkan status 200 OK dan elemen proteksi `escapeHtml` terverifikasi aktif.

---

## [2026-11-10] Pemisahan Konfigurasi Lingkungan (.env)
- **File diubah**: `database.py`, `requirements.txt`.
- **File baru**: `.gitignore`, `.env.example`, `.env`.
- **Perubahan**:
  - Konfigurasi URL koneksi database pada `database.py` dialihkan membaca dari variabel lingkungan `DATABASE_URL` dengan fallback default lokal yang aman.
  - Menambahkan template konfigurasi `.env.example` dan mengabaikan file `.env` di `.gitignore`.
  - Menambahkan dependensi `python-dotenv` ke `requirements.txt`.
- **Pengujian**: Verifikasi koneksi SQLAlchemy membaca 7 data beasiswa dari `.env` dan pengujian penuh endpoint POST rekomendasi berjalan sukses 100%.

---

## [2026-11-10] Implementasi Arsitektur Modular Multi-Role (Mahasiswa & Admin) Sesuai Spesifikasi Final
- **Struktur Baru**: `routers/`, `models/`, `services/`, `templates/`, `static/`, `uploads/`.
- **Model ORM (`models/`)**:
  - `models/user.py`: Akun pengguna (`id`, `username`, `email`, `password_hash`, `role`, `nama_lengkap`, profil akademik).
  - `models/beasiswa.py`: Pemetaan ORM master beasiswa riil.
  - `models/riwayat.py`: Pemetaan ORM riwayat simulasi dengan relasi `user_id`.
- **Layanan Bisnis (`services/`)**:
  - `services/auth_service.py`: Hashing PBKDF2-HMAC-SHA256, verifikasi password, session token, dan dependency injection RBAC (`require_role`).
  - `services/recommendation_service.py`: Enkapsulasi algoritma hybrid (60:40) dan fungsi penyimpanan riwayat.
- **Router Modular (`routers/`)**:
  - `routers/auth.py`: Login, register, me, logout.
  - `routers/simulasi.py`: Endpoint simulasi hybrid dengan pencatatan otomatis ke akun mahasiswa.
  - `routers/mahasiswa.py`: Profil, riwayat simulasi pribadi (*data isolation*), dan detail riwayat.
  - `routers/admin.py`: Dashboard statistik, master beasiswa CRUD (tambah, edit, hapus, detail).
- **Frontend Terpadu (`index.html`)**:
  - Navigasi peran dinamis (Tab Simulasi, Tab Riwayat Saya, Tab Admin Panel).
  - Modal login & registrasi dengan tombol demo cepat.
  - Modal manajemen CRUD beasiswa untuk admin dengan update seketika ke MySQL.
- **Dokumentasi**: Membuat berkas teknis `README.md`.
- **Pengujian**: 9 skenario uji otomatis lulus 100% (Auth, RBAC, Hybrid Simulasi, Data Isolation, dan Admin CRUD).

---

## [2026-11-10] Perbaikan Frontend Auth & Session Management (Dashboard Admin & Riwayat)
- **Masalah Teridentifikasi**:
  1. Frontend fetch ke `/api/admin/stats` dan `/api/admin/beasiswa` tidak menyertakan cookie kredensial sehingga menghasilkan respons `401 Unauthorized`.
  2. Tab admin dan riwayat tidak memiliki auth guard di client-side saat berpindah tab.
  3. Indikator error belum memberikan feedback spesifik saat sesi berakhir (401) atau akses ditolak (403).
- **Perubahan yang Dilakukan**:
  - `routers/auth.py`: Memastikan cookie session `scholarai_token` diatur dengan `path="/"` secara konsisten saat login, register, dan logout.
  - `index.html`:
    - Menambahkan `credentials: 'same-origin'` pada semua panggilan `fetch` terproteksi (`/api/admin/stats`, `/api/admin/beasiswa`, `/api/mahasiswa/riwayat`, `/api/simulasi-rekomendasi`, dan logout).
    - Memperbaiki `switchTab()` dengan guard auth: pengguna tanpa role admin/mahasiswa dicegah membuka tab terproteksi.
    - Menambahkan penanganan status 401 dan 403 yang ramah pengguna pada tabel beasiswa dan statistik admin.
- **Hasil Pengujian**:
  - Login Admin terverifikasi sukses (HTTP 200), statistik memuat `total_beasiswa: 7`, `total_mahasiswa: 1`, `total_simulasi: 2`.
  - Akses role Mahasiswa terisolasi: akses riwayat sukses (HTTP 200), akses endpoint admin terblokir aman dengan HTTP 403 Forbidden.
  - Server FastAPI Uvicorn berjalan aktif dengan fitur hot-reload.


## [2026-11-24] Perbaikan integrasi Ollama
- Timeout pada `llm_evaluator.py` dinaikkan dari **15 detik** ke **30 detik** untuk mengakomodasi cold‑start model Qwen 2.5.
- File kosong `D:\TA\ollama` (0 byte) dihapus, sehingga tidak mengganggu pencarian `where ollama`.
- Catatan ini ditambahkan ke `PROGRESS.md` untuk melengkapi riwayat perubahan terbaru.

---

## [2026-11-26] Implementasi Menu "Akun Saya", Dropdown Sesi Beranda & Aplikasi, dan Ubah Password
- **File diubah**: `routers/auth.py`, `routers/mahasiswa.py`, `landing.html`, `index.html`.
- **File baru**: `tests/test_akun_saya.py`.
- **Perubahan Backend**:
  - `routers/auth.py`: Menambahkan endpoint `POST /api/auth/change-password` untuk akun terautentikasi (verifikasi password lama, validasi kekuatan kombinasi 2 jenis karakter, dan pencegahan pemakaian ulang password yang sama).
  - `routers/mahasiswa.py`: Memperbarui `GET/PUT /api/mahasiswa/profil` agar mendukung kolom `nim` (opsional), mengembalikan nilai kosong bawaan (`prodi: ""`, `semester: 0`) tanpa memaksa nilai default lama, serta validasi rentang IPK, semester, nama, prodi, dan penghasilan.
- **Perubahan Frontend**:
  - `landing.html`: Menambahkan dropdown status akun (`#landingAccountWrap`) pada navbar Beranda ketika sesi `scholarai_token` aktif, dengan tautan ke `Akun Saya & Profil`, `Riwayat Simulasi Saya` / `Panel Admin`, dan tombol `Keluar (Logout)` agar sesi terlihat jelas saat kembali ke Beranda.
  - `index.html`:
    - Mengubah badge profil navbar menjadi dropdown menu **Akun Saya** lengkap dengan tombol `Keluar (Logout)` (`handleLogout()`).
    - Menambahkan tab dan panel **Akun Saya** (`#tab-content-akun`) yang mencakup **Profil Akademik Tersimpan** (termasuk dukungan prodi umum `__custom__` & sinkronisasi otomatis ke form simulasi), form **Ubah Password**, serta tabel **Riwayat Simulasi Saya** (*data isolation*) dan modal detail riwayat (`#riwayatDetailModal`) dengan tombol muat ulang profil & esai ke simulasi.
    - Menambahkan dukungan URL hash (`/app#akun`, `/app#riwayat`, `/app#admin`) untuk navigasi langsung dari Beranda.
- **Pengujian**: 8/8 unit test (`tests/test_akun_saya.py` + `tests/test_security_sqli.py`), validasi sintaks JS (`node --check`), `py_compile`, dan uji cookie live ke Uvicorn + MySQL lulus 100%.
