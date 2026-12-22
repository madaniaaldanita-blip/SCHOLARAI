"""
SCHOLARAI — Sistem Simulasi Rekomendasi Beasiswa (FastAPI Entry Point)

Catatan Konfigurasi & Penyesuaian Aktif:
- Cakupan proposal penelitian (`wajib_proposal_penelitian`):
  Input proposal di frontend (`index.html`) ditampilkan khusus untuk jenjang S2 dan S3,
  selaras dengan `prodi_diizinkan` pada DDP (`S2/S3`) dan Dexa Award (`S2`).
  Proposal (`ringkasan_proposal`) dievaluasi tersendiri di kriteria terstruktur & kesesuaian tema AI,
  terpisah dari perhitungan TF-IDF (40%) yang murni menghitung `draf_esai`.
- Tampilan hasil simulasi & riwayat (`index.html`, `routers/mahasiswa.py`):
  Kartu rekomendasi, daftar rekomendasi, tabel Riwayat Simulasi Saya, dan Detail Riwayat
  menampilkan rasio syarat terpenuhi (`X/Y` / `X/Y syarat`), serta ringkasan Evaluasi AI terstruktur
  (Esai: Sudah Baik, Bagian yang Perlu Diubah, Saran Kalimat Pengganti; Proposal: Kesesuaian Tema Proposal)
  tanpa menonjolkan persentase mentah Text Similarity.
- Evaluasi AI mendukung Cloud LLM (Groq/Gemini) dengan fallback Ollama lokal.
- Revisi Salma (`REV-S1` s.d. `REV-S4` pada `landing.html` & `index.html`):
  * `REV-S1` (`landing.html`): penegasan kurasi manual 12 beasiswa BUMN/swasta (LPDP & KIP-K di luar sistem) serta pemisahan TF-IDF (khusus draf esai) dari proposal penelitian.
  * `REV-S2` (`index.html`): label tombol pilihan cepat katalog diubah menjadi `Afirmasi / Keringanan UKT` (tanpa `KIP`).
  * `REV-S3` (`index.html`): label & hint input proposal diselaraskan untuk evaluasi tema resmi & AI (tetap khusus jenjang S2 dan S3).
  * `REV-S4` (`index.html`): Tab Eksplorasi TF-IDF dilengkapi penjelasan Stopword Removal & Mode Hybrid (prioritas bobot lebih besar pada Kriteria Terstruktur + kemiripan teks TF-IDF draf esai, tanpa angka persen).
- Sinkronisasi kode & dokumentasi:
  * Input `#mhs_smt` (`index.html`) disamakan menjadi `max="14"` mengikuti validasi backend (`routers/mahasiswa.py`).
  * `services/recommendation_service.py` dibersihkan dari sisa cabang `lpdp`, `bpi`, dan `unggulan` di luar 12 beasiswa BUMN/swasta.
  * `docs/PROJECT_SPEC.md` diselaraskan ke alur terbaru (landing page `/`, login email + OTP, Sastrawi Stopword Removal + Stemmer, serta Cloud LLM Groq/Gemini dengan fallback Ollama).
"""

import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from database import get_db, Base, engine, SessionLocal
from models.user import User
from models.beasiswa import Beasiswa
from models.riwayat import RiwayatSimulasi
from services.auth_service import hash_password
from routers import auth_router, simulasi_router, mahasiswa_router, admin_router

