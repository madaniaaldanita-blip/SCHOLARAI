# Product Requirements Document (PRD) — SCHOLARAI

**Nama Produk:** SCHOLARAI — Sistem Simulasi Rekomendasi Beasiswa Politeknik Negeri Semarang (Polines)  
**Versi Dokumen:** 1.0  
**Tanggal:** November 2026  
**Lingkup Penerapan:** Politeknik Negeri Semarang (Polines)  
**Repositori Utama:** `E:\TA\SCHOLARAI`

---

## 1. Ringkasan Eksekutif & Latar Belakang

### 1.1 Latar Belakang Masalah
Mahasiswa memiliki beragam peluang beasiswa dari pemerintah, yayasan, maupun perusahaan swasta (seperti KIP Kuliah, Beasiswa Unggulan, Djarum Plus, Bank Indonesia/GenBI, BCA Finance, dan KSE). Namun, proses pemilihan beasiswa sering menghadapi kendala:
1. Informasi syarat administratif (IPK minimum, rentang semester, program studi, batas penghasilan orang tua) tersebar di banyak kanal.
2. Mahasiswa kesulitan mengukur seberapa relevan **draf esai motivasi** mereka terhadap karakter dan kata kunci tiap penyelenggara beasiswa.
3. Bagian Kemahasiswaan membutuhkan sarana terpusat untuk memperbarui master data beasiswa sekaligus memantau tren kebutuhan beasiswa mahasiswa.

### 1.2 Solusi Produk
**SCHOLARAI** adalah aplikasi web simulasi rekomendasi beasiswa berbasis **Adaptive Hybrid Recommendation System** yang menyesuaikan skema perhitungan dengan ketentuan masing-masing program beasiswa:
- **Beasiswa dengan Syarat Esai (Hybrid 60% / 40%):**
  - **Content-Based / Rule-Based Filtering (Bobot 60%)** untuk mengevaluasi kepatuhan kriteria administratif terstruktur.
  - **Text Similarity (Bobot 40%)** menggunakan pemrosesan teks Bahasa Indonesia (**Sastrawi** + **TF-IDF** + **Cosine Similarity**) untuk menilai kecocokan draf esai motivasi terhadap kata kunci karakteristik beasiswa.
- **Beasiswa Tanpa Syarat Esai (100% Content-Based / Rule-Based Filtering):**
  - Karena tidak semua penyelenggara beasiswa mewajibkan pengunggahan esai/motivation letter, sistem secara otomatis menggunakan **100% Content-Based / Rule-Based Filtering** berdasarkan kriteria administratif terstruktur tanpa penalti skor teks.
- **AI Qualitative Evaluator (Opsional):** Menggunakan LLM lokal **Ollama (`qwen2.5`)** untuk memberi saran perbaikan esai secara kualitatif (khusus untuk draf esai pada beasiswa yang mensyaratkan esai).

### 1.3 Tujuan Produk
- Membantu mahasiswa Polines menemukan program beasiswa yang paling sesuai dengan profil akademik, kondisi ekonomi, dan kekuatan esai motivasi.
- Menyediakan katalog beasiswa terverifikasi lengkap dengan tautan resmi penyelenggara.
- Memberikan kendali penuh kepada Administrator Kemahasiswaan Polines untuk mengelola data beasiswa, memantau riwayat simulasi, dan mengaudit kata kunci TF-IDF.

---

## 2. Ruang Lingkup & Target Pengguna

### 2.1 Lingkup Sistem
- **Institusi:** Politeknik Negeri Semarang (Polines).
- **Fokus Awal Program Studi:** D3 Teknik Informatika dan D4 Teknik Informatika (dapat diperluas ke seluruh jurusan/prodi di Polines melalui Panel Admin).
- **Mode Akses:** Publik (eksplorasi & simulasi cepat) serta Terautentikasi khusus warga Polines (Mahasiswa Polines & Administrator Kemahasiswaan).

