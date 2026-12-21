import json
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.riwayat import RiwayatSimulasi
from services.auth_service import require_role

router = APIRouter(prefix="/api/mahasiswa", tags=["Fitur Mahasiswa"])

class UpdateProfilRequest(BaseModel):
    nama_lengkap: Optional[str] = None
    nim: Optional[str] = None
    ipk: Optional[float] = None
    semester: Optional[int] = None
    prodi: Optional[str] = None
    penghasilan_ortu: Optional[int] = None

@router.get("/profil")
def get_profil(current_user: User = Depends(require_role("mahasiswa"))):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "nama_lengkap": current_user.nama_lengkap,
        "email": current_user.email,
        "nim": current_user.nim or "",
        "ipk": float(current_user.ipk) if current_user.ipk else 0.0,
        "semester": current_user.semester or 0,
        "prodi": current_user.prodi or "",
        "penghasilan_ortu": current_user.penghasilan_ortu or 0,
        "is_verified": bool(current_user.is_verified),
    }

@router.put("/profil")
def update_profil(
    req: UpdateProfilRequest,
    current_user: User = Depends(require_role("mahasiswa")),
    db: Session = Depends(get_db)
):
    if req.nama_lengkap is not None:
        clean_nama = req.nama_lengkap.strip()
        if len(clean_nama) < 3:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nama lengkap minimal 3 karakter.")
        current_user.nama_lengkap = clean_nama
    if req.nim is not None:
        current_user.nim = req.nim.strip()
    if req.ipk is not None:
        if req.ipk < 0.0 or req.ipk > 4.0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="IPK harus berada pada rentang 0.00 - 4.00.")
        current_user.ipk = req.ipk
    if req.semester is not None:
        if req.semester < 1 or req.semester > 14:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Semester harus berada pada rentang 1 - 14.")
        current_user.semester = req.semester
    if req.prodi is not None:
        clean_prodi = req.prodi.strip()
        if not clean_prodi:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Program studi tidak boleh kosong.")
        current_user.prodi = clean_prodi
    if req.penghasilan_ortu is not None:
        if req.penghasilan_ortu < 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Penghasilan orang tua tidak boleh bernilai negatif.")
        current_user.penghasilan_ortu = req.penghasilan_ortu

    db.commit()
    db.refresh(current_user)

    return {
        "success": True,
        "message": "Profil berhasil diperbarui!",
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "nama_lengkap": current_user.nama_lengkap,
            "role": current_user.role,
            "email": current_user.email,
            "nim": current_user.nim or "",
            "ipk": float(current_user.ipk) if current_user.ipk else 0.0,
            "semester": current_user.semester or 0,
            "prodi": current_user.prodi or "",
            "penghasilan_ortu": current_user.penghasilan_ortu or 0,
            "is_verified": bool(current_user.is_verified),
        }
    }

@router.get("/riwayat")
def get_riwayat_saya(
    current_user: User = Depends(require_role("mahasiswa")),
    db: Session = Depends(get_db)
):
    # Mahasiswa HANYA dapat melihat riwayat miliknya sendiri
    riwayat_list = db.query(RiwayatSimulasi).filter(
        (RiwayatSimulasi.user_id == current_user.id) | (RiwayatSimulasi.nim == current_user.username)
    ).order_by(RiwayatSimulasi.id.desc()).all()

    items = []
    for r in riwayat_list:
        top_lolos = None
        top_total = None
        if r.hasil_lengkap_json:
            try:
                hasil_parsed = json.loads(r.hasil_lengkap_json)
                if isinstance(hasil_parsed, list) and len(hasil_parsed) > 0:
                    det = hasil_parsed[0].get("detail_evaluasi") or {}
                    top_lolos = det.get("kriteria_lolos")
                    top_total = det.get("total_kriteria")
            except Exception:
                pass
        items.append({
            "id": r.id,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else "-",
            "top_rekomendasi": r.top_rekomendasi,
            "top_score_hybrid": float(r.top_score_hybrid),
            "top_kriteria_lolos": top_lolos,
            "top_total_kriteria": top_total,
            "top_status": r.top_status,
            "ipk": float(r.ipk),
            "semester": r.semester,
            "prodi": r.prodi
        })

    return {"total": len(items), "data": items}

@router.get("/riwayat/{riwayat_id}")
def get_detail_riwayat(
    riwayat_id: int,
    current_user: User = Depends(require_role("mahasiswa")),
    db: Session = Depends(get_db)
):
    riwayat = db.query(RiwayatSimulasi).filter(RiwayatSimulasi.id == riwayat_id).first()
    if not riwayat:
        raise HTTPException(status_code=404, detail="Riwayat tidak ditemukan.")

    # Pastikan data isolation: hanya pemilik riwayat yang bisa mengakses
    if riwayat.user_id != current_user.id and riwayat.nim != current_user.username:
        raise HTTPException(status_code=403, detail="Akses ditolak: Anda tidak memiliki akses ke riwayat ini.")

    hasil_detail = []
    if riwayat.hasil_lengkap_json:
        try:
            hasil_detail = json.loads(riwayat.hasil_lengkap_json)
        except Exception:
            hasil_detail = []

    return {
        "id": riwayat.id,
        "created_at": riwayat.created_at.strftime("%Y-%m-%d %H:%M") if riwayat.created_at else "-",
        "nama": riwayat.nama,
        "nim": riwayat.nim,
        "ipk": float(riwayat.ipk),
        "semester": riwayat.semester,
        "prodi": riwayat.prodi,
        "penghasilan_ortu": riwayat.penghasilan_ortu,
        "draf_esai": riwayat.draf_esai,
        "top_rekomendasi": riwayat.top_rekomendasi,
        "top_score_hybrid": float(riwayat.top_score_hybrid),
        "top_status": riwayat.top_status,
        "hasil_rekomendasi": hasil_detail
    }

