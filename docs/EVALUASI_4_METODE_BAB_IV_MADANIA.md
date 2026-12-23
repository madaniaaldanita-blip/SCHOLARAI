# Dokumentasi Evaluasi 4 Metode & Pembahasan Bab IV — Bagian Madania (`SCHOLARAI`)

**Kontributor:** Madania (`madaniaaldanita-blip`)  
**Tanggal Eksekusi:** 14 Desember 2026  
**Ruang Lingkup Revisi:** Tindak lanjut hasil bimbingan TA terkait eksperimen perbandingan 4 metode (*Ablation Study*), perhitungan metrik kinerja rekomendasi di Python, analisis pembahasan Bab IV, serta klarifikasi makna skor kesesuaian (`%`).

---

## 1. Sumber Data Uji & Posisinya terhadap Data Excel Polines

- **Data Lapangan Kampus ([REKAPITULASI PENERIMA BEASISWA.xls](file:///d:/TA/data%20alumni/REKAPITULASI%20PENERIMA%20BEASISWA.xls) & [REKAPITULASI PENERIMA BEASISWA_analisis.xlsx](file:///d:/TA/data%20alumni/REKAPITULASI%20PENERIMA%20BEASISWA_analisis.xlsx)):**  
  Berisi rekapitulasi agregat penerima beasiswa Politeknik Negeri Semarang tahun `2018–2026` per jurusan (`CI, ME, EC, AK, AB`), bukan profil individu per mahasiswa (tidak memuat IPK, semester, usia, kepemilikan SKTM/organisasi, draf esai, maupun data pelamar yang ditolak). Data agregat ini menunjukkan dominasi KIP-K (`1.423` dari `1.476` penerima atau `~96,4%` pada sheet `2023`) dibandingkan beasiswa swasta seperti `Beasiswa Djarum Foundation` (`7` penerima), sehingga menjadi landasan empiris pembatasan masalah di Bab I (fokus Swasta & BUMN mahasiswa aktif, tanpa KIP-K/LPDP).
- **Dataset Uji Terkontrol ([data_uji_scholarai.csv](file:///d:/TA/evaluation/data_uji_scholarai.csv) & [ground_truth_pairs.csv](file:///d:/TA/evaluation/ground_truth_pairs.csv)):**  
  Dibangun oleh [build_dataset.py](file:///d:/TA/evaluation/build_dataset.py) sebanyak **`40` profil skenario mahasiswa** lintas jenjang (`D3`, `D4`, `S1`, `S2`, `S3`, `PTN/PTS`) yang dipasangkan ke **`12` beasiswa resmi** (`DATA_BEASISWA_DEFAULT` di [main.py](file:///d:/TA/main.py)), menghasilkan **`480` pasangan uji** (`Positif / Layak Penuh = 79`, `Negatif / Tidak Layak = 401`).  
  Label kebenaran (*ground truth*) ditetapkan secara objektif dari:
  1. Kepatuhan 100% terhadap syarat resmi penyelenggara ([CRITERIA_SOURCE.md](file:///d:/TA/docs/CRITERIA_SOURCE.md)), dan
  2. Penilaian rubrik kesesuaian topik esai/proposal untuk beasiswa dengan syarat esai (`wajib_esai = True`).

---

## 2. Skenario 4 Metode Pembanding (*Ablation Study*) di Python

Seluruh eksperimen dijalankan secara terisolasi pada SQLite in-memory melalui [evaluate_methods.py](file:///d:/TA/evaluation/evaluate_methods.py) dengan memanggil fungsi produksi inti pada [recommendation_service.py](file:///d:/TA/services/recommendation_service.py) dan [text_processing.py](file:///d:/TA/text_processing.py):

1. **Metode 1 — *Rule-Based Filtering Only***  
   Mengevaluasi kesesuaian aturan resmi terstruktur (`IPK`, `Semester`, `Jenjang/Prodi`, `PTN/PTS`, `Usia`, `Bebas Beasiswa Lain`, `SKTM`, `Organisasi`, `Ikatan Dinas`, `Proposal`) tanpa pemrosesan teks TF-IDF (`score_pred = match_rate_terstruktur`).
2. **Metode 2 — *TF-IDF Cosine Similarity Only***  
   Mengevaluasi kesamaan teks draf esai/proposal mahasiswa terhadap kata kunci esai tiap beasiswa (`KEYWORDS_SOURCE.md`) melalui preprocessing Sastrawi + `TfidfVectorizer` + `cosine_similarity` dengan ambang relevansi `>= 20%`, tanpa validasi syarat administratif.
3. **Metode 3 — *Hybrid 1 (Filtering-First + Bobot 60:40)* [Metode Utama SCHOLARAI]**  
   Menjalankan *Rule-Based Filtering* terlebih dahulu sebagai gerbang utama (`60%`), lalu menghitung *TF-IDF Cosine Similarity* (`40%`) untuk program wajib esai (`wajib_esai=False` memakai `100%` skor terstruktur). Pengurutan menempatkan kelayakan prodi & pemenuhan syarat 100% di prioritas teratas, disusul jumlah kriteria lolos dan skor hybrid. Pada perbandingan setara (`TF-IDF >= 20%`), ambang hybrid terkalibrasi setara `>= 68%` (dan dianalisis pula ambang produksi ketat `>= 75%`).
4. **Metode 4 — *Hybrid 2 (Cosine-First + Bobot 40:60)***  
   Membalik urutan eksekusi sesuai arahan dosen pembimbing: menghitung & memprioritaskan TF-IDF Cosine Similarity terlebih dahulu (`cos_sim >= 20%` sebagai saringan awal) dengan bobot terbalik (`40% Terstruktur + 60% Cosine`), lalu memvalidasi kriteria terstruktur serta mengurutkan hasil berdasarkan skor kesamaan teks terlebih dahulu.

---

## 3. Hasil Eksperimen Python (`480` Pasangan Uji)

### Tabel 4.1 — Confusion Matrix & Metrik Klasifikasi
| Metode | TP | FP | TN | FN | Accuracy (%) | Precision (%) | Recall (%) | Specificity (%) | F1-Score (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. Rule-Based Filtering Only | 79 | 18 | 383 | 0 | 96.25 | 81.44 | **100.00** | 95.51 | 89.77 |
| 2. TF-IDF Cosine Similarity Only | 61 | 52 | 349 | 18 | 85.42 | 53.98 | 77.22 | 87.03 | 63.54 |
| **3. Hybrid 1 (Filtering-First 60:40)** | **75** | **0** | **401** | **4** | **99.17** | **100.00** | **94.94** | **100.00** | **97.40** |
| 4. Hybrid 2 (Cosine-First 40:60) | 61 | 0 | 401 | 18 | 96.25 | 100.00 | 77.22 | 100.00 | 87.14 |

### Tabel 4.2 — Kualitas Peringkat (*Ranking*), Error Skor (*MAE/RMSE*), Latensi, & Keragaman (*Diversity*)
| Metode | P@3 (%) | R@3 (%) | P@5 (%) | R@5 (%) | MRR | MAE (0–100) | RMSE (0–100) | MAE (0–1) | RMSE (0–1) | Latensi (ms) | Diversity Top-3 | Entropy Norm |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. Rule-Based Filtering Only | 66.67 | 88.12 | 50.32 | 99.46 | 1.0000 | 14.30 | 19.52 | 0.1430 | 0.1952 | **1.71** | 12/12 (100%) | 0.9615 |
| 2. TF-IDF Cosine Similarity Only | 55.91 | 73.87 | 42.58 | 90.48 | 0.9366 | 45.62 | 50.19 | 0.4562 | 0.5019 | 72.28 | 11/12 (91.67%) | 0.9403 |
| **3. Hybrid 1 (Filtering-First 60:40)** | **67.74** | **89.19** | **50.32** | **99.46** | **1.0000** | **5.79** | **10.48** | **0.0579** | **0.1048** | **21.98** | **12/12 (100%)** | **0.9644** |
| 4. Hybrid 2 (Cosine-First 40:60) | 59.14 | 77.90 | 46.45 | 94.95 | 0.9382 | 22.17 | 27.09 | 0.2217 | 0.2709 | 37.15 | 11/12 (91.67%) | 0.8843 |

### Tabel 4.3 — Analisis Sensitivitas Kalibrasi Ambang pada `Hybrid 1`
| Skenario Ambang `Hybrid 1` | TP | FP | TN | FN | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | Catatan Teknis |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Ketat Produksi (`>= 75%`, setara TF-IDF `>= 37.5%`) | 54 | 0 | 401 | 25 | 94.79 | 100.00 | 68.35 | 81.20 | Nol *False Positive*; esai singkat (`20–36%` TF-IDF) masuk kategori *Beasiswa Direkomendasikan* (`68–74%`). |
| **Terkalibrasi (`>= 68%`, setara TF-IDF `>= 20%`)** | **75** | **0** | **401** | **4** | **99.17** | **100.00** | **94.94** | **97.40** | Keseimbangan optimal antara nol pelanggaran syarat & penerimaan esai relevan alami. |
| Longgar (`>= 60%`, seluruh *Beasiswa Direkomendasikan*) | 79 | 18 | 383 | 0 | 96.25 | 81.44 | 100.00 | 89.77 | Setara biner *Rule-Based Filtering Only*; esai tidak nyambung tetap diloloskan. |

---

## 4. Draft Analisis & Pembahasan Siap Tempel untuk Bab IV

### 4.1 Perbandingan Kinerja 4 Metode
1. **Kelemahan *Rule-Based Filtering Only* (Metode 1):**  
   Meskipun mencapai *Recall* `100.00%` pada pemenuhan administrasi dengan latensi tercepat (`1.71 ms`), metode ini menghasilkan **`18` *False Positive*** (*Precision* turun menjadi `81.44%`, *F1-Score* `89.77%`) serta memiliki nilai error skor cukup tinggi (**MAE `14.30`**, **RMSE `19.52`**). Hal ini terjadi karena metode ini memperlakukan kandidat bersyarat lengkap dengan skor identik `100%` meskipun draf esainya kosong atau bertema melenceng jauh dari misi beasiswa (misal profil `MHS-06`, `MHS-22`, `MHS-27`), sehingga tidak mampu membedakan kualitas esai di peringkat atas (`P@3 = 66.67%`).
2. **Kelemahan *TF-IDF Cosine Similarity Only* (Metode 2):**  
   Metode teks murni memiliki kinerja terlemah (*Accuracy* `85.42%`, *Precision* `53.98%`, *F1-Score* `63.54%`, **MAE `45.62`**, **RMSE `50.19`**, `P@3 = 55.91%`). Penyebab utamanya ada dua: (a) muncul **`52` *False Positive*** karena mahasiswa dengan esai kaya kata kunci tetap direkomendasikan meski gagal syarat mutlak seperti IPK kurang (`MHS-20`), salah jenjang Vokasi vs S1 Non-Vokasi (`MHS-09`), PTS mendaftar program khusus PTN (`MHS-26`), tidak memiliki SKTM, atau sedang menerima beasiswa lain (`MHS-04`, `MHS-38`); dan (b) muncul **`18` *False Negative*** karena program beasiswa non-esai (*Djarum Plus*, *BCA Finance*, *BSI Inspirasi*) tidak memiliki kata kunci esai untuk dicocokkan.
3. **Keunggulan *Hybrid 1 (Filtering-First 60:40)* (Metode 3 — Metode Utama SCHOLARAI):**  
   Metode *Hybrid 1* mencatat kinerja tertinggi dan paling seimbang di seluruh dimensi kualitas utama: **Accuracy `99.17%`**, **Precision `100.00%`** (`FP = 0`), **F1-Score `97.40%`**, **Precision@3 `67.74%`**, **Recall@3 `89.19%`**, **MRR `1.0000`**, serta **MAE terendah `5.79`** dan **RMSE terendah `10.48`**. Pada aspek non-akurasi, *Hybrid 1* tetap sangat responsif untuk layanan web interaktif dengan latensi rata-rata **`21.98 ms/profil`** (`P95 = 29.27 ms`) dan cakupan keragaman penuh (**`12/12` beasiswa atau `100%` *catalog coverage***, entropi ternormalisasi **`0.9644`**).
4. **Mengapa *Hybrid 1 (Filtering-First)* Lebih Tepat Dibanding *Hybrid 2 (Cosine-First)* (Metode 4):**  
   Ketika urutan dibalik menjadi *Cosine-First* dengan prioritas teks di depan (`40:60`), program non-esai tereliminasi di tahap awal dan tergeser ke peringkat bawah sehingga menghasilkan **`18` *False Negative*** (*Recall* turun tajam dari `94.94%` menjadi `77.22%`, *F1-Score* `87.14%`, `P@3 = 59.14%`, **MAE membengkak hampir 4x lipat menjadi `22.17`**, dan keragaman turun menjadi `11/12` karena `Beasiswa BSI Inspirasi` tersingkir dari Top-3). Sebaliknya, arsitektur *Filtering-First* pada SCHOLARAI menjamin **kepatuhan syarat resmi tidak pernah dilanggar (`FP = 0`)**, namun tetap menggunakan TF-IDF esai sebagai pembeda peringkat antar kandidat yang sama-sama lolos administrasi.
5. **Temuan Kalibrasi Ambang Produksi:**  
   Pada ambang produksi saat ini (`>= 75%` untuk label *Sangat Direkomendasikan*, setara `TF-IDF >= 37.5%`), *Precision* tetap `100.00%` tetapi *Recall* berada di `68.35%` (`F1 = 81.20%`) karena esai pendek alami mahasiswa cenderung meraih kemiripan `TF-IDF` di rentang `20%–36%` (`Hybrid Score 68%–74.7%`). Oleh karena itu, temuan empiris ini merekomendasikan kalibrasi ambang atau perluasan kamus sinonim kata kunci esai ke depan.

### 4.2 Makna Skor Sistem & Penyajian ke Pengguna
Pada tahap komputasi internal, skor hybrid skala `0–100` (bobot `60%` kesesuaian syarat terstruktur dan `40%` kemiripan teks TF-IDF esai) digunakan untuk mengurutkan peringkat beasiswa serta menghitung error prediksi (`MAE` dan `RMSE`) pada pengujian Bab IV. Sementara itu, pada antarmuka web SCHOLARAI, nilai persentase tersebut tidak ditampilkan langsung kepada pengguna dan diringkas dalam bentuk rasio pemenuhan syarat (`X/Y`, misalnya `6/6` atau `5/6`). Penyajian ini menegaskan bahwa rekomendasi yang muncul menggambarkan tingkat kecocokan profil terhadap persyaratan resmi dan relevansi draf esai, bukan kepastian diterima oleh penyelenggara beasiswa, karena hasil seleksi akhir tetap bergantung pada kuota, verifikasi berkas asli, dan wawancara.

---

## 5. Cara Menjalankan Ulang Eksperimen di Python
```powershell
python d:\TA\evaluation\build_dataset.py
python d:\TA\evaluation\evaluate_methods.py
python d:\TA\evaluation\plot_charts.py
```
File output otomatis tersimpan di folder [evaluation/](file:///d:/TA/evaluation/):
- [data_uji_scholarai.csv](file:///d:/TA/evaluation/data_uji_scholarai.csv)
- [ground_truth_pairs.csv](file:///d:/TA/evaluation/ground_truth_pairs.csv)
- [evaluation_summary_4_methods.csv](file:///d:/TA/evaluation/evaluation_summary_4_methods.csv)
- [evaluation_detailed_predictions.csv](file:///d:/TA/evaluation/evaluation_detailed_predictions.csv)
- [evaluation_results.json](file:///d:/TA/evaluation/evaluation_results.json)
- Grafik PNG: [chart_01_perbandingan_metrik.png](file:///d:/TA/evaluation/charts/chart_01_perbandingan_metrik.png), [chart_02_confusion_matrix_4_metode.png](file:///d:/TA/evaluation/charts/chart_02_confusion_matrix_4_metode.png), [chart_03_mae_rmse_latency.png](file:///d:/TA/evaluation/charts/chart_03_mae_rmse_latency.png)
