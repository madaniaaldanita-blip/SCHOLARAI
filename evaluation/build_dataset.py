"""
Pembangun Dataset Uji Terkontrol SCHOLARAI (40 Profil Mahasiswa x 12 Beasiswa = 480 Pasangan Uji).

Dataset ini dirancang berdasarkan kriteria resmi pada docs/CRITERIA_SOURCE.md dan
kata kunci pada docs/KEYWORDS_SOURCE.md untuk mengevaluasi 4 metode rekomendasi di Python:
1. Rule-Based Filtering Only
2. TF-IDF Cosine Similarity Only
3. Hybrid 1 (Filtering-First + Bobot 60:40) - Metode Utama SCHOLARAI
4. Hybrid 2 (Cosine-First)
"""

import csv
import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from main import DATA_BEASISWA_DEFAULT
from services.recommendation_service import _check_layak_prodi

OUT_DIR = Path(__file__).resolve().parent
PROFILES_CSV = OUT_DIR / "data_uji_scholarai.csv"
PAIRS_CSV = OUT_DIR / "ground_truth_pairs.csv"

# 40 Skenario Profil Mahasiswa yang mencakup D3, D4, S1, S2, S3, PTN/PTS, kasus layak penuh,
# kasus batas (boundary), kasus esai generik/tidak relevan, dan kasus esai bagus namun gagal syarat resmi.
PROFILES = [
    # --- KELOMPOK A: D3 Vokasi (PTN & PTS) ---
    {
        "profile_id": "MHS-01",
        "kelompok_uji": "D3 Layak Pertamina & DataPrint",
        "nama_skenario": "D3 Teknik Sipil PTN aktif organisasi, esai lingkungan energi",
        "ipk": 3.45,
        "semester": 4,
        "prodi": "D3 Teknik Sipil",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 3500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Sebagai mahasiswa aktif organisasi kampus, saya menginisiasi proyek lingkungan dan energi "
            "berkelanjutan di masyarakat melalui inovasi pengelolaan sampah digital serta kontribusi sosial "
            "pemuda berprestasi penuh motivasi dan kreativitas."
        ),
        "essay_topic_relevance": {
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 100,
            "Beasiswa Bakti BCA": 75,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 75,
        },
    },
    {
        "profile_id": "MHS-02",
        "kelompok_uji": "D3 Gagal Semester Pertamina",
        "nama_skenario": "D3 Teknik Mesin PTN semester 6 (melewati batas D3 smt 4 Pertamina), layak DataPrint",
        "ipk": 3.30,
        "semester": 6,
        "prodi": "D3 Teknik Mesin",
        "jenis_pt": "PTN",
        "usia": 21,
        "penghasilan_ortu": 4000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya berfokus pada inovasi teknologi kreatif pemuda dan kontribusi digital bagi masyarakat "
            "dengan motivasi prestasi organisasi serta efisiensi energi ramah lingkungan."
        ),
        "essay_topic_relevance": {
            "Beasiswa DataPrint": 100,
            "Beasiswa Pertamina Sobat Bumi": 75,
        },
    },
    {
        "profile_id": "MHS-03",
        "kelompok_uji": "D3 Tanpa Organisasi",
        "nama_skenario": "D3 Akuntansi PTS tidak aktif organisasi, IPK tinggi, esai relevan",
        "ipk": 3.70,
        "semester": 3,
        "prodi": "D3 Akuntansi",
        "jenis_pt": "PTS",
        "usia": 19,
        "penghasilan_ortu": 5000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": False,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Kreativitas dan prestasi akademik memotivasi saya menciptakan inovasi digital di bidang "
            "lingkungan sosial masyarakat untuk kontribusi nyata pemuda."
        ),
        "essay_topic_relevance": {
            "Beasiswa DataPrint": 100,
            "Beasiswa Pertamina Sobat Bumi": 75,
        },
    },
    {
        "profile_id": "MHS-04",
        "kelompok_uji": "D3 Sedang Terima Beasiswa Lain",
        "nama_skenario": "D3 Manajemen Pemasaran PTN sudah terima KIP-K tapi esai sangat relevan",
        "ipk": 3.60,
        "semester": 2,
        "prodi": "D3 Manajemen Pemasaran",
        "jenis_pt": "PTN",
        "usia": 19,
        "penghasilan_ortu": 1800000,
        "sedang_terima_beasiswa_lain": True,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya aktif memimpin gerakan lingkungan energi berkelanjutan, inovasi sosial masyarakat, "
            "kreativitas digital pemuda, dan kontribusi nyata penuh motivasi."
        ),
        "essay_topic_relevance": {
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 100,
            "Beasiswa Bakti BCA": 75,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 75,
        },
    },

    # --- KELOMPOK B: D4 Sarjana Terapan (PTN & PTS) ---
    {
        "profile_id": "MHS-05",
        "kelompok_uji": "D4 Semester 4 Multibeasiswa",
        "nama_skenario": "D4 Teknik Informatika PTN smt 4, organisasi + SKTM, esai ekonomi & lingkungan",
        "ipk": 3.55,
        "semester": 4,
        "prodi": "D4 Teknik Informatika",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 1900000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Dari keluarga prasejahtera, bantuan ekonomi sangat memotivasi prestasi saya dalam inovasi "
            "digital lingkungan sosial masyarakat dan keberlanjutan energi pemuda Indonesia."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 100,
            "Beasiswa Bakti BCA": 75,
        },
    },
    {
        "profile_id": "MHS-06",
        "kelompok_uji": "D4 Semester 4 Non-SKTM",
        "nama_skenario": "D4 Analis Keuangan PTN smt 4, aktif organisasi, tanpa SKTM, esai umum",
        "ipk": 3.40,
        "semester": 4,
        "prodi": "D4 Analis Keuangan",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 6500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya mengikuti perkuliahan dengan disiplin serta aktif mengikuti kegiatan himpunan jurusan setiap minggu."
        ),
        "essay_topic_relevance": {},
    },
    {
        "profile_id": "MHS-07",
        "kelompok_uji": "D4 PTS Boundary IPK BCA Finance",
        "nama_skenario": "D4 Teknik Telekomunikasi PTS smt 5, IPK 3.40 (lolos BRILiaN, gagal BCA Finance PTS 3.50)",
        "ipk": 3.40,
        "semester": 5,
        "prodi": "D4 Teknik Telekomunikasi",
        "jenis_pt": "PTS",
        "usia": 21,
        "penghasilan_ortu": 2500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya mengembangkan inovasi teknologi perbankan digital keuangan dengan kepemimpinan kuat "
            "untuk karier profesional, komunikasi efektif, organisasi berprestasi, dan kreativitas pemuda."
        ),
        "essay_topic_relevance": {
            "BRILiaN Scholarship Program (BSP)": 100,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 100,
            "CIMB ASEAN Scholarship": 100,
            "Beasiswa DataPrint": 100,
            "Beasiswa Pertamina Sobat Bumi": 25,
        },
    },
    {
        "profile_id": "MHS-08",
        "kelompok_uji": "D4 PTS IPK Tinggi BCA Finance",
        "nama_skenario": "D4 Akuntansi Manajerial PTS smt 5, IPK 3.65, punya SKTM, siap ikatan dinas & organisasi",
        "ipk": 3.65,
        "semester": 5,
        "prodi": "D4 Akuntansi Manajerial",
        "jenis_pt": "PTS",
        "usia": 21,
        "penghasilan_ortu": 2200000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya meneliti inovasi digital keuangan perbankan modern serta kepemimpinan organisasi "
            "dan pengembangan komunikasi karier untuk prestasi pemuda berdaya saing."
        ),
        "essay_topic_relevance": {
            "BRILiaN Scholarship Program (BSP)": 100,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 100,
            "CIMB ASEAN Scholarship": 100,
            "Beasiswa DataPrint": 75,
        },
    },
    {
        "profile_id": "MHS-09",
        "kelompok_uji": "D4 PTN Semester 3 (Cek Vokasi vs Bakti BCA)",
        "nama_skenario": "D4 Rekayasa Perangkat Lunak PTN smt 3 (layak KSE, BSI, Pertamina, DataPrint; gagal Bakti BCA karena D4 vokasi)",
        "ipk": 3.50,
        "semester": 3,
        "prodi": "D4 Rekayasa Perangkat Lunak",
        "jenis_pt": "PTN",
        "usia": 19,
        "penghasilan_ortu": 2000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Berangkat dari keluarga prasejahtera, bantuan ekonomi memacu motivasi prestasi saya lewat "
            "kepemimpinan organisasi sosial masyarakat serta inovasi lingkungan energi digital."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 75,
        },
    },
    {
        "profile_id": "MHS-10",
        "kelompok_uji": "D4 Semester 7 Usia 22 (BRILiaN & DataPrint)",
        "nama_skenario": "D4 Teknik Komputer PTN smt 7 usia 22 siap BFLP, tidak aktif organisasi",
        "ipk": 3.45,
        "semester": 7,
        "prodi": "D4 Teknik Komputer",
        "jenis_pt": "PTN",
        "usia": 22,
        "penghasilan_ortu": 5500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": False,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya berambisi membangun karier teknologi digital keuangan perbankan melalui inovasi "
            "sistem pembayaran serta kepemimpinan tim transformasi digital."
        ),
        "essay_topic_relevance": {
            "BRILiaN Scholarship Program (BSP)": 75,
            "Beasiswa DataPrint": 50,
            "CIMB ASEAN Scholarship": 75,
        },
    },

    # --- KELOMPOK C: S1 Reguler PTN (Berbagai Semester & Kasus) ---
    {
        "profile_id": "MHS-11",
        "kelompok_uji": "S1 PTN Smt 3 Bakti BCA + BSI + KSE + Pertamina",
        "nama_skenario": "S1 Manajemen PTN smt 3 usia 19, SKTM + organisasi, esai sosial kepemimpinan",
        "ipk": 3.55,
        "semester": 3,
        "prodi": "S1 Manajemen",
        "jenis_pt": "PTN",
        "usia": 19,
        "penghasilan_ortu": 1800000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Kepemimpinan organisasi sosial dan pengembangan prestasi masyarakat menjadi motivasi saya. "
            "Bantuan ekonomi keluarga prasejahtera akan mendorong kontribusi lingkungan energi berkelanjutan "
            "dan kreativitas inovasi pemuda digital."
        ),
        "essay_topic_relevance": {
            "Beasiswa Bakti BCA": 100,
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 100,
        },
    },
    {
        "profile_id": "MHS-12",
        "kelompok_uji": "S1 PTN Smt 3 Tanpa SKTM (Bakti BCA)",
        "nama_skenario": "S1 Psikologi PTN smt 3 usia 20, aktif organisasi, tanpa SKTM, esai kepemimpinan sosial",
        "ipk": 3.40,
        "semester": 3,
        "prodi": "S1 Psikologi",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 7000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Melalui organisasi kemahasiswaan, saya melatih kepemimpinan sosial untuk pengembangan "
            "masyarakat, prestasi komunitas, serta kontribusi pemberdayaan pemuda kreatif."
        ),
        "essay_topic_relevance": {
            "Beasiswa Bakti BCA": 100,
            "Beasiswa Pertamina Sobat Bumi": 50,
            "Beasiswa DataPrint": 75,
        },
    },
    {
        "profile_id": "MHS-13",
        "kelompok_uji": "S1 PTN Smt 4 Djarum + BCA Finance + KSE + Pertamina",
        "nama_skenario": "S1 Akuntansi PTN smt 4, IPK 3.60, organisasi + SKTM, esai ekonomi & kreativitas",
        "ipk": 3.60,
        "semester": 4,
        "prodi": "S1 Akuntansi",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 2100000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Sebagai anak dari keluarga prasejahtera, bantuan ekonomi sangat memotivasi prestasi akademik "
            "saya. Saya juga menggerakkan inovasi digital pemuda serta kontribusi lingkungan sosial masyarakat."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 100,
            "Beasiswa Bakti BCA": 75,
        },
    },
    {
        "profile_id": "MHS-14",
        "kelompok_uji": "S1 PTN Smt 5 Perbankan (BRILiaN + CIMB Niaga + CIMB ASEAN)",
        "nama_skenario": "S1 Sistem Informasi PTN smt 5, IPK 3.72, usia 20, organisasi + ikatan dinas, esai fintech ASEAN",
        "ipk": 3.72,
        "semester": 5,
        "prodi": "S1 Sistem Informasi",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 6000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya merancang inovasi teknologi digital keuangan perbankan untuk karier regional ASEAN "
            "berbekal prestasi kepemimpinan organisasi, komunikasi tim, dan pengembangan sistem cerdas."
        ),
        "essay_topic_relevance": {
            "BRILiaN Scholarship Program (BSP)": 100,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 100,
            "CIMB ASEAN Scholarship": 100,
            "Beasiswa DataPrint": 75,
        },
    },
    {
        "profile_id": "MHS-15",
        "kelompok_uji": "S1 PTN Smt 5 Tolak Ikatan Dinas",
        "nama_skenario": "S1 Ilmu Komputer PTN smt 5, IPK 3.65, organisasi aktif, tidak bersedia ikatan dinas",
        "ipk": 3.65,
        "semester": 5,
        "prodi": "S1 Ilmu Komputer",
        "jenis_pt": "PTN",
        "usia": 21,
        "penghasilan_ortu": 4800000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya mengembangkan inovasi keuangan digital perbankan dan komunikasi organisasi kepemimpinan "
            "pemuda dengan prestasi kompetisi teknologi nasional."
        ),
        "essay_topic_relevance": {
            "Beasiswa CIMB Niaga (#KejarMimpi)": 100,
            "Beasiswa DataPrint": 100,
            "BRILiaN Scholarship Program (BSP)": 100,
            "CIMB ASEAN Scholarship": 100,
        },
    },
    {
        "profile_id": "MHS-16",
        "kelompok_uji": "S1 PTN Smt 7 Dexa Award Kesehatan",
        "nama_skenario": "S1 Farmasi PTN smt 7 dengan proposal riset herbal formulasi obat, tanpa organisasi",
        "ipk": 3.58,
        "semester": 7,
        "prodi": "S1 Farmasi",
        "jenis_pt": "PTN",
        "usia": 22,
        "penghasilan_ortu": 4500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": False,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": (
            "Proposal riset formulasi obat herbal dan senyawa sintetik biologis untuk diagnostik kesehatan manusia."
        ),
        "draf_esai": (
            "Penelitian farmasi ini meneliti efektivitas obat bahan alam herbal dan terapi diagnostik "
            "untuk meningkatkan kualitas kesehatan manusia secara berkelanjutan."
        ),
        "essay_topic_relevance": {
            "Dexa Award Science Scholarship (DASS)": 100,
        },
    },
    {
        "profile_id": "MHS-17",
        "kelompok_uji": "S1 PTN Smt 8 Dexa Award Gagal Tema Proposal",
        "nama_skenario": "S1 Teknik Elektro smt 8 punya proposal tapi bertema robotika industri (bukan kesehatan)",
        "ipk": 3.50,
        "semester": 8,
        "prodi": "S1 Teknik Elektro",
        "jenis_pt": "PTN",
        "usia": 22,
        "penghasilan_ortu": 5000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": "Proposal sistem otomasi lengan robotika berbasis sensor industri manufaktur.",
        "draf_esai": (
            "Saya berinovasi mengembangkan prestasi teknologi digital pemuda melalui otomatisasi otomasi industri "
            "serta kontribusi kreatif bagi masyarakat."
        ),
        "essay_topic_relevance": {
            "Beasiswa DataPrint": 100,
        },
    },
    {
        "profile_id": "MHS-18",
        "kelompok_uji": "S1 PTN Smt 2 BSI & KSE & Pertamina",
        "nama_skenario": "S1 Ekonomi Syariah PTN smt 2, IPK 3.25, SKTM + organisasi, esai ekonomi prasejahtera & lingkungan",
        "ipk": 3.25,
        "semester": 2,
        "prodi": "S1 Ekonomi Syariah",
        "jenis_pt": "PTN",
        "usia": 19,
        "penghasilan_ortu": 1500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Sebagai mahasiswa dari keluarga prasejahtera, bantuan ekonomi menumbuhkan motivasi prestasi "
            "untuk kontribusi sosial masyarakat, lingkungan energi berkelanjutan, dan kreativitas pemuda."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 75,
        },
    },
    {
        "profile_id": "MHS-19",
        "kelompok_uji": "S1 PTN Smt 1 DataPrint & CIMB ASEAN",
        "nama_skenario": "S1 Teknik Industri PTN smt 1 (baru masuk, IPK belum ada / 0.0), aktif organisasi",
        "ipk": 0.00,
        "semester": 1,
        "prodi": "S1 Teknik Industri",
        "jenis_pt": "PTN",
        "usia": 18,
        "penghasilan_ortu": 4000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Dengan kreativitas inovasi teknologi digital, saya bertekad memberi kontribusi prestasi pemuda "
            "yang penuh motivasi di kampus."
        ),
        "essay_topic_relevance": {
            "Beasiswa DataPrint": 100,
        },
    },
    {
        "profile_id": "MHS-20",
        "kelompok_uji": "S1 PTN IPK Rendah Esai Sangat Bagus (Uji False Positive Cosine)",
        "nama_skenario": "S1 Informatika PTN smt 5, IPK 2.65 (gagal hampir semua syarat IPK >= 3.00), esai sangat bagus penuh keyword",
        "ipk": 2.65,
        "semester": 5,
        "prodi": "S1 Informatika",
        "jenis_pt": "PTN",
        "usia": 21,
        "penghasilan_ortu": 4200000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Saya memimpin inovasi teknologi digital perbankan keuangan ASEAN dan aksi lingkungan energi "
            "berkelanjutan untuk kontribusi sosial masyarakat serta prestasi kepemimpinan karier pemuda."
        ),
        "essay_topic_relevance": {
            "Beasiswa DataPrint": 100,
            "BRILiaN Scholarship Program (BSP)": 100,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "CIMB ASEAN Scholarship": 100,
            "Beasiswa Bakti BCA": 75,
        },
    },

    # --- KELOMPOK D: S1 PTS & Edge Cases (Usia, PTN vs PTS, Esai Kosong/Generik) ---
    {
        "profile_id": "MHS-21",
        "kelompok_uji": "S1 PTS Boundary IPK 3.35 (Gagal BCA Finance PTS 3.50, Lolos Djarum/DataPrint)",
        "nama_skenario": "S1 Ilmu Komunikasi PTS smt 4, IPK 3.35, punya SKTM & organisasi, esai tidak ditulis",
        "ipk": 3.35,
        "semester": 4,
        "prodi": "S1 Ilmu Komunikasi",
        "jenis_pt": "PTS",
        "usia": 20,
        "penghasilan_ortu": 1900000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": "",
        "essay_topic_relevance": {},
    },
    {
        "profile_id": "MHS-22",
        "kelompok_uji": "S1 PTS Smt 3 Esai Generik Tidak Nyambung (Uji Rule-Based vs Hybrid)",
        "nama_skenario": "S1 Teknik Sipil PTS smt 3, IPK 3.55, organisasi aktif, tapi draf esai sangat generik tentang hobi",
        "ipk": 3.55,
        "semester": 3,
        "prodi": "S1 Teknik Sipil",
        "jenis_pt": "PTS",
        "usia": 19,
        "penghasilan_ortu": 4500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": "Waktu luang saya dihabiskan untuk olahraga lari pagi, membaca novel fiksi, dan bermain musik gitar.",
        "essay_topic_relevance": {},
    },
    {
        "profile_id": "MHS-23",
        "kelompok_uji": "S1 PTS Smt 4 Lolos Djarum & BCA Finance + Pertamina",
        "nama_skenario": "S1 Teknik Informatika PTS smt 4, IPK 3.62, SKTM + organisasi, esai lingkungan energi",
        "ipk": 3.62,
        "semester": 4,
        "prodi": "S1 Teknik Informatika",
        "jenis_pt": "PTS",
        "usia": 20,
        "penghasilan_ortu": 2000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Dengan inovasi teknologi digital, saya mendorong aksi lingkungan energi berkelanjutan "
            "bagi masyarakat sosial serta kreativitas prestasi pemuda."
        ),
        "essay_topic_relevance": {
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 100,
            "Beasiswa Bakti BCA": 75,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 75,
        },
    },
    {
        "profile_id": "MHS-24",
        "kelompok_uji": "S1 PTS Smt 5 Usia 23 (Lewat Batas Usia 22 BRILiaN & CIMB Niaga)",
        "nama_skenario": "S1 Akuntansi PTS smt 5, IPK 3.55, usia 23 (lolos CIMB ASEAN <=25 & DataPrint; gagal BRILiaN/CIMB Niaga <=22)",
        "ipk": 3.55,
        "semester": 5,
        "prodi": "S1 Akuntansi",
        "jenis_pt": "PTS",
        "usia": 23,
        "penghasilan_ortu": 5000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Sebagai pemimpin organisasi di bidang perbankan keuangan ASEAN, saya mengembangkan inovasi "
            "digital untuk karier komunikasi berprestasi dan kontribusi pemuda."
        ),
        "essay_topic_relevance": {
            "CIMB ASEAN Scholarship": 100,
            "Beasiswa DataPrint": 75,
            "BRILiaN Scholarship Program (BSP)": 75,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 75,
            "Beasiswa Bakti BCA": 75,
        },
    },
    {
        "profile_id": "MHS-25",
        "kelompok_uji": "S1 PTS Smt 6 Dexa Award & DataPrint",
        "nama_skenario": "S1 Bioteknologi PTS smt 6, IPK 3.45, punya proposal kesehatan herbal + organisasi",
        "ipk": 3.45,
        "semester": 6,
        "prodi": "S1 Bioteknologi",
        "jenis_pt": "PTS",
        "usia": 21,
        "penghasilan_ortu": 4700000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": "Proposal riset formulasi herbal dan diagnostik biologis untuk penyakit metabolik.",
        "draf_esai": (
            "Proposal riset formulasi obat herbal biologis untuk diagnostik kesehatan manusia ini juga "
            "mengajak kontribusi inovasi pemuda digital penuh motivasi prestasi."
        ),
        "essay_topic_relevance": {
            "Dexa Award Science Scholarship (DASS)": 100,
            "Beasiswa DataPrint": 75,
            "Beasiswa Pertamina Sobat Bumi": 50,
        },
    },
    {
        "profile_id": "MHS-26",
        "kelompok_uji": "S1 PTS Gagal PTN-Only (KSE & BSI & Bakti BCA)",
        "nama_skenario": "S1 Ekonomi Pembangunan PTS smt 3, IPK 3.70, punya SKTM & organisasi, esai prasejahtera & kepemimpinan",
        "ipk": 3.70,
        "semester": 3,
        "prodi": "S1 Ekonomi Pembangunan",
        "jenis_pt": "PTS",
        "usia": 20,
        "penghasilan_ortu": 1600000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Bantuan ekonomi keluarga prasejahtera sangat memotivasi prestasi serta kepemimpinan "
            "organisasi sosial saya dalam kontribusi lingkungan masyarakat dan kreativitas pemuda."
        ),
        "essay_topic_relevance": {
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 75,
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Bakti BCA": 100,
        },
    },
    {
        "profile_id": "MHS-27",
        "kelompok_uji": "S1 PTN Smt 5 Esai Tidak Relevan Meski Layak Admin (Uji Filtering vs Hybrid)",
        "nama_skenario": "S1 Teknik Mesin PTN smt 5, IPK 3.55, usia 20, organisasi + ikatan dinas, tapi esai salah fokus ke kuliner",
        "ipk": 3.55,
        "semester": 5,
        "prodi": "S1 Teknik Mesin",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 3800000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": "Saya menyukai resep masakan tradisional nusantara dan bercita-cita membuka kafe roti keluarga.",
        "essay_topic_relevance": {},
    },
    {
        "profile_id": "MHS-28",
        "kelompok_uji": "S1 PTN Smt 4 IPK 3.00 Tepat Ambang Batas",
        "nama_skenario": "S1 Pendidikan Matematika PTN smt 4, IPK pas 3.00, SKTM + organisasi, esai motivasi prasejahtera",
        "ipk": 3.00,
        "semester": 4,
        "prodi": "S1 Pendidikan Matematika",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 1700000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Dukungan bantuan ekonomi keluarga prasejahtera meningkatkan motivasi prestasi saya di sekolah "
            "serta kepedulian lingkungan sosial masyarakat."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Pertamina Sobat Bumi": 50,
        },
    },
    {
        "profile_id": "MHS-29",
        "kelompok_uji": "S1 PTN Smt 6 IPK 3.29 (Tepat di Bawah 3.30 BCA Finance PTN)",
        "nama_skenario": "S1 Hukum PTN smt 6, IPK 3.29, SKTM + ikatan dinas + organisasi, esai perbankan & ekonomi",
        "ipk": 3.29,
        "semester": 6,
        "prodi": "S1 Hukum",
        "jenis_pt": "PTN",
        "usia": 21,
        "penghasilan_ortu": 2000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Inovasi hukum perbankan keuangan digital ASEAN serta bantuan ekonomi keluarga prasejahtera "
            "menjadi motivasi karier kepemimpinan saya dalam organisasi dan kontribusi lingkungan masyarakat."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "BRILiaN Scholarship Program (BSP)": 100,
            "CIMB ASEAN Scholarship": 100,
            "Beasiswa Pertamina Sobat Bumi": 75,
            "Beasiswa DataPrint": 75,
        },
    },
    {
        "profile_id": "MHS-30",
        "kelompok_uji": "S1 PTN Smt 3 Bakti BCA Usia 22 (Gagal Usia <=21)",
        "nama_skenario": "S1 Sastra Inggris PTN smt 3 usia 22 (gagal Bakti BCA usia <=21), esai kepemimpinan sosial",
        "ipk": 3.45,
        "semester": 3,
        "prodi": "S1 Sastra Inggris",
        "jenis_pt": "PTN",
        "usia": 22,
        "penghasilan_ortu": 3500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Pengembangan prestasi kepemimpinan sosial organisasi dan kontribusi masyarakat menjadi fokus "
            "aksi pemuda kreatif dalam inovasi lingkungan berkelanjutan."
        ),
        "essay_topic_relevance": {
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 75,
            "Beasiswa Bakti BCA": 100,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 75,
        },
    },

    # --- KELOMPOK E: S2 & S3 Pascasarjana (DDP, Dexa Award, CIMB ASEAN, Negative Controls) ---
    {
        "profile_id": "MHS-31",
        "kelompok_uji": "S2 Yayasan DDP Pancasila",
        "nama_skenario": "S2 Ilmu Administrasi Publik PTN smt 2, proposal tesis Tiga Ranah Pancasila",
        "ipk": 3.68,
        "semester": 2,
        "prodi": "S2 Ilmu Administrasi Publik",
        "jenis_pt": "PTN",
        "usia": 24,
        "penghasilan_ortu": 4500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": (
            "Proposal penelitian tesis mengenai implementasi nilai Pancasila pada tata kelola pemerintahan "
            "dan tata sejahtera ekonomi kerakyatan."
        ),
        "draf_esai": (
            "Tesis penelitian ini mengkaji penerapan Pancasila meliputi tata nilai, tata kelola, dan "
            "tata sejahtera dalam kebijakan publik nasional melalui proposal riset terstruktur."
        ),
        "essay_topic_relevance": {
            "Beasiswa Yayasan Dana Darma Pancasila (DDP)": 100,
        },
    },
    {
        "profile_id": "MHS-32",
        "kelompok_uji": "S2 Dexa Award Farmasi",
        "nama_skenario": "S2 Ilmu Farmasi PTS smt 2, IPK 3.70, proposal riset obat sintetik & diagnostik",
        "ipk": 3.70,
        "semester": 2,
        "prodi": "S2 Ilmu Farmasi",
        "jenis_pt": "PTS",
        "usia": 24,
        "penghasilan_ortu": 5000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": False,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": (
            "Proposal riset pengembangan obat sintetik dan biologis herbal terstandar untuk formulasi terapi kesehatan manusia."
        ),
        "draf_esai": (
            "Riset farmasi berfokus pada formulasi obat sintetik, bahan alam herbal, dan metode diagnostik "
            "untuk peningkatan kesehatan manusia dalam proposal penelitian tesis."
        ),
        "essay_topic_relevance": {
            "Dexa Award Science Scholarship (DASS)": 100,
        },
    },
    {
        "profile_id": "MHS-33",
        "kelompok_uji": "S2 CIMB ASEAN + DDP",
        "nama_skenario": "S2 Keuangan & Perbankan PTN smt 1, usia 24, organisasi + ikatan dinas + proposal tata kelola Pancasila",
        "ipk": 3.75,
        "semester": 1,
        "prodi": "S2 Keuangan dan Perbankan",
        "jenis_pt": "PTN",
        "usia": 24,
        "penghasilan_ortu": 6000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": (
            "Proposal penelitian tesis tata kelola perbankan syariah berlandaskan nilai Pancasila dan tata sejahtera."
        ),
        "draf_esai": (
            "Saya memadukan karier perbankan keuangan digital ASEAN dengan kepemimpinan organisasi serta "
            "proposal penelitian tesis tata nilai dan tata kelola Pancasila."
        ),
        "essay_topic_relevance": {
            "CIMB ASEAN Scholarship": 100,
            "Beasiswa Yayasan Dana Darma Pancasila (DDP)": 100,
        },
    },
    {
        "profile_id": "MHS-34",
        "kelompok_uji": "S2 CIMB ASEAN Gagal Semester 3 (S2 Max Smt 2)",
        "nama_skenario": "S2 Manajemen Bisnis PTN smt 3 (melewati batas S2 max_semester 2 CIMB ASEAN), esai keuangan ASEAN",
        "ipk": 3.60,
        "semester": 3,
        "prodi": "S2 Manajemen Bisnis",
        "jenis_pt": "PTN",
        "usia": 24,
        "penghasilan_ortu": 5500000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Inovasi digital perbankan keuangan ASEAN serta kepemimpinan organisasi menjadi jalur karier masa depan saya."
        ),
        "essay_topic_relevance": {
            "CIMB ASEAN Scholarship": 100,
            "BRILiaN Scholarship Program (BSP)": 100,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 75,
        },
    },
    {
        "profile_id": "MHS-35",
        "kelompok_uji": "S3 Yayasan DDP Disertasi",
        "nama_skenario": "S3 Ilmu Hukum PTN smt 4, IPK 3.80, proposal disertasi gotong royong & keadilan sosial Pancasila",
        "ipk": 3.80,
        "semester": 4,
        "prodi": "S3 Ilmu Hukum",
        "jenis_pt": "PTN",
        "usia": 32,
        "penghasilan_ortu": 0,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": (
            "Proposal penelitian disertasi mengenai rekonstruksi hukum keadilan sosial Pancasila, "
            "tata nilai, tata kelola, dan tata sejahtera."
        ),
        "draf_esai": (
            "Disertasi doktoral ini menelaah tata nilai, tata kelola, dan tata sejahtera Pancasila sebagai "
            "fondasi keadilan sosial dan ekonomi kerakyatan melalui proposal penelitian mendalam."
        ),
        "essay_topic_relevance": {
            "Beasiswa Yayasan Dana Darma Pancasila (DDP)": 100,
        },
    },
    {
        "profile_id": "MHS-36",
        "kelompok_uji": "S3 Gagal DDP (Proposal Tidak Bertema Pancasila)",
        "nama_skenario": "S3 Teknik Mesin PTN smt 3 punya proposal tapi tema metalurgi (bukan Tiga Ranah Pancasila)",
        "ipk": 3.70,
        "semester": 3,
        "prodi": "S3 Teknik Mesin",
        "jenis_pt": "PTN",
        "usia": 30,
        "penghasilan_ortu": 0,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": False,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": "Disertasi rekayasa paduan logam titanium untuk turbin pembangkit panas bumi.",
        "draf_esai": "Penelitian disertasi ini menguji ketahanan korosi material paduan logam suhu tinggi.",
        "essay_topic_relevance": {},
    },

    # --- KELOMPOK F: Kasus Khusus Tambahan (Memperkaya Variasi Uji) ---
    {
        "profile_id": "MHS-37",
        "kelompok_uji": "S1 PTN Smt 5 Full Package Tidak Terima Beasiswa",
        "nama_skenario": "S1 Teknik Elektro PTN smt 5, IPK 3.68, SKTM + organisasi + ikatan dinas, esai komplit",
        "ipk": 3.68,
        "semester": 5,
        "prodi": "S1 Teknik Elektro",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 1750000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Dari keluarga prasejahtera, bantuan ekonomi memicu inovasi teknologi digital perbankan "
            "keuangan ASEAN, kepemimpinan organisasi komunikasi, serta aksi lingkungan energi masyarakat."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "BRILiaN Scholarship Program (BSP)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa CIMB Niaga (#KejarMimpi)": 100,
            "Beasiswa DataPrint": 25,
            "CIMB ASEAN Scholarship": 100,
        },
    },
    {
        "profile_id": "MHS-38",
        "kelompok_uji": "S1 Sedang Terima Beasiswa Lain (Blokir Semua Syarat Bebas Beasiswa)",
        "nama_skenario": "S1 Manajemen PTN smt 4, profil sempurna & esai sempurna tapi sedang menerima beasiswa lain",
        "ipk": 3.85,
        "semester": 4,
        "prodi": "S1 Manajemen",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 1500000,
        "sedang_terima_beasiswa_lain": True,
        "punya_sktm": True,
        "aktif_organisasi": True,
        "punya_sertifikat_prestasi": True,
        "bersedia_ikatan_dinas": True,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": (
            "Bantuan ekonomi keluarga prasejahtera, inovasi keuangan perbankan digital ASEAN, serta aksi "
            "lingkungan energi sosial masyarakat menguatkan prestasi kepemimpinan saya."
        ),
        "essay_topic_relevance": {
            "Beasiswa Karya Salemba Empat (KSE)": 100,
            "Beasiswa Pertamina Sobat Bumi": 100,
            "Beasiswa DataPrint": 100,
            "CIMB ASEAN Scholarship": 100,
        },
    },
    {
        "profile_id": "MHS-39",
        "kelompok_uji": "S1 PTN Smt 4 Tanpa Organisasi & Tanpa SKTM (Tidak Ada Yang Layak)",
        "nama_skenario": "S1 Ilmu Sejarah PTN smt 4, IPK 3.20, tanpa organisasi, tanpa SKTM, tanpa proposal, esai kosong",
        "ipk": 3.20,
        "semester": 4,
        "prodi": "S1 Ilmu Sejarah",
        "jenis_pt": "PTN",
        "usia": 20,
        "penghasilan_ortu": 6000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": False,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": False,
        "ringkasan_proposal": "",
        "draf_esai": "",
        "essay_topic_relevance": {},
    },
    {
        "profile_id": "MHS-40",
        "kelompok_uji": "S2 PTS IPK 2.95 Gagal DDP & CIMB ASEAN, Lolos Dexa (Tanpa Batas IPK)",
        "nama_skenario": "S2 Biologi PTS smt 2, IPK 2.95, punya proposal kesehatan obat herbal, tanpa organisasi",
        "ipk": 2.95,
        "semester": 2,
        "prodi": "S2 Biologi",
        "jenis_pt": "PTS",
        "usia": 25,
        "penghasilan_ortu": 5000000,
        "sedang_terima_beasiswa_lain": False,
        "punya_sktm": False,
        "aktif_organisasi": False,
        "punya_sertifikat_prestasi": False,
        "bersedia_ikatan_dinas": False,
        "punya_proposal_penelitian": True,
        "ringkasan_proposal": "Proposal riset formulasi ekstrak herbal biologis sebagai kandidat obat penyakit infeksi.",
        "draf_esai": (
            "Proposal penelitian biologis ini meneliti formulasi obat herbal untuk kesehatan manusia "
            "dan uji diagnostik senyawa aktif alami."
        ),
        "essay_topic_relevance": {
            "Dexa Award Science Scholarship (DASS)": 100,
        },
    },
]