### 2.2 Persona Pengguna & Matriks Hak Akses (RBAC)

| Fitur / Modul | Publik (Tamu) | Mahasiswa (`mahasiswa`) | Administrator (`admin`) |
| :--- | :---: | :---: | :---: |
| Landing Page, Katalog, Filter & Detail Link Resmi | Ya | Ya | Ya |
| Komparasi Beasiswa | Ya | Ya | Ya |
| Simulasi Rekomendasi Hybrid Adaptif | Tidak (Wajib Login) | Ya (tersimpan ke riwayat akun) | Ya |
| Menu Akun Saya, Profil Akademik & Ubah Password | Tidak | Ya | Ya (Info & Ubah Password) |
| Riwayat Simulasi Pribadi (*Data Isolation*) | Tidak | Ya (hanya milik sendiri) | Ya (monitoring global) |
| Panel Admin (Dashboard Statistik & CRUD Beasiswa) | Tidak | Tidak | **Ya (Khusus Admin)** |
| Eksplorasi Kata Kunci TF-IDF Sastrawi | Tidak | Tidak | **Ya (Khusus Admin)** |

---

## 3. Alur Sistem Login Khusus Lingkup Polines

### 3.1 Prinsip Autentikasi
- **Satu Pintu Login (Single Login Form):** Modal login hanya menampilkan form `Username / NIM` dan `Password` tanpa tombol pemilihan role (Admin/Mahasiswa) dan tanpa tombol *quick-login* demo.
- **Penentuan Role Otomatis di Backend:** Sistem menentukan hak akses berdasarkan kolom `role` pada tabel `users` (`mahasiswa` atau `admin`).
- **Kredensial Aman:** Password di-hash menggunakan **PBKDF2-HMAC-SHA256** dengan *random salt* 16-byte per akun (100.000 iterasi). Sesi menggunakan token bertanda tangan **HMAC-SHA256** (`scholarai_token`) yang disimpan di cookie `HttpOnly` (`SameSite=Lax`, masa berlaku 24 jam).

### 3.2 Alur Pembatasan Khusus Warga Polines (Fase TA — Mandiri)
Karena aplikasi belum terhubung langsung ke API internal SIAKAD UPT TIK Polines, pembatasan akses khusus lingkup Polines diterapkan melalui validasi identitas akademik:

1. **Registrasi / Aktivasi Akun Mahasiswa:**
   - **Validasi Format Email & OTP:** Pendaftaran menerima email aktif mahasiswa (baik email kampus maupun email umum), password kombinasi minimal 2 jenis karakter (huruf/angka/simbol) dengan konfirmasi password, serta **verifikasi OTP 6 digit** via SMTP (dengan fallback simulasi lokal jika SMTP belum dikonfigurasi). Jika email memuat 8 digit NIM Polines, NIM otomatis diekstrak ke profil.
2. **Pembuatan Akun Administrator:**
   - Akun `admin` **tidak dapat dibuat melalui registrasi mandiri**. Akun admin hanya dibuat melalui *seeding* awal sistem atau oleh Super Admin Kemahasiswaan Polines.
3. **Alur Proses Login:**
   ```text
   Pengguna membuka Modal Login -> Input Username/NIM + Password
          │
          ▼
   POST /api/auth/login -> Verifikasi username & hash PBKDF2 di tabel `users`
          │
          ├── Tidak valid ──> HTTP 401 ("Username atau password salah.")
          │
          └── Valid ──> Terbitkan Session Token HMAC (Cookie HttpOnly, 24 jam)
                             │
                             ├── role = "mahasiswa" ──> Muat profil mahasiswa & riwayat pribadi;
                             │                          Tab "Panel Admin" & "Eksplorasi TF-IDF" tetap tersembunyi.
                             │
                             └── role = "admin"     ──> Tampilkan tab "Panel Admin" & "Eksplorasi TF-IDF";
                                                        Aktifkan akses endpoint /api/admin/*.
   ```
