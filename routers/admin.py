from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models.user import User
from models.beasiswa import Beasiswa
from models.riwayat import RiwayatSimulasi
from services.auth_service import require_role

router = APIRouter(prefix="/api/admin", tags=["Fitur Admin"])

class BeasiswaSchema(BaseModel):
    nama: str
    penyelenggara: str
    min_ipk: float
    min_ipk_pts: Optional[float] = None
    min_semester: int
    max_semester: int
    max_usia: Optional[int] = None
    max_penghasilan_ortu: Optional[int] = None
    prodi_diizinkan: str
    jenis_pt_diizinkan: str = "PTN/PTS"
    wajib_esai: bool = True
    untuk_mahasiswa_aktif: bool = True
    wajib_bebas_beasiswa: bool = True
    wajib_sktm: bool = False
    wajib_organisasi: bool = False
    wajib_sertifikat_prestasi: bool = False
    wajib_ikatan_dinas: bool = False
    wajib_proposal_penelitian: bool = False
    keywords_esai: Optional[str] = ""
    nominal_bantuan: str
    periode: str

@router.get("/stats")
def get_dashboard_stats(
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    total_beasiswa = db.query(Beasiswa).count()
    total_mhs = db.query(User).filter(User.role == "mahasiswa").count()
    total_simulasi = db.query(RiwayatSimulasi).count()

    # Hitung beasiswa paling sering direkomendasikan di rank #1
    populer_query = db.query(
        RiwayatSimulasi.top_rekomendasi,
        func.count(RiwayatSimulasi.id).label("total")
    ).group_by(RiwayatSimulasi.top_rekomendasi).order_by(func.count(RiwayatSimulasi.id).desc()).limit(5).all()

    populer = [{"nama": p[0], "total": p[1]} for p in populer_query]

    return {
        "total_beasiswa": total_beasiswa,
        "total_mahasiswa": total_mhs,
        "total_simulasi": total_simulasi,
        "beasiswa_populer": populer
    }

@router.get("/beasiswa")
def list_beasiswa(
    q: Optional[str] = Query(None, description="Pencarian nama beasiswa/penyelenggara"),
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    query = db.query(Beasiswa)
    if q and q.strip():
        escaped = (
            q.strip()
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )
        term = f"%{escaped}%"
        query = query.filter(
            (Beasiswa.nama.ilike(term, escape="\\")) | (Beasiswa.penyelenggara.ilike(term, escape="\\"))
        )
    
    items = query.order_by(Beasiswa.id.desc()).all()
    return {"total": len(items), "data": items}

@router.post("/beasiswa")
def tambah_beasiswa(
    req: BeasiswaSchema,
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    new_bsw = Beasiswa(
        nama=req.nama.strip(),
        penyelenggara=req.penyelenggara.strip(),
        min_ipk=req.min_ipk,
        min_ipk_pts=req.min_ipk_pts,
        min_semester=req.min_semester,
        max_semester=req.max_semester,
        max_usia=req.max_usia,
        max_penghasilan_ortu=req.max_penghasilan_ortu,
        prodi_diizinkan=req.prodi_diizinkan.strip(),
        jenis_pt_diizinkan=(req.jenis_pt_diizinkan or "PTN/PTS").strip().upper(),
        wajib_esai=req.wajib_esai,
        untuk_mahasiswa_aktif=req.untuk_mahasiswa_aktif,
        wajib_bebas_beasiswa=req.wajib_bebas_beasiswa,
        wajib_sktm=req.wajib_sktm,
        wajib_organisasi=req.wajib_organisasi,
        wajib_sertifikat_prestasi=req.wajib_sertifikat_prestasi,
        wajib_ikatan_dinas=req.wajib_ikatan_dinas,
        wajib_proposal_penelitian=req.wajib_proposal_penelitian,
        keywords_esai=(req.keywords_esai or "").strip(),
        nominal_bantuan=req.nominal_bantuan.strip(),
        periode=req.periode.strip()
    )
    db.add(new_bsw)
    db.commit()
    db.refresh(new_bsw)
    return {"success": True, "message": "Beasiswa berhasil ditambahkan!", "data": new_bsw}

@router.get("/beasiswa/{bsw_id}")
def detail_beasiswa(
    bsw_id: int,
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    bsw = db.query(Beasiswa).filter(Beasiswa.id == bsw_id).first()
    if not bsw:
        raise HTTPException(status_code=404, detail="Data beasiswa tidak ditemukan.")
    return bsw

@router.put("/beasiswa/{bsw_id}")
def edit_beasiswa(
    bsw_id: int,
    req: BeasiswaSchema,
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    bsw = db.query(Beasiswa).filter(Beasiswa.id == bsw_id).first()
    if not bsw:
        raise HTTPException(status_code=404, detail="Data beasiswa tidak ditemukan.")

    bsw.nama = req.nama.strip()
    bsw.penyelenggara = req.penyelenggara.strip()
    bsw.min_ipk = req.min_ipk
    bsw.min_ipk_pts = req.min_ipk_pts
    bsw.min_semester = req.min_semester
    bsw.max_semester = req.max_semester
    bsw.max_usia = req.max_usia
    bsw.max_penghasilan_ortu = req.max_penghasilan_ortu
    bsw.prodi_diizinkan = req.prodi_diizinkan.strip()
    bsw.jenis_pt_diizinkan = (req.jenis_pt_diizinkan or "PTN/PTS").strip().upper()
    bsw.wajib_esai = req.wajib_esai
    bsw.untuk_mahasiswa_aktif = req.untuk_mahasiswa_aktif
    bsw.wajib_bebas_beasiswa = req.wajib_bebas_beasiswa
    bsw.wajib_sktm = req.wajib_sktm
    bsw.wajib_organisasi = req.wajib_organisasi
    bsw.wajib_sertifikat_prestasi = req.wajib_sertifikat_prestasi
    bsw.wajib_ikatan_dinas = req.wajib_ikatan_dinas
    bsw.wajib_proposal_penelitian = req.wajib_proposal_penelitian
    bsw.keywords_esai = (req.keywords_esai or "").strip()
    bsw.nominal_bantuan = req.nominal_bantuan.strip()
    bsw.periode = req.periode.strip()

    db.commit()
    db.refresh(bsw)
    return {"success": True, "message": "Data beasiswa berhasil diperbarui!", "data": bsw}

@router.delete("/beasiswa/{bsw_id}")
def hapus_beasiswa(
    bsw_id: int,
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    bsw = db.query(Beasiswa).filter(Beasiswa.id == bsw_id).first()
    if not bsw:
        raise HTTPException(status_code=404, detail="Data beasiswa tidak ditemukan.")

    nama_bsw = bsw.nama
    db.delete(bsw)
    db.commit()
    return {"success": True, "message": f"Beasiswa '{nama_bsw}' berhasil dihapus."}

@router.get("/riwayat")
def list_semua_riwayat(
    current_admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    riwayat = db.query(RiwayatSimulasi).order_by(RiwayatSimulasi.id.desc()).limit(50).all()
    return {"total": len(riwayat), "data": riwayat}