def check_official_admin_rule(profile: dict, bsw: dict):
    """Mengecek syarat resmi per beasiswa secara deterministik dari aturan CRITERIA_SOURCE.md."""
    nama = bsw["nama"].lower()
    prodi = profile["prodi"]
    prodi_l = prodi.lower()
    jenis_pt = profile["jenis_pt"].upper()
    ipk = float(profile["ipk"])
    semester = int(profile["semester"])
    usia = int(profile["usia"])

    is_d3 = "d3" in prodi_l
    is_s2 = "s2" in prodi_l
    is_s3 = "s3" in prodi_l

    checks = []

    # 1. IPK
    min_ipk = bsw["min_ipk_pts"] if (jenis_pt == "PTS" and bsw["min_ipk_pts"] is not None) else bsw["min_ipk"]
    checks.append(ipk >= float(min_ipk))

    # 2. Semester (DDP & Dexa tidak menetapkan batas kaku di kriteria)
    if "darma pancasila" in nama or "dexa award" in nama:
        pass
    else:
        max_smt = int(bsw["max_semester"])
        if is_d3 and "sobat bumi" in nama:
            max_smt = min(max_smt, 4)
        elif is_s2 and "cimb asean" in nama:
            max_smt = min(max_smt, 2)
        checks.append(int(bsw["min_semester"]) <= semester <= max_smt)

    # 3. Jenjang & Prodi
    checks.append(_check_layak_prodi(prodi, bsw["prodi_diizinkan"]))

    # 4. Jenis PT
    if bsw["jenis_pt_diizinkan"] in ("PTN", "PTS"):
        checks.append(jenis_pt == bsw["jenis_pt_diizinkan"])

    # 5. Batas usia
    if bsw["max_usia"] is not None:
        checks.append(usia <= int(bsw["max_usia"]))

    # 6. Bebas beasiswa lain
    if bsw.get("wajib_bebas_beasiswa", True):
        checks.append(not profile["sedang_terima_beasiswa_lain"])

    # 7. SKTM
    if bsw.get("wajib_sktm", False):
        checks.append(bool(profile["punya_sktm"]))

    # 8. Organisasi
    if bsw.get("wajib_organisasi", False):
        checks.append(bool(profile["aktif_organisasi"]))

    # 9. Ikatan dinas
    if bsw.get("wajib_ikatan_dinas", False):
        checks.append(bool(profile["bersedia_ikatan_dinas"]))

    # 10. Proposal penelitian & tema wajib
    if bsw.get("wajib_proposal_penelitian", False):
        prop_txt = profile["ringkasan_proposal"].lower()
        if "darma pancasila" in nama:
            tema_ok = any(k in prop_txt for k in ("pancasila", "tata nilai", "tata kelola", "tata sejahtera", "ekonomi kerakyatan", "keadilan sosial"))
            checks.append(bool(profile["punya_proposal_penelitian"]) and tema_ok)
        elif "dexa award" in nama:
            tema_ok = any(k in prop_txt for k in ("kesehatan", "obat", "farmasi", "sintetik", "biologis", "herbal", "formulasi", "diagnostik"))
            checks.append(bool(profile["punya_proposal_penelitian"]) and tema_ok)
        else:
            checks.append(bool(profile["punya_proposal_penelitian"]))

    passed = sum(1 for c in checks if c)
    total = len(checks)
    return (passed == total), (passed / total) * 100.0