4. **Alur Logout:**
   - Memanggil `POST /api/auth/logout` untuk menghapus cookie `scholarai_token`, menyembunyikan tab khusus admin (`Panel Admin` dan `Eksplorasi TF-IDF`), serta mengarahkan pengguna keluar dari tab terbatas ke halaman Simulasi Rekomendasi.

### 3.3 Roadmap Autentikasi Terintegrasi Kampus (Fase Produksi UPT TIK Polines)
Untuk implementasi penuh di lingkungan produksi Polines, sistem dirancang siap diintegrasikan dengan **SSO / SIAKAD Polines** (OAuth 2.0 / CAS / LDAP):
- Mahasiswa login menggunakan kredensial SIAKAD Polines.
- Data **NIM, Nama Lengkap, Program Studi, Semester Aktif, dan IPK Terakhir** ditarik langsung secara *read-only* dari SIAKAD sehingga mencegah manipulasi input akademik saat simulasi.
- Staf Kemahasiswaan login menggunakan akun pegawai (NIP) dengan otorisasi role `admin`.

---

## 4. Spesifikasi Kebutuhan Fungsional (Functional Requirements)

### FR-01: Identitas Visual & Navigasi
- Skema warna institusional akademik: **Deep Navy (`#002D62`)** sebagai warna primer dan **Gold (`#FDB813`)** sebagai aksen.
- Tipografi: `Playfair Display` (heading) dan `Plus Jakarta Sans` (body), dibangun dengan Tailwind CSS.
- Halaman utama terdiri dari Landing Page (`/`) dan Aplikasi SPA (`/app`).
- Fitur **Cetak / Print** tidak digunakan (dihapus dari navbar dan hasil simulasi).

### FR-02: Formulir Profil Mahasiswa & Simulasi Rekomendasi
- Saat halaman pertama kali dibuka (belum login), **seluruh kolom formulir profil mahasiswa dalam keadaan kosong** (tanpa nilai bawaan/prefill dan tanpa tombol Demo Prestasi / Demo Afirmasi).
- Field input mahasiswa:
  - Nama Lengkap Mahasiswa
  - Program Studi (pilihan prodi Polines maupun umum)
  - Jenis Perguruan Tinggi (`PTN` atau `PTS`) & Usia Saat Ini (`16` – `35` tahun)
  - IPK Terakhir (`0.00` – `4.00`)
  - Semester Aktif (`1` – `8`)
  - Status Administratif & Prestasi Resmi: sedang menerima beasiswa lain (`Ya/Tidak`), kepemilikan SKTM / prasejahtera (`Ya/Tidak`), keaktifan organisasi (`Ya/Tidak`), kepemilikan sertifikat prestasi nasional/internasional (`Ya/Tidak`), dan kesediaan ikatan dinas BUMN (`Ya/Tidak`)
  - Draf Esai Motivasi & Prestasi (opsional, dilengkapi penghitung jumlah karakter; digunakan untuk evaluasi beasiswa yang mensyaratkan esai)
