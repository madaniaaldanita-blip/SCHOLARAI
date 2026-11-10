# GEMINI.md — SCHOLARAI

## IDENTITAS PROYEK
Nama: SCHOLARAI
Lokasi: D:\TA
Tujuan: Sistem Simulasi Rekomendasi Beasiswa Swasta dan BUMN Berbasis Hybrid Content-Based Filtering dan Text Similarity.

## KONTEKS
Baca dokumen berikut sebelum mengerjakan:
1. docs/PROJECT_SPEC.md — spesifikasi dan kebutuhan sistem.
2. docs/PROJECT_AUDIT.md — hasil audit proyek.
3. docs/PROGRESS.md — progres terakhir.

Jangan mengulang audit yang sudah tersedia jika belum ada perubahan yang memerlukannya.

## TEKNOLOGI
- Backend: Python + FastAPI.
- Frontend: HTML + Tailwind CSS + JavaScript.
- Database: MySQL.
- ORM: SQLAlchemy + PyMySQL.
- Algoritma: TF-IDF + Cosine Similarity + Sastrawi.
- Bobot hybrid: 60% terstruktur + 40% similarity.

Pertahankan teknologi dan implementasi yang sudah berjalan.

## ATURAN PENGEMBANGAN
1. Gunakan kode compact, efisien, dan mudah dipahami.
2. Hindari duplikasi, abstraksi, dan file yang tidak diperlukan.
3. Gunakan kembali fungsi dan komponen yang sudah tersedia.
4. Jangan menampilkan seluruh isi kode dalam laporan.
5. Berikan penjelasan singkat dalam Bahasa Indonesia.
6. Jangan menambah fitur di luar spesifikasi tanpa persetujuan.
7. Jangan mengganti framework tanpa alasan dan persetujuan.
8. Jangan mengaktifkan Ollama tanpa persetujuan.
9. Jangan melakukan refactor besar tanpa alasan.
10. Tetap prioritaskan keamanan, validasi, dan keterbacaan.

## KEAMANAN DAN PERLINDUNGAN DATA
- Jangan menjalankan DROP TABLE atau seed destruktif.
- Jangan menghapus database atau data proyek.
- Jangan mengubah file penting tanpa memeriksa dampaknya.
- Jangan menampilkan atau membocorkan isi .env.
- Jangan mengubah kredensial tanpa persetujuan.
- Jangan menjalankan perintah destruktif tanpa persetujuan.

## CARA BEKERJA
1. Periksa progres terakhir.
2. Kerjakan satu tahap dalam satu waktu.
3. Periksa kode yang berkaitan sebelum mengubahnya.
4. Uji perubahan yang dibuat.
5. Catat progres ke docs/PROGRESS.md.
6. Catat pengujian ke docs/TESTING_REPORT.md.
7. Jangan mengklaim pengujian berhasil jika belum dijalankan.

## FORMAT LAPORAN
Laporkan secara ringkas:
- Status.
- Fitur yang dikerjakan.
- File yang berubah.
- Hasil pengujian.
- Kendala.
- Langkah berikutnya.

## PRINSIP UTAMA
SCHOLARAI harus lengkap secara fungsi, sederhana secara implementasi, aman, konsisten, dan hemat token AI.

