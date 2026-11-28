# Run-sheet Bimbingan SCHOLARAI

Durasi target: 10 menit  ·  Tanggal: 17 November 2026

## Persiapan (sebelum masuk ruangan)

- [ ] Server jalan: `python -m uvicorn main:app --host 127.0.0.1 --port 8000` (cek `http://127.0.0.1:8000` → 200)
- [ ] MySQL XAMPP aktif; kalau mati, sistem otomatis pakai SQLite `scholarai.db` (tetap bisa demo)
- [ ] Ollama **aktif**: ikon tray hidup, lalu warm-up `ollama run qwen2.5 "halo"` tepat sebelum demo
  (respons 10–12 detik; timeout aplikasi 30 detik). Kalau mati, sistem tetap jalan dengan pesan fallback
- [ ] Siapkan tab browser: `http://127.0.0.1:8000`, file drawio, dokumen di `docs/`
- [ ] Screenshot cadangan tiap layar (antisipasi server/database bermasalah)

Akun demo:

| Peran | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Mahasiswa | `3.34.24.0.12` | `mhs123` |

## Alur presentasi

### 0:00–1:00 — Pembuka (masalah, bukan fitur)

> "Saya membuat sistem simulasi pemilihan beasiswa untuk mahasiswa Polines. Masalahnya, mahasiswa sering
> salah memilih beasiswa karena tidak tahu syarat mana yang belum terpenuhi dan bagaimana menyesuaikan esai.
> Sistem ini menilai kesesuaian syarat formal dan relevansi esai, lalu memberi rekomendasi berperingkat."

### 1:00–4:00 — Demo alur mahasiswa

1. Buka `http://127.0.0.1:8000` → tunjukkan landing page sebentar → masuk `/app`.
2. Login mahasiswa `3.34.24.0.12` / `mhs123`.
3. Isi simulasi dengan data uji berikut:

| Field | Nilai |
|---|---|
| Nama | Madania Aldanita |
| Program Studi | D4 Teknik Informatika |
| Jenis Perguruan Tinggi | PTN |
| Usia | 20 tahun |
| IPK | 3.20 |
| Semester | 4 |
| Sedang Terima Beasiswa Lain | Tidak (Bebas beasiswa lain) |
| Punya SKTM / Prasejahtera | Ya |
| Aktif Berorganisasi | Ya |
| Sertifikat Prestasi Nas./Internas. | Tidak |
| Draf esai | "Saya ingin berkontribusi bagi masyarakat melalui komunitas sosial. Latar belakang ekonomi keluarga saya membuat saya termotivasi belajar dan meraih prestasi. Saya percaya semangat kebangsaan dan kontribusi nyata dapat membangun masyarakat yang lebih baik." |

4. Hasil yang diharapkan: **Djarum Plus #1 (100,0 — 100% Rule-Based, tanpa tes esai)**, disusul **GenBI #2 (skor hybrid 80,84 — Sangat Direkomendasikan**, match terstruktur 100%, similarity esai 52,10%) dan **KSE #3 (67,92 — Beasiswa Direkomendasikan)**. Ketiganya memenuhi seluruh syarat terstruktur karena kriteria ekonomi GenBI/KSE dievaluasi via SKTM, bukan plafon gaji fiktif; sedangkan BCA Finance dan program lain yang tidak cocok menampilkan alasan transparan tiap syarat beserta rumus perhitungannya.
5. Kolom **Umpan Balik Esai** terisi ulasan AI Ollama Qwen 2.5 pada peringkat teratas ber-esai yang lolos semua syarat (bukan teks fallback).
6. Buka tab Riwayat → tunjukkan snapshot hasil tersimpan yang terisolasi per akun mahasiswa.

Kalau ditanya ulasan AI:
> "Ollama Qwen 2.5 berjalan lokal dan hanya dipanggil untuk kandidat ber-esai teratas yang lolos seluruh kriteria.
> Kalau layanan mati, sistem menampilkan pesan fallback dan simulasi tetap berhasil."

### 4:00–7:00 — Demo admin + artefak

1. Logout → login `admin` / `admin123` → Panel Admin terbuka otomatis.
2. Jelaskan empat kartu statistik: total beasiswa, mahasiswa, simulasi, dan top rekomendasi #1
   (dihitung dari riwayat, bukan angka statis).
3. Tunjukkan tabel master beasiswa: kolom kata kunci esai, pencarian, tombol tambah, aksi edit/hapus.
   Poin kunci: perubahan master langsung dipakai simulasi berikutnya, sedangkan riwayat lama tetap
   valid karena disimpan sebagai snapshot JSON.
4. Tunjukkan log riwayat: 50 simulasi terakhir, termasuk simulasi tanpa login (publik).
5. Buka tab TF-IDF → pipeline Stopword Removal + Stemmer dan daftar kata kunci per beasiswa.
   Sambungkan dengan `docs/KEYWORDS_SOURCE.md` (kutipan + URL resmi).
6. Tunjukkan `docs/diagrams/SCHOLARAI_Diagrams.drawio`: arsitektur, ERD, flowchart, use case.
7. Sebut bukti RBAC: akun mahasiswa ke endpoint admin → 403; tanpa login → 401.

### 7:00–9:00 — Dua keputusan desain