def build_files():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "profile_id",
        "kelompok_uji",
        "nama_skenario",
        "ipk",
        "semester",
        "prodi",
        "jenis_pt",
        "usia",
        "penghasilan_ortu",
        "sedang_terima_beasiswa_lain",
        "punya_sktm",
        "aktif_organisasi",
        "punya_sertifikat_prestasi",
        "bersedia_ikatan_dinas",
        "punya_proposal_penelitian",
        "ringkasan_proposal",
        "draf_esai",
        "target_beasiswa_layak_penuh",
        "essay_topic_relevance_json",
    ]

    pair_rows = []
    profile_rows = []

    for p in PROFILES:
        rel_map = p["essay_topic_relevance"]
        layak_penuh_list = []

        for bsw in DATA_BEASISWA_DEFAULT:
            bname = bsw["nama"]
            admin_ok, admin_pct = check_official_admin_rule(p, bsw)
            wajib_esai = bool(bsw.get("wajib_esai", True)) and bool((bsw.get("keywords_esai") or "").strip())

            if wajib_esai:
                esai_manual = int(rel_map.get(bname, 0))
                # Relevan penuh jika lolos syarat administratif resmi 100% dan topik esai dinilai relevan (>= 50)
                ground_truth_layak = 1 if (admin_ok and esai_manual >= 50) else 0
                # Skor target rubrik ahli (skala 0-100): 60% kepatuhan syarat resmi + 40% kesesuaian topik esai manual
                target_rubrik_score = round((0.6 * admin_pct) + (0.4 * esai_manual), 2)
            else:
                esai_manual = None
                ground_truth_layak = 1 if admin_ok else 0
                target_rubrik_score = round(admin_pct, 2)

            if ground_truth_layak == 1:
                layak_penuh_list.append(bname)

            pair_rows.append({
                "profile_id": p["profile_id"],
                "beasiswa_nama": bname,
                "wajib_esai": int(wajib_esai),
                "admin_ok": int(admin_ok),
                "admin_pct": round(admin_pct, 2),
                "esai_relevance_rubric": esai_manual if esai_manual is not None else "",
                "ground_truth_layak": ground_truth_layak,
                "target_rubrik_score": target_rubrik_score,
            })

        row = {k: p[k] for k in fieldnames if k in p}
        row["target_beasiswa_layak_penuh"] = "; ".join(layak_penuh_list)
        row["essay_topic_relevance_json"] = json.dumps(rel_map, ensure_ascii=False)
        profile_rows.append(row)

    with open(PROFILES_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(profile_rows)

    pair_fields = [
        "profile_id",
        "beasiswa_nama",
        "wajib_esai",
        "admin_ok",
        "admin_pct",
        "esai_relevance_rubric",
        "ground_truth_layak",
        "target_rubrik_score",
    ]
    with open(PAIRS_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=pair_fields)
        writer.writeheader()
        writer.writerows(pair_rows)

    pos = sum(r["ground_truth_layak"] for r in pair_rows)
    neg = len(pair_rows) - pos
    print(f"Dataset berhasil dibuat: {len(profile_rows)} profil, {len(pair_rows)} pasangan uji (Positif={pos}, Negatif={neg}).")
    print(f"File: {PROFILES_CSV} & {PAIRS_CSV}")


if __name__ == "__main__":
    build_files()
