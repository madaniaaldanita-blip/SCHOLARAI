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
