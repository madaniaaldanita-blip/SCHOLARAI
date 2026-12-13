# Dokumen Analisis Desain & Arsitektur UI/UX SCHOLARAI

**File Referensi Awal**: `D:\TA\docs\ui-ux\reference\bright_future_reference.jpg`  
**File Desain Native FigCraft**: `D:\TA\docs\ui-ux\figcraft\scholarai_full_dashboard.figcraft`  
**Skrip Generator & Preview PNG**: `D:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py` -> `D:\TA\docs\ui-ux\figcraft\previews\`  
**Proyek**: SCHOLARAI — Sistem Simulasi Rekomendasi Beasiswa Swasta dan BUMN (Jenjang D3–S3)

---

## 1. Palet Warna, Tipografi & Token Visual Aktual (`landing.html` & `index.html`)

- **Primary / Dominant Navy**: `#002D62` (hover `#001F44`, deep hero/footer `#001733`).
- **Secondary / Gold Accent**: `#FDB813` (highlight light `#FDE047`).
- **Background & Surface**:
  - Background aplikasi (`index.html`): `#F8FAFC` (`Slate-50`)
  - Surface kartu/modal: `#FFFFFF` dengan border `#E2E8F0`
- **Status Semantik**:
  - Lolos / Sangat Direkomendasikan: Emerald `#059669` (`#ECFDF5` / `#D1FAE5`)
  - Peringatan / Prestasi / Demo OTP: Amber `#B45309` (`#FFFBEB`)
  - Tidak Direkomendasikan / Keluar / Hapus: Rose `#E11D48` (`#FFF1F2`)
  - Informasi / Rekomendasi / TF-IDF: Blue/Indigo `#2563EB` / `#4338CA` (`#EFF6FF`)
  - Khusus Proposal Riset (S2/S3 & DASS): Purple `#7E22CE` (`#FAF5FF`)
- **Tipografi**:
  - Heading & Judul Kartu: `Playfair Display` (serif akademik)
  - Body, Form, Tabel & Badge: `Plus Jakarta Sans` / `Inter` (sans-serif)

---

## 2. Cakupan Sistem Terbaru yang Direpresentasikan di Mockup

Mockup telah diselaraskan dengan implementasi aplikasi aktual:
1. **Terbuka Umum (PTN/PTS, D3–S3)** — tidak lagi terbatas pada akun Polines saja; pendaftaran menerima email publik dengan verifikasi **OTP 6 digit** (`email_service.py`) serta **Lupa Password 3-langkah** bertoken HMAC-SHA256.
2. **12 Master Data Beasiswa BUMN & Swasta** (termasuk **Yayasan DDP S2/S3**, **Dexa Award S1 Akhir/S2**, **CIMB ASEAN**, **BRILiaN**, **Pertamina Sobat Bumi**, **Bakti BCA**, **BCA Finance**, **Djarum Plus**, **BSI Inspirasi**, **KSE**, **CIMB Niaga**, **DataPrint**).
3. **Evaluasi Adaptif**:
   - **Mode Hybrid**: `60%` Kriteria Terstruktur (hingga 9 syarat adaptif termasuk `IPK PTN/PTS`, `Usia Maks`, `Cakupan PTN/PTS`, `Ikatan Dinas`, dan `Proposal Penelitian`) + `40%` Kemiripan Teks (`TF-IDF + Sastrawi + Cosine Similarity`).
   - **Mode Rule-Based (100%)**: untuk program tanpa syarat esai (`Djarum Plus`, `BCA Finance`, `BSI Inspirasi`) tanpa penalti teks.
   - **Ulasan AI Opsional Dual-Mode**: **Cloud LLM (Groq / Gemini)** sebagai mode utama dan **Ollama (`qwen2.5`)** sebagai fallback lokal, tidak memengaruhi skor inti.
4. **Menu Akun Saya & Data Isolation**: Profil Akademik Tersimpan (auto-fill ke simulasi), Ubah Password, dan Riwayat Simulasi Pribadi per `user_id`.

---

## 3. Pembagian Mockup & Tanggung Jawab Tim (Madania & Salma)