DATA_BEASISWA_DEFAULT = [
    {
        "nama": "Beasiswa Djarum Plus",
        "penyelenggara": "Djarum Foundation",
        "min_ipk": 3.00,
        "min_ipk_pts": None,
        "min_semester": 4,
        "max_semester": 4,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D4/S1)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": False,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": True,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "",
        "nominal_bantuan": "Rp 1.000.000,-/bulan",
        "periode": "1 Tahun"
    },
    {
        "nama": "Beasiswa BCA Finance",
        "penyelenggara": "BCA Finance",
        "min_ipk": 3.30,
        "min_ipk_pts": 3.50,
        "min_semester": 4,
        "max_semester": 6,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D4/S1)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": False,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": True,
        "wajib_organisasi": False,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "",
        "nominal_bantuan": "Rp 3.500.000,-/semester",
        "periode": "1 Tahun"
    },
    {
        "nama": "Beasiswa Karya Salemba Empat (KSE)",
        "penyelenggara": "Yayasan KSE",
        "min_ipk": 3.00,
        "min_ipk_pts": None,
        "min_semester": 2,
        "max_semester": 8,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D4/S1)",
        "jenis_pt_diizinkan": "PTN",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": True,
        "wajib_organisasi": False,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "ekonomi, prasejahtera, keluarga, prestasi, motivasi, bantuan",
        "nominal_bantuan": "Rp 750.000,-/bulan",
        "periode": "1 Tahun (dapat diperpanjang)"
    },
    {
        "nama": "BRILiaN Scholarship Program (BSP)",
        "penyelenggara": "Bank BRI (BUMN)",
        "min_ipk": 3.25,
        "min_ipk_pts": None,
        "min_semester": 5,
        "max_semester": 7,
        "max_usia": 22,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D4/S1)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": False,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": True,
        "keywords_esai": "inovasi, digital, keuangan, perbankan, teknologi, kepemimpinan, karier",
        "nominal_bantuan": "Biaya pendidikan + uang saku + jalur BFLP",
        "periode": "Semester 5 s.d. lulus"
    },
    {
        "nama": "Beasiswa Pertamina Sobat Bumi",
        "penyelenggara": "Pertamina Foundation (BUMN)",
        "min_ipk": 3.00,
        "min_ipk_pts": None,
        "min_semester": 2,
        "max_semester": 6,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D3/D4/S1)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": True,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "lingkungan, energi, keberlanjutan, sosial, masyarakat, kontribusi, inovasi",
        "nominal_bantuan": "Bantuan UKT + biaya hidup + aksi lingkungan",
        "periode": "1 Tahun (dapat diperpanjang)"
    },
    {
        "nama": "Beasiswa BSI Scholarship (Inspirasi)",
        "penyelenggara": "BSI Maslahat & Bank Syariah Indonesia (BUMN)",
        "min_ipk": 3.00,
        "min_ipk_pts": None,
        "min_semester": 2,
        "max_semester": 3,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D4/S1)",
        "jenis_pt_diizinkan": "PTN",
        "wajib_esai": False,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": True,
        "wajib_organisasi": False,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "",
        "nominal_bantuan": "Rp 3.000.000,-/semester (UKT) + pembinaan",
        "periode": "Maksimal 6 semester"
    },
    {
        "nama": "Beasiswa Bakti BCA",
        "penyelenggara": "PT Bank Central Asia Tbk (Swasta)",
        "min_ipk": 3.00,
        "min_ipk_pts": None,
        "min_semester": 3,
        "max_semester": 3,
        "max_usia": 21,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (S1 Non-Vokasi)",
        "jenis_pt_diizinkan": "PTN",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": True,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "kepemimpinan, sosial, kontribusi, organisasi, prestasi, masyarakat, pengembangan",
        "nominal_bantuan": "Subsidi UKT + uang saku + Bakti Champions",
        "periode": "1 Tahun"
    },
    {
        "nama": "Beasiswa CIMB Niaga (#KejarMimpi)",
        "penyelenggara": "PT Bank CIMB Niaga Tbk (Swasta)",
        "min_ipk": 3.25,
        "min_ipk_pts": None,
        "min_semester": 5,
        "max_semester": 5,
        "max_usia": 22,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D4/S1)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": True,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "prestasi, kepemimpinan, organisasi, inovasi, keuangan, komunikasi, pengembangan",
        "nominal_bantuan": "Biaya kuliah + biaya hidup + penunjang",
        "periode": "Semester 5 s.d. 8"
    },
    {
        "nama": "Beasiswa DataPrint",
        "penyelenggara": "PT DataPrint (Swasta)",
        "min_ipk": 0.00,
        "min_ipk_pts": None,
        "min_semester": 1,
        "max_semester": 8,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (D3/D4/S1)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": True,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "keywords_esai": "kreativitas, inovasi, prestasi, motivasi, kontribusi, pemuda, digital",
        "nominal_bantuan": "Rp 500.000,- (dana tunai sekali terima)",
        "periode": "Per Periode"
    },
    {
        "nama": "Beasiswa Yayasan Dana Darma Pancasila (DDP)",
        "penyelenggara": "Yayasan Dana Darma Pancasila (Swasta)",
        "min_ipk": 3.00,
        "min_ipk_pts": None,
        "min_semester": 1,
        "max_semester": 10,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (S2/S3)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": False,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "wajib_proposal_penelitian": True,
        "keywords_esai": "pancasila, tata nilai, tata kelola, tata sejahtera, tesis, disertasi, penelitian, proposal",
        "nominal_bantuan": "Rp 10.000.000 (S2) / Rp 17.500.000 (S3)",
        "periode": "Tesis S2 (1 thn) / Disertasi S3 (2-3 thn)"
    },
    {
        "nama": "Dexa Award Science Scholarship (DASS)",
        "penyelenggara": "Dexa Group (Swasta)",
        "min_ipk": 0.00,
        "min_ipk_pts": None,
        "min_semester": 1,
        "max_semester": 8,
        "max_usia": None,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (S2)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": False,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": False,
        "wajib_proposal_penelitian": True,
        "keywords_esai": "kesehatan manusia, obat, farmasi, sintetik, biologis, herbal, formulasi, diagnostik, riset, proposal",
        "nominal_bantuan": "Beasiswa penuh S2 + biaya riset tesis",
        "periode": "Hingga lulus S2 (maks. 2 tahun)"
    },
    {
        "nama": "CIMB ASEAN Scholarship",
        "penyelenggara": "CIMB Group (Swasta)",
        "min_ipk": 3.25,
        "min_ipk_pts": None,
        "min_semester": 1,
        "max_semester": 6,
        "max_usia": 25,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "Semua Program Studi (S1/S2)",
        "jenis_pt_diizinkan": "PTN/PTS",
        "wajib_esai": True,
        "wajib_bebas_beasiswa": True,
        "wajib_sktm": False,
        "wajib_organisasi": True,
        "wajib_sertifikat_prestasi": False,
        "wajib_ikatan_dinas": True,
        "wajib_proposal_penelitian": False,
        "keywords_esai": "perbankan, keuangan, kepemimpinan, asean, karier, organisasi, inovasi, digital",
        "nominal_bantuan": "Beasiswa penuh (kuliah, biaya hidup, laptop & tiket)",
        "periode": "Hingga lulus (sisa studi min. 1 tahun)"
    }
]

