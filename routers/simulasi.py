from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from database import get_db
from services.auth_service import require_auth
from services.recommendation_service import proses_rekomendasi_hybrid, simpan_riwayat_simulasi
from models.user import User

router = APIRouter(tags=["Simulasi Rekomendasi"])

class ProfilMahasiswaInput(BaseModel):
    nama: str
    nim: Optional[str] = ""
    ipk: float
    semester: int
    prodi: str
    jenis_pt: str = "PTN"
    usia: Optional[int] = None
    penghasilan_ortu: Optional[int] = 0
    sedang_terima_beasiswa_lain: bool = False
    punya_sktm: bool = False
    aktif_organisasi: bool = False
    punya_sertifikat_prestasi: bool = False
    bersedia_ikatan_dinas: bool = False
    punya_proposal_penelitian: bool = False
    ringkasan_proposal: Optional[str] = ""
    draf_esai: Optional[str] = ""

@router.post("/api/simulasi-rekomendasi")
def simulasi_rekomendasi(
    payload: ProfilMahasiswaInput,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    user_id = current_user.id
    resolved_nim = (payload.nim or "").strip() or current_user.nim or current_user.email or "-"
    gaji_val = payload.penghasilan_ortu or 0

    # Eksekusi algoritma hybrid
    hasil = proses_rekomendasi_hybrid(
        db=db,
        ipk=payload.ipk,
        semester=payload.semester,
        prodi=payload.prodi,
        penghasilan_ortu=gaji_val,
        draf_esai=payload.draf_esai or "",
        jenis_pt=payload.jenis_pt,
        usia=payload.usia,
        sedang_terima_beasiswa_lain=payload.sedang_terima_beasiswa_lain,
        punya_sktm=payload.punya_sktm,
        aktif_organisasi=payload.aktif_organisasi,
        punya_sertifikat_prestasi=payload.punya_sertifikat_prestasi,
        bersedia_ikatan_dinas=payload.bersedia_ikatan_dinas,
        punya_proposal_penelitian=payload.punya_proposal_penelitian,
        ringkasan_proposal=payload.ringkasan_proposal or "",
    )

    # Simpan riwayat simulasi ke database
    riwayat = simpan_riwayat_simulasi(
        db=db,
        user_id=user_id,
        nama=payload.nama,
        nim=resolved_nim,
        ipk=payload.ipk,
        semester=payload.semester,
        prodi=payload.prodi,
        penghasilan_ortu=gaji_val,
        draf_esai=payload.draf_esai or "",
        hasil_rekomendasi=hasil
    )

    return {
        "simulasi_id": riwayat.id if riwayat else None,
        "mahasiswa": payload.nama,
        "nim": resolved_nim,
        "total_rekomendasi": len(hasil),
        "hasil": hasil
    }

