"""
Membangun dokumen Word (.docx) Dokumentasi Evaluasi 4 Metode & Pembahasan Bab IV (Bagian Madania).
Membaca angka langsung dari evaluation/evaluation_results.json dan menyematkan 3 grafik PNG.
"""

import json
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
EVAL_DIR = Path(__file__).resolve().parent
RESULTS_JSON = EVAL_DIR / "evaluation_results.json"
CHARTS_DIR = EVAL_DIR / "charts"
OUT_DOCX = ROOT_DIR / "docs" / "Dokumentasi_Evaluasi_Madania_Bab_IV.docx"

NAVY = RGBColor(0x0B, 0x2E, 0x5B)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
SLATE = RGBColor(0x33, 0x41, 0x55)
DARK = RGBColor(0x0F, 0x17, 0x2A)


def _set_cell_bg(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_heading_1(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(13.5)
    run.font.color.rgb = NAVY
    return p


def add_heading_2(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(11.5)
    run.font.color.rgb = TEAL
    return p


def add_body(doc: Document, text: str, bold_prefix: str = ""):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.bold = True
        r1.font.size = Pt(10.5)
        r1.font.color.rgb = DARK
    r2 = p.add_run(text)
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = SLATE
    return p


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.18
    r1 = p.add_run(bold_prefix)
    r1.bold = True
    r1.font.size = Pt(10.2)
    r1.font.color.rgb = DARK
    r2 = p.add_run(text)
    r2.font.size = Pt(10.2)
    r2.font.color.rgb = SLATE
    return p


def add_callout(doc: Document, title: str, body: str, bg_hex: str = "EFF6FF"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    _set_cell_bg(cell, bg_hex)
    _set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r_t = p.add_run(title + "\n")
    r_t.bold = True
    r_t.font.size = Pt(10.5)
    r_t.font.color.rgb = NAVY
    r_b = p.add_run(body)
    r_b.font.size = Pt(10)
    r_b.font.color.rgb = DARK
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_styled_table(doc: Document, headers, rows, highlight_row_idx=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        _set_cell_bg(cell, "0B2E5B")
        _set_cell_margins(cell, top=90, bottom=90, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8.8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, r in enumerate(rows):
        is_hl = highlight_row_idx is not None and r_idx == highlight_row_idx
        bg = "ECFDF5" if is_hl else ("F8FAFC" if r_idx % 2 == 1 else "FFFFFF")
        for c_idx, val in enumerate(r):
            cell = tbl.cell(r_idx + 1, c_idx)
            _set_cell_bg(cell, bg)
            _set_cell_margins(cell, top=75, bottom=75, left=70, right=70)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(val))
            run.bold = is_hl
            run.font.size = Pt(8.8)
            run.font.color.rgb = NAVY if is_hl else DARK

    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def build_docx():
    with open(RESULTS_JSON, encoding="utf-8") as f:
        data = json.load(f)

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.8)
        sec.right_margin = Inches(0.8)

    # Banner Header
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = banner.cell(0, 0)
    _set_cell_bg(bcell, "0B2E5B")
    _set_cell_margins(bcell, top=180, bottom=180, left=220, right=220)
    bp = bcell.paragraphs[0]
    r_k = bp.add_run("DOKUMENTASI KONTRIBUSI & EVALUASI ALGORITMA (BAGIAN MADANIA)\n")
    r_k.bold = True
    r_k.font.size = Pt(10)
    r_k.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    r_m = bp.add_run("SCHOLARAI — Eksperimen 4 Metode, Metrik Kinerja Python, & Pembahasan Bab IV\n")
    r_m.bold = True
    r_m.font.size = Pt(15)
    r_m.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    r_s = bp.add_run("Tindak Lanjut Bimbingan Tugas Akhir (14 Desember 2026) | Dataset Uji 40 Profil x 12 Beasiswa = 480 Pasangan")
    r_s.font.size = Pt(9.5)
    r_s.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    add_heading_1(doc, "1. Ruang Lingkup Pekerjaan & Posisi Data Uji")
    add_body(
        doc,
        "Dokumen ini merangkum seluruh pekerjaan evaluasi teknis dan penulisan hasil Bab IV yang dikerjakan pada bagian Madania "
        "berdasarkan arahan dosen pembimbing tanggal 14 Desember 2026.",
    )
    add_bullet(
        doc,
        "Hubungan dengan Data Excel Polines (data alumni/): ",
        "Rekapitulasi penerima beasiswa Polines (2018-2026) berbentuk tabel agregat per jurusan (CI, ME, EC, AK, AB) yang menunjukkan dominasi KIP-K (1.423 dari 1.476 penerima atau ~96,4% pada tahun 2023) vs swasta seperti Djarum Foundation (7 penerima). Data tersebut dipakai sebagai dasar pembatasan masalah di Bab I & III, bukan sebagai data testing individu karena tidak memuat IPK, semester, SKTM, organisasi, esai, maupun pendaftar yang ditolak.",
    )
    add_bullet(
        doc,
        "Dataset Uji Terkontrol (evaluation/data_uji_scholarai.csv): ",
        "Terdiri dari 40 profil skenario mahasiswa lintas jenjang (D3, D4, S1, S2, S3; PTN & PTS) x 12 beasiswa resmi = 480 pasangan uji (82 Layak Penuh [Positif] dan 398 Tidak Layak [Negatif]). Ground truth disusun deterministik berdasarkan aturan resmi (CRITERIA_SOURCE.md) dan kesesuaian rubrik topik esai/proposal.",
    )

    add_heading_1(doc, "2. Rancangan 4 Metode Pembanding (Ablation Study Python)")
    add_body(doc, "Keempat metode diuji pada fungsi inti sistem melalui skrip evaluation/evaluate_methods.py dengan SQLite terisolasi:")
    add_bullet(doc, "Metode 1 - Rule-Based Filtering Only: ", "Menilai kecocokan syarat terstruktur saja tanpa TF-IDF esai (score = match_rate_terstruktur).")
    add_bullet(doc, "Metode 2 - TF-IDF Cosine Similarity Only: ", "Menilai kesamaan teks esai terhadap keywords_esai (Sastrawi + TF-IDF Cosine >= 20%) tanpa filter syarat terstruktur.")
    add_bullet(doc, "Metode 3 - Hybrid 1 (Filtering-First 60:40) [Utama SCHOLARAI]: ", "Menjalankan filter syarat terstruktur lebih dulu (60%) lalu TF-IDF esai (40%) untuk beasiswa wajib esai (non-esai = 100% rule-based).")
    add_bullet(doc, "Metode 4 - Hybrid 2 (Cosine-First 40:60): ", "Membalik urutan prioritas sesuai permintaan dosen: menyaring/memprioritaskan skor TF-IDF terlebih dahulu (40% Rule + 60% Cosine) sebelum filter syarat.")

    add_heading_1(doc, "3. Hasil Eksperimen Kuantitatif Python (480 Pasangan Uji)")

    add_heading_2(doc, "Tabel 4.1 Confusion Matrix & Metrik Klasifikasi")
    m_rows = []
    for m in data["methods"]:
        m_rows.append([
            m["method_name"],
            m["TP"],
            m["FP"],
            m["TN"],
            m["FN"],
            f"{m['accuracy_pct']:.2f}%",
            f"{m['precision_pct']:.2f}%",
            f"{m['recall_pct']:.2f}%",
            f"{m['f1_score_pct']:.2f}%",
        ])
    add_styled_table(
        doc,
        ["Metode Evaluasi", "TP", "FP", "TN", "FN", "Accuracy", "Precision", "Recall", "F1-Score"],
        m_rows,
        highlight_row_idx=2,
    )

    add_heading_2(doc, "Tabel 4.2 Kualitas Peringkat (Precision@K, Recall@K, MRR), Error (MAE/RMSE), Latensi, & Diversity")
    r_rows = []
    for m in data["methods"]:
        r_rows.append([
            m["method_name"],
            f"{m['precision_at_3_pct']:.2f}%",
            f"{m['recall_at_3_pct']:.2f}%",
            f"{m['precision_at_5_pct']:.2f}%",
            f"{m['recall_at_5_pct']:.2f}%",
            f"{m['mrr']:.4f}",
            f"{m['mae_100']:.2f}",
            f"{m['rmse_100']:.2f}",
            f"{m['avg_latency_ms']:.2f} ms",
            f"{m['diversity_unique_top3']}/12 ({m['diversity_entropy_norm']:.3f})",
        ])
    add_styled_table(
        doc,
        ["Metode Evaluasi", "P@3", "R@3", "P@5", "R@5", "MRR", "MAE", "RMSE", "Latensi", "Div Top-3 (Entropi)"],
        r_rows,
        highlight_row_idx=2,
    )

    add_heading_2(doc, "Tabel 4.3 Analisis Sensitivitas Kalibrasi Ambang Hybrid 1")
    cal_rows = []
    for c in data["hybrid1_calibration"]:
        cal_rows.append([
            c["skenario"],
            c["TP"],
            c["FP"],
            c["TN"],
            c["FN"],
            f"{c['accuracy_pct']:.2f}%",
            f"{c['precision_pct']:.2f}%",
            f"{c['recall_pct']:.2f}%",
            f"{c['f1_score_pct']:.2f}%",
        ])
    add_styled_table(
        doc,
        ["Skenario Ambang Hybrid 1", "TP", "FP", "TN", "FN", "Accuracy", "Precision", "Recall", "F1-Score"],
        cal_rows,
        highlight_row_idx=1,
    )

    add_heading_1(doc, "4. Visualisasi Grafik Perbandingan (Siap Tempel Bab IV)")
    for fname, cap in [
        ("chart_01_perbandingan_metrik.png", "Gambar 4.1 Perbandingan Accuracy, Precision, Recall, F1-Score, Precision@3, dan Recall@3."),
        ("chart_02_confusion_matrix_4_metode.png", "Gambar 4.2 Confusion Matrix 4 Metode Evaluasi SCHOLARAI pada 480 Pasangan Uji."),
        ("chart_03_mae_rmse_latency.png", "Gambar 4.3 Perbandingan MAE/RMSE (makin kecil makin akurat), Latensi Komputasi, dan Keragaman Top-3."),
    ]:
        fpath = CHARTS_DIR / fname
        if fpath.exists():
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.add_run().add_picture(str(fpath), width=Inches(6.4))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(8)
            rc = p_cap.add_run(cap)
            rc.italic = True
            rc.font.size = Pt(9.2)
            rc.font.color.rgb = SLATE

    add_heading_1(doc, "5. Narasi Pembahasan Ilmiah untuk Bab IV & Tanya-Jawab Sidang")
    add_bullet(
        doc,
        "1. Mengapa Rule-Based Filtering Only kurang memadai: ",
        "Meskipun cepat (1,71 ms) dan Recall administrasi mencapai 100%, metode ini menghasilkan 18 False Positive (Precision 81,44%) dengan MAE 14,30 karena tetap meloloskan mahasiswa dengan skor 100 walaupun draf esainya kosong atau topiknya tidak sesuai dengan beasiswa.",
    )
    add_bullet(
        doc,
        "2. Keterbatasan TF-IDF Cosine Similarity Only: ",
        "Tanpa penyaringan syarat resmi, metode ini menghasilkan 52 False Positive (Precision 53,98%, MAE 45,62) karena mahasiswa dengan IPK di bawah batas, jenjang berbeda, atau sedang menerima beasiswa lain tetap direkomendasikan hanya karena esainya memuat kata kunci yang mirip. Sebaliknya, terjadi 18 False Negative pada program non-esai (Djarum Plus, BCA Finance, BSI Inspirasi).",
    )
    add_bullet(
        doc,
        "3. Keunggulan Hybrid 1 (Filtering-First 60:40) dibanding Hybrid 2 (Cosine-First): ",
        "Hybrid 1 memperoleh Accuracy tertinggi (99,17%), Precision 100% (FP=0), F1-Score tertinggi (97,40%), P@3 tertinggi (67,74%), R@3 tertinggi (89,19%), serta MAE (5,79) dan RMSE (10,48) terendah dengan latensi 21,98 ms dan Diversity 12/12 (entropi 0,9644). Ketika alur dibalik menjadi Cosine-First (Hybrid 2), program non-esai tergeser dari prioritas awal sehingga memicu 18 False Negative (Recall turun ke 77,22%, MAE naik ke 22,17, dan keragaman turun ke 11/12).",
    )

    add_callout(
        doc,
        "Catatan Makna Skor Rekomendasi & Tampilan Antarmuka",
        "Pada proses perhitungan internal, sistem menggunakan skor hybrid skala 0–100 (gabungan 60% kecocokan syarat terstruktur dan 40% kemiripan teks TF-IDF esai) untuk mengurutkan peringkat serta mengevaluasi metrik MAE dan RMSE. Pada tampilan web bagi mahasiswa, angka persentase tersebut tidak ditampilkan dan diringkas menjadi rasio pemenuhan syarat (format X/Y, misalnya 6/6) agar pengguna memahami bahwa hasil rekomendasi menunjukkan tingkat kesesuaian profil terhadap kriteria, bukan jaminan lolos seleksi.",
        bg_hex="F0FDF4",
    )

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"DOCX generated: {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)")


if __name__ == "__main__":
    build_docx()
