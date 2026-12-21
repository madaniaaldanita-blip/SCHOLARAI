import json
import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models.beasiswa import Beasiswa
from models.riwayat import RiwayatSimulasi
from text_processing import hitung_text_similarity, analisis_kata_kunci_esai, preprocess_text
from llm_evaluator import evaluasi_esai_ollama

BOBOT_TERSTRUKTUR = 0.6
BOBOT_TEKS = 0.4


def _is_d3_prodi(prodi_mhs: str) -> bool:
    prodi_lower = (prodi_mhs or "").strip().lower()
    return bool(re.search(r"\b(d3|d-3|diploma\s*3|diploma\s*iii|ahli\s*madya)\b", prodi_lower))


def _is_d4_prodi(prodi_mhs: str) -> bool:
    prodi_lower = (prodi_mhs or "").strip().lower()
    return bool(re.search(r"\b(d4|d-4|diploma\s*4|diploma\s*iv|sarjana\s*terapan)\b", prodi_lower))


def _check_layak_prodi(prodi_mhs: str, prodi_diizinkan: str) -> bool:
    """Evaluasi kecocokan program studi termasuk aturan jenjang (D3, D4, S1, S2, S3)."""
    prodi_lower = (prodi_mhs or "").strip().lower()
    prodi_list_lower = [p.strip().lower() for p in (prodi_diizinkan or "").split(",") if p.strip()]
    if prodi_lower in prodi_list_lower:
        return True

    is_d3 = _is_d3_prodi(prodi_mhs)
    is_d4 = _is_d4_prodi(prodi_mhs)
    is_s2 = bool(re.search(r"\b(s2|s-2|magister)\b", prodi_lower))
    is_s3 = bool(re.search(r"\b(s3|s-3|doktor)\b", prodi_lower))
    is_pasca = is_s2 or is_s3
    is_s1 = (not is_d3 and not is_d4 and not is_pasca) and bool(
        re.search(r"\b(s1|s-1|sarjana)\b", prodi_lower)
    )

    for allowed in prodi_list_lower:
        if any(tok in allowed for tok in ("semua program studi", "semua jurusan", "semua prodi", "all", "bidang")):
            has_d3 = "d3" in allowed
            has_d4 = "d4" in allowed
            has_s1 = "s1" in allowed
            has_s2 = "s2" in allowed
            has_s3 = "s3" in allowed
            if any((has_d3, has_d4, has_s1, has_s2, has_s3)):
                if "non-vokasi" in allowed and (is_d3 or is_d4):
                    continue
                if (
                    (is_d3 and has_d3)
                    or (is_d4 and has_d4)
                    or (is_s1 and has_s1)
                    or (is_s2 and has_s2)
                    or (is_s3 and has_s3)
                ):
                    return True
            elif not is_pasca:
                return True
    return False


def _format_rp(val: Optional[int]) -> str:
    if val is None:
        return "-"
    return f"Rp {int(val):,}".replace(",", ".")


