# Transkrip Lengkap Rekaman Bimbingan Akademik SCHOLARAI (14 Desember 2026)

- **File Sumber Video:** `D:\TA\20261214_113326.mp4`
- **Durasi Rekaman:** `00:33:54` (`33 menit 54 detik`)
- **Tanggal Rekaman:** 14 Desember 2026 (`11:33 WIB`)
- **Bahasa:** Campuran Bahasa Indonesia dan Bahasa Jawa
- **Pembicara Utama:**
  - **Dosen Pembimbing (Dosen):** Pembimbing utama yang menguji demo sistem, alur data, validasi, eksperimen, dan metrik evaluasi.
  - **Dosen 2 / Rekan Dosen:** Rekan dosen di ruang kerja yang sesekali menimpali pertanyaan teknis (*crawling*, *confusion matrix*, *ablation study*) serta berbincang santai di sela bimbingan.
  - **Mahasiswi:** Mahasiswi pengusul TA yang mempresentasikan aplikasi **SCHOLARAI**.
  - **Mahasiswi 2:** Rekan tim yang ikut mendampingi dan sesekali melengkapi jawaban.

---

## Ringkasan Indeks Topik Bimbingan (Akses Cepat)

| Rentang Waktu | Kategori | Pokok Pembahasan |
| :--- | :--- | :--- |
| `00:00 – 03:00` | Teknis Sistem | Demo awal simulasi beasiswa BUMN & Swasta, skor `60%` saat esai kosong, fungsi TF-IDF Sastrawi & *preprocessing* (*stemming* `"kepemimpinan"`/`"pemimpin"` -> `"pimpin"`, penghapusan kata sambung `"yang"`, `"dan"`). |
| `03:09 – 05:35` | Obrolan Ruangan | Jeda makan siang rekan dosen (usus goreng krispi, cingur goreng Malang, rujak cingur) dan candaan penangkapan perokok di ruang kerja. |
| `05:35 – 06:41` | Teknis Sistem | Bobot `60%` terstruktur vs `40%` *text similarity*, dasar pembobotan, dan skenario pengaruh nilai esai terhadap hasil rekomendasi. |
| `06:41 – 08:11` | Obrolan Santai | Tamu masuk menyapa, obrolan santai asal daerah mahasiswi (Banyumanik & Tulungagung), serta nasihat berseloroh menjawab pertanyaan penguji Polines saat ujian. |
| `08:11 – 09:20` | Teknis Sistem | Fungsi *text similarity* pada esai dan perilaku sistem jika syarat wajib **IPK tidak memenuhi** (dicarikan beasiswa lain yang IPK-nya memenuhi). |
| `09:20 – 12:10` | Sumber Data | Klarifikasi tegas antara *crawling* langsung ke web resmi vs **input manual ke database** (*Pertamina Sobat Bumi*, *Djarum* min. IPK `3,0`), dan uji demo IPK `3,7` vs `2`. |
| `12:10 – 16:12` | Obrolan Ruangan | Obrolan santai antar-dosen di ruang kerja (kabar pendaki Semeru, topik riset *carrier* / uji swab vs sistem informasi *"kita yang SI aja"*, serta diskusi nilai & submit proposal RSI 1 bersama Prof. Hadi, Prof. Risal, Pak Lutfi, Pak Handoko). |
| `16:13 – 18:40` | Batasan Masalah | Cakupan basis data (`12` beasiswa BUMN & Swasta) serta pertanyaan kritis penguji: **mengapa LPDP dan KIP-K tidak dimasukkan** ke dalam batasan masalah. |
| `18:41 – 21:38` | Validasi & Skor | Makna angka `61%` pada kartu rekomendasi (kesesuaian syarat vs peluang diterima `100%`) serta kebutuhan **validasi dengan fakta lapangan** (data pelamar diterima/ditolak). |
| `21:38 – 23:48` | Data Lapangan | Kendala data Excel dari Kemahasiswaan (hanya ada jurusan, nominal biaya, dan durasi; belum memuat IPK & profil lengkap syarat) + jeda candaan ruang dosen. |
| `23:48 – 28:00` | Level TA & Metrik | Perbedaan proyek sistem biasa vs riset TA *recommender system*: pertanyaan *data training/testing* di Python, algoritma selain TF-IDF/*cosine similarity*, dan arahan mengecek **metrik evaluasi performa**. |
| `28:00 – 28:50` | Eksperimen Python | Arahan pengujian pembanding 3 skenario di Python: **Filtering saja**, **Cosine Similarity saja**, dan **Hybrid (Filter + Cosine)** sebagai argumen ilmiah pemilihan metode. |
| `28:51 – 30:17` | Obrolan Santai | Obrolan rute mudik Jawa Timur (Tulungagung, Wonogiri, Ponorogo, Trenggalek, kereta Madiun–Kediri–Tulungagung). |
| `30:17 – 32:12` | Metrik Evaluasi | Penjelasan metrik *recommender system*: relevansi daftar sasaran (`Precision@K` / `Recall@K`), kualitas di luar akurasi (*diversity*, *novelty*, latensi, dampak bisnis online), `Confusion Matrix`, **MAE / RMSE**, serta konfirmasi `F1-Score` yang terkait langsung dengan `Confusion Matrix`. |
| `32:12 – 33:54` | Penutup & PR Revisi | Rekap PR revisi (validasi, metrik `Confusion Matrix`: presisi, akurasi, `F1-Score`, dan uji bolak-balik Python: Filtering dulu, Cosine dulu, Hybrid 1 vs Hybrid 2), arahan kirim Bab I untuk divalidasi, dan candaan penutup bimbingan. |

---

## Transkrip Detail (00:00 – 33:54)

### Bagian 1 (00:00 – 09:20)

#### 00:00 – 03:00 | Pembahasan Awal Sistem, Rekomendasi Beasiswa, & Preprocessing TF-IDF Sastrawi
- **00:00 – 00:20**
  - **Dosen:** Beasiswa apa ini yang direkomendasikan?
  - **Mahasiswi:** BUMN sama swasta, Pak.
  - **Dosen:** Mana? Keterangannya?
  - **Mahasiswi:** Ini.
  - **Dosen:** Mana? Beasiswa yang direkomendasikan buat pelamar mana?
  - **Mahasiswi:** *(kebingungan menunjuk layar)* Masih...
- **00:21 – 01:12**
  - **Dosen:** Kamu aja bingung, saya juga bingung jadinya. Enggak, maksudnya kan ini sistem toh. Sistem buat pencari...
  - **Mahasiswi:** Beasiswa.
  - **Dosen:** Beasiswa. Nah berarti nanti sistem itu kan siapa saja bisa memakai kan? Misalkan saya nih mau kuliah, saya mau cari beasiswa. Pakai sistemmu kan nanti masukin data-datanya, kemudian oleh sistemmu — oleh sistemmu, ya — oleh siapa? Oleh sistem... oleh siapa?
  - **Mahasiswi:** Sistem saya / kami.
  - **Dosen:** Iya, oleh sistemmu kan. Nah itu akan dicek toh, di- apa namanya, diproses lah bukan dicek, diproses. Kemudian dari sistemmu lagi akan memberikan rekomendasi beasiswa apa aja yang bisa — apa namanya — bisa memiliki peluang diterima, kan gitu kan maksudnya kan?
  - **Mahasiswi:** Iya, betul.
  - **Dosen:** Nah berarti mana ini beasiswanya?
- **01:12 – 01:54**
  - **Mahasiswi:** Ini Pak, beasiswa... ini yang...
  - **Dosen:** Yang direkomendasikan?
  - **Mahasiswi:** Ini yang direkomendasikan.
  - **Dosen:** Mana? Ini berapa... Oh ini persennya, persentasenya. Coba kalau yang atas?
  - **Mahasiswi:** 60%.
  - **Dosen:** Loh, 60%? 60%?
  - **Mahasiswi:** Iya, karena ini belum... ini Pak, belum mengisi esainya. Sementara ini wajib...
  - **Dosen:** Ini *text similarity*-nya?
  - **Mahasiswi:** *Text similarity*-nya belum...
  - **Dosen:** 0%?
  - **Mahasiswi:** Iya, belum diisi.
  - **Dosen:** Oh begitu. Coba diisi coba. Kamu contoh yang lengkap toh.
- **01:54 – 03:00**
  - **Dosen:** Kalau TF-IDF Sastrawi itu yang di- ini apa, Mbak? Yang diproses apa itu, dilihat apanya?
  - **Mahasiswi:** Kesamaan teksnya, Pak.
  - **Dosen:** Yang Sastrawi?
  - **Mahasiswi:** Iya, Sastrawi.
  - **Dosen:** *Preprocessing*-nya kan ada kan? Apa aja yang diproses di situ, di Sastrawinya? Kan misalnya ada penggunaan kata yang sama-sama...
  - **Mahasiswi:** Oh iya, misalnya "kepemimpinan" sama "pemimpin", yang diproses "pimpin"-nya, Pak. Terus menghilangkan kata sambung "yang", "dan"... seperti itu.
  - **Dosen:** Nah ya maksudnya itu nanti di *preprocessing*-nya harus ada juga di tempatmu. Gimana? Sudah? *Text similarity*-nya?

#### 03:09 – 05:35 | Jeda Obrolan Santai Dosen di Ruang Kerja (Makan Siang & Bercanda Merokok)
*(Catatan: Pada segmen ini dosen pembimbing berbincang santai dengan rekan-rekan dosen di ruangan sambil makan bersama, sesekali menyelingi bimbingan.)*
- **03:11 – 04:14**
  - **Dosen & Rekan Dosen:** Bereskan dulu. Nggih monggo, Pak. Yang sudah dibungkuskan kok... Sudah diapakan? Jadi bungkusan, Mbak. Dimakan, Pak. Menunya beda... Enak ini. Itu apa itu? Usus goreng krispi. Yang ini? Sama cingur goreng. Cingur? Di mana kok ada cingur goreng ya? Di Malang. Wah, jauh banget... Kalau ini enak ini, dibanding yang tadi kayaknya saya suka ini... Cingur goreng ini Pak... Tahu enggak cingur itu apa Pak? Cingur itu hidungnya... moncong, kepala bagian depan... Tapi rasanya kenyal-kenyal... Yuk nyoba yuk... Ada rujak cingur. Rujak cingur kan ini ya, pecel ya jadinya? Iya, pecel mangga, nanas... Terkenal toh Pak di situ Pak? Enak Pak? Enak.
- **04:15 – 05:35**
  - **Dosen 2 / Tamu:** Assalamualaikum.
  - **Dosen:** Waalaikumsalam... Dhek, tak goleki tak ajak maem, nang ndi Pakdhe?
  - **Dosen 2:** Saya nangkep dua perokok. *(tertawa)*
  - **Dosen:** Alhamdulillah... ngene-ngene... Matur suwun. Loh, Pak Yudha ngerokok sekarang? ... Dhek, tak foto sik dhek, tak laporke! Pak Dan, sudah? Foto dulu. Menangkap dua perokok. Mantap ketua komisi saya. ... *(Mahasiswi sempat menyambung: "Ini Pak yang aktif organisasinya di...")* ... Bentar, tak foto sik... kita sudah melakukan penindakan juga... Kirim ke tempat saya, Pak Soni. Kamu jangan merokok lho ya, Mbak. Nanti tak tangkap lho. Pak Yudha nanti nangkap kamu gitu.

#### 05:35 – 06:41 | Pembahasan Bobot 40% Text Similarity & Skenario Nilai Esai
- **05:35 – 06:21**
  - **Dosen:** Nah ini syaratnya berapa persen kalau yang kesamaannya ini? Berapa persen, Mbak?
  - **Mahasiswi:** Mm... 40 persen, Pak.
  - **Dosen:** 40%? 40% itu dianggap?
  - **Mahasiswi:** Dianggap sesuai.
  - **Dosen:** Dasarnya dari mana?
  - **Mahasiswi:** Karena kami ambil 60–40 itu dari... kan syarat utamanya kan ini Pak, jadi kita membobotkan lebih tinggi itu di apa... di *filtering*, persyaratan...
  - **Mahasiswi 2:** Persyaratan di beasiswanya.
  - **Mahasiswi:** Iya.
  - **Dosen:** Di ini? Iya. Ininya berapa persen? 40?
- **06:21 – 06:41**
  - **Dosen:** Enggak maksudnya ini kalau misalkan di sini esainya ini berapa? 8%? 50% misalkan di sini terdeteksi 50% sama itu... hasilnya bagaimana rekomendasinya?

#### 06:41 – 08:11 | Obrolan Santai dengan Tamu & Asal Daerah Mahasiswi
- **06:41 – 07:16**
  - *(Tamu masuk mengucap salam; dosen berbincang soal kontrol ke kantor/pusat, menawari makan Pak Arif, lalu menyadari bimbingan masih berlangsung.)*
  - **Dosen:** Loh, ini bertiga toh? Oh tinggal tiga ya. ... Bimbingan Pak, ini bimbingan. Oh kelas tiga toh? Kalian kelas tiga toh?
  - **Mahasiswi:** Iya.
  - **Dosen:** Oh lho kok enggak pernah kelihatan?
  - **Dosen 2:** Aku ya ora ngerti kok bukan sampean...
- **07:17 – 08:11**
  - **Dosen:** Kamu rumahnya mana toh, Mbak?
  - **Mahasiswi 2:** Di Banyumanik.
  - **Dosen:** Kamu, Mbak? Rumahmu, bukan tinggal di sini. Rumahmu *homebase*-nya.
  - **Mahasiswi:** Aslinya Tulungagung.
  - **Dosen:** Jauh banget! Tulungagung itu... berarti mau... kok bisa kebawa angin sampai sini? Heh?
  - **Mahasiswi:** Keterimanya sini, Pak.
  - **Dosen:** Oh jangan bilang gitu! Kamu enggak punya anu... "Saya memang kepengin sekali diterima di Polines!" *(tertawa)* Memang ini memilih... Kamu enggak boleh bilang gitu, ini pilihannya... Pasti dipertimbangkan lulus atau enggak ini... enggak punya nasionalisme... *(Dosen 2 menimpali soal mimpi ketemu Pak Bambang di sini)* Ah itu sangat dipertimbangkan itu, langsung lulus tanpa ujian! ... Tapi itu sudah lewat, kamu sudah ngomongnya itu berarti tetap ujian kamu.

#### 08:11 – 09:20 | Fungsi Text Similarity & Syarat IPK Tidak Memenuhi
- **08:11 – 08:52**
  - **Dosen:** Nanti kalau ada pertanyaan lagi ya...
  - **Mahasiswi:** Maaf Pak, bukan ini Pak...
  - **Dosen:** Gimana Mbak? Tadi misalkan...
  - **Mahasiswi:** Ininya... nanti kalau ada yang tanya misalkan...
  - **Dosen:** Berapa persen atau semisal fungsinya buat apa maksudnya gitu lho. Menyamakan esai kan antara esai dengan yang ditulis ini dengan standarnya sana. Nah terus itu apakah ada penilaiannya terkait ini kesamaan? Kalau ini kan jelas kan, misalkan di sini tidak... misalkan di sini Mbak, ini ada syarat apa aja? Verifikasi persyaratan: IPK memenuhi. Misalnya IPK tidak memenuhi, dia rekomendasinya bisa enggak? IPK tidak memenuhi tapi rekomendasinya direkomendasikan di mana?
- **08:53 – 09:20**
  - **Mahasiswi:** Bisa Pak kalau IPK-nya tidak memenuhi.
  - **Dosen:** He'em. Tetap bisa dapat beasiswa?
  - **Mahasiswi:** Eh tidak... eh kalau IPK-nya tidak memenuhi dicarikan beasiswa yang IPK-nya memenuhi, Pak.
  - **Dosen:** Oh gitu. Iya. Ada syarat yang... coba ini kalau ini IPK-nya berapa ini yang di beasiswa ini? Ini diambil dari mana kamu?

---

### Bagian 2 (09:20 – 18:40)

#### 09:20 – 12:10 | Klarifikasi Sumber Data (Manual Database vs Crawling Web) & Pengujian IPK (Djarum)
- **09:20 – 10:15**
  - **Dosen:** Otomatis dari itu, di apa namanya... kalau ngambil dari internet itu istilahnya...
  - **Mahasiswi:** Iya.
  - **Dosen:** Apa namanya? *Crowdsourcing*, apa namanya? Data yang diambil dari internet istilahnya?
  - **Dosen 2:** *Crawling*.
  - **Dosen:** Apa, Pak? *Crawling* ya? *Crawling* data itu langsung gitu atau gimana?
  - **Mahasiswi:** Iya, langsung dari webnya.
  - **Dosen:** Dari webnya langsung, atau kamu datanya masukin ke *database*-mu? Ini langsung terhubung ke sistemnya itu webnya?
  - **Mahasiswi:** Iya. Eh, tapi enggak langsung daftar itu enggak, Pak.
  - **Dosen:** Iya maksudnya, ini kan beasiswa ini kan, misalnya Pertamina Sobat Bumi ya. Ini kan terhubung dengan sistemnya sana? Dengan sistem webnya sana terkait IPK dan sebagainya gitu?
  - **Mahasiswi:** Iya. Ini webnya langsung... Ini ngambilnya langsung dari webnya sana.
  - **Dosen:** IPK-nya misalkan berapa ini misalkan? Coba dicek, Pak Yudha...
- **10:15 – 10:53** *(Selingan singkat obrolan latar rekan dosen soal budaya merokok, pendaki/hiker, dan cuaca musim hujan)*
- **10:53 – 11:30**
  - **Mahasiswi:** Ini contoh yang di Djarum, Pak. Kalau di Djarum ini...
  - **Dosen:** Ini dia nanti sistemmu akan ngecek membandingkan dengan ini?
  - **Mahasiswi:** Iya.
  - **Dosen:** Bukan data ini dimasukkan ke...
  - **Mahasiswi:** Ini di *database* sudah ada. Di-manual-di...
  - **Dosen:** Pertanyaannya harus jawab dengan jelas nih! Data ini kamu masukkan ke dalam *database*?
  - **Mahasiswi:** Iya, manual.
  - **Dosen:** Kemudian sistemmu — ya manual — kemudian sistemmu ngecek di *database*-mu, atau sistem ini tidak dimasukkan ke *database* tapi sistemmu mengecek di sistem sana? Yang mana?
  - **Mahasiswi:** Manual *database*.
  - **Dosen:** Berarti ini kamu tulis dimasukkan *database*, gitu ya?
  - **Mahasiswi:** Betul.
  - **Dosen:** Oke, nah itu harus jelas.
- **11:31 – 12:10**
  - **Dosen:** Ini IPK-nya berapa?
  - **Mahasiswi:** Minimal 3.
  - **Dosen:** Minimal 3. Tadi IPK-nya berapa? Dia masuk rekomendasi enggak ini?
  - **Mahasiswi:** Ini yang... Ini karena...
  - **Dosen:** Dia IPK-nya berapa tadi yang kamu masukin?
  - **Mahasiswi:** 3,7.
  - **Dosen:** Coba kalau IPK-nya 2, dia ada... Kamu masukin yang IPK-nya 2, coba tes rekomendasi yang...

#### 12:10 – 16:12 | Jeda Obrolan Dosen di Ruang Kerja (Kabar Semeru, Topik Riset/Kimia vs SI, & Nilai Kuliah/Proposal RSI)
- **12:10 – 13:05**
  - *(Obrolan santai rekan dosen: makan di mana, sarapan jam 6 terlalu pagi, lalu membahas berita dua pendaki meninggal di Semeru karena salah jalur saat jalur ditutup, dan kabar pengajuan profesor yang sudah fiks final.)*
- **13:05 – 14:44**
  - **Dosen 2:** Sampaikan kalau kemarin ada permintaan dari Bu Diani terkait dengan kemungkinan kalau apa... yang *carrier* (pembawa virus/penyakit). Itu kalau *carrier* setelah literatur saya coba cari itu di feses/susu itu 28 hari baru dinyatakan sembuh; paling lama itu di nasofaring — kayak swab Covid gitu — bisa 6 sampai 12 bulan. Kemarin saya coba diskusi pas ke Jakarta itu, Pak, kalau itu nanti reaksinya reaksi kimia, pakai sensor enggak bisa. Terus parameter-nya apa saja, terus nanti yang dianu kayak berubah jadi warna apa misal itu ada virus misalnya gitu. Tadi Prof. Hadi juga tak sampaikan gitu: "Ya kalau itu jangan, kita yang SI aja."
  - **Dosen:** Iya. Oh jadi kayak wong kimia toh?
  - **Dosen 2:** Nggih. Saya ketemu Bu Diani besok, Rabu.
  - **Dosen:** Oke.
- **14:45 – 16:12**
  - **Dosen 2:** Mau nilainya itu dikei 80.
  - **Dosen:** Sama?
  - **Dosen 2:** Prof. Hadi, RSI. Padahal kene kan ra wani njaluk toh. Padahal wingi sampeyan menehi piro?
  - **Dosen:** 80 ya 80... 80 ya B, AB.
  - **Dosen 2:** AB toh. Padahal wingi Pak sopo... Prof. Risal wae aku menehi 85, padahal sik wingine ngono. Aku menehi rodo duwur kan engko Prof. Hadi kan menehine koyo Pak sopo jenenge... Pak Lutfi. Pak Lutfi kan ke tempatku dulu tak kasih 85 koma. Nah, tadi takon anu opo kui... "Wingi RSI-ne anu ra, submit toh ora?"
  - **Dosen:** Oh gitu.
  - **Dosen 2:** Wingi ora ana tuntutan sampai submit.
  - **Dosen:** Sing penting iso kumpul neh.
  - **Dosen 2:** Ya Pakde, Pak Handoko ya diwenehi AB dening Prof. Hadi.
  - **Dosen:** Bab opo?
  - **Dosen 2:** RSI. RSI 1, proposal berarti. Mau njaluk submit toh. Wingi jane wis tak gawe kuwi tapi kan urung rampung.

#### 16:13 – 18:40 | Pembahasan Cakupan Data Beasiswa (12 Beasiswa, Batasan Masalah: LPDP & KIP-K)
- **16:13 – 17:19**
  - **Dosen:** Gimana hasilnya? Sudah sampai mana?
  - **Mahasiswi:** Ini, Pak. Ada beasiswa yang enggak perlu minimal IPK ada, Pak.
  - **Dosen:** Coba.
  - **Mahasiswi:** Ini basis data tadi.
  - **Dosen:** Oh berarti kamu ini ya memiliki *database* tentang beasiswa-beasiswa gitu ya? Iya, ada berapa?
  - **Mahasiswi:** 12... 13.
  - **Dosen:** 13. LPDP enggak harusnya dimasukin?
  - **Mahasiswi:** Berarti ini... pemerintah, Pak.
  - **Dosen:** Hah? Lha kenapa memang?
  - **Mahasiswi:** Ini batasannya... kita ambilnya BUMN sama swasta.
  - **Dosen:** BUMN kan pemerintah toh? BUMN pemerintah apa bukan?
  - **Mahasiswi:** Pemerintah.
  - **Dosen:** Pemerintah BUMN itu?
  - **Mahasiswi:** Bukan, nya beda. Pemerintah itu... Jadi kalau misalnya nanti LPDP itu dimasukkan, nanti KIP-K masuk enggak, Pak?
  - **Dosen:** KIP itu... Kalau KIP gimana toh saya enggak paham.
  - **Mahasiswi:** Itu daftarnya masalahnya di awal... awal mau masuk kuliah di sekolah biasanya sih, Pak.
  - **Dosen:** Oh, iya iya iya.
- **17:20 – 17:55**
  - **Dosen:** Enggak apa-apa sih kalau itu, tergantung aja nanti tinggal waktu ujian aja lah kamu punya argumentasinya kan ya. Karena terkait batasan masalah itu kan. Kalau misalnya nanti, paling tidak ketika nanti kamu diuji kamu tahu jawabnya karena sudah saya tanyakan juga kan. Kenapa? Karena yang paling terkenal LPDP.
  - **Mahasiswi:** Iya, Pak.
  - **Dosen:** Iya, kenapa LPDP enggak masuk gitu kan. Itu mungkin standar itu maksudnya.
  - **Mahasiswi:** Paham, Pak. LPDP juga bisa swasta juga...
- **17:55 – 18:40**
  - *(Selingan singkat obrolan rekan dosen soal "maju sekali mundur 10 kali", "bebas merdeka", dan pendaki perempuan Uki Wardoyo, lalu kembali ke mahasiswi.)*
  - **Mahasiswi:** Ini punyanya beasiswa yang terdaftar di *database* kami.
  - **Dosen:** Ini *database*, *database*-nya ini? Yang terdaftar ya?
  - **Mahasiswi:** Iya, yang terdaftar. 12.

---

### Bagian 3 (18:40 – 28:00)

#### 18:40 – 21:38 | Pembahasan Validasi Sistem, Makna Skor Rekomendasi (61%), & Data Fakta Lapangan
- **18:41 – 19:01**
  - **Dosen:** Tapi untuk memvalidasinya gimana? Cara memvalidasi sistemmu, bahwa sistem itu betul misalkan ini ya... *(terjeda sejenak oleh candaan rekan dosen di ruangan soal sidang terbuka dan malam pertama)*.
- **19:02 – 20:03**
  - **Dosen:** Nah misalkan di sini, ini kan rekomendasi, ini berarti ini peluang ya? Peluangnya 50% atau apa?
  - **Mahasiswi:** Iya peluangnya...
  - **Dosen:** Yang paling tinggi yang di atas ini? Yang 61%. Ini kan sebenarnya sama saja menunjukkan akurasi sistemmu kan ya, benar enggak? Benar kan? Misalkan orang ini akurasinya ini. Nah kalau dibandingkan divalidasi dengan sistem manualnya mereka... memvalidasinya gimana caranya? Bahwa ini 60% berarti peluangnya kan bisa keterima bisa enggak ya, gitu toh?
  - **Mahasiswi:** Iya. Tapi sistem kita enggak menyatakan itu bisa diterima 100%, Pak.
  - **Dosen:** Lah terus ini menunjukkan apa angka ini?
  - **Mahasiswi:** Kesesuaian ini aja sih, Pak... kesesuaian...
  - **Dosen:** Menunjukkan kesesuaian? Iya tapi kan rekomendasi toh?
  - **Mahasiswi:** Iya direkomendasikan, tapi belum tentu diterima kan, Pak.
- **20:03 – 21:38**
  - **Dosen:** Iya benar. Tapi maksudnya bahwa rekomendasi itu kamu kan seberapa akuratnya... Misalkan gini lho, Mbak: ada orang daftar ya, kemudian di sistemmu kamu tepat 61% nih. Ya kan? Kemudian nanti orang daftar, dia kan kalau 61% ya berarti 50% + 1 lah kemungkinan keterimanya kan ya. Iya toh? Lah hasilnya gimana kalau orang manual itu? Oh ternyata dia keterima gitu kan, meskipun 50% + 1 kan keterima artinya kan, benar enggak? Tapi untuk memvalidasi kayak gitu kan susah. Jadi kamu memvalidasinya minta data-data dari perusahaan ini misalkan, dari beasiswa ini dia datanya apa kemudian dimasukin benar enggak dia keterima atau tidak gitu lho maksudnya memvalidasi. Validasi itu menguji — menguji apa yang kamu rekomendasikan ini sesuai dengan fakta di lapangan. Tapi sebenarnya harusnya sih *next* sih, tapi enggak apa-apa fakta di lapangan susah ya kamu nyarinya. Lah kamu tanya saya, kayak itu agak susah karena kamu harus mencari data penerima dan yang tidak terima di masing-masing penyedia beasiswa. Iya kan, benar enggak?
  - **Mahasiswi:** Betul, Pak.
  - **Dosen:** Lah tapi saya bingung juga kalau enggak kayak gitu kamu cara memvalidasinya gimana? Ada enggak? Kebayang enggak? Barangkali bayanganmu dengan bayanganku berbeda. Iya kan?

#### 21:38 – 23:48 | Kendala Data dari Kemahasiswaan & Candaan Dosen di Ruangan
- **21:38 – 23:10**
  - **Mahasiswi:** Sebenarnya itu kami sudah minta data dari kemahasiswaan, cuma dapatnya tuh... cuma kan ada beberapa yang mendapat beasiswa dari beberapa...
  - **Dosen:** Iya, kemudian kamu juga tidak hanya data dalam Excel. Kalau misalkan Excel penerima ini enggak, tapi minta data sesuai punyamu: IPK ini, ini, kemudian kamu coba masukin datanya. Kan kamu sudah tahu tuh data yang mendaftar di sana, kemudian profilnya seperti apa kan kamu sudah tahu di sana dalam bentuk Excel kan? Iya Mbak ya? Lihat saya, Mbak. Nah, ketika di data Excel misalkan di kemahasiswaan ini dapat ya — misalkan dapat nih — dapat kan di situ tertera profilnya, kemudian dia diterima atau tidak di beasiswa tertentu kan? Sudah punya kan? Kamu coba ini profilnya dia masukin ke sistemmu, gitu. Nah kalau misalkan dia keterima, ini dimasukin sama "oh keterima", ya kan?
  - **Mahasiswi:** Sebenarnya data yang kami dapat juga minim, Pak. Cuma jurusan, terus biaya yang diterima itu berapa, sama selama berapa lama mereka menerima biaya beasiswa tersebut, Pak. Cuma itu saja. Jadi enggak memenuhi ini... cuma mengandalkan ini apa namanya... kesamaan...
- **23:10 – 23:48**
  - *(Selingan candaan rekan-rekan dosen di meja kerja: bahasan Pak Handoko bimbingan Prof. Hadi, acara keluarga, hingga dosen pembimbing berseloroh kepada mahasiswi: "Mbak, apapun yang kamu dengar di sini jangan sampai keluar dan jangan sampai kamu dengar, Mbak ya — abaikan saja, Mbak!")*

#### 23:48 – 28:00 | Validasi Sistem untuk Level TA, Data Training/Testing, Algoritma, & Metrik Performa
- **23:48 – 25:08**
  - **Dosen:** Gimana ya, Mbak, tadi jadinya? Sistem kamu itu hanya mencocokkan antara kriteria beasiswa dengan persyaratan, terus buat apa gitu maksudnya kan ya? Jadi kamu sendiri masih bingung enggak sih?
  - **Mahasiswi:** Masih, Pak, sebenarnya.
  - **Dosen:** Masih bingung ya? Saya juga bingung. Sistemmu sudah jalan, cuma: satu, repot memvalidasi; yang kedua, kemudian buat apa gitu kan ya? Tapi saya tahu untuk rekomendasi kan, jadi ketika nanti orang ini mau memilih ini. Tapi kan orang mau untuk ujian, untuk TA, itu beda sekadar membuat sistem toh maksudnya gitu. Kalau cuma sekadar sistem, kamu sistemmu sudah jadi. Tapi begitu ini untuk TA, kan perlu harus ada validasi, apalagi terkait dengan apa ini... AI kan? Ya kan, *recommender system* kan harus diuji toh, divalidasi bahwa sistem itu sesuai dengan yang ini misalkan. Caranya gimana tadi? Validasi dengan menggunakan data *real* kan, ibaratnya data *testing*-mu gitu lho. Iya kan?
- **25:09 – 26:12**
  - **Dosen:** Eh kamu, bentar dulu, ini ada data *training* dan data *testing*-nya juga enggak kamu kan? Pakai enggak di sistemmu?
  - **Mahasiswi:** Data *training* sama data *testing*?
  - **Dosen:** Untuk data latihmu kamu pakai apa toh ini? Python juga kan?
  - **Mahasiswi:** Iya, Python.
  - **Dosen:** Lah kan pasti ada data dibagi dua kan: data *training* sama data *testing*, ya kan? Kemudian nanti kan baru terakhir *recommender system* kan? Kamu algoritmanya pakai apa selain *recommender system*? Mesti ada algoritma lain kan? Apa? Selain TF-IDF ini kan kamu tambahan sih. TF-IDF hanya untuk satu, tapi untuk algoritma lain selain TF-IDF ada enggak? Sama... selain *recommender system* kan tadi ada *cosine similarity*, itu algoritma juga. Tapi ada enggak itu untuk mengklasifikasikan niat atau apa?
  - **Mahasiswi:** Hanya itu sih, Pak.
  - **Dosen:** Berarti hanya *recommender system* tok?
  - **Mahasiswi:** Iya.
- **26:12 – 28:00**
  - **Dosen:** Coba kamu performa — performa dari *recommender system* itu pakainya apa metriknya? Pakai *confusion matrix* atau pakai apa? Metrik yang digunakan coba pakai anu Google, di Google.
  - **Mahasiswi:** Belum ketemu sih...
  - **Dosen:** Coba *performance analysis*-nya apa, coba dicek di Google. Nganggo opo toh? *Machine learning*?
  - **Mahasiswi:** Iya pakai *recommender system*.
  - **Dosen:** *Recommender* itu kan *machine learning*. Iya toh? Nganggo Mbak anunya apa?
  - **Mahasiswi:** *Cosine similarity* sama *filtering*.
  - *(Selingan candaan dosen-dosen di ruangan: "Bimbingan dikelilingi dosen kabeh tanya semua... salah tempat... mending pulang aja sih... latihan ujian! Besok ujian kayak gini, Mbak, nanti ditanya-tanya pas lima orang.")*
  - **Mahasiswi:** Performa apa, Pak?
  - **Dosen:** Menguji kinerja atau performa dari *recommender system*. Ada model pembanding barang, Mbak...

---

### Bagian 4 (28:00 – 33:54)

#### 28:00 – 28:50 | Skenario Eksperimen Pembanding (Filtering vs Cosine Similarity vs Hybrid)
- **28:00 – 28:10**
  - *(Selingan singkat rekan dosen: "diskusikan... mbok nyoba siji weh apik wis... wis ngono tok kuwi... nari nguji meneh sing...")*
- **28:11 – 28:50**
  - **Dosen:** Berarti nanti kalau kayak gitu kamu satu tadi pakai ini kan, *filtering* sendiri diuji hasilnya seperti apa — di Python-nya aja, di Python-mu. Satu kamu *recommender system* menggunakan *filtering*, satunya pakai *cosine similarity*, ya terus yang pengujian ketiganya pakai *hybrid*: *filter* sama *cosine similarity*.
  - **Dosen 2:** Sebagai pembanding, sebagai eksperimen awal.
  - **Dosen:** Iya. Sehingga ngapa toh? "Kowe milih kuwi, lha kan lebih bagus kok dari ini sama ini oh..." Ah gitu kan alasannya! "Saya milih ini. Ya pokoknya saya milih ini, Pak." Jadi gimana kan alasannya...

#### 28:51 – 30:17 | Obrolan Santai Asal Daerah & Jalur Kereta (Tulungagung – Wonogiri – Madiun)
- **28:51 – 30:17**
  - **Dosen:** Tulungagung itu Jawa Timurnya sebelah mana toh, Mbak? Berarti ke bawah sini?
  - **Mahasiswi:** Iya pojok sana, Pak, selatan.
  - **Dosen:** Kamu lewatnya mana, Malang?
  - **Mahasiswi:** Saya lewat Wonogiri.
  - **Dosen:** Oh Wonogiri, terus Wonogiri... Wonogiri arahkan ke... Batu? Pacitan?
  - **Mahasiswi:** Bukan, Ponorogo.
  - **Dosen:** Ponorogo lalu Trenggalek. Naik bis dari situ? Kamu naik apa?
  - **Mahasiswi:** Diantar, kadang kereta.
  - **Dosen:** Kereta lewat jalur Wonogiri juga?
  - **Mahasiswi:** Kalau kereta lewat Madiun.
  - **Dosen:** Oh kalau Madiun terus nanti... Madiun, Kediri. Terus habis Kediri?
  - **Mahasiswi:** Tulungagung.
  - **Dosen:** Bisa berhenti di Tulungagung? Kereta apinya itu?
  - **Mahasiswi:** Bisa, Pak, ada stasiunnya. Semarang–Tulungagung ada, Pak.
  - **Dosen:** Ada? Lewatnya mana dia?
  - **Mahasiswi:** Madiun, Pak. *(Dosen 2 dan dosen lain ikut menimpali rute jalur rel/stasiun hingga jalur Bali-Banyuwangi).*

#### 30:17 – 32:12 | Penjelasan Metrik Evaluasi Recommender System & Selingan Obrolan Dosen
- **30:17 – 30:40**
  - **Dosen:** Kamu harus sudah ngitung ininya belum? Evaluasi kinerja *recommender system* ya: relevansi daftar sasaran — menggunakan ini-ini untuk melihat seberapa tepat item yang muncul di daftar rekomendasi. Ada belum? Di Python-mu ada enggak? Itu nanti dituliskan di naskahmu.
- **30:40 – 31:15**
  - **Dosen:** Kualitas di luar akurasi memperhatikan *diversity* (keragaman item), *novelty* item ya, dan latensi, dampak bisnis *online*. Ini kamu ya paling enggak ini: *confusion matrix* ada di situ ya. Sama tambah misalnya akurasi rating: mengukur seberapa dekat skor prediksi dengan rating asli ya, biasanya memakai MAE atau RMSE. Kalau ini semakin kecil nilainya semakin akurat ini MAE. Kalau yang ini semakin besar semakin bagus. Jadi MAE sama RMSE... Belum ada di Python-mu?
  - **Mahasiswi:** Belum...
- **31:16 – 32:12**
  - **Mahasiswi:** *F1-score*, Pak.
  - **Dosen:** Berarti kalau *F1-score* pasti ada *confusion matrix*-nya, itu pasti bagian dari *confusion matrix*.
  - *(Catatan audio latar: Bersamaan dengan segmen `31:11–32:12`, dua rekan dosen di ruangan juga berdiskusi tentang pengalaman wawancara/pertanyaan saat merasa "blank" menghadapi Pak Budi / Pak Cipto / Mas Agung / Mas Soni serta pentingnya mengulang pertanyaan agar tetap nyambung.)*

#### 32:12 – 33:54 | Rekap PR Revisi, Hybrid Bolak-Balik, Pengumpulan Bab I, & Penutup
- **32:12 – 33:05**
  - **Dosen:** Jadi nanti masih itu ya PR-nya ya: bagaimana memvalidasinya, yang kedua terkait dengan kinerja — kinerja itu *performance metric*-nya kamu. Ya paling enggak pakai *confusion matrix* itu nanti presisi, akurasi, *F1-score*, gitu ya. Kamu pelajari *confusion matrix* sama validasi. Nah pengujiannya nanti ditambah tadi: kamu di Python-mu pakai *filtering* dulu, kemudian pakai *cosine similarity* dulu. Ya, *filtering* hasilnya seperti apa akurasinya diukur, kemudian pakai *cosine* seperti apa, kemudian *hybrid* satu dan dua. *Hybrid* itu bisa bolak-balik ya: *cosine* dulu baru *filtering*, atau *filtering* dulu baru *cosine*. Kalau kamunya mau pakai apa — mana duluan?
  - **Mahasiswi:** *Cosine*...
  - **Dosen:** Nah gitu ya kan. Nanti hasilnya akan beda.
- **33:05 – 33:54**
  - **Dosen 2:** Pak Yudha itu jawabnya terlalu cepat, Pak!
  - **Dosen:** Gitu? Iya terlalu lancar terus, terlalu cepat. *(Dosen lain menimpali: "lancar terus...")*
  - **Dosen:** Yang di-file-file-kan kamu yang dikirim apa? Misalkan Bab 1 ya kirimkan Bab 1 nanti tak coba validasi gitu.
  - **Mahasiswi:** Bukan, bukan itunya, Pak. Bukan bimbingannya...
  - **Dosen:** Iya bimbingannya maksudnya? Oh pas *blank* kemarin itu? Pak Amin dari belakang...
  - **Mahasiswi:** Kita ngambil file laporannya... file PDF tentang bimbingannya.
  - **Dosen:** Oh salah paham toh. Padahal aku kan cuma nunduk ndelok HP. Pak Amin yang teriak... Padahal saya sudah diem, ini sudah ngatur napas. *(Rekan-rekan dosen tertawa & berseloroh "cie-cie" hingga rekaman berakhir di `33:54`.)*