- Hasil simulasi menampilkan:
  - **Rekomendasi Tertinggi (#1)** lengkap dengan persentase **Skor Akhir**, label metode perhitungan (**Hybrid 60/40** untuk beasiswa ber-esai atau **100% Rule-Based** untuk beasiswa tanpa syarat esai), breakdown skor, status rekomendasi (**Sangat Direkomendasikan** / **Beasiswa Direkomendasikan** / **Tidak Direkomendasikan**), transparansi alasan cocok/tidak cocok serta rumus perhitungan, dan checklist syarat administratif resmi yang berlaku.
  - **Daftar Peringkat Beasiswa Lainnya** lengkap beserta penjelasan alasan cocok/tidak cocoknya tiap syarat dan rumus perhitungannya.

### FR-03: Algoritma Rekomendasi Hybrid Adaptif
1. **Kriteria Terstruktur / Content-Based Rule-Based Filtering** — mengevaluasi syarat resmi yang berlaku pada masing-masing beasiswa:
   - `layak_ipk`: $IPK_{\text{mhs}} \ge \text{min\_ipk}$ (menggunakan `min_ipk_pts` bila mahasiswa berasal dari PTS dan beasiswa membedakan ambang PTN/PTS)
   - `layak_smt`: $\text{min\_semester} \le \text{semester}_{\text{mhs}} \le \text{max\_semester}$
   - `layak_prodi`: kecocokan jenjang & program studi (`D3` vs `D4/S1` atau prodi spesifik)
   - `pt_ok`: kecocokan cakupan perguruan tinggi (`PTN` vs `PTS` bila dibatasi, mis. KSE khusus PTN)
   - `usia_ok`: jika `max_usia` ditetapkan, maka $\text{usia} \le \text{max\_usia}$ (GenBI otomatis 22 thn untuk D3 dan 23 thn untuk D4/S1)
   - `bebas_beasiswa_ok`: jika `wajib_bebas_beasiswa = true`, mahasiswa tidak sedang menerima beasiswa lain
   - `ekonomi_ok`: jika `max_penghasilan_ortu` diisi, cek batas gaji; jika `wajib_sktm = true`, cek kepemilikan SKTM/prasejahtera (jika tidak keduanya, tidak dihitung sebagai pembatas)
   - `organisasi_ok`: jika `wajib_organisasi = true`, cek keaktifan organisasi
   - `prestasi_ok`: jika `wajib_sertifikat_prestasi = true`, cek kepemilikan sertifikat prestasi nasional/internasional
   - `ikatan_dinas_ok`: jika `wajib_ikatan_dinas = true`, cek kesediaan ikatan dinas (BFLP/BUMN)
   - $\text{Match Rate Terstruktur} = \left(\frac{\text{Kriteria Terpenuhi}}{\text{Total Kriteria Berlaku}}\right) \times 100\%$
2. **Text Similarity (Khusus Beasiswa yang Mensyaratkan Esai)**:
   - Preprocessing Bahasa Indonesia: *case folding*, penghapusan karakter non-alfabet, *stopword removal* & *stemming* via **Sastrawi**.
   - Vektorisasi **TF-IDF** dan perhitungan **Cosine Similarity** antara draf esai mahasiswa dan kata kunci beasiswa (skala `0%`–`100%`).
3. **Formula Skor Akhir (Adaptif Berdasarkan Ketentuan Esai Beasiswa)**:
   - **Kasus A — Beasiswa Mensyaratkan Esai (`wajib_esai = true`):**
     $$\text{Score Akhir} = (0.6 \times \text{Match Rate Terstruktur}) + (0.4 \times \text{Score Text Similarity})$$
   - **Kasus B — Beasiswa Tidak Mensyaratkan Esai (`wajib_esai = false` atau tanpa tes esai):**
     $$\text{Score Akhir} = 1.0 \times \text{Match Rate Terstruktur} \quad (\text{100\% Content-Based / Rule-Based Filtering})$$
     *Catatan: Untuk beasiswa tanpa ketentuan upload esai, komponen TF-IDF tidak dihitung (ditampilkan sebagai `Tidak Dipersyaratkan / N/A`) sehingga mahasiswa tidak terkena penalti pengurangan bobot 40%.*
4. **Klasifikasi Rekomendasi**:
   - **Sangat Direkomendasikan:** seluruh syarat berlaku terpenuhi ($\text{Kriteria Terpenuhi} = \text{Total Kriteria Berlaku}$) dan $\text{Score Akhir} \ge 75\%$.
   - **Beasiswa Direkomendasikan:** seluruh syarat berlaku terpenuhi dan $\text{Score Akhir} < 75\%$.
   - **Tidak Direkomendasikan:** $\text{Kriteria Terpenuhi} < \text{Total Kriteria Berlaku}$ (dengan rincian transparan syarat mana saja yang tidak cocok dengan profil).

### FR-04: Evaluasi Kualitatif Esai (AI Reviewer Opsional)
- Integrasi ke layanan lokal **Ollama (`qwen2.5`)** untuk memberi ulasan kelebihan dan saran perbaikan draf esai.
- Wajib memiliki *graceful fallback* apabila layanan Ollama sedang tidak aktif agar kalkulasi rekomendasi hybrid tetap berjalan lancar.

### FR-05: Katalog & Filter Pencarian Beasiswa
- Menampilkan seluruh daftar beasiswa aktif dalam tampilan kartu (*card*) yang rapi (teks panjang terbungkus rapi / tidak meluber keluar kolom).
- Menyediakan pencarian teks (nama, penyelenggara, deskripsi) dan filter: Status Pendaftaran, Skema Pendanaan, Jenjang, Kategori, serta pengurutan (*sorting*).
- **Tombol Pilihan Cepat (*Quick Filter*):** *Sedang Dibuka*, *Prestasi & Swasta*, dan *Bantuan KIP/Afirmasi* — indikator warna biru aktif (`#002D62`) wajib berpindah mengikuti tombol yang dipilih pengguna.
- Modal **Ketentuan & Link Resmi** menampilkan syarat lengkap, jadwal resmi, dan tautan aktif menuju portal resmi penyelenggara (termasuk domain terbaru pemerintah seperti `https://kip-kuliah.kemdiktisaintek.go.id` dan `https://beasiswaunggulan.kemendikdasmen.go.id`).

### FR-06: Komparasi Beasiswa
- Memungkinkan pengguna membandingkan beberapa program beasiswa secara berdampingan (*side-by-side*) berdasarkan IPK minimum, rentang semester, batas penghasilan orang tua, nominal bantuan, dan periode.

### FR-07: Profil & Riwayat Simulasi Mahasiswa
- Mahasiswa yang login dapat memperbarui profil akademiknya (`GET/PUT /api/mahasiswa/profil`).
- Setiap simulasi yang dijalankan tersimpan ke tabel `riwayat_simulasi` (`user_id` & `nim`).
- Mahasiswa hanya dapat melihat dan membuka ulang detail riwayat miliknya sendiri (*data isolation* divalidasi di backend, menolak akses lintas akun dengan HTTP 403).

### FR-08: Panel Administrator (Khusus Role `admin`)
- **Dashboard Statistik:** Menampilkan total beasiswa aktif, total mahasiswa terdaftar, total simulasi yang dijalankan, dan daftar beasiswa terpopuler di peringkat #1.
- **Manajemen Master Beasiswa (CRUD):** Tambah, ubah, hapus (dengan konfirmasi), detail, dan pencarian data beasiswa — termasuk pengaturan apakah beasiswa tersebut **mewajibkan esai (`wajib_esai`)** atau **tanpa esai (100% Rule-Based)**. Perubahan langsung berlaku pada katalog dan kalkulasi rekomendasi.
- **Monitoring Riwayat:** Melihat log aktivitas simulasi terbaru mahasiswa Polines.

### FR-09: Eksplorasi TF-IDF Sastrawi (Khusus Role `admin`)
- Tab **Eksplorasi TF-IDF** hanya ditampilkan dan dapat diakses setelah login sebagai **Administrator** (tersembunyi dari publik dan mahasiswa, serta dilindungi guard pada navigasi tab).
- Menampilkan penjelasan pipeline Sastrawi (pembersihan, stemming, vektorisasi TF-IDF, skema pembobotan adaptif: 60/40 untuk beasiswa ber-esai dan 100% Rule-Based untuk beasiswa tanpa syarat esai) serta daftar kata kunci karakteristik tiap beasiswa untuk keperluan audit dan penyempurnaan bobot kata kunci oleh admin.

---

## 5. Arsitektur Teknis, Data & API

### 5.1 Tumpukan Teknologi (*Tech Stack*)
- **Backend:** Python 3.10+, FastAPI, Uvicorn, Pydantic
- **Database & ORM:** MySQL (`db_simulasi_beasiswa`) via SQLAlchemy & PyMySQL, dengan *automatic fallback* ke SQLite (`scholarai.db`) bila server MySQL lokal tidak aktif
- **NLP & ML:** `PySastrawi`, `scikit-learn` (`TfidfVectorizer`, `cosine_similarity`)
- **AI Evaluator:** Ollama (`qwen2.5`, lokal/opsional)
- **Frontend:** HTML5, Tailwind CSS (CDN), Font Awesome, Vanilla JavaScript SPA

### 5.2 Skema Entitas Basis Data
1. **`users`**: `id`, `username` (unik, NIM/admin), `email` (unik, domain umum atau Polines), `password_hash`, `role` (`mahasiswa`/`admin`), `is_verified` (boolean), `otp_code`, `otp_expires_at`, `nama_lengkap`, `nim`, `ipk`, `semester`, `prodi`, `penghasilan_ortu`, `created_at`.
2. **`beasiswa`**: `id`, `nama`, `penyelenggara`, `min_ipk`, `min_ipk_pts`, `min_semester`, `max_semester`, `max_usia`, `max_penghasilan_ortu`, `prodi_diizinkan`, `jenis_pt_diizinkan`, `wajib_esai` (boolean: menentukan mode Hybrid 60/40 vs 100% Rule-Based), `wajib_bebas_beasiswa`, `wajib_sktm`, `wajib_organisasi`, `wajib_sertifikat_prestasi`, `wajib_ikatan_dinas`, `keywords_esai` (opsional jika `wajib_esai = false`), `nominal_bantuan`, `periode`, `link_resmi`.
3. **`riwayat_simulasi`**: `id`, `user_id`, `nama`, `nim`, `ipk`, `semester`, `prodi`, `penghasilan_ortu`, `draf_esai`, `top_rekomendasi`, `top_score_hybrid`, `top_status`, `hasil_lengkap_json`, `created_at`.

### 5.3 Ringkasan Endpoint API
- **Halaman & Publik:** `GET /` (landing), `GET /app` (SPA utama), `GET /api/beasiswa`
- **Autentikasi (`/api/auth`):** `POST /login` (menerima Email Polines atau NIM/Username), `POST /register` (validasi NIM & email Polines + kirim OTP 6 digit), `POST /verify-otp`, `POST /resend-otp`, `POST /forgot-password` (kirim OTP reset password ke email Polines), `POST /reset-password` (verifikasi OTP & simpan password baru), `GET /me`, `POST /logout`
- **Simulasi:** `POST /api/simulasi-rekomendasi`
- **Mahasiswa (`/api/mahasiswa`, role `mahasiswa`):** `GET /profil`, `PUT /profil`, `GET /riwayat`, `GET /riwayat/{id}`
- **Admin (`/api/admin`, role `admin`):** `GET /stats`, `GET /beasiswa`, `POST /beasiswa`, `GET /beasiswa/{id}`, `PUT /beasiswa/{id}`, `DELETE /beasiswa/{id}`, `GET /riwayat`

---

## 6. Kebutuhan Non-Fungsional (Non-Functional Requirements)

| Kategori | Spesifikasi |
| :--- | :--- |
| **Keamanan** | Password di-hash PBKDF2-HMAC-SHA256; token sesi bertanda tangan HMAC di cookie `HttpOnly`; validasi RBAC wajib di backend (`require_role`); proteksi XSS dengan sanitasi DOM (`escapeHtml()`); file `.env` tidak boleh masuk ke repositori Git. |
| **Performa** | Respon kalkulasi rekomendasi hybrid (tanpa LLM) selesai dalam < 1 detik untuk daftar master beasiswa kampus. |
| **Reliabilitas** | Otomatis fallback ke SQLite apabila MySQL tidak berjalan; simulasi tetap menghasilkan skor hybrid apabila Ollama sedang offline. |
| **Usabilitas** | Antarmuka responsif (desktop & mobile), formulir bersih tanpa data dummy awal, pesan error validasi jelas dalam Bahasa Indonesia. |
| **Maintainability** | Struktur backend modular terpisah berdasarkan `routers/`, `models/`, dan `services/`. |

---

## 7. Roadmap & Status Implementasi

### Fase 1 — Core MVP & TA (Selesai / Berjalan)
- [x] Engine Hybrid Recommendation (Rule-Based 60% + TF-IDF Sastrawi 40%)
- [x] Autentikasi berbasis role (Mahasiswa & Admin) dengan login satu pintu
- [x] Katalog Beasiswa, Quick Filter dinamis, Komparasi, dan Modal Detail Link Resmi
- [x] Panel Admin (Statistik + CRUD Master Beasiswa + Monitoring Riwayat)
- [x] Pembatasan tab Eksplorasi TF-IDF khusus Admin
- [x] Pembersihan UX (formulir awal kosong, hapus tombol demo, hapus fitur cetak, perbaikan tata letak kartu)

### Fase 2 — Penguatan Lingkup Polines (Rencana Lanjutan)
- [x] Implementasi flag `wajib_esai` pada model `beasiswa`, Panel Admin, dan engine rekomendasi (mode 100% Content-Based / Rule-Based untuk beasiswa tanpa syarat esai)
- [x] Validasi ketat email mahasiswa `@mhs.polines.ac.id` (contoh: `nama.33424021@mhs.polines.ac.id`) + konfirmasi password + verifikasi OTP 6 digit via SMTP (dengan fallback simulasi lokal) pada registrasi mahasiswa
- [x] Perbaikan sinkronisasi penuh tautan resmi beasiswa pemerintah di basis data & frontend (`kip-kuliah.kemdiktisaintek.go.id`, `beasiswaunggulan.kemendikdasmen.go.id`)
- [ ] Manajemen Whitelist NIM aktif oleh Admin (impor CSV/Excel)
- [ ] Ekspansi master data ke seluruh jurusan/prodi di Politeknik Negeri Semarang

### Fase 3 — Integrasi Produksi Kampus (Pengembangan Jangka Panjang)
- [ ] Integrasi SSO / SIAKAD Polines (OAuth 2.0 / CAS) untuk penarikan otomatis IPK, Semester, dan Prodi
- [ ] Notifikasi jadwal pembukaan & penutupan pendaftaran beasiswa via email kampus

---

## 8. Kriteria Penerimaan (*Acceptance Criteria*)
1. Mahasiswa yang sudah login dapat menjalankan simulasi dengan seluruh field kriteria resmi yang tersedia, sedangkan seluruh pengguna dapat mencari/memfilter katalog, membandingkan beasiswa, dan membuka seluruh tautan resmi tanpa error (simulasi ditolak dengan pesan autentikasi bila belum login).
2. Pengguna publik maupun mahasiswa **tidak dapat** melihat atau mengakses **Panel Admin** maupun **Eksplorasi TF-IDF** (baik lewat UI maupun panggilan API langsung).
3. Login sebagai `admin` membuka akses penuh ke **Panel Admin** dan **Eksplorasi TF-IDF**, serta perubahan CRUD beasiswa langsung tercermin pada hasil simulasi.
4. Login sebagai `mahasiswa` hanya dapat melihat riwayat simulasi miliknya sendiri dan ditolak (`403 Forbidden`) bila mencoba mengakses riwayat mahasiswa lain.
5. Seluruh hasil kalkulasi skor konsisten dengan skema adaptif: `(0.6 × Match Rate Terstruktur) + (0.4 × Score Text Similarity)` untuk beasiswa dengan syarat esai, serta `100% Match Rate Terstruktur` (Content-Based / Rule-Based Filtering) untuk beasiswa tanpa syarat esai.
