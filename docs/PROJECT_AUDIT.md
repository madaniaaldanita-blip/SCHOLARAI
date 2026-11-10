# Audit Proyek Sistem Rekomendasi Beasiswa Polines

Tanggal pemeriksaan: 9 November 2026  
Lokasi proyek: `D:\TA`  
Cakupan: pemeriksaan baca-saja. Kode aplikasi dan isi database tidak diubah. `seed_real_data.py` tidak dijalankan.

## Ringkasan

Aplikasi FastAPI sedang aktif pada `http://127.0.0.1:8000`. Pemeriksaan HTTP mendapatkan status 200 untuk halaman `/` (HTML) dan endpoint `/api/beasiswa` (JSON). Query `SELECT` baca-saja ke MySQL berhasil dan mengembalikan 7 baris beasiswa.

Rekomendasi berbasis aturan, TF-IDF/cosine similarity, dan skor hybrid sudah diimplementasikan dalam kode. Endpoint simulasi tidak dipanggil ulang dalam audit ini; karena itu perhitungan langsung pada audit ini dinilai dari pemeriksaan kode, bukan dari uji permintaan baru. Ollama tidak merespons pemeriksaan endpoint lokal dan perintah `ollama` tidak ditemukan, sehingga feedback AI belum dapat dikonfirmasi berfungsi.

Ada ketidaksesuaian fungsional: API simulasi tidak menyertakan `nominal_bantuan` dan `periode`, tetapi frontend mencoba menampilkan keduanya. Kartu hasil karena itu akan menampilkan tanda `-` untuk nilai tersebut walaupun kolomnya tersedia di database.

## Struktur file

| File/folder | Fungsi atau kondisi |
|---|---|
| `main.py` | FastAPI, route HTML, pembacaan beasiswa dari MySQL, penilaian aturan, similarity, skor hybrid, dan pemanggilan evaluator Ollama. |
| `index.html` | Form profil dan esai, mengirim POST ke `/api/simulasi-rekomendasi`, merender kartu hasil. |
| `database.py` | Engine SQLAlchemy dan dependency sesi MySQL; URL saat ini menggunakan user `root` tanpa password. |
| `seed_real_data.py` | Berisi 7 data beasiswa dan DDL/insert untuk mengisi tabel. Skrip menjalankan `DROP TABLE IF EXISTS beasiswa`, lalu membuat ulang tabel. Tidak dijalankan dalam audit. |
| `text_processing.py` | Pembersihan teks, penghapusan stopword Sastrawi, TF-IDF, dan cosine similarity. |
| `llm_evaluator.py` | POST prompt ke Ollama lokal dengan model `qwen2.5`, batas waktu 15 detik. |
| `docs/PROJECT_AUDIT.md` | Laporan audit ini. |
| `data alumni/`, `__pycache__/` | Direktori ada; isi tidak diaudit secara mendalam karena tidak termasuk komponen runtime yang dibaca aplikasi ini. |
| PDF di root | Beberapa laporan TA; tidak dibaca sebagai bagian audit kode. |
| `ollama` | Ada file kosong bernama `ollama` di root proyek; bukan bukti instalasi Ollama. |

Tidak terlihat file dependency/reproducibility seperti `requirements.txt` atau `pyproject.toml` di root proyek. Paket Python yang dipakai oleh aplikasi (FastAPI, Uvicorn, SQLAlchemy, PyMySQL, Sastrawi, scikit-learn, requests) ditemukan di environment Python aktif. Pandas dan xlrd juga terpasang, walaupun seed versi saat ini tidak mengimpornya.

## Hasil per area

### 1. Struktur dan fungsi file

Lima modul backend memiliki pemisahan peran yang jelas: `main.py` mengorkestrasi API, `database.py` mengelola koneksi, `text_processing.py` menghitung kemiripan, `llm_evaluator.py` menghubungi model lokal, dan `seed_real_data.py` menyiapkan data. `index.html` adalah frontend tunggal.

`seed_real_data.py` bersifat destruktif terhadap tabel `beasiswa`: ketika dijalankan, tabel dihapus dan dibuat kembali. Jangan jalankan pada database yang datanya harus dipertahankan tanpa meninjau prosedur backup/migrasi terlebih dahulu.

### 2. FastAPI dan frontend

**Terverifikasi langsung:** `GET /` menghasilkan HTTP 200 dan `Content-Type: text/html`; body dimulai dengan dokumen HTML proyek. `GET /api/beasiswa` menghasilkan HTTP 200.

