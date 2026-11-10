import os
from pathlib import Path
from fastapi import FastAPI, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import get_db
from models.beasiswa import Beasiswa
from routers import auth_router, simulasi_router, mahasiswa_router, admin_router

app = FastAPI(
    title="SCHOLARAI — Sistem Simulasi Rekomendasi Beasiswa",
    description="Sistem Rekomendasi Beasiswa Swasta & BUMN Berbasis Hybrid Filtering & Text Similarity",
    version="2.0.0"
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

# Halaman Utama (SPA / Antarmuka Web)
@app.get("/")
def index():
    return FileResponse(Path(__file__).with_name("index.html"))

# Endpoint Kompatibilitas Publik Beasiswa
@app.get("/api/beasiswa")
def get_semua_beasiswa_publik(db: Session = Depends(get_db)):
    result = db.query(Beasiswa).all()
    return {"total": len(result), "data": result}