**Bobot 60:40**
> "Kriteria terstruktur dominan karena esai tidak boleh meloloskan yang gagal syarat; 40% cukup untuk
> membedakan kandidat yang sama-sama lolos. Kandidat 4/4 butuh relevansi esai minimal 37,5% untuk status
> Sangat Direkomendasikan, jadi esai generik tidak otomatis dapat predikat tertinggi."

**Kata kunci dan stemming**
> "Kata kunci dikurasi dari halaman resmi penyelenggara dan dicatat sumbernya. Preprocessing ditambah
> stemming Sastrawi agar 'berprestasi' dan 'prestasi' dianggap sama."
>
> Bukti: `docs/KEYWORDS_VALIDATION.md` — P2 naik dari 71,10 menjadi 79,58 (rekaman historis sebelum audit kriteria).

**Kriteria terstruktur yang sudah diaudit**
> "Semua kriteria IPK (termasuk pembeda PTN 3.30 vs PTS 3.50 di BCA Finance), semester, jenjang D3/D4, jenis PT (KSE khusus PTN), batas usia (GenBI 22 thn D3 / 23 thn D4; Unggulan 22 thn), bebas beasiswa lain, SKTM, organisasi, dan sertifikat prestasi dicek ke sumber resmi (`docs/CRITERIA_SOURCE.md`). Input penghasilan orang tua dihapus dari UI karena mayoritas penyelenggara memakai SKTM alih-alih angka plafon gaji. Hasilnya: Djarum/BCA/KSE/Unggulan hanya untuk D4/S1, KIPK hanya semester 1 untuk calon mahasiswa, dan Tanoto dikeluarkan karena hanya 10 kampus mitra."

### 9:00–10:00 — Batasan jujur + pertanyaan ke dosen

Sebutkan:
- belum ada evaluasi akurasi terhadap ground truth (baru uji fungsional + studi kasus)
- data master 12 beasiswa BUMN, Swasta, dan Pemerintah (Tanoto dikeluarkan karena Polines bukan kampus mitra)
- validasi kata kunci dan kriteria belum dikonfirmasi resmi oleh penyelenggara
- admin belum bisa mengelola akun mahasiswa
- mahasiswa D3 aktif kini dapat menjangkau GenBI, Pertamina Sobat Bumi (D3 smt 2–4), dan DataPrint; program khusus D4/S1 atau S1 non-vokasi (Bakti BCA) tertolak dengan alasan transparan

Pertanyaan:
1. Untuk Bab 4, cukup uji fungsional + studi kasus, atau perlu uji akurasi (mis. Precision@k)?
2. Apakah cakupan 12 data beasiswa BUMN & Swasta ini sudah memadai?
3. Ollama/LLM ditulis sebagai fitur opsional atau di luar batasan masalah?

## Pertanyaan yang mungkin muncul

**"Kenapa skor profil di laporan turun dari 71,37?"**
> "Karena kata kunci 'pengembangan perangkat lunak' dihapus — kata itu tidak ada di halaman resmi Djarum.
> Peringkat #1 tetap Djarum; penurunannya konsekuensi validasi kata kunci dan sudah didokumentasikan."

**"Kenapa mahasiswa D3 jarang dapat rekomendasi?"**
> "Karena hampir semua beasiswa target (Djarum, BCA Finance, KSE, Unggulan) mensyaratkan D4/S1, dan KIPK
> hanya untuk calon mahasiswa semester 1. Untuk D3 semester 3–6, yang tersisa GenBI. Ini sudah dicek ke
> sumber resmi dan dicatat di `docs/CRITERIA_SOURCE.md` — sistem tidak memaksakan hasil agar terlihat banyak."

**"Kenapa Tanoto tidak ada lagi?"**
> "TELADAN hanya untuk 10 kampus mitra, Polines tidak termasuk. Supaya rekomendasi tidak menyesatkan,
> data itu dikeluarkan dari master."

**"Kenapa 'Tidak Lolos' bisa tampil di atas 'Lolos'?"**
> "Urutan memakai skor hybrid, sedangkan status adalah gate terpisah. Kandidat 3/4 bisa punya skor lebih
> tinggi dari 4/4 dengan esai lemah. Statusnya tetap Tidak Lolos. Kalau dianggap membingungkan, tampilan
> bisa diurutkan per kelompok status."

**"Apakah kata kunci diambil otomatis dari web?"**
> "Tidak. Kata kunci dikurasi sekali dari halaman resmi, lalu disimpan sebagai master data yang bisa
> diperbarui admin. Pengambilan otomatis saat runtime sengaja dihindari agar hasil tidak berubah-ubah."

**"Apakah 60:40 berasal dari literatur?"**
> "Tidak ada standar baku untuk angka itu. Bobot adalah parameter desain yang merefleksikan prioritas
> syarat formal. Uji sensitivitas 0,30–0,70 pada tiga profil uji menunjukkan peringkat pertama stabil,
> tetapi status dapat berubah di sekitar ambang 75. Karena itu 60:40 tetap baseline, bukan bobot optimal."

## Yang jangan dikatakan

- "60:40 sudah terbukti optimal"
- "Kata kunci otomatis dari website"
- "Sistem sudah teruji akurasinya"
- Menjanjikan scraping otomatis

## Artefak yang dibawa

- `docs/diagrams/SCHOLARAI_Diagrams.drawio`
- `docs/KEYWORDS_SOURCE.md`
- `docs/CRITERIA_SOURCE.md`
- `docs/KEYWORDS_VALIDATION.md`
- `docs/TESTING_REPORT.md`
- `docs/PROGRESS.md`