Frontend memakai URL relatif `fetch('/api/simulasi-rekomendasi')`, sehingga sesuai jika halaman dibuka dari origin FastAPI yang sama. Memerlukan jaringan internet untuk mengambil Tailwind dari `https://cdn.tailwindcss.com`; tanpa CDN, logika JavaScript tetap ada tetapi styling tidak tersedia.

**Temuan:** Frontend merender `item.nominal_bantuan` dan `item.periode`, namun objek hasil simulasi di `main.py` tidak menambahkan kedua kolom itu. Akibatnya, bagian nominal/periode akan jatuh ke fallback `-`. Endpoint GET `/api/beasiswa` memang mengembalikan kolom tersebut, tetapi frontend tidak menggunakannya.

Frontend membangun HTML memakai `innerHTML` dan memasukkan nilai hasil API langsung ke string HTML. Feedback AI atau data database yang mengandung markup dapat ditafsirkan sebagai HTML/script. Ini perlu ditangani sebelum aplikasi digunakan dengan data yang tidak sepenuhnya dipercaya.

Frontend juga tidak memeriksa `res.ok` atau menampilkan detail error HTTP/backend; respons error JSON dapat terlihat sebagai hasil kosong.

### 3. Koneksi MySQL

`database.py` menghubungkan SQLAlchemy ke `mysql+pymysql://root:@localhost/db_simulasi_beasiswa`. Pada audit ini, koneksi berhasil dan query baca-saja berikut mengembalikan tujuh baris: memilih kolom tabel `beasiswa`, diurutkan berdasarkan `id`. Tidak ada perintah tulis, DDL, atau seed yang dijalankan.

Koneksi memakai akun `root` tanpa password, sesuai komentar konfigurasi XAMPP lokal. Ini praktis untuk lingkungan pengembangan lokal, tetapi tidak sesuai untuk deployment bersama/produksi. Kredensial juga ditulis langsung di source.

### 4. Data beasiswa

Database berisi 7 baris:

1. Beasiswa Djarum Plus
2. Beasiswa Bank Indonesia (GenBI)
3. Beasiswa BCA Finance
4. Beasiswa Karya Salemba Empat (KSE)
5. Beasiswa Tanoto Foundation
6. KIP Kuliah (KIPK)
7. Beasiswa Unggulan

Setiap baris memuat kriteria IPK/semester, batas penghasilan jika ditetapkan, prodi, kata kunci, nominal bantuan, dan periode. Data tersebut berasal dari seed statis. Audit hanya mengonfirmasi isi database yang tersedia, bukan memvalidasi kebenaran terbaru syarat/nominal terhadap penyelenggara beasiswa.

### 5. Content-Based Filtering / aturan terstruktur

Kode menguji empat kondisi: IPK minimum, rentang semester, kecocokan prodi persis, dan penghasilan orang tua. Untuk beasiswa tanpa batas penghasilan (`NULL`), kondisi penghasilan selalu dihitung lolos. Skor terstruktur adalah jumlah kondisi lolos dibagi empat, dikali 100.

Ini berjalan sebagai penilaian aturan terstruktur. `status` kelayakan minimum dan skor rekomendasi merupakan hal berbeda: mahasiswa bisa mendapat sebagian skor meski tidak memenuhi satu atau lebih syarat. Rekomendasi tidak mengeluarkan beasiswa yang gagal; semua baris tetap ditampilkan dan diurutkan.

Rentang semester dan ambang lain berasal dari isi tabel statis dan belum diverifikasi terhadap aturan resmi terkini. Prodi memakai perbandingan teks persis, sehingga variasi penulisan akan dianggap tidak cocok.

### 6. TF-IDF dan Cosine Similarity

`text_processing.py` menurunkan huruf, mengganti karakter selain `a-z`/spasi, menghapus stopword Sastrawi, lalu membuat TF-IDF atas dua dokumen: esai bersih dan gabungan kata kunci beasiswa. Cosine similarity dikembalikan sebagai persentase 0–100. Jika draf kosong atau hasil pembersihan kosong, fungsi mengembalikan 0.

Implementasi memakai unigram default scikit-learn. Sastrawi di sini dipakai untuk stopword removal, bukan stemming. Kemiripan bersifat leksikal: kata/ungkapan relevan yang berbeda bentuk atau sinonim dapat mendapat skor rendah. Tanda baca, angka, dan huruf non-ASCII dihapus sebelum vektorisasi.

### 7. Hybrid Recommendation

