# Rencana & Pembagian Tugas Revisi Web + TA SCHOLARAI (Madania & Salma)

**Acuan Utama:**
1. Hasil bimbingan akademik 14 Desember 2026 ([Transkrip_Bimbingan_14Des2026.md](file:///d:/TA/docs/Transkrip_Bimbingan_14Des2026.md))
2. Kondisi kode terbaru pasca-pull commit `cc662b6` (`2026-12-21`)
3. Evaluasi 4 metode & metrik Python ([EVALUASI_4_METODE_BAB_IV_MADANIA.md](file:///d:/TA/docs/EVALUASI_4_METODE_BAB_IV_MADANIA.md))

> **Tujuan Dokumen Ini:** Menjadi spesifikasi **tunggal yang mengikat** bagi Madania, Salma, dan asisten AI masing-masing agar tidak terjadi tumpang-tindih file, perbedaan penafsiran, maupun penambahan fitur di luar ruang lingkup bimbingan.

---

## 1. Status Revisi yang SUDAH Selesai (Jangan Diubah Lagi)

Bagian berikut sudah selesai dikerjakan di commit sebelumnya (`1234e5d`, `e341e51`, `cc662b6`) maupun pekerjaan evaluasi lokal, sehingga **tidak perlu dikerjakan ulang**:

1. **Tampilan Skor Utama `X/Y` Syarat Terpenuhi** (`cc662b6`): Kartu Peringkat #1, daftar Peringkat Lainnya, tabel Riwayat Simulasi Saya, dan Detail Riwayat di [index.html](file:///d:/TA/index.html) sudah menampilkan rasio `X/Y` (`X terpenuhi dari Y syarat`) sebagai angka utama, bukan persentase mentah `61%`.
2. **Pemisahan Proposal Penelitian dari TF-IDF & Format AI Terstruktur** (`cc662b6`): [recommendation_service.py](file:///d:/TA/services/recommendation_service.py) memisahkan `draf_esai` (untuk TF-IDF 40%) dari `ringkasan_proposal` (kriteria terstruktur + AI), dan [llm_evaluator.py](file:///d:/TA/llm_evaluator.py) menampilkan ulasan terstruktur (*Sudah Baik*, *Bagian yang Perlu Diubah*, *Saran Kalimat Pengganti*, *Kesesuaian Tema Proposal*).
3. **Penghilangan Angka Ambang Internal `(>= 75%)` dari Pesan Saran Web**: Teks saran di [recommendation_service.py](file:///d:/TA/services/recommendation_service.py#L368) sudah bersih tanpa menyebut angka ambang `>= 75%`.
4. **Eksperimen 4 Metode & Metrik Kinerja Python (Bagian Madania)**: Skrip [build_dataset.py](file:///d:/TA/evaluation/build_dataset.py), [evaluate_methods.py](file:///d:/TA/evaluation/evaluate_methods.py), dan [plot_charts.py](file:///d:/TA/evaluation/plot_charts.py) sudah tersedia beserta grafik dan pembahasan Bab IV (*hanya perlu re-run verifikasi akhir setelah `cc662b6`, lihat `REV-M4`*).

---

## 2. Peta Kepemilikan File & Baris (Anti-Konflik Git)

Setiap anggota **hanya boleh menyunting file/blok yang menjadi haknya** di bawah ini:

| Anggota | File & Blok Tanggung Jawab | Dilarang Mengubah |
| :--- | :--- | :--- |
| **Salma (`salma12-blip`)** | • [landing.html](file:///d:/TA/landing.html) (baris `784`, `790`, `901`, `909–914`)<br>• [index.html](file:///d:/TA/index.html) **khusus blok**: Input Proposal (`294`, `298`, `2341`), Tombol Katalog (`597`), Tab TF-IDF (`655–688`)<br>• [main.py](file:///d:/TA/main.py) (baris `5–15` komentar catatan jika perlu diselaraskan) | • Blok hasil simulasi kanan `index.html` (`170–185`, `350–490`, `2615–2640`)<br>• Folder `evaluation/` & `docs/EVALUASI_*`<br>• `services/recommendation_service.py` logika bobot `60:40` |
| **Madania (`madaniaaldanita-blip`)** | • [index.html](file:///d:/TA/index.html) **khusus blok**: Banner/info Tab Simulasi (`170–182`, `355–360`), Blok Hasil Kanan & Banner Tanpa Kecocokan (`380–485`, `2615–2640`)<br>• [evaluation/evaluate_methods.py](file:///d:/TA/evaluation/evaluate_methods.py) & output `evaluation/*`<br>• [docs/EVALUASI_4_METODE_BAB_IV_MADANIA.md](file:///d:/TA/docs/EVALUASI_4_METODE_BAB_IV_MADANIA.md), [TESTING_REPORT.md](file:///d:/TA/docs/TESTING_REPORT.md), [PROGRESS.md](file:///d:/TA/docs/PROGRESS.md) | • `landing.html`<br>• Tab Katalog, Tab TF-IDF, dan JS input proposal `index.html`<br>• Prompt AI di `llm_evaluator.py` |

---

## 3. Rincian Tugas Salma (`REV-S1` s.d. `REV-S4`) — Total 4 Item Web

### `REV-S1` — Perbaiki Istilah "Pemerintah" & Penegasan Batasan Masalah di `landing.html`
- **Target File:** [landing.html](file:///d:/TA/landing.html)
- **Mengacu Transkrip:** Menit `16:13–17:55` (*Batasan Masalah: fokus BUMN & Swasta mahasiswa aktif, tidak memasukkan LPDP dan KIP-K*).
- **Perubahan Eksak:**
  1. **Baris `790` (seksi Galeri/Katalog):**
     - **Sebelum:** `Katalog diambil dari master data aplikasi, mencakup program pemerintah, yayasan, dan perusahaan. Status pendaftaran tidak dipantau real-time.`
     - **Sesudah:** `Katalog diambil dari master data aplikasi yang dikurasi manual oleh admin, mencakup program BUMN, yayasan, dan perusahaan swasta untuk mahasiswa aktif. Status pendaftaran tidak dipantau real-time.`
  2. **Baris `912` (FAQ: *"Apa saja beasiswa yang tersedia di katalog?"*):**
     - **Sebelum:** `Daftar dan jumlah program diambil langsung dari <strong>master data server</strong>, sehingga dapat berubah ketika pengelola memperbarui katalog. Program untuk calon mahasiswa ditandai sebagai referensi dan tidak masuk peringkat simulasi mahasiswa aktif. Status buka/tutup tidak dipantau real-time.`
     - **Sesudah:** Tambahkan kalimat di akhir paragraf: ` Fokus katalog adalah beasiswa BUMN dan swasta untuk mahasiswa aktif; beasiswa pemerintah umum berskema APBN seperti LPDP dan KIP-K berada di luar batasan simulasi sistem.`
  3. **Baris `784` (`hero-note`) & Baris `901` (FAQ `Content-Based Similarity`):**
     - **Baris `784` Sebelum:** `TF-IDF mengukur kemiripan kata pada esai atau ringkasan proposal, bukan prediksi kelolosan.`
     - **Baris `784` Sesudah:** `TF-IDF mengukur kemiripan kata pada draf esai, bukan prediksi kelolosan.` *(menyelaraskan dengan `cc662b6` yang memisahkan proposal dari TF-IDF)*.
     - **Baris `901` Sebelum:** `...analisis kemiripan draf esai atau ringkasan proposal terhadap kata kunci karakteristik beasiswa menggunakan TF-IDF Sastrawi dan Cosine Similarity.`
     - **Baris `901` Sesudah:** `...analisis kemiripan draf esai terhadap kata kunci karakteristik beasiswa menggunakan TF-IDF Sastrawi dan Cosine Similarity, sedangkan tema proposal penelitian dievaluasi terpisah pada kriteria terstruktur dan ulasan AI.`

### `REV-S2` — Hapus Label `"KIP"` pada Tombol Pilihan Cepat Katalog (`index.html`)
- **Target File:** [index.html](file:///d:/TA/index.html#L597)
- **Mengacu Transkrip:** Menit `16:45–17:55` (*KIP-K tidak masuk dalam cakupan simulasi mahasiswa aktif*).
- **Perubahan Eksak:**
  - **Baris `597` (`#quick-tag-afirmasi`):**
    - **Sebelum:** `<button onclick="setQuickCategory('afirmasi')" id="quick-tag-afirmasi" ...>Bantuan KIP/Afirmasi</button>`
    - **Sesudah:** `<button onclick="setQuickCategory('afirmasi')" id="quick-tag-afirmasi" ...>Afirmasi / Keringanan UKT</button>`
  - **Larangan:** Jangan mengubah fungsi `setQuickCategory('afirmasi')` ataupun value `<option value="afirmasi">`.

### `REV-S3` — Sinkronkan Kebijakan Proposal `S1/S2/S3` (DASS) & Perbaiki Label Input Proposal (`index.html` & `main.py`)
- **Target File:** [index.html](file:///d:/TA/index.html#L294-L298), [index.html](file:///d:/TA/index.html#L2341), dan [main.py](file:///d:/TA/main.py#L5-L10)
- **Temuan Konflik Internal Pasca-`cc662b6`:**
  - Commit `cc662b6` mengubah `index.html:2341` menjadi `supportsProposal = (prodi === 'S2' || prodi === 'S3')`.
  - Padahal pada [main.py](file:///d:/TA/main.py#L245-L263), **Dexa Award Science Scholarship (DASS)** memiliki `prodi_diizinkan = "Semua Program Studi (S1/S2)"` dan `wajib_proposal_penelitian = True`, sehingga mahasiswa `S1` yang berhak memilih DASS menjadi terblokir karena kolom proposal disembunyikan.
  - Selain itu, label di `index.html:294` dan `298` masih tertulis `"untuk uji kecocokan TF-IDF"` padahal di `cc662b6` proposal sudah dipisahkan dari TF-IDF.
- **Keputusan Terkunci & Perubahan Eksak:**
  1. **Baris `2341` ([index.html](file:///d:/TA/index.html#L2341)):** Kembalikan agar jenjang `S1`, `S2`, dan `S3` tetap dapat membuka input proposal:
     - `const supportsProposal = (prodi === 'S1' || prodi === 'S2' || prodi === 'S3');`
  2. **Baris `294` & `298` ([index.html](file:///d:/TA/index.html#L294-L298)):**
     - **Baris `294` Sebelum:** `<span class="font-normal text-slate-400">(Untuk uji kecocokan TF-IDF)</span>`
     - **Baris `294` Sesudah:** `<span class="font-normal text-slate-400">(Evaluasi syarat tema resmi &amp; AI — jenjang S1/S2 DASS &amp; S2/S3 DDP)</span>`
     - **Baris `298` Sebelum:** `Belum diisi — tuliskan judul/tema proposal untuk uji kecocokan TF-IDF.`
     - **Baris `298` Sesudah:** `Belum diisi — tuliskan judul/tema proposal untuk evaluasi kesesuaian tema beasiswa.`
  3. **Baris `5–8` ([main.py](file:///d:/TA/main.py#L5-L8)):** Perbarui komentar docstring dari `khusus untuk jenjang S2 dan S3` menjadi `untuk jenjang S1, S2, dan S3 (mendukung DASS S1/S2 serta DDP S2/S3)`.

### `REV-S4` — Lengkapi Penjelasan *Stopword Removal* & Bobot `60% : 40%` di Tab TF-IDF (`index.html`)
- **Target File:** [index.html](file:///d:/TA/index.html#L661-L688)
- **Mengacu Transkrip:** Menit `01:54–03:00` (*pertanyaan preprocessing Sastrawi: stemming & penghapusan kata sambung "yang", "dan"*) dan menit `05:35–06:21` (*dasar bobot 60% terstruktur vs 40% kesamaan teks*).
- **Perubahan Eksak:**
  1. Pada kartu **`Sastrawi Stemmer Pipeline`** (sekitar baris `667–672`), tambahkan 1 baris di dalam kotak contoh:
     - `<div><strong>Stopword Removal:</strong> kata sambung ("yang", "dan", "untuk", "di") dihapus sebelum pembobotan</div>`
  2. Pada kartu **`Vektorisasi & Cosine Similarity`** (baris `682–685`), perbarui teks menjadi:
     - `<div><strong>Mode Hybrid (Beasiswa Wajib Esai):</strong> 60% Kriteria Terstruktur (prioritas utama syarat administratif wajib) + 40% Text Similarity TF-IDF draf esai</div>`
     - `<div><strong>Mode Rule-Based (Tanpa Esai):</strong> 100% evaluasi langsung dari kriteria administratif resmi tanpa penalti teks</div>`
- **Larangan:** Jangan mengubah fungsi di [text_processing.py](file:///d:/TA/text_processing.py) atau menambah form uji TF-IDF baru.

---

## 4. Rincian Tugas Madania (`REV-M1` s.d. `REV-M4`) — Total 4 Item Web + Evaluasi

### `REV-M1` — Tegaskan Sumber Data "Kurasi Manual Basis Data" & Batasan Masalah di Tab Simulasi (`index.html`)
- **Target File:** [index.html](file:///d:/TA/index.html#L179-L181) dan [index.html](file:///d:/TA/index.html#L358-L360)
- **Mengacu Transkrip:** Menit `09:20–11:30` (*dosen menekankan kejelasan bahwa data dimasukkan manual ke database, bukan crawling web resmi*) dan menit `16:13–17:55` (*cakupan 12 beasiswa BUMN & Swasta*).
- **Perubahan Eksak:**
  1. Pada deskripsi hero Tab Simulasi (**baris `179–181`**), tambahkan kalimat penjelas di akhir paragraf:
     - ` Data syarat berasal dari 12 beasiswa BUMN dan swasta yang dikurasi manual oleh admin ke basis data sistem (bukan crawling otomatis dan tidak mencakup LPDP/KIP-K).`
  2. Tidak perlu mengubah struktur tata letak banner atau form kiri.

### `REV-M2` — Tambahkan Keterangan Arti Rasio `X/Y` di Kotak Transparansi Hasil (`index.html`)
- **Target File:** [index.html](file:///d:/TA/index.html#L473-L490) (`#resTopTransparencyBox`)
- **Mengacu Transkrip:** Menit `19:02–21:38` (*penegasan bahwa hasil sistem menunjukkan tingkat kesesuaian profil terhadap syarat dan kata kunci, bukan jaminan kepastian diterima*).
- **Perubahan Eksak:**
  - Di bagian bawah dalam `#resTopTransparencyBox` (setelah `<div id="resTopCriteriaChips"></div>`), tambahkan elemen catatan ringkas:
    ```html
    <p class="text-[11px] text-slate-500 pt-2 border-t border-slate-200/70">
      <strong>Catatan Hasil:</strong> Rasio syarat (X/Y) menunjukkan kecocokan profil terhadap syarat resmi basis data, bukan jaminan kepastian diterima oleh penyelenggara.
    </p>
    ```
- **Larangan:** Jangan mengubah id `#resTopHybrid`, `#resTopScoreLabel`, `#resTopTfidf`, atau format `X/Y` yang sudah dibuat pada `cc662b6`.

### `REV-M3` — Tambahkan Banner Peringatan Jika Semua Beasiswa Tidak Memenuhi Syarat (`index.html`)
- **Target File:** [index.html](file:///d:/TA/index.html#L384) dan fungsi `renderSimulasiResults(data)` ([index.html](file:///d:/TA/index.html#L2615-L2630))
- **Mengacu Transkrip:** Menit `08:11–09:20` & `11:31–12:10` (*pengujian demo saat IPK mahasiswa = 2,0 tidak memenuhi minimal IPK beasiswa*).
- **Perubahan Eksak:**
  1. Tepat di baris pertama di dalam `#resultsContainer` (sebelum komentar `<!-- Top 1 Recommendation Spotlight Card -->` di baris `384`), sisipkan banner tersembunyi `#resNoMatchBanner`:
     ```html
     <div id="resNoMatchBanner" class="hidden rounded-2xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-950 flex items-start gap-3">
       <i class="fa-solid fa-triangle-exclamation text-amber-600 mt-0.5 text-sm"></i>
       <div>
         <strong class="block font-bold">Belum Ada Beasiswa yang Memenuhi 100% Syarat Wajib</strong>
         <span>Profil saat ini belum memenuhi seluruh kriteria administratif dari 12 beasiswa di basis data. Daftar di bawah ditampilkan berurutan berdasarkan kesesuaian terdekat agar syarat yang kurang dapat langsung terlihat.</span>
       </div>
     </div>
     ```
  2. Di awal `renderSimulationUI(data)` (sekitar baris `2613`):
     - Hitung `const hasAnyEligible = Array.isArray(data.list) && data.list.some(item => isStatusDirekomendasikan(item.status));`
     - Tampilkan `#resNoMatchBanner` jika `!hasAnyEligible`, dan tambahkan class `hidden` jika `hasAnyEligible`.
- **Larangan:** Jangan menghapus kartu Peringkat #1 maupun daftar peringkat lainnya; jangan ubah aturan sorting di [recommendation_service.py](file:///d:/TA/services/recommendation_service.py).

### `REV-M4` — Re-Run Evaluasi 4 Metode Pasca-`cc662b6` & Sinkronisasi Laporan (`evaluation/` & `docs/`)
- **Target File:** [evaluation/evaluate_methods.py](file:///d:/TA/evaluation/evaluate_methods.py), [evaluation/plot_charts.py](file:///d:/TA/evaluation/plot_charts.py), [EVALUASI_4_METODE_BAB_IV_MADANIA.md](file:///d:/TA/docs/EVALUASI_4_METODE_BAB_IV_MADANIA.md), [TESTING_REPORT.md](file:///d:/TA/docs/TESTING_REPORT.md), [PROGRESS.md](file:///d:/TA/docs/PROGRESS.md)
- **Alasan Teknis:** Commit `cc662b6` mengubah `proses_rekomendasi_hybrid()` sehingga `ringkasan_proposal` tidak lagi digabung ke `teks_untuk_tf_idf` (`services/recommendation_service.py:331`). Skrip eksperimen Python **wajib dijalankan ulang** agar seluruh angka metrik (`Confusion Matrix`, `Accuracy`, `Precision`, `Recall`, `F1-Score`, `Precision@K`, `Recall@K`, `MAE`, `RMSE`, `Latensi`, `Diversity`) pada naskah Bab IV 100% akurat terhadap kode produksi terbaru.
- **Keputusan Terkunci Ambang Predikat:**
  - Pertahankan aturan backend `hybrid_score >= 75` pada [recommendation_service.py](file:///d:/TA/services/recommendation_service.py#L354) agar tidak mengubah perilaku aplikasi tanpa kesepakatan terpisah.
  - Catat hasil perbandingan kalibrasi (`>= 75%` vs `>= 68%`) hanya di dokumen evaluasi & Bab IV/Bab V.

---

## 5. Aturan Ketat Anti-Ambigu & Anti-Improvisasi (Untuk AI & Tim)

1. **Dilarang Menambah Fitur di Luar Daftar 8 Item (`REV-S1..S4` dan `REV-M1..M4`)** — Tidak ada *crawling* otomatis, tidak ada penambahan data LPDP/KIP-K, tidak ada model ML *supervised/training*, tidak ada perubahan bobot `60:40`.
2. **Dilarang Mengubah Kontrak API & Database** — Nama field di `models/beasiswa.py`, `routers/*.py`, dan payload JSON `/api/simulasi-rekomendasi` tetap dipertahankan.
3. **Urutan Eksekusi Disarankan (Mencegah Merge Conflict di `index.html`):**
   - **Tahap 1 (Salma):** Kerjakan `REV-S1` -> `REV-S2` -> `REV-S3` -> `REV-S4`, uji `py_compile` + `unittest`, lalu `git push`.
   - **Tahap 2 (Madania):** `git pull`, kerjakan `REV-M1` -> `REV-M2` -> `REV-M3` -> `REV-M4` (termasuk re-run `evaluate_methods.py` + `plot_charts.py` + `unittest`), catat di `TESTING_REPORT.md` & `PROGRESS.md`, lalu `git push`.
4. **Checklist Verifikasi Wajib Setelah Mengedit:**
   - `python -m py_compile main.py llm_evaluator.py services/recommendation_service.py`
   - `python -u -m unittest tests/test_akun_saya.py tests/test_security_sqli.py -v`
   - Validasi sintaks JS inline pada [index.html](file:///d:/TA/index.html) (`node --check`).
   - Khusus Madania setelah `REV-M4`: jalankan `python evaluation/evaluate_methods.py` dan `python evaluation/plot_charts.py`, lalu samakan seluruh angka di tabel Bab IV dengan `evaluation/evaluation_summary_4_methods.csv`.
