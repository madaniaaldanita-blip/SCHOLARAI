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

---

## [2026-11-26] Audit Menyeluruh Kesesuaian Aturan Web Resmi (Anti-Data Fiktif)
- **File diubah**: `main.py`, `services/recommendation_service.py`, `index.html`, `landing.html`, `tests/test_akun_saya.py`, `docs/CRITERIA_SOURCE.md`, `docs/KEYWORDS_SOURCE.md`.
- **Database disinkronkan (tanpa DROP TABLE / tanpa hapus riwayat)**: MySQL `db_simulasi_beasiswa` dan SQLite fallback `scholarai.db` (termasuk penghapusan 1 baris usang Tanoto ID 5 di `scholarai.db` agar sama dengan 6 baris MySQL).
- **Perbaikan Utama**:
  1. **Beasiswa Djarum Plus (`wajib_esai = False`, `keywords_esai = ""`)**: Halaman regulasi resmi `djarumbeasiswaplus.org` tidak mencantumkan syarat dokumen esai di berkas administrasi, sehingga dievaluasi 100% Rule-Based agar tidak memakai asumsi blog pihak ketiga.
  2. **Beasiswa BCA Finance (`min_ipk = 3.30`)**: Disesuaikan dengan aturan resmi `bcafinance.co.id` untuk PTN (Polines adalah PTN, bukan PTS `3.50`); keterangan di `index.html` diperbaiki menjadi `PTN ≥ 3,30 (Polines); PTS ≥ 3,50`.
  3. **Cakupan Prodi Resmi (`_check_layak_prodi`)**: Master data diperluas dari khusus Teknik Informatika menjadi `Semua Program Studi (D4/S1)` (Djarum, BCA, KSE, Unggulan) dan `Semua Program Studi (D3/D4/S1)` (GenBI, KIPK) dengan validasi jenjang di `services/recommendation_service.py` sehingga mahasiswa D3 tetap tertolak pada beasiswa khusus D4/S1, sementara mahasiswa D4/S1 lintas jurusan tetap lolos sesuai aturan resmi.
  4. **Filter Katalog**: Menambahkan opsi `S1` pada `#filterJenjang` di `index.html`.
- **Pengujian**: 9/9 unit test (`tests/test_akun_saya.py` + `tests/test_security_sqli.py`), `py_compile`, `node --check`, dan sinkronisasi MySQL/SQLite lulus 100%.

---

## [2026-11-26] Penambahan Kriteria Resmi Tambahan (Bebas Beasiswa Lain, SKTM, Organisasi) & Penghasilan Opsional
- **File diubah**: `models/beasiswa.py`, `main.py`, `routers/admin.py`, `routers/simulasi.py`, `services/recommendation_service.py`, `index.html`, `seed_real_data.py`, `tests/test_akun_saya.py`, `docs/CRITERIA_SOURCE.md`.
- **Perubahan Model & Skema**:
  - Menambahkan `wajib_bebas_beasiswa`, `wajib_sktm`, dan `wajib_organisasi` pada model `Beasiswa` beserta migrasi otomatis aman (`ALTER TABLE`) di `main.py` dan sinkronisasi MySQL + SQLite.
- **Perubahan Algoritma & API**:
  - `routers/simulasi.py`: `penghasilan_ortu` dibuat opsional (default `0`), ditambah `sedang_terima_beasiswa_lain`, `punya_sktm`, dan `aktif_organisasi`.
  - `services/recommendation_service.py`: Evaluasi terstruktur kini hanya menghitung syarat yang benar-benar berlaku pada masing-masing beasiswa (IPK, semester, prodi/jenjang, bebas beasiswa lain, batas gaji atau SKTM, dan keaktifan organisasi — tanpa memberi poin gratis dari syarat gaji yang tidak dibatasi).
- **Perubahan UI (`index.html`)**:
  - Form Simulasi memperbarui kolom penghasilan menjadi opsional dan menambahkan 3 pilihan status administratif resmi; checklist hasil menampilkan rincian syarat secara jujur (termasuk *"Ekonomi: Tidak Dibatasi"*, *"SKTM Terpenuhi/Belum Ada SKTM"*, *"Bebas Beasiswa Lain"*, *"Aktif Organisasi"*).
  - Modal CRUD Panel Admin menambahkan 3 checkbox pengelolaan syarat resmi tersebut.

---

## [2026-11-26] Penghapusan Input Penghasilan Orang Tua dari Form UI & Sinkronisasi Landing Page/PRD
- **File diubah**: `index.html`, `landing.html`, `docs/PRD.md`.
- **Perubahan**:
  - Menghapus input `mhs_gaji` dan `profilGaji` dari Form Simulasi, Form Profil Akademik, `prefillMahasiswaForm`, `loadAkunData`, `handleProfilSubmit`, serta tampilan detail riwayat di `index.html` (kolom database tetap dipertahankan demi kompatibilitas data riwayat historis).
  - Menyelaraskan deskripsi Cara Kerja dan FAQ di `landing.html` (menyebutkan Djarum & BCA Finance non-esai, syarat resmi baru termasuk bebas beasiswa lain/SKTM/organisasi, serta keharusan login untuk simulasi).
  - Memperbarui `docs/PRD.md` (`FR-02` & `FR-03`) agar konsisten 100% dengan implementasi aktual.

---

