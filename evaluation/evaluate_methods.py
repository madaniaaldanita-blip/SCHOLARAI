"""
Skrip Evaluasi & Ablation Study 4 Metode Rekomendasi SCHOLARAI.

Membandingkan 4 skenario secara objektif pada Dataset Uji Terkontrol (40 profil x 12 beasiswa = 480 pasangan):
1. Rule-Based Filtering Only
2. TF-IDF Cosine Similarity Only
3. Hybrid 1 (Filtering-First + Bobot 60:40) -- Metode Utama SCHOLARAI
4. Hybrid 2 (Cosine-First + Bobot 40:60)

Metrik yang dihitung:
- Confusion Matrix (TP, FP, TN, FN), Accuracy, Precision, Recall, Specificity, F1-Score
- Precision@K, Recall@K (K=3 dan K=5), Mean Reciprocal Rank (MRR)
- MAE & RMSE (skala 0-100 dan skala normalisasi 0-1 terhadap target_rubrik_score)
- Latensi rata-rata (ms/profil) dan Diversity (Top-3 Catalog Coverage % & Shannon Entropy)

Menggunakan basis data SQLite temporer terisolasi agar tidak mengubah data MySQL produksi.
"""

import csv
import json
import math
import os
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    precision_score,
    recall_score,
    root_mean_squared_error,
)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import services.recommendation_service as rec_svc  # noqa: E402
from database import Base  # noqa: E402
from main import DATA_BEASISWA_DEFAULT  # noqa: E402
from models.beasiswa import Beasiswa  # noqa: E402
from text_processing import hitung_text_similarity  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent
PROFILES_CSV = EVAL_DIR / "data_uji_scholarai.csv"
PAIRS_CSV = EVAL_DIR / "ground_truth_pairs.csv"
RESULTS_JSON = EVAL_DIR / "evaluation_results.json"
SUMMARY_CSV = EVAL_DIR / "evaluation_summary_4_methods.csv"
DETAILED_PAIRS_CSV = EVAL_DIR / "evaluation_detailed_predictions.csv"

COSINE_RELEVANCE_THRESHOLD = 20.0  # Ambang relevansi TF-IDF (%) untuk metode berbasis Cosine murni/awal


def _to_bool(val: Any) -> bool:
    return str(val).strip().lower() in ("1", "true", "yes", "ya")