def proses_rekomendasi_hybrid(
    db: Session,
    ipk: float,
    semester: int,
    prodi: str,
    penghasilan_ortu: int = 0,
    draf_esai: str = "",
    jenis_pt: str = "PTN",
    usia: Optional[int] = None,
    sedang_terima_beasiswa_lain: bool = False,
    punya_sktm: bool = False,
    aktif_organisasi: bool = False,
    punya_sertifikat_prestasi: bool = False,
    bersedia_ikatan_dinas: bool = False,
    punya_proposal_penelitian: bool = False,
    ringkasan_proposal: str = "",
) -> List[Dict[str, Any]]:
    """
    Menjalankan evaluasi rekomendasi adaptif sesuai syarat resmi tiap program:
    - Hanya mengevaluasi syarat yang benar-benar berlaku pada beasiswa tersebut.
    - Beasiswa dengan syarat esai (wajib_esai=True): Hybrid 60% Rule-Based + 40% TF-IDF.
    - Beasiswa tanpa syarat esai (wajib_esai=False): 100% Rule-Based Filtering.
    - Menyertakan rincian transparansi syarat cocok/tidak cocok dan rumus perhitungan.
    """
    beasiswa_list = db.query(Beasiswa).filter(Beasiswa.untuk_mahasiswa_aktif.is_(True)).all()
    hasil_rekomendasi = []
    jenis_pt_clean = (jenis_pt or "PTN").strip().upper()
    prodi_lower_mhs = (prodi or "").strip().lower()
    is_d3 = _is_d3_prodi(prodi)
    is_d4 = _is_d4_prodi(prodi)
    is_s2 = bool(re.search(r"\b(s2|s-2|magister)\b", prodi_lower_mhs))
    is_s3 = bool(re.search(r"\b(s3|s-3|doktor)\b", prodi_lower_mhs))
    is_s1 = (not is_d3 and not is_d4 and not is_s2 and not is_s3) and bool(
        re.search(r"\b(s1|s-1|sarjana)\b", prodi_lower_mhs)
    )
    esai_stems_cache = set(preprocess_text(draf_esai or "").split()) if (draf_esai or "").strip() else set()

    for bsw in beasiswa_list:
        keywords_list = [k.strip() for k in (bsw.keywords_esai or "").split(",") if k.strip()]
        wajib_esai = bool(getattr(bsw, "wajib_esai", True)) and len(keywords_list) > 0

        rincian_kriteria: List[Dict[str, Any]] = []

        def _add_check(label: str, ok: bool, syarat_txt: str, profil_txt: str) -> None:
            rincian_kriteria.append({
                "label": label,
                "terpenuhi": bool(ok),
                "syarat_beasiswa": syarat_txt,
                "profil_anda": profil_txt,
            })

        nama_lower = bsw.nama.lower()
        min_ipk_pts = getattr(bsw, "min_ipk_pts", None)
        ipk_threshold = float(min_ipk_pts) if (jenis_pt_clean == "PTS" and min_ipk_pts is not None) else float(bsw.min_ipk)
        ipk_note = ""
        if ("lpdp" in nama_lower or "pendidikan indonesia" in nama_lower or "(bpi)" in nama_lower) and is_s3:
            ipk_threshold = max(ipk_threshold, 3.25)
            ipk_note = " (khusus S3)"
        elif "unggulan" in nama_lower and (is_s2 or is_s3):
            ipk_threshold = max(ipk_threshold, 3.00)
            ipk_note = " (khusus S2/S3)"
        layak_ipk = ipk >= ipk_threshold
        ipk_syarat_txt = f">= {ipk_threshold:.2f} ({jenis_pt_clean})" if min_ipk_pts is not None else (
            "Tanpa batas IPK kaku" if ipk_threshold <= 0 else f">= {ipk_threshold:.2f}{ipk_note}"
        )
        _add_check("IPK Minimum", layak_ipk, ipk_syarat_txt, f"{ipk:.2f}")

        # Pertamina Sobat Bumi membatasi D3 hingga semester 4 dan D4/S1 hingga semester 6;
        # DDP & Dexa Award tidak menetapkan batas angka semester kaku di sumber resminya
        if "darma pancasila" in nama_lower or "dexa award" in nama_lower:
            effective_max_smt = int(bsw.max_semester)
            layak_smt = True
        else:
            effective_max_smt = int(bsw.max_semester)
            smt_note = ""
            if is_d3 and "sobat bumi" in nama_lower:
                effective_max_smt = min(effective_max_smt, 4)
                smt_note = " (khusus D3)"
            elif is_s2 and "cimb asean" in nama_lower:
                effective_max_smt = min(effective_max_smt, 2)
                smt_note = " (khusus S2, sisa studi min. 1 thn)"
            layak_smt = int(bsw.min_semester) <= semester <= effective_max_smt
            smt_syarat_txt = f"Semester {bsw.min_semester}" if int(bsw.min_semester) == effective_max_smt else f"Semester {bsw.min_semester}-{effective_max_smt}"
            smt_syarat_txt += smt_note
            _add_check("Semester Aktif", layak_smt, smt_syarat_txt, f"Semester {semester}")

        layak_prodi = _check_layak_prodi(prodi, bsw.prodi_diizinkan or "")
        _add_check("Jenjang & Prodi", layak_prodi, bsw.prodi_diizinkan or "-", prodi or "-")

        # Cakupan jenis PT (misal KSE & Bakti BCA & BSI khusus PTN)
        allowed_pt = (getattr(bsw, "jenis_pt_diizinkan", "PTN/PTS") or "PTN/PTS").strip().upper()
        if allowed_pt in ("PTN", "PTS"):
            pt_ok = (jenis_pt_clean == allowed_pt)
            _add_check("Jenis Perguruan Tinggi", pt_ok, f"Khusus {allowed_pt}", jenis_pt_clean)
        else:
            pt_ok = None

        # Batas usia maksimum dinamis per jenjang (GenBI D3 22/23; LPDP S2 35/S3 40; BPI S1 30/S2 40/S3 51; Unggulan S1 22/S2 33/S3 47)
        raw_max_usia = getattr(bsw, "max_usia", None)
        if raw_max_usia is not None and usia is not None:
            effective_max_usia = int(raw_max_usia)
            usia_note = ""
            if is_d3 and "genbi" in nama_lower:
                effective_max_usia = min(effective_max_usia, 22)
                usia_note = " (khusus D3)"
            elif "lpdp" in nama_lower and is_s3:
                effective_max_usia = 40
                usia_note = " (khusus S3)"
            elif "pendidikan indonesia" in nama_lower or "(bpi)" in nama_lower:
                if is_s1:
                    effective_max_usia = 30
                    usia_note = " (khusus S1)"
                elif is_s2:
                    effective_max_usia = 40
                    usia_note = " (khusus S2)"
                elif is_s3:
                    effective_max_usia = 51
                    usia_note = " (khusus S3)"
            elif "unggulan" in nama_lower:
                if is_s2:
                    effective_max_usia = 33
                    usia_note = " (khusus S2)"
                elif is_s3:
                    effective_max_usia = 47
                    usia_note = " (khusus S3)"
            usia_ok = usia <= effective_max_usia
            usia_syarat = f"<= {effective_max_usia} tahun{usia_note}"
            _add_check("Batas Usia", usia_ok, usia_syarat, f"{usia} tahun")
        else:
            effective_max_usia = int(raw_max_usia) if raw_max_usia is not None else None
            usia_ok = None

        # Syarat bebas beasiswa lain
        wajib_bebas = bool(getattr(bsw, "wajib_bebas_beasiswa", True))
        bebas_beasiswa_ok = (not sedang_terima_beasiswa_lain) if wajib_bebas else None
        if wajib_bebas:
            _add_check(
                "Bebas Beasiswa Lain",
                bebas_beasiswa_ok,
                "Tidak sedang menerima beasiswa lain",
                "Sedang menerima" if sedang_terima_beasiswa_lain else "Bebas beasiswa lain",
            )

        # Syarat ekonomi: batas gaji angka atau SKTM
        wajib_sktm = bool(getattr(bsw, "wajib_sktm", False))
        if bsw.max_penghasilan_ortu is not None:
            ekonomi_ok = penghasilan_ortu <= bsw.max_penghasilan_ortu
            ekonomi_label = "Batas Gaji"
            _add_check(
                "Kondisi Ekonomi",
                ekonomi_ok,
                f"<= {_format_rp(bsw.max_penghasilan_ortu)}",
                _format_rp(penghasilan_ortu),
            )
        elif wajib_sktm:
            ekonomi_ok = bool(punya_sktm)
            ekonomi_label = "SKTM / Prasejahtera"
            _add_check(
                "SKTM / Prasejahtera",
                ekonomi_ok,
                "Memiliki SKTM / prasejahtera",
                "Memiliki SKTM" if punya_sktm else "Tidak / Belum ada",
            )
        else:
            ekonomi_ok = None
            ekonomi_label = "Tidak Dibatasi"

        # Syarat keaktifan organisasi
        wajib_org = bool(getattr(bsw, "wajib_organisasi", False))
        organisasi_ok = bool(aktif_organisasi) if wajib_org else None
        if wajib_org:
            _add_check(
                "Keaktifan Organisasi",
                organisasi_ok,
                "Aktif berorganisasi",
                "Aktif organisasi" if aktif_organisasi else "Tidak / Belum aktif",
            )

        # Syarat sertifikat prestasi nasional/internasional
        wajib_prestasi = bool(getattr(bsw, "wajib_sertifikat_prestasi", False))
        prestasi_ok = bool(punya_sertifikat_prestasi) if wajib_prestasi else None
        if wajib_prestasi:
            _add_check(
                "Sertifikat Prestasi",
                prestasi_ok,
                "Sertifikat prestasi nasional / internasional",
                "Memiliki sertifikat" if punya_sertifikat_prestasi else "Tidak / Belum ada",
            )

        # Syarat ikatan dinas / rekrutmen awal BUMN (mis. BRILiaN BRI)
        wajib_ikatan = bool(getattr(bsw, "wajib_ikatan_dinas", False))
        ikatan_dinas_ok = bool(bersedia_ikatan_dinas) if wajib_ikatan else None
        if wajib_ikatan:
            _add_check(
                "Ikatan Dinas / BFLP",
                ikatan_dinas_ok,
                "Bersedia ikatan dinas setelah lulus",
                "Bersedia" if bersedia_ikatan_dinas else "Tidak / Belum bersedia",
            )

        # Syarat proposal penelitian tugas akhir (mis. Yayasan Dana Darma Pancasila)
        wajib_proposal = bool(getattr(bsw, "wajib_proposal_penelitian", False))
        if wajib_proposal:
            if "darma pancasila" in nama_lower:
                proposal_txt_lower = (ringkasan_proposal or "").strip().lower()
                ranah_pancasila_keywords = (
                    "pancasila", "tata nilai", "tata kelola", "tata sejahtera",
                    "tiga ranah", "ekonomi kerakyatan", "gotong royong",
                    "bhinneka", "keadilan sosial", "ketuhanan", "kemanusiaan",
                    "persatuan indonesia", "musyawarah",
                )
                tema_pancasila_ok = any(kw in proposal_txt_lower for kw in ranah_pancasila_keywords)
                proposal_ok = bool(punya_proposal_penelitian) and tema_pancasila_ok
                if not punya_proposal_penelitian:
                    profil_proposal_txt = "Tidak / Belum ada"
                elif not tema_pancasila_ok:
                    profil_proposal_txt = "Tema proposal belum berkaitan dengan Tiga Ranah Pancasila"
                else:
                    profil_proposal_txt = "Memiliki proposal bertema Tiga Ranah Pancasila"
                syarat_proposal_txt = (
                    "Proposal penelitian lolos sidang bertema Tiga Ranah Pancasila "
                    "(tata nilai, tata kelola, tata sejahtera)"
                )
            elif "dexa award" in nama_lower:
                proposal_txt_lower = (ringkasan_proposal or "").strip().lower()
                kesehatan_keywords = (
                    "kesehatan", "obat", "farmasi", "biologis", "sintetik",
                    "herbal", "bahan alam", "formulasi", "diagnostik", "penyakit",
                    "medis", "bioteknologi", "vaksin", "klinis", "terapi",
                )
                tema_kesehatan_ok = any(kw in proposal_txt_lower for kw in kesehatan_keywords)
                proposal_ok = bool(punya_proposal_penelitian) and tema_kesehatan_ok
                if not punya_proposal_penelitian:
                    profil_proposal_txt = "Tidak / Belum ada"
                elif not tema_kesehatan_ok:
                    profil_proposal_txt = "Tema proposal belum berkaitan dengan kesehatan manusia"
                else:
                    profil_proposal_txt = "Memiliki proposal bertema kesehatan manusia"
                syarat_proposal_txt = (
                    "Proposal riset S2 bertema kesehatan manusia "
                    "(obat, bahan alam, formulasi, atau diagnostik)"
                )
            else:
                proposal_ok = bool(punya_proposal_penelitian)
                profil_proposal_txt = "Memiliki proposal" if punya_proposal_penelitian else "Tidak / Belum ada"
                syarat_proposal_txt = "Proposal penelitian lolos sidang & surat kampus"

            _add_check(
                "Proposal Penelitian",
                proposal_ok,
                syarat_proposal_txt,
                profil_proposal_txt,
            )
        else:
            proposal_ok = None

        total_kriteria = len(rincian_kriteria)
        kriteria_lolos = sum(1 for item in rincian_kriteria if item["terpenuhi"])
        match_terstruktur = (kriteria_lolos / float(total_kriteria)) * 100.0 if total_kriteria > 0 else 0.0
        semua_kriteria_terpenuhi = (kriteria_lolos == total_kriteria)

        if wajib_esai:
            # TF-IDF (40%) hanya mengevaluasi draf esai; judul/tema proposal dievaluasi terpisah di kriteria terstruktur & AI
            teks_untuk_tf_idf = draf_esai or ""
            score_text_sim = hitung_text_similarity(teks_untuk_tf_idf, keywords_list)
            kw_analysis = analisis_kata_kunci_esai(teks_untuk_tf_idf, keywords_list, esai_stems=esai_stems_cache)
            if not teks_untuk_tf_idf.strip():
                keselarasan_tema = "Draf Esai Belum Diisi"
            elif score_text_sim >= 35 or len(kw_analysis["cocok"]) >= max(2, (len(keywords_list) + 1) // 2):
                keselarasan_tema = "Sangat Selaras"
            elif score_text_sim >= 15 or len(kw_analysis["cocok"]) >= 1:
                keselarasan_tema = "Cukup Selaras"
            else:
                keselarasan_tema = "Perlu Penguatan Tema"
            hybrid_score = (match_terstruktur * BOBOT_TERSTRUKTUR) + (score_text_sim * BOBOT_TEKS)
            metode_perhitungan = "Hybrid (60% Rule-Based + 40% TF-IDF)"
            rumus_perhitungan = (
                f"Match Terstruktur = ({kriteria_lolos}/{total_kriteria}) x 100% = {match_terstruktur:.2f}% | "
                f"Similarity Esai = {score_text_sim:.2f}% | "
                f"Skor Akhir = (60% x {match_terstruktur:.2f}%) + (40% x {score_text_sim:.2f}%) = {hybrid_score:.2f}%"
            )
        else:
            score_text_sim = None
            kw_analysis = {"cocok": [], "saran": []}
            keselarasan_tema = "Tidak Dipersyaratkan"
            hybrid_score = match_terstruktur
            metode_perhitungan = "100% Rule-Based Filtering (Tanpa Esai)"
            rumus_perhitungan = (
                f"Match Terstruktur = ({kriteria_lolos}/{total_kriteria}) x 100% = {match_terstruktur:.2f}% | "
                f"Tanpa syarat esai -> Skor Akhir = 100% x {match_terstruktur:.2f}% = {hybrid_score:.2f}%"
            )

        status_kelayakan = "Sangat Direkomendasikan" if hybrid_score >= 75 and semua_kriteria_terpenuhi else (
            "Beasiswa Direkomendasikan" if semua_kriteria_terpenuhi else "Tidak Direkomendasikan"
        )

        syarat_cocok = [item["label"] for item in rincian_kriteria if item["terpenuhi"]]
        syarat_tidak_cocok = [
            f"{item['label']} (Profil: {item['profil_anda']} | Syarat: {item['syarat_beasiswa']})"
            for item in rincian_kriteria
            if not item["terpenuhi"]
        ]
        if semua_kriteria_terpenuhi:
            alasan_ringkas = (
                f"Direkomendasikan karena seluruh {kriteria_lolos}/{total_kriteria} syarat resmi cocok "
                f"({', '.join(syarat_cocok)})."
            )
            if wajib_esai and (score_text_sim or 0) < 37.5:
                alasan_ringkas += " Lengkapi atau sesuaikan draf esai dengan tema beasiswa untuk meningkatkan skor kesesuaian rekomendasi."
        else:
            alasan_ringkas = (
                f"Belum direkomendasikan karena {len(syarat_tidak_cocok)} dari {total_kriteria} syarat tidak cocok: "
                + "; ".join(syarat_tidak_cocok)
                + "."
            )

        effective_nominal = bsw.nominal_bantuan
        effective_periode = bsw.periode
        if "darma pancasila" in nama_lower:
            if is_s2:
                effective_nominal = "Rp 10.000.000,- (Bantuan Riset Tesis S2)"
                effective_periode = "Maks. 1 tahun (Tesis S2)"
            elif is_s3:
                effective_nominal = "Rp 17.500.000,- (Bantuan Riset Disertasi S3)"
                effective_periode = "Maks. 2–3 tahun (Disertasi S3)"

        hasil_rekomendasi.append({
            "beasiswa_id": bsw.id,
            "nama_beasiswa": bsw.nama,
            "penyelenggara": bsw.penyelenggara,
            "nominal_bantuan": effective_nominal,
            "periode": effective_periode,
            "status": status_kelayakan,
            "wajib_esai": wajib_esai,
            "wajib_proposal_penelitian": wajib_proposal,
            "keywords_esai": keywords_list,
            "metode_perhitungan": metode_perhitungan,
            "score_hybrid": round(hybrid_score, 2),
            "match_rate_terstruktur": round(match_terstruktur, 2),
            "score_text_similarity": score_text_sim,
            "umpan_balik_esai": "-",
            "detail_evaluasi": {
                "ipk_ok": layak_ipk,
                "ipk_dipakai": ipk_threshold,
                "semester_ok": layak_smt,
                "max_semester_dipakai": effective_max_smt,
                "prodi_ok": layak_prodi,
                "pt_ok": pt_ok,
                "usia_ok": usia_ok,
                "max_usia": effective_max_usia,
                "penghasilan_ortu_ok": True if ekonomi_ok is None else ekonomi_ok,
                "ekonomi_ok": ekonomi_ok,
                "ekonomi_label": ekonomi_label,
                "bebas_beasiswa_ok": bebas_beasiswa_ok,
                "organisasi_ok": organisasi_ok,
                "prestasi_ok": prestasi_ok,
                "ikatan_dinas_ok": ikatan_dinas_ok,
                "proposal_ok": proposal_ok,
                "kriteria_lolos": kriteria_lolos,
                "total_kriteria": total_kriteria,
                "alasan_ringkas": alasan_ringkas,
                "syarat_cocok": syarat_cocok,
                "syarat_tidak_cocok": syarat_tidak_cocok,
                "rincian_kriteria": rincian_kriteria,
                "rumus_perhitungan": rumus_perhitungan,
                "kata_kunci_cocok": kw_analysis["cocok"],
                "kata_kunci_saran": kw_analysis["saran"],
                "keselarasan_tema": keselarasan_tema,
            }
        })

    # Urutkan: prioritas jenjang/prodi cocok dulu, lalu syarat terpenuhi 100%, jumlah syarat terpenuhi terbanyak, persentase kecocokan tertinggi, dan skor akhir tertinggi
    hasil_rekomendasi.sort(
        key=lambda x: (
            bool(x["detail_evaluasi"]["prodi_ok"]),
            x["match_rate_terstruktur"] == 100,
            x["detail_evaluasi"]["kriteria_lolos"],
            x["match_rate_terstruktur"],
            x["score_hybrid"],
        ),
        reverse=True,
    )

    # Evaluasi AI dipanggil untuk peringkat pertama jika kriteria terstruktur 100%
    if len(hasil_rekomendasi) > 0:
        top_bsw = hasil_rekomendasi[0]
        top_keywords = top_bsw.get("keywords_esai") or []
        top_det = top_bsw.get("detail_evaluasi") or {}
        top_matched_kw = top_det.get("kata_kunci_cocok") or []
        top_missing_kw = top_det.get("kata_kunci_saran") or []
        top_wajib_proposal = bool(top_bsw.get("wajib_proposal_penelitian"))
        has_esai = bool(draf_esai and draf_esai.strip())
        has_proposal = bool(top_wajib_proposal and ringkasan_proposal and ringkasan_proposal.strip())

        if not top_bsw["wajib_esai"]:
            if has_proposal and top_bsw["match_rate_terstruktur"] == 100:
                top_bsw["umpan_balik_esai"] = evaluasi_esai_ollama(
                    "",
                    top_bsw["nama_beasiswa"],
                    keywords_esai=top_keywords,
                    ringkasan_proposal=ringkasan_proposal,
                    wajib_proposal=True,
                )
            else:
                top_bsw["umpan_balik_esai"] = (
                    "Beasiswa ini tidak mensyaratkan unggahan esai. "
                    "Kelayakan dievaluasi penuh menggunakan Rule-Based Filtering berdasarkan persyaratan administratif."
                )
        elif has_esai or has_proposal:
            if top_bsw["match_rate_terstruktur"] == 100:
                top_bsw["umpan_balik_esai"] = evaluasi_esai_ollama(
                    draf_esai or "",
                    top_bsw["nama_beasiswa"],
                    keywords_esai=top_keywords,
                    ringkasan_proposal=ringkasan_proposal or "",
                    wajib_proposal=top_wajib_proposal,
                    matched_keywords=top_matched_kw,
                    missing_keywords=top_missing_kw,
                )
            else:
                top_bsw["umpan_balik_esai"] = "Kriteria terstruktur belum memenuhi seluruh syarat wajib, sehingga ulasan AI dilewati."
        else:
            top_bsw["umpan_balik_esai"] = "Draf esai belum diisi. Tambahkan draf esai motivasi agar TF-IDF Sastrawi dapat memetakan fokus tema dan AI dapat memberi saran perbaikan kalimat."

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