`main.py` menggunakan bobot 60% untuk skor terstruktur dan 40% untuk similarity teks:

`score_hybrid = 0.6 × match_terstruktur + 0.4 × score_text_similarity`

Hasil diurutkan menurun berdasarkan skor hybrid. Label `Sangat Direkomendasikan` hanya diberikan bila seluruh kriteria terstruktur lolos dan skor hybrid minimal 75; jika semua syarat lolos tapi skor di bawah 75, labelnya `Lolos Syarat Minimum`. Ambang dan bobot tersebut tertulis langsung di kode, belum dikonfigurasi dari database.

### 8. Ollama / evaluasi esai

`llm_evaluator.py` mengirim POST ke `http://localhost:11434/api/generate`, meminta model `qwen2.5`, dengan `stream: false` dan timeout 15 detik. Fungsi mengembalikan pesan fallback jika terjadi exception atau status HTTP bukan 200.

**Status saat audit:** pemeriksaan endpoint `http://localhost:11434/api/tags` mengalami timeout dan perintah `ollama` tidak tersedia di PATH. Ini konsisten dengan informasi sebelumnya bahwa Ollama belum diunduh. Jadi integrasi kode ada, tetapi layanan/model lokal belum tersedia dan feedback AI belum berfungsi terverifikasi.

Di endpoint simulasi, evaluator hanya dipanggil untuk satu beasiswa peringkat pertama, serta hanya bila esai berisi teks dan skor terstruktur peringkat pertama tepat 100. Beasiswa lain tidak diberi feedback. Jika Ollama belum aktif, permintaan dapat menunggu hingga batas timeout 15 detik sebelum mengembalikan pesan offline.

## Status fitur

| Fitur | Status audit |
|---|---|
| FastAPI berjalan | Berfungsi pada saat audit; HTTP GET `/` dan `/api/beasiswa` mendapat 200. |
| Frontend dilayani FastAPI | Berfungsi; route `/` mengembalikan HTML. |
| Pembacaan database | Berfungsi; SELECT baca-saja sukses, 7 row. |
| Data beasiswa | Tersedia; 7 row terkonfirmasi. |
| Evaluasi aturan terstruktur | Implementasi ada; belum dieksekusi ulang melalui POST dalam audit ini. |
| TF-IDF/cosine similarity | Implementasi ada; belum dieksekusi ulang melalui POST dalam audit ini. |
| Skor hybrid dan pengurutan | Implementasi ada; belum dieksekusi ulang melalui POST dalam audit ini. |
| Umpan balik Ollama | Belum berfungsi terverifikasi; endpoint lokal timeout dan perintah tidak tersedia. |
| Nominal/periode pada kartu frontend | Belum berfungsi sesuai harapan; hasil POST tidak menyertakan field ini. |

## Prioritas pekerjaan berikutnya

1. Tambahkan `nominal_bantuan` dan `periode` ke objek rekomendasi POST, atau ubah frontend agar mengambil/mengaitkan data tersebut dari endpoint beasiswa.
2. Tangani teks yang dimasukkan ke `innerHTML` dengan rendering aman agar feedback/data tidak ditafsirkan sebagai markup.
3. Tambahkan penanganan status error HTTP di frontend agar kegagalan database atau backend terlihat jelas.
4. Putuskan perilaku rekomendasi untuk mahasiswa yang tidak memenuhi syarat minimum: tetap tampil sebagai peringkat parsial atau dikeluarkan dari rekomendasi.
5. Jika feedback AI diperlukan, instal dan jalankan Ollama serta model `qwen2.5`, kemudian verifikasi respons nyata. Pertimbangkan membatasi waktu tunggu dan menjelaskan bahwa feedback hanya dibuat untuk peringkat pertama.
6. Buat daftar dependency yang terkunci versinya dan pindahkan konfigurasi database dari source code ke konfigurasi environment.
7. Validasi kriteria dan nominal beasiswa terhadap sumber resmi, serta tambahkan mekanisme pembaruan data yang tidak menghapus tabel secara tidak sengaja.

## Batas pemeriksaan

Audit ini memeriksa source code, meminta halaman dan endpoint GET lokal, menjalankan query database SELECT saja, memeriksa paket Python yang sudah terpasang, serta mencoba endpoint tags Ollama dengan timeout pendek. Audit tidak menjalankan POST simulasi, tidak menjalankan seed, tidak mengubah data database, tidak menginstal paket, dan tidak memeriksa kebenaran eksternal data beasiswa.