Struktur file `scholarai_full_dashboard.figcraft` dibagi ke dalam **3 Halaman (Page)** dan **7 Frame** sesuai kepemilikan fitur masing-masing anggota:

### A. Halaman Bersama (`00 - Design System (Bersama)`)
- **`00_Design_System_SCHOLARAI.png`**: Token warna aktual (`#002D62`, `#FDB813`, `#F8FAFC`), skala tipografi (`Playfair Display` & `Plus Jakarta Sans`), tombol, input D3–S3 & PTN/PTS, badge status, arsitektur pembagian tim, serta preview kartu 12 program aktif.

### B. Bagian **Madania Aldanita** (`madaniaaldanita-blip` — Page `01 - Bagian Madania`)
1. **`M1_Hasil_Simulasi_Hybrid_Breakdown.png`**:
   - Kartu Peringkat #1 dengan breakdown **60% Kriteria Terstruktur + 40% TF-IDF Sastrawi**, 9 indikator checklist adaptif, box **Ulasan AI Evaluator (Cloud LLM Groq/Gemini & Ollama Fallback)**, serta daftar peringkat dari **12 beasiswa** (termasuk program 100% Rule-Based).
2. **`M2_Detail_Katalog_Modal.png`**:
   - Modal Detail & Ketentuan Resmi Beasiswa (status `Tidak Dipantau`, 4 tile metrik IPK/Semester/Batas Gaji/Bantuan Dana, ringkasan syarat + tautan sumber resmi, tombol `Kunjungi Website Resmi` & `Simulasikan Profil Ini`).
3. **`M3_Akun_Saya_dan_Panel_Admin.png`**:
   - **Akun Saya**: Banner status terverifikasi, Form `Profil Akademik Tersimpan` (sinkron ke simulasi), Ubah Password, dan catatan *Data Isolation* Riwayat Pribadi.
   - **Panel Administrator**: 4 kartu statistik (12 Master Beasiswa, Mahasiswa Terdaftar, Total Simulasi, Top #1), tabel CRUD 12 beasiswa, log simulasi mahasiswa, dan modal Tambah/Edit (Min. IPK PTS, Batas Usia, Cakupan PT, Ikatan Dinas, Wajib Proposal, Semester `1–14`).

### C. Bagian **Salma Adinda Aishella** (`salma12-blip` — Page `02 - Bagian Salma`)
1. **`S1_Landing_Page_Publik.png`**:
   - Halaman awal publik (`landing.html`) bertema Deep Navy & Gold: Hero CTA `Coba Simulasi` & `Jelajahi Beasiswa`, statistik dinamis (`12 Program`, `5 Jenjang D3–S3`, `2 Metode`), galeri 3 program rujukan (`Djarum Plus`, `Pertamina Sobat Bumi`, `Bakti BCA`), penjelasan Cara Kerja, dan FAQ.
2. **`S2_Auth_Login_OTP_Reset_Password.png`**:
   - Rangkaian antarmuka autentikasi publik: tab `Masuk Akun` & `Daftar Mahasiswa` (email umum + aturan password min. 2 jenis karakter), modal **Verifikasi OTP 6-Digit** (SMTP + mode demo lokal), dan alur **Lupa Password 3-Langkah**.
3. **`S3_Form_Simulasi_Katalog_Komparasi_TFIDF.png`**:
   - Formulir Profil Mahasiswa (`D3–S3`, `PTN/PTS`, `Usia`, 5 syarat administratif, panel **Proposal Penelitian** untuk S2/S3 & riset DASS, dan draf esai), filter **Cari Beasiswa**, **Komparasi 2 Beasiswa**, serta tab **Eksplorasi TF-IDF Sastrawi** (khusus Administrator).

---

## 4. Cara Regenerasi File FigCraft & Preview PNG

Untuk memperbarui `.figcraft` dan seluruh preview PNG secara otomatis tanpa membuka GUI:
```powershell
python d:\TA\docs\ui-ux\figcraft\build_scholarai_mockups.py
```
File native yang dihasilkan (`scholarai_full_dashboard.figcraft`) dapat langsung dibuka dan diedit manual di aplikasi **FigCraft**.