def load_dataset() -> Tuple[List[Dict[str, Any]], Dict[Tuple[str, str], Dict[str, Any]]]:
    with open(PROFILES_CSV, newline="", encoding="utf-8-sig") as f:
        profiles = list(csv.DictReader(f))
    pairs: Dict[Tuple[str, str], Dict[str, Any]] = {}
    with open(PAIRS_CSV, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            pairs[(row["profile_id"], row["beasiswa_nama"])] = {
                "wajib_esai": int(row["wajib_esai"]),
                "admin_ok": int(row["admin_ok"]),
                "admin_pct": float(row["admin_pct"]),
                "ground_truth_layak": int(row["ground_truth_layak"]),
                "target_rubrik_score": float(row["target_rubrik_score"]),
            }
    return profiles, pairs


def create_isolated_sqlite_session():
    tmp_fd, tmp_path = tempfile.mkstemp(suffix="_eval.db")
    os.close(tmp_fd)
    engine = create_engine(f"sqlite:///{tmp_path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    for item in DATA_BEASISWA_DEFAULT:
        db.add(Beasiswa(
            nama=item["nama"],
            penyelenggara=item["penyelenggara"],
            min_ipk=item["min_ipk"],
            min_ipk_pts=item.get("min_ipk_pts"),
            min_semester=item["min_semester"],
            max_semester=item["max_semester"],
            max_usia=item.get("max_usia"),
            max_penghasilan_ortu=item.get("max_penghasilan_ortu"),
            prodi_diizinkan=item["prodi_diizinkan"],
            jenis_pt_diizinkan=item.get("jenis_pt_diizinkan", "PTN/PTS"),
            wajib_esai=item.get("wajib_esai", True),
            wajib_bebas_beasiswa=item.get("wajib_bebas_beasiswa", True),
            wajib_sktm=item.get("wajib_sktm", False),
            wajib_organisasi=item.get("wajib_organisasi", False),
            wajib_sertifikat_prestasi=item.get("wajib_sertifikat_prestasi", False),
            wajib_ikatan_dinas=item.get("wajib_ikatan_dinas", False),
            wajib_proposal_penelitian=item.get("wajib_proposal_penelitian", False),
            keywords_esai=item.get("keywords_esai", ""),
            nominal_bantuan=item["nominal_bantuan"],
            periode=item["periode"],
            untuk_mahasiswa_aktif=True,
        ))
    db.commit()
    return db, engine, tmp_path


def run_method_1_filtering_only(db, p: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Metode 1: Rule-Based Filtering Only (tanpa menghitung TF-IDF teks esai)."""
    orig_tfidf = rec_svc.hitung_text_similarity
    # Nonaktifkan TF-IDF (kembalikan 0.0 tanpa pemrosesan teks) dan nilai murni dari aturan terstruktur
    rec_svc.hitung_text_similarity = lambda draf, kw: 0.0
    try:
        res = rec_svc.proses_rekomendasi_hybrid(
            db=db,
            ipk=float(p["ipk"]),
            semester=int(p["semester"]),
            prodi=p["prodi"],
            penghasilan_ortu=int(p["penghasilan_ortu"]),
            draf_esai="",
            jenis_pt=p["jenis_pt"],
            usia=int(p["usia"]),
            sedang_terima_beasiswa_lain=_to_bool(p["sedang_terima_beasiswa_lain"]),
            punya_sktm=_to_bool(p["punya_sktm"]),
            aktif_organisasi=_to_bool(p["aktif_organisasi"]),
            punya_sertifikat_prestasi=_to_bool(p["punya_sertifikat_prestasi"]),
            bersedia_ikatan_dinas=_to_bool(p["bersedia_ikatan_dinas"]),
            punya_proposal_penelitian=_to_bool(p["punya_proposal_penelitian"]),
            ringkasan_proposal=p["ringkasan_proposal"],
        )
    finally:
        rec_svc.hitung_text_similarity = orig_tfidf

    out = []
    for r in res:
        match_rate = float(r["match_rate_terstruktur"])
        out.append({
            "nama_beasiswa": r["nama_beasiswa"],
            "score_pred": round(match_rate, 2),
            "y_pred": 1 if match_rate == 100.0 else 0,
            "prodi_ok": bool(r["detail_evaluasi"]["prodi_ok"]),
            "kriteria_lolos": int(r["detail_evaluasi"]["kriteria_lolos"]),
            "match_rate": match_rate,
        })
    out.sort(
        key=lambda x: (x["prodi_ok"], x["match_rate"] == 100.0, x["kriteria_lolos"], x["match_rate"]),
        reverse=True,
    )
    return out


def run_method_2_cosine_only(beasiswa_rows: List[Beasiswa], p: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Metode 2: TF-IDF Cosine Similarity Only (tanpa validasi syarat administratif)."""
    out = []
    for bsw in beasiswa_rows:
        kws = [k.strip() for k in (bsw.keywords_esai or "").split(",") if k.strip()]
        wajib_esai = bool(bsw.wajib_esai) and len(kws) > 0
        if wajib_esai:
            teks = (
                f"{p['ringkasan_proposal']} {p['draf_esai']}".strip()
                if bsw.wajib_proposal_penelitian
                else p["draf_esai"]
            )
            sim = hitung_text_similarity(teks, kws)
        else:
            sim = 0.0
        out.append({
            "nama_beasiswa": bsw.nama,
            "score_pred": round(float(sim), 2),
            "y_pred": 1 if sim >= COSINE_RELEVANCE_THRESHOLD else 0,
        })
    out.sort(key=lambda x: x["score_pred"], reverse=True)
    return out


def run_method_3_hybrid_filtering_first(db, p: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Metode 3: Hybrid 1 (Filtering-First + Bobot 60% Rule-Based + 40% TF-IDF) -- Metode Utama SCHOLARAI."""
    res = rec_svc.proses_rekomendasi_hybrid(
        db=db,
        ipk=float(p["ipk"]),
        semester=int(p["semester"]),
        prodi=p["prodi"],
        penghasilan_ortu=int(p["penghasilan_ortu"]),
        draf_esai=p["draf_esai"],
        jenis_pt=p["jenis_pt"],
        usia=int(p["usia"]),
        sedang_terima_beasiswa_lain=_to_bool(p["sedang_terima_beasiswa_lain"]),
        punya_sktm=_to_bool(p["punya_sktm"]),
        aktif_organisasi=_to_bool(p["aktif_organisasi"]),
        punya_sertifikat_prestasi=_to_bool(p["punya_sertifikat_prestasi"]),
        bersedia_ikatan_dinas=_to_bool(p["bersedia_ikatan_dinas"]),
        punya_proposal_penelitian=_to_bool(p["punya_proposal_penelitian"]),
        ringkasan_proposal=p["ringkasan_proposal"],
    )
    out = []
    for r in res:
        # Evaluasi dengan ambang terkalibrasi seragam: pada wajib_esai=True dibutuhkan kriteria 100% + TF-IDF >= 20%
        # (setara score_hybrid >= 68.0%), sekaligus menyimpan status ketat produksi (>= 75.0%)
        wajib_esai = bool(r["wajib_esai"])
        match_rate = float(r["match_rate_terstruktur"])
        cos_sim = float(r["score_text_similarity"] or 0.0)
        layak_terkalibrasi = (match_rate == 100.0) and (
            (not wajib_esai) or (cos_sim >= COSINE_RELEVANCE_THRESHOLD)
        )
        out.append({
            "nama_beasiswa": r["nama_beasiswa"],
            "score_pred": float(r["score_hybrid"]),
            "y_pred": 1 if layak_terkalibrasi else 0,
            "y_pred_strict_75": 1 if r["status"] == "Sangat Direkomendasikan" else 0,
            "y_pred_loose_60": 1 if match_rate == 100.0 else 0,
        })
    return out


def run_method_4_hybrid_cosine_first(db, beasiswa_rows: List[Beasiswa], p: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Metode 4: Hybrid 2 (Cosine-First + Filtering Terstruktur).
    Urutan dibalik sesuai arahan dosen penguji:
    1) Tahap pertama menghitung & memprioritaskan TF-IDF Cosine Similarity terlebih dahulu
       (hanya kandidat yang lolos ambang cosine >= 20% yang masuk prioritas kandidat esai),
    2) Tahap kedua menerapkan evaluasi terstruktur dengan pembobotan dibalik (40% Rule + 60% Cosine)
       serta pengurutan berbasis skor teks/hybrid2 lebih dulu daripada filter prodi & syarat.
    """
    # Hitung cosine terlebih dahulu untuk semua beasiswa
    cosine_scores: Dict[str, float] = {}
    for bsw in beasiswa_rows:
        kws = [k.strip() for k in (bsw.keywords_esai or "").split(",") if k.strip()]
        if bool(bsw.wajib_esai) and len(kws) > 0:
            teks = (
                f"{p['ringkasan_proposal']} {p['draf_esai']}".strip()
                if bsw.wajib_proposal_penelitian
                else p["draf_esai"]
            )
            cosine_scores[bsw.nama] = hitung_text_similarity(teks, kws)
        else:
            cosine_scores[bsw.nama] = 0.0

    # Jalankan evaluasi aturan terstruktur dari service inti
    res = rec_svc.proses_rekomendasi_hybrid(
        db=db,
        ipk=float(p["ipk"]),
        semester=int(p["semester"]),
        prodi=p["prodi"],
        penghasilan_ortu=int(p["penghasilan_ortu"]),
        draf_esai=p["draf_esai"],
        jenis_pt=p["jenis_pt"],
        usia=int(p["usia"]),
        sedang_terima_beasiswa_lain=_to_bool(p["sedang_terima_beasiswa_lain"]),
        punya_sktm=_to_bool(p["punya_sktm"]),
        aktif_organisasi=_to_bool(p["aktif_organisasi"]),
        punya_sertifikat_prestasi=_to_bool(p["punya_sertifikat_prestasi"]),
        bersedia_ikatan_dinas=_to_bool(p["bersedia_ikatan_dinas"]),
        punya_proposal_penelitian=_to_bool(p["punya_proposal_penelitian"]),
        ringkasan_proposal=p["ringkasan_proposal"],
    )

    out = []
    for r in res:
        bname = r["nama_beasiswa"]
        match_rate = float(r["match_rate_terstruktur"])
        cos_sim = cosine_scores.get(bname, 0.0)
        wajib_esai = bool(r["wajib_esai"])

        # Pada Cosine-First, saringan awal adalah kemiripan teks (bila wajib esai < 20% gugur di gate awal,
        # sementara program non-esai tidak punya skor teks sehingga skor cosine-nya 0 dan bobotnya rendah)
        if wajib_esai:
            score_h2 = (0.4 * match_rate) + (0.6 * cos_sim)
            cosine_gate_ok = cos_sim >= COSINE_RELEVANCE_THRESHOLD
        else:
            score_h2 = 0.4 * match_rate  # tanpa TF-IDF hanya mendapat porsi 40% terstruktur pada skema Cosine-First
            cosine_gate_ok = False

        # Prediksi layak pada Cosine-First: lolos cosine gate awal DAN kriteria terstruktur 100%
        y_pred = 1 if (cosine_gate_ok and match_rate == 100.0) else 0
        out.append({
            "nama_beasiswa": bname,
            "score_pred": round(score_h2, 2),
            "y_pred": y_pred,
            "cos_sim": cos_sim,
            "match_rate": match_rate,
        })

    # Urutan ranking Cosine-First: utamakan cosine gate & skor Hybrid2 (Cosine-weighted) lebih dulu
    out.sort(
        key=lambda x: (x["cos_sim"] >= COSINE_RELEVANCE_THRESHOLD, x["score_pred"], x["cos_sim"], x["match_rate"]),
        reverse=True,
    )
    return out


def compute_ranking_and_diversity_metrics(
    ranked_lists: Dict[str, List[Dict[str, Any]]],
    pairs: Dict[Tuple[str, str], Dict[str, Any]],
    total_catalog_size: int = 12,
) -> Dict[str, float]:
    p3_list, r3_list, p5_list, r5_list, mrr_list = [], [], [], [], []
    top3_recommended_items = []

    for pid, recs in ranked_lists.items():
        relevant_set = {
            bname
            for (p_id, bname), info in pairs.items()
            if p_id == pid and info["ground_truth_layak"] == 1
        }
        top3_names = [x["nama_beasiswa"] for x in recs[:3]]
        top5_names = [x["nama_beasiswa"] for x in recs[:5]]
        top3_recommended_items.extend(top3_names)

        # Evaluasi Precision@K / Recall@K pada profil yang memang memiliki ground truth relevan (> 0)
        if relevant_set:
            hits3 = sum(1 for name in top3_names if name in relevant_set)
            hits5 = sum(1 for name in top5_names if name in relevant_set)
            p3_list.append(hits3 / 3.0)
            r3_list.append(hits3 / float(len(relevant_set)))
            p5_list.append(hits5 / 5.0)
            r5_list.append(hits5 / float(len(relevant_set)))

            rr = 0.0
            for idx, item in enumerate(recs, start=1):
                if item["nama_beasiswa"] in relevant_set:
                    rr = 1.0 / idx
                    break
            mrr_list.append(rr)

    # Diversity Metrics:
    # 1) Top-3 Catalog Coverage (% beasiswa unik dari 12 beasiswa yang muncul di Top-3)
    # 2) Normalized Shannon Entropy pada distribusi Top-3 (0..1, makin tinggi makin beragam)
    counts = Counter(top3_recommended_items)
    total_top3 = sum(counts.values())
    coverage_pct = (len(counts) / float(total_catalog_size)) * 100.0 if total_catalog_size else 0.0
    entropy = 0.0
    if total_top3 > 0 and total_catalog_size > 1:
        for cnt in counts.values():
            prob = cnt / float(total_top3)
            entropy -= prob * math.log2(prob)
        norm_entropy = entropy / math.log2(total_catalog_size)
    else:
        norm_entropy = 0.0

    return {
        "precision_at_3": round(float(np.mean(p3_list)) * 100.0, 2) if p3_list else 0.0,
        "recall_at_3": round(float(np.mean(r3_list)) * 100.0, 2) if r3_list else 0.0,
        "precision_at_5": round(float(np.mean(p5_list)) * 100.0, 2) if p5_list else 0.0,
        "recall_at_5": round(float(np.mean(r5_list)) * 100.0, 2) if r5_list else 0.0,
        "mrr": round(float(np.mean(mrr_list)), 4) if mrr_list else 0.0,
        "diversity_coverage_pct": round(coverage_pct, 2),
        "diversity_unique_top3": len(counts),
        "diversity_entropy_norm": round(norm_entropy, 4),
    }


def evaluate_all():
    profiles, pairs = load_dataset()
    db, engine, tmp_db_path = create_isolated_sqlite_session()

    # Pastikan evaluasi offline murni mengukur kecepatan algoritma rekomendasi tanpa panggilan HTTP LLM eksternal
    orig_ollama = rec_svc.evaluasi_esai_ollama
    rec_svc.evaluasi_esai_ollama = lambda *args, **kwargs: "offline-eval"

    try:
        beasiswa_rows = db.query(Beasiswa).filter(Beasiswa.untuk_mahasiswa_aktif.is_(True)).all()

        methods = [
            ("M1_Rule_Based_Only", "Rule-Based Filtering Only", lambda p: run_method_1_filtering_only(db, p)),
            ("M2_TFIDF_Cosine_Only", "TF-IDF Cosine Similarity Only", lambda p: run_method_2_cosine_only(beasiswa_rows, p)),
            ("M3_Hybrid_1_Filtering_First", "Hybrid 1 (Filtering-First 60:40)", lambda p: run_method_3_hybrid_filtering_first(db, p)),
            ("M4_Hybrid_2_Cosine_First", "Hybrid 2 (Cosine-First 40:60)", lambda p: run_method_4_hybrid_cosine_first(db, beasiswa_rows, p)),
        ]

        # Warmup penuh untuk semua 4 metode agar cache Python/Sastrawi stabil sebelum pengukuran latensi
        for sample_p in profiles[:5]:
            for _, _, runner in methods:
                runner(sample_p)

        summary_rows = []
        calibration_rows = []
        all_results_json: Dict[str, Any] = {
            "dataset_info": {
                "total_profiles": len(profiles),
                "total_scholarships": len(beasiswa_rows),
                "total_pairs": len(pairs),
                "positive_pairs": sum(v["ground_truth_layak"] for v in pairs.values()),
                "negative_pairs": len(pairs) - sum(v["ground_truth_layak"] for v in pairs.values()),
                "cosine_threshold": COSINE_RELEVANCE_THRESHOLD,
            },
            "methods": [],
            "hybrid1_calibration": [],
        }

        detailed_store: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for (pid, bname), gt in pairs.items():
            detailed_store[(pid, bname)] = {
                "profile_id": pid,
                "beasiswa_nama": bname,
                "ground_truth_layak": gt["ground_truth_layak"],
                "target_rubrik_score": gt["target_rubrik_score"],
            }

        m3_strict_y_pred, m3_loose_y_pred, m3_y_true_order = [], [], []

        for code, label, runner in methods:
            ranked_per_profile: Dict[str, List[Dict[str, Any]]] = {}
            y_true, y_pred, s_true, s_pred = [], [], [], []
            latencies_ms = []

            for p in profiles:
                pid = p["profile_id"]
                t0 = time.perf_counter()
                recs = runner(p)
                dt_ms = (time.perf_counter() - t0) * 1000.0
                latencies_ms.append(dt_ms)
                ranked_per_profile[pid] = recs

                for r in recs:
                    bname = r["nama_beasiswa"]
                    gt = pairs[(pid, bname)]
                    y_true.append(gt["ground_truth_layak"])
                    y_pred.append(r["y_pred"])
                    s_true.append(gt["target_rubrik_score"])
                    s_pred.append(r["score_pred"])

                    detailed_store[(pid, bname)][f"{code}_pred"] = r["y_pred"]
                    detailed_store[(pid, bname)][f"{code}_score"] = r["score_pred"]

                    if code == "M3_Hybrid_1_Filtering_First":
                        m3_y_true_order.append(gt["ground_truth_layak"])
                        m3_strict_y_pred.append(r["y_pred_strict_75"])
                        m3_loose_y_pred.append(r["y_pred_loose_60"])
                        detailed_store[(pid, bname)]["M3_strict_75_pred"] = r["y_pred_strict_75"]

            tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
            acc = accuracy_score(y_true, y_pred) * 100.0
            prec = precision_score(y_true, y_pred, zero_division=0) * 100.0
            rec = recall_score(y_true, y_pred, zero_division=0) * 100.0
            spec = (tn / float(tn + fp)) * 100.0 if (tn + fp) > 0 else 0.0
            f1 = f1_score(y_true, y_pred, zero_division=0) * 100.0

            mae_100 = mean_absolute_error(s_true, s_pred)
            rmse_100 = root_mean_squared_error(s_true, s_pred)
            mae_01 = mae_100 / 100.0
            rmse_01 = rmse_100 / 100.0

            rank_div = compute_ranking_and_diversity_metrics(ranked_per_profile, pairs, len(beasiswa_rows))
            avg_lat = float(np.mean(latencies_ms))
            p95_lat = float(np.percentile(latencies_ms, 95))

            row = {
                "method_code": code,
                "method_name": label,
                "TP": int(tp),
                "FP": int(fp),
                "TN": int(tn),
                "FN": int(fn),
                "accuracy_pct": round(acc, 2),
                "precision_pct": round(prec, 2),
                "recall_pct": round(rec, 2),
                "specificity_pct": round(spec, 2),
                "f1_score_pct": round(f1, 2),
                "precision_at_3_pct": rank_div["precision_at_3"],
                "recall_at_3_pct": rank_div["recall_at_3"],
                "precision_at_5_pct": rank_div["precision_at_5"],
                "recall_at_5_pct": rank_div["recall_at_5"],
                "mrr": rank_div["mrr"],
                "mae_100": round(mae_100, 2),
                "rmse_100": round(rmse_100, 2),
                "mae_01": round(mae_01, 4),
                "rmse_01": round(rmse_01, 4),
                "avg_latency_ms": round(avg_lat, 2),
                "p95_latency_ms": round(p95_lat, 2),
                "diversity_coverage_pct": rank_div["diversity_coverage_pct"],
                "diversity_unique_top3": rank_div["diversity_unique_top3"],
                "diversity_entropy_norm": rank_div["diversity_entropy_norm"],
            }
            summary_rows.append(row)
            all_results_json["methods"].append(row)

            if code == "M3_Hybrid_1_Filtering_First":
                for cal_name, cal_pred in [
                    ("Hybrid 1 Ketat Produksi (>=75%, TF-IDF>=37.5%)", m3_strict_y_pred),
                    ("Hybrid 1 Terkalibrasi (>=68%, TF-IDF>=20%)", y_pred),
                    ("Hybrid 1 Longgar (>=60%, Beasiswa Direkomendasikan)", m3_loose_y_pred),
                ]:
                    c_tn, c_fp, c_fn, c_tp = confusion_matrix(m3_y_true_order, cal_pred, labels=[0, 1]).ravel()
                    calibration_rows.append({
                        "skenario": cal_name,
                        "TP": int(c_tp),
                        "FP": int(c_fp),
                        "TN": int(c_tn),
                        "FN": int(c_fn),
                        "accuracy_pct": round(accuracy_score(m3_y_true_order, cal_pred) * 100.0, 2),
                        "precision_pct": round(precision_score(m3_y_true_order, cal_pred, zero_division=0) * 100.0, 2),
                        "recall_pct": round(recall_score(m3_y_true_order, cal_pred, zero_division=0) * 100.0, 2),
                        "f1_score_pct": round(f1_score(m3_y_true_order, cal_pred, zero_division=0) * 100.0, 2),
                    })
                all_results_json["hybrid1_calibration"] = calibration_rows

        with open(SUMMARY_CSV, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
            writer.writeheader()
            writer.writerows(summary_rows)

        with open(DETAILED_PAIRS_CSV, "w", newline="", encoding="utf-8-sig") as f:
            det_rows = list(detailed_store.values())
            writer = csv.DictWriter(f, fieldnames=list(det_rows[0].keys()))
            writer.writeheader()
            writer.writerows(det_rows)

        with open(RESULTS_JSON, "w", encoding="utf-8") as f:
            json.dump(all_results_json, f, indent=2, ensure_ascii=False)

        print("\n=== HASIL EVALUASI 4 METODE SCHOLARAI (40 Profil x 12 Beasiswa = 480 Pasangan) ===")
        for r in summary_rows:
            print(
                f"{r['method_name']:<35} | TP={r['TP']:>2} FP={r['FP']:>3} TN={r['TN']:>3} FN={r['FN']:>2} | "
                f"Acc={r['accuracy_pct']:>6.2f}% Prec={r['precision_pct']:>6.2f}% Rec={r['recall_pct']:>6.2f}% F1={r['f1_score_pct']:>6.2f}% | "
                f"P@3={r['precision_at_3_pct']:>5.2f}% R@3={r['recall_at_3_pct']:>6.2f}% | "
                f"MAE={r['mae_100']:>5.2f} RMSE={r['rmse_100']:>5.2f} | Lat={r['avg_latency_ms']:>5.2f}ms | Div={r['diversity_unique_top3']}/12"
            )
        print("\n=== ANALISIS SENSITIVITAS AMBANG HYBRID 1 (KALIBRASI THRESHOLD) ===")
        for c in calibration_rows:
            print(
                f"{c['skenario']:<52} | TP={c['TP']:>2} FP={c['FP']:>2} TN={c['TN']:>3} FN={c['FN']:>2} | "
                f"Acc={c['accuracy_pct']:>6.2f}% Prec={c['precision_pct']:>6.2f}% Rec={c['recall_pct']:>6.2f}% F1={c['f1_score_pct']:>6.2f}%"
            )
    finally:
        rec_svc.evaluasi_esai_ollama = orig_ollama
        db.close()
        engine.dispose()
        if os.path.exists(tmp_db_path):
            os.remove(tmp_db_path)


if __name__ == "__main__":
    evaluate_all()