## [2026-11-26] Penambahan Kualifikasi Resmi Lanjutan (Jenis PT, IPK PTN vs PTS, Batas Usia, Sertifikat Prestasi) & Sinkronisasi Dokumen
- **File diubah**: `models/beasiswa.py`, `main.py`, `routers/admin.py`, `routers/simulasi.py`, `services/recommendation_service.py`, `index.html`, `seed_real_data.py`, `tests/test_akun_saya.py`, `docs/CRITERIA_SOURCE.md`, `docs/PRD.md`, `docs/PRESENTASI_BIMBINGAN.md`.
- **Perubahan Model & Database**:
  - Menambahkan `min_ipk_pts`, `max_usia`, `jenis_pt_diizinkan`, dan `wajib_sertifikat_prestasi` pada tabel `beasiswa` beserta migrasi non-destruktif (`ensure_schema_migrations`) dan sinkronisasi penuh ke MySQL `db_simulasi_beasiswa` & SQLite fallback `scholarai.db` (6 program master tetap utuh).
  - Rincian resmi yang diterapkan:
    - **Beasiswa BCA Finance**: IPK minimum `3.30` (PTN) dan `3.50` (PTS).
    - **Beasiswa KSE**: cakupan khusus `PTN` mitra (PTS ditolak otomatis di gate PT).
    - **GenBI**: batas usia maksimal `23` tahun (`22` tahun otomatis bila jenjang prodi `D3`).
    - **Beasiswa Unggulan**: batas usia maksimal `22` tahun & wajib sertifikat prestasi tingkat nasional/internasional.
- **Perubahan UI & Dokumen**:
  - `index.html`: Menambahkan input `#mhs_jenis_pt`, `#mhs_usia`, `#mhs_punya_sertifikat_prestasi` pada Form Simulasi; indikator `#chkPt`, `#chkUsia`, `#chkPrestasi` pada checklist hasil; pemformatan tampilan IPK PTN/PTS & syarat SKTM pada Katalog/Komparasi; serta kontrol input baru di Modal CRUD Panel Admin.
  - `docs/PRD.md`, `docs/CRITERIA_SOURCE.md`, `docs/PRESENTASI_BIMBINGAN.md`: Diselaraskan penuh dengan kualifikasi, skema database, dan aturan autentikasi/RBAC terkini.
- **Pengujian**: 9/9 unit test (`unittest`), `py_compile`, `node --check`, dan probe HTTP server live (`GET /app` & `GET /api/beasiswa`) lulus 100%.

---

