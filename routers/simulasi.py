from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from database import get_db
from services.auth_service import get_current_user_optional
from services.recommendation_service import proses_rekomendasi_hybrid, simpan_riwayat_simulasi

router = APIRouter(tags=["Simulasi Rekomendasi"])

class ProfilMahasiswaInput(BaseModel):
    nama: str
    nim: str
    ipk: float
    semester: int
    prodi: str
    penghasilan_ortu: int
    draf_esai: Optional[str] = ""

@router.post("/api/simulasi-rekomendasi")
def simulasi_rekomendasi(
    payload: ProfilMahasiswaInput,
    request: Request,
    db: Session = Depends(get_db)
):
    current_user = get_current_user_optional(request, db)
    user_id = current_user.id if current_user else None

    # Eksekusi algoritma hybrid
    hasil = proses_rekomendasi_hybrid(
        db=db,
        ipk=payload.ipk,
        semester=payload.semester,
        prodi=payload.prodi,
        penghasilan_ortu=payload.penghasilan_ortu,
        draf_esai=payload.draf_esai or ""
    )

    # Simpan riwayat simulasi ke database
    riwayat = simpan_riwayat_simulasi(
        db=db,
        user_id=user_id,
        nama=payload.nama,
        nim=payload.nim,
        ipk=payload.ipk,
        semester=payload.semester,
        prodi=payload.prodi,
        penghasilan_ortu=payload.penghasilan_ortu,
        draf_esai=payload.draf_esai or "",
        hasil_rekomendasi=hasil
    )

    return {
        "simulasi_id": riwayat.id if riwayat else None,
        "mahasiswa": payload.nama,
        "nim": payload.nim,
        "total_rekomendasi": len(hasil),
        "hasil": hasil
    }