def ensure_schema_migrations():
    """Migrasi ringan otomatis untuk menambahkan kolom baru pada tabel lama (SQLite/MySQL)."""
    try:
        inspector = inspect(engine)
        table_names = inspector.get_table_names()

        if "beasiswa" in table_names:
            cols = [c["name"] for c in inspector.get_columns("beasiswa")]
            if "wajib_esai" not in cols:
                with engine.begin() as conn:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN wajib_esai BOOLEAN NOT NULL DEFAULT 1"))
                    # Set default tanpa esai untuk beasiswa administratif (KIP Kuliah & BCA Finance)
                    conn.execute(text(
                        "UPDATE beasiswa SET wajib_esai = 0 "
                        "WHERE LOWER(nama) LIKE '%kip%' OR LOWER(nama) LIKE '%bca finance%'"
                    ))
                print("[SCHOLARAI] Migrasi kolom 'wajib_esai' pada tabel beasiswa berhasil.")

            cols = [c["name"] for c in inspector.get_columns("beasiswa")]
            if "untuk_mahasiswa_aktif" not in cols:
                with engine.begin() as conn:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN untuk_mahasiswa_aktif BOOLEAN NOT NULL DEFAULT 1"))
                    conn.execute(text(
                        "UPDATE beasiswa SET untuk_mahasiswa_aktif = 0 "
                        "WHERE nama = 'KIP Kuliah (KIPK)'"
                    ))
                    conn.execute(text(
                        "UPDATE beasiswa SET min_ipk = 3.30 "
                        "WHERE nama = 'Beasiswa BCA Finance'"
                    ))
                print("[SCHOLARAI] Migrasi sasaran pendaftar dan koreksi IPK BCA selesai.")

            cols = [c["name"] for c in inspector.get_columns("beasiswa")]
            with engine.begin() as conn:
                if "wajib_bebas_beasiswa" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN wajib_bebas_beasiswa BOOLEAN NOT NULL DEFAULT 1"))
                if "wajib_sktm" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN wajib_sktm BOOLEAN NOT NULL DEFAULT 0"))
                    conn.execute(text(
                        "UPDATE beasiswa SET wajib_sktm = 1 "
                        "WHERE LOWER(nama) LIKE '%genbi%' OR LOWER(nama) LIKE '%bca%' OR LOWER(nama) LIKE '%kse%' OR LOWER(nama) LIKE '%kip%'"
                    ))
                if "wajib_organisasi" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN wajib_organisasi BOOLEAN NOT NULL DEFAULT 0"))
                    conn.execute(text(
                        "UPDATE beasiswa SET wajib_organisasi = 1 "
                        "WHERE LOWER(nama) LIKE '%djarum%'"
                    ))
                if "min_ipk_pts" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN min_ipk_pts NUMERIC(3,2) NULL"))
                    conn.execute(text(
                        "UPDATE beasiswa SET min_ipk_pts = 3.50 "
                        "WHERE LOWER(nama) LIKE '%bca finance%'"
                    ))
                if "max_usia" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN max_usia INT NULL"))
                    conn.execute(text("UPDATE beasiswa SET max_usia = 23 WHERE LOWER(nama) LIKE '%genbi%'"))
                    conn.execute(text("UPDATE beasiswa SET max_usia = 22 WHERE LOWER(nama) LIKE '%unggulan%'"))
                if "jenis_pt_diizinkan" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN jenis_pt_diizinkan VARCHAR(20) NOT NULL DEFAULT 'PTN/PTS'"))
                    conn.execute(text("UPDATE beasiswa SET jenis_pt_diizinkan = 'PTN' WHERE LOWER(nama) LIKE '%kse%'"))
                if "wajib_sertifikat_prestasi" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN wajib_sertifikat_prestasi BOOLEAN NOT NULL DEFAULT 0"))
                    conn.execute(text("UPDATE beasiswa SET wajib_sertifikat_prestasi = 1 WHERE LOWER(nama) LIKE '%unggulan%'"))
                if "wajib_ikatan_dinas" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN wajib_ikatan_dinas BOOLEAN NOT NULL DEFAULT 0"))
                    conn.execute(text("UPDATE beasiswa SET wajib_ikatan_dinas = 1 WHERE LOWER(nama) LIKE '%brilian%'"))
                if "wajib_proposal_penelitian" not in cols:
                    conn.execute(text("ALTER TABLE beasiswa ADD COLUMN wajib_proposal_penelitian BOOLEAN NOT NULL DEFAULT 0"))
                    conn.execute(text("UPDATE beasiswa SET wajib_proposal_penelitian = 1 WHERE LOWER(nama) LIKE '%darma pancasila%' OR LOWER(nama) LIKE '%dexa award%'"))

        if "users" in table_names:
            user_cols = [c["name"] for c in inspector.get_columns("users")]
            with engine.begin() as conn:
                if "is_verified" not in user_cols:
                    conn.execute(text("ALTER TABLE users ADD COLUMN is_verified BOOLEAN NOT NULL DEFAULT 1"))
                    print("[SCHOLARAI] Migrasi kolom 'is_verified' pada tabel users berhasil.")
                if "otp_code" not in user_cols:
                    conn.execute(text("ALTER TABLE users ADD COLUMN otp_code VARCHAR(10)"))
                    print("[SCHOLARAI] Migrasi kolom 'otp_code' pada tabel users berhasil.")
                if "otp_expires_at" not in user_cols:
                    conn.execute(text("ALTER TABLE users ADD COLUMN otp_expires_at DATETIME"))
                    print("[SCHOLARAI] Migrasi kolom 'otp_expires_at' pada tabel users berhasil.")
    except Exception as e:
        print(f"[SCHOLARAI] Catatan migrasi skema: {e}")

