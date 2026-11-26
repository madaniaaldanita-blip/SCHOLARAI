import json
import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models.beasiswa import Beasiswa
from models.riwayat import RiwayatSimulasi
from text_processing import hitung_text_similarity
from llm_evaluator import evaluasi_esai_ollama

BOBOT_TERSTRUKTUR = 0.6
BOBOT_TEKS = 0.4


def _check_layak_prodi(prodi_mhs: str, prodi_diizinkan: str) -> bool:
    """Evaluasi kecocokan program studi termasuk aturan umum per jenjang (D3 vs D4/S1)."""
    prodi_lower = (prodi_mhs or "").strip().lower()
    prodi_list_lower = [p.strip().lower() for p in (prodi_diizinkan or "").split(",") if p.strip()]
    if prodi_lower in prodi_list_lower:
        return True

    is_d3 = bool(re.search(r"\b(d3|d-3|diploma\s*3|diploma\s*iii|ahli\s*madya)\b", prodi_lower))
    is_pasca = bool(re.search(r"\b(s2|s-2|s3|s-3|magister|doktor)\b", prodi_lower))

    for allowed in prodi_list_lower:
        if any(tok in allowed for tok in ("semua program studi", "semua jurusan", "semua prodi", "all")):
            if "d3" not in allowed and ("d4" in allowed or "s1" in allowed):
                if not is_d3 and not is_pasca:
                    return True
            elif not is_pasca:
                return True
    return False

def proses_rekomendasi_hybrid(
    db: Session,
    ipk: float,
    semester: int,
    prodi: str,
    penghasilan_ortu: int,
    draf_esai: str = ""
) -> List[Dict[str, Any]]:
    """
    Menjalankan evaluasi rekomendasi adaptif:
    - Beasiswa dengan syarat esai (wajib_esai=True): Hybrid 60% Rule-Based + 40% Text Similarity (TF-IDF).
    - Beasiswa tanpa syarat esai (wajib_esai=False): 100% Rule-Based Filtering.
    """
    beasiswa_list = db.query(Beasiswa).filter(Beasiswa.untuk_mahasiswa_aktif.is_(True)).all()
    hasil_rekomendasi = []

    for bsw in beasiswa_list:
        prodi_list = [p.strip() for p in (bsw.prodi_diizinkan or "").split(",") if p.strip()]
        keywords_list = [k.strip() for k in (bsw.keywords_esai or "").split(",") if k.strip()]
        wajib_esai = bool(getattr(bsw, "wajib_esai", True)) and len(keywords_list) > 0

        layak_ipk = ipk >= float(bsw.min_ipk)
        layak_smt = bsw.min_semester <= semester <= bsw.max_semester
        layak_prodi = _check_layak_prodi(prodi, bsw.prodi_diizinkan or "")

        layak_ortu = True
        if bsw.max_penghasilan_ortu is not None:
            layak_ortu = penghasilan_ortu <= bsw.max_penghasilan_ortu

        kriteria_lolos = sum([layak_ipk, layak_smt, layak_prodi, layak_ortu])
        match_terstruktur = (kriteria_lolos / 4.0) * 100

        if wajib_esai:
            score_text_sim = hitung_text_similarity(draf_esai or "", keywords_list)
            hybrid_score = (match_terstruktur * BOBOT_TERSTRUKTUR) + (score_text_sim * BOBOT_TEKS)
            metode_perhitungan = "Hybrid (60% Rule-Based + 40% TF-IDF)"
        else:
            score_text_sim = None
            hybrid_score = match_terstruktur
            metode_perhitungan = "100% Rule-Based Filtering (Tanpa Esai)"

        status_kelayakan = "Sangat Direkomendasikan" if hybrid_score >= 75 and kriteria_lolos == 4 else (
            "Lolos Syarat Minimum" if kriteria_lolos == 4 else "Tidak Lolos Kriteria Minimum"
        )

        hasil_rekomendasi.append({
            "beasiswa_id": bsw.id,
            "nama_beasiswa": bsw.nama,
            "penyelenggara": bsw.penyelenggara,
            "nominal_bantuan": bsw.nominal_bantuan,
            "periode": bsw.periode,
            "status": status_kelayakan,
            "wajib_esai": wajib_esai,
            "metode_perhitungan": metode_perhitungan,
            "score_hybrid": round(hybrid_score, 2),
            "match_rate_terstruktur": round(match_terstruktur, 2),
            "score_text_similarity": score_text_sim,
            "umpan_balik_esai": "-",
            "detail_evaluasi": {
                "ipk_ok": layak_ipk,
                "semester_ok": layak_smt,
                "prodi_ok": layak_prodi,
                "penghasilan_ortu_ok": layak_ortu
            }
        })

    # Urutkan: prioritas lolos 4 kriteria, lalu skor tertinggi
    hasil_rekomendasi.sort(key=lambda x: (x["match_rate_terstruktur"] == 100, x["score_hybrid"]), reverse=True)

    # Evaluasi Ollama dipanggil untuk peringkat pertama jika beasiswa mensyaratkan esai & terstruktur 100%
    if len(hasil_rekomendasi) > 0:
        top_bsw = hasil_rekomendasi[0]
        if not top_bsw["wajib_esai"]:
            top_bsw["umpan_balik_esai"] = (
                "Beasiswa ini tidak mensyaratkan unggahan esai. "
                "Skor kelayakan dihitung 100% menggunakan Content-Based / Rule-Based Filtering berdasarkan persyaratan administratif."
            )
        elif draf_esai and draf_esai.strip():
            if top_bsw["match_rate_terstruktur"] == 100:
                top_bsw["umpan_balik_esai"] = evaluasi_esai_ollama(
                    draf_esai,
                    top_bsw["nama_beasiswa"]
                )
            else:
                top_bsw["umpan_balik_esai"] = "Kriteria terstruktur tidak memenuhi 100%, evaluasi esai dilewati."
        else:
            top_bsw["umpan_balik_esai"] = "Draf esai belum diisi. Tambahkan draf esai motivasi untuk meningkatkan skor TF-IDF (40%) dan memperoleh ulasan AI."

    return hasil_rekomendasi

def simpan_riwayat_simulasi(
    db: Session,
    user_id: Optional[int],
    nama: str,
    nim: str,
    ipk: float,
    semester: int,
    prodi: str,
    penghasilan_ortu: int,
    draf_esai: str,
    hasil_rekomendasi: List[Dict[str, Any]]
) -> Optional[RiwayatSimulasi]:
    """Menyimpan hasil simulasi mahasiswa ke tabel riwayat_simulasi"""
    try:
        top_nama = hasil_rekomendasi[0]["nama_beasiswa"] if hasil_rekomendasi else "-"
        top_score = hasil_rekomendasi[0]["score_hybrid"] if hasil_rekomendasi else 0.0
        top_status = hasil_rekomendasi[0]["status"] if hasil_rekomendasi else "-"

        riwayat = RiwayatSimulasi(
            user_id=user_id,
            nama=nama,
            nim=nim,
            ipk=ipk,
            semester=semester,
            prodi=prodi,
            penghasilan_ortu=penghasilan_ortu,
            draf_esai=draf_esai or "",
            top_rekomendasi=top_nama,
            top_score_hybrid=top_score,
            top_status=top_status,
            hasil_lengkap_json=json.dumps(hasil_rekomendasi, ensure_ascii=False)
        )
        db.add(riwayat)
        db.commit()
        db.refresh(riwayat)
        return riwayat
    except Exception as e:
        db.rollback()
        print(f"[Warning] Gagal menyimpan riwayat simulasi: {e}")
        return None

