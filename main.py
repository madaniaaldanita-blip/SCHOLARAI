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
        "min_semester": 4,
        "max_semester": 4,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "D4 Teknik Informatika",
        "wajib_esai": True,
        "keywords_esai": "kepemimpinan, organisasi, soft skill, prestasi, aktif, karakter, unggul",
        "nominal_bantuan": "Rp 1.000.000,-/bulan",
        "periode": "1 Tahun"
    },
    {
        "nama": "Beasiswa Bank Indonesia (GenBI)",
        "penyelenggara": "Bank Indonesia",
        "min_ipk": 3.00,
        "min_semester": 3,
        "max_semester": 8,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "D3 Teknik Informatika, D4 Teknik Informatika",
        "wajib_esai": True,
        "keywords_esai": "komunitas, sosial, ekonomi, kebangsaan, kontribusi, masyarakat, prestasi",
        "nominal_bantuan": "Rp 1.000.000,-/bulan",
        "periode": "Maksimal 4 semester"
    },
    {
        "nama": "Beasiswa BCA Finance",
        "penyelenggara": "BCA Finance",
        "min_ipk": 3.50,
        "min_semester": 4,
        "max_semester": 6,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "D4 Teknik Informatika",
        "wajib_esai": False,
        "keywords_esai": "",
        "nominal_bantuan": "Rp 3.500.000,-/semester",
        "periode": "1 Tahun"
    },
    {
        "nama": "Beasiswa Karya Salemba Empat (KSE)",
        "penyelenggara": "Yayasan KSE",
        "min_ipk": 3.00,
        "min_semester": 2,
        "max_semester": 8,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "D4 Teknik Informatika",
        "wajib_esai": True,
        "keywords_esai": "ekonomi, prasejahtera, keluarga, prestasi, motivasi, bantuan",
        "nominal_bantuan": "Rp 750.000,-/bulan",
        "periode": "1 Tahun (dapat diperpanjang)"
    },
    {
        "nama": "KIP Kuliah (KIPK)",
        "penyelenggara": "Puslapdik Kemdiktisaintek",
        "min_ipk": 0.00,
        "min_semester": 1,
        "max_semester": 1,
        "max_penghasilan_ortu": 2327386,
        "prodi_diizinkan": "D3 Teknik Informatika, D4 Teknik Informatika",
        "wajib_esai": False,
        "untuk_mahasiswa_aktif": False,
        "keywords_esai": "",
        "nominal_bantuan": "Biaya pendidikan + biaya hidup Rp 800.000-1.400.000/bln",
        "periode": "Selama masa studi (maks. 8 semester)"
    },
    {
        "nama": "Beasiswa Unggulan",
        "penyelenggara": "Kemendikdasmen",
        "min_ipk": 2.75,
        "min_semester": 1,
        "max_semester": 3,
        "max_penghasilan_ortu": None,
        "prodi_diizinkan": "D4 Teknik Informatika",
        "wajib_esai": True,
        "keywords_esai": "prestasi nasional, prestasi internasional, akademik, intelektual, rekomendasi, unggul",
        "nominal_bantuan": "Biaya pendidikan + biaya hidup + biaya buku",
        "periode": "Maksimal 8 semester"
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
                        "UPDATE beasiswa SET min_ipk = 3.50 "
                        "WHERE nama = 'Beasiswa BCA Finance'"
                    ))
                print("[SCHOLARAI] Migrasi sasaran pendaftar dan koreksi IPK BCA selesai.")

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

            if db.query(Beasiswa).count() == 0:
                for b in DATA_BEASISWA_DEFAULT:
                    db.add(Beasiswa(**b))
                db.commit()
                print(f"[SCHOLARAI] Data master {len(DATA_BEASISWA_DEFAULT)} beasiswa riil berhasil dimuat.")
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