def sync_default_beasiswa_non_destructive(db: Session) -> None:
    """Menambahkan batch beasiswa BUMN & Swasta baru serta menyelaraskan kriteria resmi pada DB lama secara aman."""
    existing_beasiswa = db.query(Beasiswa).all()
    existing_names = {b.nama for b in existing_beasiswa}
    batch_removed = {
        "Beasiswa LPDP (Reguler S2/S3)",
        "Beasiswa Pendidikan Indonesia (BPI)",
        "Beasiswa Komdigi (S2 Dalam Negeri)",
        "Beasiswa Bank Indonesia (GenBI)",
        "KIP Kuliah (KIPK)",
        "Beasiswa Unggulan",
    }
    if len(existing_beasiswa) == 0:
        for b in DATA_BEASISWA_DEFAULT:
            db.add(Beasiswa(**b))
        db.commit()
        print(f"[SCHOLARAI] Data master {len(DATA_BEASISWA_DEFAULT)} beasiswa riil berhasil dimuat.")
    else:
        defaults_map = {b["nama"]: b for b in DATA_BEASISWA_DEFAULT}
        sync_fields = (
            "min_ipk", "min_ipk_pts", "min_semester", "max_semester", "max_usia",
            "prodi_diizinkan", "jenis_pt_diizinkan", "wajib_esai", "untuk_mahasiswa_aktif",
            "wajib_bebas_beasiswa", "wajib_sktm", "wajib_organisasi",
            "wajib_sertifikat_prestasi", "wajib_ikatan_dinas", "wajib_proposal_penelitian",
            "keywords_esai", "nominal_bantuan", "periode",
        )
        for row in existing_beasiswa:
            if row.nama in batch_removed:
                db.delete(row)
            elif row.nama in defaults_map:
                src = defaults_map[row.nama]
                for field in sync_fields:
                    if field in src:
                        setattr(row, field, src[field])
            elif "tanoto" in (row.nama or "").lower():
                row.untuk_mahasiswa_aktif = False
        added = 0
        for b in DATA_BEASISWA_DEFAULT:
            if b["nama"] not in existing_names:
                db.add(Beasiswa(**b))
                added += 1
        db.commit()
        print(f"[SCHOLARAI] Sinkronisasi {added} beasiswa BUMN/Swasta baru & pembaruan kriteria selesai.")