## [2026-11-28] Ekspansi 12 Beasiswa BUMN & Swasta Resmi, Syarat Ikatan Dinas, & Transparansi Alasan + Perhitungan
- **File diubah**: `models/beasiswa.py`, `main.py`, `routers/admin.py`, `routers/simulasi.py`, `services/recommendation_service.py`, `index.html`, `landing.html`, `seed_real_data.py`, `tests/test_akun_saya.py`, `docs/CRITERIA_SOURCE.md`, `docs/PRD.md`, `docs/PRESENTASI_BIMBINGAN.md`.
- **Ekspansi Master Data (6 -> 12 Program Resmi)**:
  - Menambahkan 3 program **BUMN** (**BRILiaN Scholarship Program Bank BRI**, **Beasiswa Pertamina Sobat Bumi**, **Beasiswa BSI Scholarship Inspirasi**) dan 3 program **Swasta** (**Beasiswa Bakti BCA**, **Beasiswa CIMB Niaga #KejarMimpi**, **Beasiswa DataPrint**).
  - Menambahkan kolom `wajib_ikatan_dinas` beserta input `#mhs_ikatan_dinas` di Form Simulasi dan `#modalWajibIkatanDinas` di Panel Admin (resmi disyaratkan oleh BRILiaN Bank BRI), dukungan prodi `S1 Non-Vokasi` (Bakti BCA), serta batas semester `2–4` khusus D3 pada Pertamina Sobat Bumi.
- **Pembaruan Status & Transparansi Hasil Simulasi**:
  - Mengubah label status agar tidak memakai kata *"Lolos"*: menjadi **`Sangat Direkomendasikan`**, **`Beasiswa Direkomendasikan`**, dan **`Tidak Direkomendasikan`**.
  - Menambahkan `alasan_ringkas`, `syarat_cocok`, `syarat_tidak_cocok`, `rincian_kriteria` (`Profil Anda` vs `Syarat Beasiswa`), dan `rumus_perhitungan` pada respons API dan UI baik untuk **Peringkat #1** maupun setiap kartu **Peringkat Beasiswa Lainnya**.
- **Sinkronisasi & Pengujian**: MySQL `db_simulasi_beasiswa` & SQLite `scholarai.db` disinkronkan non-destruktif ke `12` baris; `unittest` (`9/9 PASS`), `py_compile`, `node --check`, dan probe HTTP live (`/app` & `/api/beasiswa`) lulus 100%.

---

## [2026-12-02] Sinkronisasi Otomatis Non-Destruktif untuk DB Lama Saat Startup (`git pull`)
- **File diubah**: `main.py`, `tests/test_akun_saya.py`.
- **Masalah**: Pada perangkat lain yang sebelumnya sudah memiliki 6 atau 7 data beasiswa lama, `seed_database()` berhenti di pemeriksaan `count() == 0` sehingga batch 6 beasiswa BUMN & Swasta baru serta kriteria terbarunya tidak otomatis masuk setelah `git pull`.
- **Perbaikan**: Menambahkan `sync_default_beasiswa_non_destructive(db)` di `main.py` untuk otomatis menyisipkan batch 6 beasiswa baru jika belum ada dan menyelaraskan kriteria resmi bawaan (serta menonaktifkan `untuk_mahasiswa_aktif` pada Tanoto Foundation bila masih tersisa dari versi lama) tanpa `DROP TABLE` maupun menghapus data lain.
- **Pengujian**: `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` -> **10/10 PASS** (`OK`), `py_compile` exit code `0`.

---

## [2026-12-04] Dukungan Dual-Mode API LLM Cloud (Groq & Gemini) + Fallback Ollama Lokal
- **File diubah**: `llm_evaluator.py`, `.env.example`, `tests/test_akun_saya.py`.
- **Perubahan**:
  - Menambahkan pembacaan konfigurasi `.env` (`LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, `LLM_API_URL`) di `llm_evaluator.py` agar aplikasi siap dipakai saat *hosting* dengan **Groq** (`openai/gpt-oss-20b`) atau **Google Gemini** (`gemini-2.5-flash` via header `x-goog-api-key`), serta otomatis kembali menggunakan **Ollama lokal (`qwen2.5`)** bila `LLM_API_KEY` dikosongkan.
  - Menjaga *graceful fallback* sehingga perhitungan skor rekomendasi tidak pernah terganggu apabila API/Ollama sedang offline atau melebihi batas kuota.
  - Menambahkan unit test `test_llm_evaluator_supports_groq_gemini_and_ollama_fallback` dengan *mock* HTTP terisolasi.
- **Pengujian**: `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` -> **11/11 PASS** (`Ran 11 tests in 3.333s — OK`), uji panggilan langsung ke Groq API (`openai/gpt-oss-20b`) berhasil menghasilkan ulasan esai Bahasa Indonesia, dan `py_compile` exit code `0`.

---

## [2026-12-07] Pembaruan Paket Lengkap 13 Diagram Sistem Sesuai Kondisi Terkini
- **File diubah**: `docs/diagrams/build_diagrams.js`, `docs/diagrams/SCHOLARAI_Diagrams.drawio`.
- **Perubahan**:
  - Menyusun ulang `SCHOLARAI_Diagrams.drawio` menjadi **13 halaman diagram** sesuai konvensi dokumentasi sistem profesional: `ERD bulat`, `DFD level 0`, `DFD LEVEL 1`, `ERD fiks`, `Use Case Diagram`, `Class Diagram`, `Super Activity`, `Admin Activity`, `User Activity`, `Statechart`, `sequence`, `component`, dan `deployment`.
  - Seluruh diagram diselaraskan 100% dengan implementasi SCHOLARAI terbaru (`landing.html`, OTP email + `email_service.py`, `require_auth` pada `/api/simulasi-rekomendasi`, 15 master beasiswa, evaluasi syarat adaptif s.d. 9 kriteria termasuk `min_ipk_pts`, `max_usia`, `jenis_pt_diizinkan`, `wajib_ikatan_dinas`, Hybrid 60/40 vs 100% Rule-Based, serta dual-mode `llm_evaluator` Groq/Gemini + fallback Ollama `qwen2.5`).
- **Verifikasi**: `node d:\TA\docs\diagrams\build_diagrams.js` menghasilkan `13` halaman (`618` sel, `273.230` byte); `verify_drawio.py` dan `check_waypoints.py` mengonfirmasi `bad_edges=0`, `overlaps=0`, dan `waypoint_hits=0` di seluruh 13 halaman.

---

## [2026-12-07] Sinkronisasi `git pull` (`d0a694a`): 12 Beasiswa BUMN/Swasta (D3–S3), Proposal Penelitian, & Penyelarasan Test + Diagram
- **File ditarik (`origin/main` `ee3a8c2..d0a694a`)**: `models/beasiswa.py`, `routers/admin.py`, `routers/simulasi.py`, `services/recommendation_service.py`, `main.py`, `index.html`, `landing.html`, `docs/PROJECT_SPEC.md`, `docs/CRITERIA_SOURCE.md`.
- **File diselaraskan lokal**: `tests/test_akun_saya.py`, `docs/diagrams/build_diagrams.js`, `docs/diagrams/SCHOLARAI_Diagrams.drawio`.
- **Perubahan**:
  - Menarik commit `8b08845..d0a694a` secara *fast-forward*: fokus ke **12 beasiswa BUMN/Swasta (jenjang D3–S3)** termasuk **Yayasan Dana Darma Pancasila (DDP)**, **Dexa Award Science Scholarship (DASS)**, dan **CIMB ASEAN Scholarship**, penambahan kolom `wajib_proposal_penelitian` + evaluasi TF-IDF tema proposal (`punya_proposal_penelitian`, `ringkasan_proposal`), serta pembersihan label bobot persenan di UI.
  - Memperbarui `tests/test_akun_saya.py` agar selaras dengan 12 beasiswa aktif terkini dan menambahkan verifikasi untuk fitur baru `wajib_proposal_penelitian` & tema proposal.
  - Memperbarui `docs/diagrams/build_diagrams.js` & `SCHOLARAI_Diagrams.drawio` (`274.334` byte, `13` halaman, `622` sel, ID unik `page-1..page-13`) agar selaras 100% dengan kode aktual: menambahkan `wajib_proposal_penelitian` dan `Judul Proposal (S2/S3)`, menghapus klaim non-eksisten (`Cetak PDF`, `@mhs.polines.ac.id` khusus saat daftar, dan klaim `Uji TF-IDF` di Admin yang sebenarnya hanya menampilkan pipeline + daftar kata kunci), serta menyesuaikan jumlah `12` beasiswa BUMN/Swasta.
  - Menjalankan `main.seed_database()` untuk menyinkronkan MySQL `db_simulasi_beasiswa` (dan SQLite fallback `scholarai.db`) ke 12 program aktif + kolom `wajib_proposal_penelitian`.
- **Pengujian**: `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` pada MySQL `db_simulasi_beasiswa` -> **11/11 PASS** (`Ran 11 tests in 5.538s — OK`), `py_compile` PASS, `node --check` pada inline JS `index.html` PASS, dan validasi 13 halaman Draw.io `bad_edges=0, overlaps=0, waypoint_hits=0`.

---

## [2026-12-13] Perbaikan Hasil Audit Bagian Madania (`madaniaaldanita-blip`)
- **File diubah**: `index.html`, `landing.html`, `main.py`, `services/recommendation_service.py`, `seed_real_data.py` (lokal/ignored).
- **Perubahan**:
  - Memperbarui `simulasikanBeasiswa(bswId)` di `index.html` agar menerima `bswId`, menggulir ke formulir `#simForm`, dan menampilkan nama beasiswa tujuan pada notifikasi toast.
  - Menaikkan batas `max` input `#modalMinSmt` dan `#modalMaxSmt` di modal Admin `index.html` dari `8` ke `14` agar selaras dengan batas semester profil mahasiswa.
  - Memperbarui teks AI pada bagian Tentang, kartu mahasiswa, dan FAQ `landing.html` agar mencerminkan dukungan **Cloud LLM (Groq/Gemini) dan Ollama lokal**.
  - Menjelaskan pada `alasan_ringkas` di `services/recommendation_service.py` bahwa batas `>= 75%` merujuk ke **skor hybrid**.
  - Menghapus variabel tidak terpakai `batch_bumn_swasta` pada `sync_default_beasiswa_non_destructive()` di `main.py`.
  - Mengganti skrip destruktif lama di `seed_real_data.py` agar memanggil `main.seed_database()` secara non-destruktif tanpa `DROP TABLE` maupun kredensial hardcode.
- **Pengujian**: `python -m py_compile main.py seed_real_data.py services/recommendation_service.py` (`exit code 0`) dan `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` pada MySQL `db_simulasi_beasiswa` -> **11/11 PASS** (`Ran 11 tests in 1.925s — OK`).

---

## [2026-12-13] Pembaruan Dokumentasi & Mockup UI/UX FigCraft Terbagi (Madania & Salma)
- **File dibuat/diperbarui**: `docs/ui-ux/DASHBOARD_DESIGN_ANALYSIS.md`, `docs/ui-ux/figcraft/build_scholarai_mockups.py`, `docs/ui-ux/figcraft/scholarai_full_dashboard.figcraft`, dan 7 file PNG di `docs/ui-ux/figcraft/previews/`.
- **Perubahan**:
  - Menyelaraskan dokumentasi analisis dan mockup FigCraft dari konsep lama (Nov 2026) ke sistem SCHOLARAI terbaru (`12` beasiswa BUMN/Swasta D3–S3, email publik + OTP 6-digit, Akun Saya, Proposal Penelitian S2/S3 & DASS, Hybrid 60/40 vs 100% Rule-Based, Dual-Mode Cloud LLM Groq/Gemini & Ollama).
  - Membagi kanvas FigCraft ke 3 halaman dan 7 frame sesuai kontribusi fitur:
    - **Bersama**: `00_Design_System_SCHOLARAI.png`
    - **Bagian Madania (`madaniaaldanita-blip`)**: `M1_Hasil_Simulasi_Hybrid_Breakdown.png`, `M2_Detail_Katalog_Modal.png`, `M3_Akun_Saya_dan_Panel_Admin.png`
    - **Bagian Salma (`salma12-blip`)**: `S1_Landing_Page_Publik.png`, `S2_Auth_Login_OTP_Reset_Password.png`, `S3_Form_Simulasi_Katalog_Komparasi_TFIDF.png`
- **Verifikasi**: `python d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py` (`1032` perintah FigCraft selaras layout web asli `landing.html` & `index.html`, `7` PNG ter-export) dan `python -m py_compile d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py` (`exit code 0`), serta verifikasi visual langsung pada seluruh `7` PNG hasil render.

---

## [2026-12-13] Pembuatan Desain Langsung di Figma (`SCHOLARAI UI-UX — Bagian Madania`)
- **URL Figma**: `https://www.figma.com/design/0dS1ZiRvdorDswljhhd3Rl` (`fileKey: 0dS1ZiRvdorDswljhhd3Rl`, akun `madania.33424012@mhs.polines.ac.id`)
- **Isi Desain (`3` Halaman Figma Starter)**:
  1. `00 - Design System` (`0:1`): koleksi variable `SCHOLARAI Tokens` (`15` token warna), tipografi `Playfair Display` & `Plus Jakarta Sans`, `4` komponen tombol reusable (`Button/Primary Navy`, `Button/Emerald CTA`, `Button/Secondary Outline`, `Button/Danger Logout`), dan badge status.
  2. `M1 & M2 - Simulasi & Detail Katalog` (`2:4`): frame `M1_Simulasi_dan_Hasil_Hybrid` (`6:4`, lengkap dengan Hero Banner, Form Kiri, Peringkat #1, `11` checklist, Transparansi Alasan & Perhitungan, Ulasan AI Evaluator, Peringkat Lainnya) dan `M2_Modal_Detail_Katalog` (`6:214`, modal Dexa Award DASS).
  3. `M3 - Akun Saya & Panel Admin` (`2:5`): frame `M3A_Akun_Saya` (`6:284`, banner profil, form Profil Akademik Tersimpan, Ubah Password, tabel Riwayat Simulasi Saya) dan `M3B_Panel_Admin_CRUD` (`6:414`, Hero Admin, `4` kartu statistik, tabel CRUD `12` beasiswa, modal Tambah/Edit `Semester 1–14` & `Wajib Proposal Penelitian`).
- **Verifikasi**: Screenshot visual via `get_screenshot` lolos pada `00 - Design System` (`3:18`), `M1` (`6:4`), `M2` pasca-perbaikan (`6:214`), dan `M3A` (`6:284`); perbaikan tinggi kotak syarat pada `M3B` (`7:9`, `height: 109`) berhasil diterapkan via `use_figma`, sementara screenshot ulang `M3B` tertahan batas kuota tool call Figma Starter plan.

---

## [2026-12-13] Pembaruan Paket UI/UX Khusus Bagian Madania (5 Frame Lengkap + Export `.fig` & PDF)
- **File dibuat/diperbarui**: `docs/ui-ux/figcraft/build_scholarai_mockups.py`, `docs/ui-ux/figcraft/scholarai_madania.figcraft`, `docs/ui-ux/DASHBOARD_DESIGN_ANALYSIS.md`, serta output di `docs/ui-ux/figcraft/previews/` (`00_Design_System_SCHOLARAI.png`, `M1_Hasil_Simulasi_Hybrid_Breakdown.png`, `M2A_Cari_Beasiswa_Katalog.png`, `M2B_Detail_Katalog_Modal.png`, `M3A_Akun_Saya_dan_Dropdown.png`, `M3B_Panel_Admin_CRUD_dan_Log.png`, `SCHOLARAI_Madania.fig`, `SCHOLARAI_Madania_All_Pages.pdf`).
- **Perubahan**:
  - Memfokuskan paket UI/UX FigCraft/Figma **khusus bagian Madania (`madaniaaldanita-blip`)** tanpa mencampurkan layar Salma agar dapat langsung diimpor ke Figma maupun dilampirkan terpisah pada laporan.
  - Melengkapi fitur milik Madania dari riwayat Git (`3fef2a9`, `4e1af67`, `ff54468`, `ee3a8c2`, `897e835`) menjadi **5 frame layar lengkap + 1 Design System**:
    - `M1_Hasil_Simulasi_Hybrid_Breakdown`
    - `M2A_Cari_Beasiswa_Katalog` (halaman penuh `Cari & Eksplorasi Beasiswa` dengan filter lengkap, Pilihan Cepat, dan grid 6 kartu 2x2)
    - `M2B_Detail_Katalog_Modal` (Modal Ketentuan Resmi DASS di atas latar `Cari Beasiswa`)
    - `M3A_Akun_Saya_dan_Dropdown` (dengan Navbar Account Dropdown Menu terbuka di kanan atas, Banner Akun, Profil Tersimpan, Ubah Password, dan Riwayat Simulasi Saya)
    - `M3B_Panel_Admin_CRUD_dan_Log` (Hero Admin, 4 statistik, Master CRUD 12 beasiswa, Modal Tambah/Edit Smt 1–14, serta tabel penuh `Log Riwayat Simulasi Mahasiswa` 7 kolom).
  - Membersihkan preview lama/bagian Salma di `docs/ui-ux/figcraft/previews/` agar direktori output hanya memuat aset bagian Madania.
- **Verifikasi**: `python -m py_compile` PASS (`exit code 0`), `python d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py` PASS (`1091` perintah FigCraft), `SCHOLARAI_Madania.fig` (`99.036` byte) & `SCHOLARAI_Madania_All_Pages.pdf` (`244.521` byte) ter-export, serta pemeriksaan visual langsung pada seluruh `6` PNG hasil render dinyatakan bersih tanpa clipping atau tabrakan elemen.

---

## [2026-12-13] Video Penjelasan Sistem & Pemutar Narasi Bimbingan TA
- **File dibuat**: `docs/SCHOLARAI_Video_Penjelasan_Bimbingan.mp4`, `docs/SCHOLARAI_Video_Player_Bimbingan.html`.
- **Perubahan**:
  - Menyusun penjelasan menyeluruh 10 Bab persiapan bimbingan dosen: latar belakang masalah, arsitektur 3 lapis (Frontend/Backend/Database), peran Frontend (`landing.html` & `index.html` + `fetch()`), 5 fungsi inti Backend (`main.py`, `routers/`, `services/`), alur end-to-end `POST /api/simulasi-rekomendasi`, algoritma Rule-Based + TF-IDF Sastrawi (60:40 vs 100%), peran AI Evaluator opsional (`llm_evaluator.py`), database & isolasi riwayat, mekanisme pembaruan data manual terkontrol (`Panel Admin CRUD` + `sync_default_beasiswa_non_destructive()`), serta simulasi Tanya-Jawab dosen.
  - Merender video Full HD `1920x1080` (`140.0` detik, `2800` frame @ `20 fps`, codec `mp4v`) dan pemutar HTML interaktif dengan narasi suara Bahasa Indonesia (`Web Speech API id-ID`).
- **Verifikasi**: `cv2.VideoCapture` memverifikasi file MP4 valid (`2800` frame, `1920x1080`, `20.0 fps`), ukuran `103.772.122` byte, HTML player `34.425` byte, dan pemeriksaan visual sample frame Bab 09 mengonfirmasi tata letak terbaca rapi tanpa teks terpotong.

---

## [2026-12-13] Upgrade Video Penjelasan Lengkap 14 Bab Bersuara Indonesia (`24m 27s`, H.264 + AAC) & Materi NotebookLM
- **File dibuat/diperbarui**: `docs/SCHOLARAI_Video_Penjelasan_Lengkap_Bersuara.mp4`, `docs/SCHOLARAI_Video_Player_Bimbingan.html`, `docs/SCHOLARAI_NotebookLM_Master_Brief.md`.
- **Perubahan**:
  - Memperluas cakupan penjelasan menjadi **14 Bab mendalam** meliputi: masalah nyata & posisi sistem, analogi arsitektur 3 lapis, isi detail `landing.html` & 6 tab `index.html`, cara komunikasi JS `fetch()` vs `localStorage`, fungsi `main.py` & 4 router modular, keamanan `PBKDF2-SHA256` / cookie `HMAC-SHA256` `HttpOnly` / OTP / RBAC `401`/`403`, tracing end-to-end 1 klik `POST /api/simulasi-rekomendasi`, 11 indikator Rule-Based adaptif, pipeline TF-IDF + Sastrawi (`text_processing.py`), contoh hitung nyata Hybrid `60:40` vs `100% Rule-Based`, peran opsional AI (`llm_evaluator.py`), database 3 tabel + auto-fallback SQLite, mekanisme pembaruan data manual terkontrol (`Panel Admin CRUD` + `sync_default_beasiswa_non_destructive()` + snapshot JSON `hasil_lengkap_json` + status `"Tidak Dipantau"`), serta 6 simulasi Tanya-Jawab dosen.
  - Menyintesis suara narator Bahasa Indonesia (`edge-tts`, voice `id-ID-GadisNeural`) untuk seluruh 14 bab dan menggabungkannya menggunakan `ffmpeg` (`imageio-ffmpeg`) menjadi MP4 `1920x1080` (`H.264` + `AAC 44100 Hz`), serta memperbarui pemutar HTML interaktif ke 14 bab dan menyusun naskah sumber siap tempel untuk NotebookLM.
- **Verifikasi**: `ffmpeg -i` memverifikasi video valid berdurasi `00:24:27.81` (`54.443.877` byte, video `h264 1920x1080 24 fps`, audio `aac 44100 Hz mono 119 kb/s`), pemutar HTML (`52.346` byte), brief NotebookLM (`22.282` byte), serta inspeksi visual sample frame Bab 13 (`video_v2_sample.png`).

---

## [2026-12-14] Pembuatan Dokumen Word Panduan Belajar Bimbingan (`Panduan_Belajar_Bimbingan_SCHOLARAI.docx`)
- **File dibuat**: `docs/Panduan_Belajar_Bimbingan_SCHOLARAI.docx`.
- **Perubahan**:
  - Menyusun panduan belajar bimbingan tugas akhir dalam bahasa santai dan mudah dipahami, lengkap dengan analogi restoran untuk arsitektur 3 lapis (Frontend/Backend/Database), tabel pemetaan file proyek, cara kerja `fetch()` vs `localStorage`, fungsi 4 router FastAPI & keamanan (`PBKDF2-SHA256`, cookie `HMAC-SHA256` `HttpOnly`, OTP, RBAC `401`/`403`), tracing 1 klik simulasi, algoritma Rule-Based 11 syarat + TF-IDF Sastrawi + contoh hitung `60:40` vs `100% Rule-Based`, peran AI opsional, mekanisme pembaruan data manual terkontrol (`Panel Admin CRUD` real-time + startup sync `main.py` + snapshot JSON), serta bank 6 Tanya-Jawab dosen + 4 kalimat yang perlu dihindari.
- **Verifikasi**: Generasi `python-docx` PASS (`49.286` byte) dan verifikasi baca ulang `Document()` mengonfirmasi `61` paragraf, `17` tabel terformat (tabel data, banner cover, serta kotak callout & tanya-jawab), dan `1` section tanpa error.

---

## [2026-12-14] Sinkronisasi `git pull` (`e341e51`)
- **Commit ditarik (`4df0f51..e341e51`, *fast-forward*)**: `e341e51` oleh `salma12-blip` (`fix: sinkronisasi proposal penelitian S1-S3, skor hybrid %, sanitasi OTP, dan copy LLM`).
- **File diperbarui dari remote**: `index.html`, `landing.html`, `main.py`, `routers/admin.py`, `services/email_service.py`.
- **Ringkasan perubahan**:
  - Input proposal penelitian di `index.html` diperluas untuk jenjang `S1`, `S2`, dan `S3` (termasuk label checklist khusus `Proposal Riset Kesehatan` untuk Dexa Award DASS), serta penambahan baris `Proposal Penelitian` pada tab Komparasi dan mapping katalog.
  - Tampilan angka besar kartu hasil Top #1 dan daftar peringkat lainnya menampilkan persentase skor (`Skor Hybrid` / `Skor Rule-Based`), sementara rasio syarat tetap tampil pada sub-detail.
  - `routers/admin.py` kini menyimpan field `wajib_proposal_penelitian` pada `POST`/`PUT`, dan `main.py` menandai `wajib_proposal_penelitian = 1` pada migrasi untuk Darma Pancasila & Dexa Award.
  - `services/email_service.py` menambahkan sanitasi `html.escape(nama_lengkap)` pada template HTML email OTP; `landing.html` dan footer `index.html` diselaraskan ke teks `Cloud LLM (Groq/Gemini) / Ollama`.
- **Verifikasi**: `python -m py_compile main.py routers/admin.py services/email_service.py` PASS (`exit code 0`), dan `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` **11/11 PASS** (`Ran 11 tests in 2.371s — OK`, berjalan di SQLite fallback karena MySQL lokal belum menyala saat pengujian).

---

## [2026-12-14] Pembuatan PDF Lampiran Log Bimbingan 14 Desember 2026 (`< 2 MB`)
- **File dibuat**: `docs/Lampiran_Bimbingan_SCHOLARAI_14Des2026.pdf`.
- **Perubahan**:
  - Menyusun dokumen lampiran 4 halaman A4 siap unggah (`992.2 KB`, di bawah batas `2 MB`) berisi poin arahan revisi dosen (14/12/2026), tabel perbandingan perbaikan kode sebelum vs sesudah (`1234e5d` & `e341e51`), bukti uji simulasi web aktual (`4/5` vs `5/5` syarat) & katalog Cari Beasiswa, serta dokumentasi antarmuka `M1` dan `M3B`.
- **Verifikasi**: Generasi PDF (`build_bimbingan_pdf.py`) PASS (`exit code 0`, `4` halaman, `1.015.986` byte / `992.2 KB`), serta pemeriksaan visual pada `pdf_p1.png` dan `pdf_p3.png` bersih tanpa teks terpotong.

---

## [2026-12-14] Eksperimen Evaluasi 4 Metode, Metrik Kinerja Python, Grafik, & Dokumentasi Bab IV (Bagian Madania)
- **File dibuat**:
  - `evaluation/build_dataset.py`, `evaluation/data_uji_scholarai.csv`, `evaluation/ground_truth_pairs.csv` (`40` profil x `12` beasiswa = `480` pasangan uji; `82` positif, `398` negatif).
  - `evaluation/evaluate_methods.py`, `evaluation/evaluation_results.json`, `evaluation/evaluation_summary_4_methods.csv`, `evaluation/evaluation_detailed_predictions.csv`.
  - `evaluation/plot_charts.py` -> `evaluation/charts/chart_01_perbandingan_metrik.png`, `chart_02_confusion_matrix_4_metode.png`, `chart_03_mae_rmse_latency.png`.
  - `docs/EVALUASI_4_METODE_BAB_IV_MADANIA.md` dan `docs/Dokumentasi_Evaluasi_Madania_Bab_IV.docx`.
- **Ringkasan hasil**:
  - Mengukur 4 metode (*Rule-Based Only*, *TF-IDF Cosine Only*, *Hybrid 1 Filtering-First 60:40*, *Hybrid 2 Cosine-First 40:60*) menggunakan `Confusion Matrix`, `Accuracy`, `Precision`, `Recall`, `Specificity`, `F1-Score`, `Precision@3/5`, `Recall@3/5`, `MRR`, `MAE`, `RMSE`, `Latensi`, `Diversity`, dan analisis kalibrasi ambang produksi (`>=75%` vs `>=68%` vs `>=60%`).
  - Menyusun pembahasan Bab IV siap pakai + klarifikasi tegas bahwa skor `%` adalah skor kesesuaian profil terhadap syarat & kata kunci, bukan probabilitas kelulusan `100%`.
- **Verifikasi**: Eksperimen 4 metode & 3 grafik PNG PASS, dokumen Word diverifikasi terbaca, serta pencatatan lengkap ditambahkan ke `docs/TESTING_REPORT.md`.

---

## [2026-12-14] Penghilangan Angka Ambang Internal `(>= 75%)` dari Teks Saran Web
- **File diubah**: `services/recommendation_service.py` (baris `368`).
- **Perubahan**:
  - Mengubah teks `alasan_ringkas` ketika `wajib_esai` dan `score_text_sim < 37.5` agar tidak menampilkan angka ambang internal `(>= 75%)` pada antarmuka pengguna (`"Lengkapi atau sesuaikan draf esai dengan tema beasiswa untuk meningkatkan skor kesesuaian rekomendasi."`), sementara logika batas `hybrid_score >= 75` tetap berjalan di backend.
- **Verifikasi**: `python -m py_compile services/recommendation_service.py` PASS dan unit test regresi PASS.

---

## [2026-12-14] Pembuatan Google Docs Online Dokumentasi Revisi & Evaluasi Bab IV (Madania)
- **Link Google Docs (`daniamada2@gmail.com`)**: `https://docs.google.com/document/d/1RlF1zajYo-rPB2HVDE-0-SXLvTIKZ5vlEbvGucVp8Pw/edit`
- **Isi dokumen**: Ringkasan revisi 14 Desember 2026, pembagian tugas Madania vs Salma, posisi Excel Polines (`data alumni/`), dataset uji `480` pasangan, 4 tabel terformat (*auto-fit*), 3 grafik PNG tersemat (`chart_01`, `chart_02`, `chart_03`), narasi Bab IV, dan klarifikasi makna skor `%`.
- **Verifikasi**: `gdocs mutate import-md`, `gdocs mutate insert-image-from-file` (`3/3` gambar terpasang, `list-images` & `word-count`: `1304` kata, `9375` karakter, `205` baris), dan `gdocs readonly get-url` **PASS**.

---

## [2026-12-21] Ekstraksi Transkrip Lengkap Video Bimbingan `20261214_113326.mp4` (`33m 54s`) & Rencana Pembagian Revisi
- **File dibuat**: `docs/Transkrip_Bimbingan_14Des2026.md`, `docs/RENCANA_REVISI_MADANIA_SALMA.md`.
- **Perubahan**:
  - Mengekstrak jalur audio penuh dari video rekaman konsultasi bimbingan `20261214_113326.mp4` (`00:33:54.43`) dan menyusun transkrip verbatim lengkap berbahasa Indonesia–Jawa dari menit `00:00` hingga `33:54`, dilengkapi tabel indeks topik dan pemisahan jelas antara sesi tanya-jawab teknis bimbingan dan jeda obrolan santai ruangan.
  - Menyusun dokumen spesifikasi pembagian revisi pasca-pull `cc662b6` secara eksak untuk **Salma** (`REV-S1` s.d. `REV-S4`) dan **Madania** (`REV-M1` s.d. `REV-M4`) lengkap dengan target file/baris, teks sebelum–sesudah, dan batasan anti-improvisasi.
- **Verifikasi**: Audit penuh 4 segmen audio (`00:00–09:20`, `09:20–18:40`, `18:40–28:00`, `28:00–33:54`) selesai dan dokumen spesifikasi diverifikasi terbaca utuh.

---

## [2026-12-21] Sinkronisasi `git pull` (`cc662b6`) & Eksekusi Revisi Bagian Madania (`REV-M1` s.d. `REV-M4`)
- **Commit ditarik (`e341e51..cc662b6`, *fast-forward*)**: `cc662b6` oleh `salma12-blip` (tampilan rasio syarat `X/Y`, pemisahan proposal dari TF-IDF, dan evaluasi AI terstruktur pada `index.html`, `llm_evaluator.py`, `main.py`, `routers/mahasiswa.py`, `services/recommendation_service.py`).
- **File diubah (Bagian Madania)**: `index.html`, `evaluation/evaluation_results.json`, `evaluation/evaluation_summary_4_methods.csv`, `evaluation/evaluation_detailed_predictions.csv`, `evaluation/charts/*`, `docs/EVALUASI_4_METODE_BAB_IV_MADANIA.md`, `docs/TESTING_REPORT.md`, `docs/RENCANA_REVISI_MADANIA_SALMA.md`.
- **Perubahan (`REV-M1` s.d. `REV-M4`)**:
  - `REV-M1`: Menambahkan keterangan sumber data kurasi manual admin (12 beasiswa BUMN/swasta, bukan *crawling*, di luar LPDP/KIP-K) pada banner hero Tab Simulasi `index.html`.
  - `REV-M2`: Menambahkan catatan arti rasio syarat `X/Y` di kotak `#resTopTransparencyBox` serta menyeragamkan 3 sisa tampilan persentase (`#resTopTerstruktur`, daftar peringkat Modal Detail Riwayat, dan tabel Log Riwayat Admin) ke format `X/Y`.
  - `REV-M3`: Menambahkan banner peringatan `#resNoMatchBanner` di `#resultsContainer` serta toggle di `renderSimulationUI()` apabila tidak ada satu pun beasiswa yang memenuhi 100% syarat wajib.
  - `REV-M4`: Menjalankan ulang `evaluate_methods.py` dan `plot_charts.py` pasca-`cc662b6` lalu menyelaraskan angka metrik pada `EVALUASI_4_METODE_BAB_IV_MADANIA.md` dan `TESTING_REPORT.md`.
- **Verifikasi**: `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v` -> **11/11 PASS** (SQLite fallback), serta re-run eksperimen Python `480` pasangan uji PASS. Bagian Salma (`REV-S1` s.d. `REV-S4`) tidak diubah agar bebas konflik Git.

---

## [2026-12-21] Peningkatan TF-IDF-Guided AI Coaching & UI Hasil Simulasi (`index.html`, `text_processing.py`, `llm_evaluator.py`, `services/recommendation_service.py`)
- **File diubah**: `text_processing.py`, `llm_evaluator.py`, `services/recommendation_service.py`, `index.html`, `tests/test_akun_saya.py`.
- **Perubahan**:
  - `text_processing.py`: Menambahkan `analisis_kata_kunci_esai()` untuk mendeteksi fokus kata kunci resmi yang sudah muncul (*stemming* Sastrawi) vs yang belum muncul pada draf esai tanpa mengubah fungsi skor `hitung_text_similarity()`.
  - `services/recommendation_service.py`: Menambahkan `kata_kunci_cocok`, `kata_kunci_saran`, dan label kualitatif `keselarasan_tema` ke `detail_evaluasi`, menyuntikkan hasil TF-IDF ke `evaluasi_esai_ollama()`, serta mengoptimalkan stemming esai agar cukup sekali per simulasi.
  - `llm_evaluator.py`: Menyuntikkan gap kata kunci TF-IDF ke `_build_prompt()` agar saran kalimat pengganti AI tepat sasaran, serta menambahkan `_offline_tfidf_feedback()` terstruktur apabila layanan AI eksternal tidak tersedia.
  - `index.html`: Menambahkan ringkasan eksekutif `#resultsSummaryStrip`, progress bar rasio `X/Y` (tanpa `%`), kotak pemetaan chip fokus tema TF-IDF Sastrawi (`#resTopTfidfTopicsBox`), parser kartu ulasan AI terstruktur (`renderAiFeedbackHtml()`), filter daftar peringkat lainnya (`Semua | Direkomendasikan | Belum Memenuhi`), dan perbaikan bug deteksi `hasEsaiFilled` langsung dari input esai.
- **Verifikasi**: `py_compile` PASS, `tests/test_akun_saya.py` + `tests/test_security_sqli.py` **11/11 PASS** (`Ran 11 tests in 1.743s`, SQLite fallback), `MISSING_DOM_IDS: []`, dan uji langsung `analisis_kata_kunci_esai` + `_offline_tfidf_feedback` PASS.

---

## [2026-12-21] Audit Live Browser E2E & Perbaikan 5 Temuan UI (`index.html`)
- **File diubah**: `index.html`, `docs/TESTING_REPORT.md`, `docs/PROGRESS.md`.
- **Perbaikan pasca-uji E2E**:
  - Memperbaiki urutan regex pada `renderAiFeedbackHtml()` + `formatMarkdownSafe()` agar heading markdown AI (`**Sudah Baik**`, `**Bagian yang Perlu Diubah**`, `**Saran Kalimat Pengganti**`) terurai bersih menjadi 3 kartu berwarna HTML tanpa `**` mentah.
  - Menjadikan badge sumber AI (`#resTopAiSourceBadge`) dinamis (`AI Cloud + TF-IDF` / `Fallback TF-IDF Lokal` / `Info Evaluasi`).
  - Memisahkan `#sumTopName` dan pill `#sumTopRatio` (`5/5`) pada `#resultsSummaryStrip` agar tidak terpotong.
  - Mereset `#resultsContainer` ke `#resultsEmptyState` saat logout di `setUserLoggedOut()`.
  - Memformat input IPK 2 desimal (`toFixed(2)`) pada prefill simulasi, profil, dan muat ulang riwayat, serta merapikan 6 tab navbar Admin menjadi 1 baris (`whitespace-nowrap`, `h: 28px`).
- **Verifikasi**: `tests/test_akun_saya.py` + `tests/test_security_sqli.py` **11/11 PASS** (`Ran 11 tests in 1.783s`, SQLite fallback), verifikasi Playwright E2E `1440x900` PASS (`AI_CARDS_COUNT: 3`, `HAS_RAW_STARS: False`, `PAGE_ERRORS: []`, `CLEANED_TEST_ROWS` tuntas), dan inspeksi visual screenshot `e2e_fix_results.png` bersih.

### [2026-12-23] Sinkronisasi Dataset & Evaluasi Bab IV pasca `git pull` (`7d797bc` — DASS `S2`)
- **Sinkronisasi `evaluation/build_dataset.py`**: Menyesuaikan profil `MHS-16`, `MHS-17`, dan `MHS-25` dari jenjang `S1` menjadi `S2` agar selaras dengan pembaruan syarat `Dexa Award Science Scholarship (DASS)` (`S2`) di `main.py` (`7d797bc`).
- **Eksekusi Ulang Pipeline Evaluasi & Grafik**: Menjalankan ulang `build_dataset.py`, `evaluate_methods.py`, dan `plot_charts.py` pada `40` profil (`480` pasangan uji: `Positif=79`, `Negatif=401`), dengan hasil `Hybrid 1 (Filtering-First 60:40)` mencapai `Accuracy 99.17%`, `Precision 100.00%`, `Recall 94.94%`, `F1-Score 97.40%`, `P@3 67.74%`, `MAE 5.79`, `RMSE 10.48`, dan `Latensi 21.98 ms`.
- **Regenerasi Dokumen Bab IV**: Memperbarui `docs/Dokumentasi_Evaluasi_Madania_Bab_IV.docx` via `evaluation/build_bab4_docx.py` serta menyinkronkan angka pada `docs/EVALUASI_4_METODE_BAB_IV_MADANIA.md` dan `docs/TESTING_REPORT.md`.