def seed_database():
    try:
        Base.metadata.create_all(bind=engine)
        ensure_schema_migrations()
        db = SessionLocal()
        try:
            if db.query(User).count() == 0:
                admin_user = User(
                    username="admin",
                    email="admin@polines.ac.id",
                    password_hash=hash_password("admin123"),
                    role="admin",
                    nama_lengkap="Administrator SCHOLARAI",
                    nim="ADMIN-01",
                    ipk=4.00,
                    semester=8,
                    prodi="Teknik Informatika",
                    penghasilan_ortu=0
                )
                mhs_user = User(
                    username="3.34.24.0.12",
                    email="madania.33424012@mhs.polines.ac.id",
                    password_hash=hash_password("mhs123"),
                    role="mahasiswa",
                    nama_lengkap="Madania Aldanita",
                    nim="3.34.24.0.12",
                    ipk=3.45,
                    semester=4,
                    prodi="D3 Teknik Informatika",
                    penghasilan_ortu=3500000
                )
                db.add_all([admin_user, mhs_user])
                db.commit()
                print("[SCHOLARAI] Akun default admin dan mahasiswa siap.")

            sync_default_beasiswa_non_destructive(db)
        finally:
            db.close()
    except Exception as e:
        print(f"[SCHOLARAI] Inisialisasi basis data: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_database()
    yield

app = FastAPI(
    title="SCHOLARAI — Sistem Simulasi Rekomendasi Beasiswa",
    description="Sistem Simulasi Rekomendasi Beasiswa Berbasis Kriteria Terstruktur dan Kemiripan Esai",
    version="2.0.0",
    lifespan=lifespan
)

# Mount folder static & uploads jika ada
static_path = Path(__file__).parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

uploads_path = Path(__file__).parent / "uploads"
if uploads_path.exists():
    app.mount("/uploads", StaticFiles(directory=str(uploads_path)), name="uploads")

# Registrasi Router Modular
app.include_router(auth_router)
app.include_router(simulasi_router)
app.include_router(mahasiswa_router)
app.include_router(admin_router)

# Landing page publik
@app.get("/")
def landing():
    return FileResponse(Path(__file__).with_name("landing.html"))

# Antarmuka simulasi beasiswa
@app.get("/app")
def index():
    return FileResponse(Path(__file__).with_name("index.html"))

# Endpoint Kompatibilitas Publik Beasiswa
@app.get("/api/beasiswa")
def get_semua_beasiswa_publik(db: Session = Depends(get_db)):
    result = db.query(Beasiswa).all()
    return {"total": len(result), "data": result}
