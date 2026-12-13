"""Generator mockup UI/UX SCHOLARAI yang diselaraskan persis dengan tampilan web aktual (landing.html & index.html).

Pembagian frame sesuai kontribusi fitur:
- Page 1 (00 - Design System): 00_Design_System_SCHOLARAI (Bersama)
- Page 2 (01 - Bagian Madania): M1_Hasil_Simulasi_Hybrid_Breakdown, M2_Detail_Katalog_Modal, M3_Akun_Saya_dan_Panel_Admin
- Page 3 (02 - Bagian Salma): S1_Landing_Page_Publik, S2_Auth_Login_OTP_Reset_Password, S3_Form_Simulasi_Katalog_Komparasi_TFIDF
"""

import json
import os
import subprocess
import tempfile

FIGCRAFT_CLI = r"C:\Program Files\ArtCraft\FigCraft\figcraft-cli.exe"
OUT_FIGCRAFT = r"D:\TA\docs\ui-ux\figcraft\scholarai_full_dashboard.figcraft"
PREVIEW_DIR = r"D:\TA\docs\ui-ux\figcraft\previews"

T = {
    "navy": "#002D62",
    "navyDark": "#001F44",
    "navyDeep": "#001733",
    "gold": "#FDB813",
    "goldLight": "#FDE047",
    "bg": "#F8FAFC",
    "white": "#FFFFFF",
    "s900": "#0F172A",
    "s800": "#1E293B",
    "s700": "#334155",
    "s600": "#475569",
    "s500": "#64748B",
    "s400": "#94A3B8",
    "s300": "#CBD5E1",
    "s200": "#E2E8F0",
    "s100": "#F1F5F9",
    "s50": "#F8FAFC",
    "emerald": "#059669",
    "emerald50": "#ECFDF5",
    "emerald200": "#A7F3D0",
    "amber50": "#FFFBEB",
    "amber700": "#B45309",
    "amber200": "#FDE68A",
    "rose": "#E11D48",
    "rose50": "#FFF1F2",
    "rose200": "#FECDD3",
    "blue50": "#EFF6FF",
    "blue100": "#DBEAFE",
    "blue200": "#BFDBFE",
    "indigo": "#4338CA",
    "indigo50": "#EEF2FF",
    "purple": "#7E22CE",
    "purple50": "#FAF5FF",
}


class Builder:
    def __init__(self, frame_ids):
        self.cmds = []
        self.frame_ids = frame_ids
        self.parent = None

    def use(self, key):
        self.parent = self.frame_ids[key]

    def rect(self, name, x, y, w, h, fill, **props):
        self.cmds.append({
            "command": "node.create",
            "params": {"type": "rectangle", "name": name, "x": x, "y": y, "width": w, "height": h, "parent": self.parent, "props": {"fill": fill, **props}},
        })

    def ellipse(self, name, x, y, w, h, fill, **props):
        self.cmds.append({
            "command": "node.create",
            "params": {"type": "ellipse", "name": name, "x": x, "y": y, "width": w, "height": h, "parent": self.parent, "props": {"fill": fill, **props}},
        })

    def text(self, name, txt, x, y, w, size=12, family="Inter", style="Regular", color=None, **extra):
        if "align" in extra:
            extra["textAlign"] = extra.pop("align")
        p = {
            "fontSize": size,
            "fontFamily": family,
            "fontStyle": style,
            "fill": color or T["s900"],
            "textAutoResize": "height",
            **extra,
        }
        self.cmds.append({
            "command": "node.create",
            "params": {"type": "text", "name": name, "text": txt, "x": x, "y": y, "width": w, "parent": self.parent, "props": p},
        })

    def pill(self, name, x, y, w, h, bg, fg, txt, size=10, style="Bold", border=None, case="upper", ls=0.4):
        props = {"cornerRadius": h / 2}
        if border:
            props["stroke"] = border
            props["strokeWeight"] = 1
        self.rect(name + " BG", x, y, w, h, bg, **props)
        lh = max(12, int(size * 1.3))
        self.text(name + " T", txt, x + 6, y + (h - lh) / 2, max(20, w - 12), size=size, style=style, color=fg, align="center", lineHeight=lh, textCase=case, letterSpacing=ls)

    def app_navbar(self, active_tab="simulasi", logged_in=True, role="Mahasiswa", name="Madania"):
        self.rect("Nav BG", 0, 0, 1440, 80, T["white"])
        self.rect("Nav Line", 0, 79, 1440, 1, T["s200"])
        self.ellipse("Nav Logo BG", 48, 20, 40, 40, "#EFF3F8", stroke=T["navy"], strokeWeight=2)
        self.text("Nav Logo S", "S", 48, 28, 40, size=18, family="Playfair Display", style="Bold", color=T["navy"], align="center")
        self.text("Nav Brand", "SCHOLARAI", 100, 20, 130, size=16, family="Playfair Display", style="Bold", color=T["s900"], letterSpacing=0.5)
        self.pill("Nav Brand Tag", 220, 22, 82, 20, T["blue100"], T["navy"], "BEASISWA", size=9, ls=0.4)
        self.text("Nav Brand Sub", "SCHOLARSHIP SIMULATION HUB", 100, 46, 260, size=9, style="SemiBold", color=T["s500"], letterSpacing=1.4)

        tabs = [("simulasi", "Simulasi Rekomendasi", 154), ("katalog", "Cari Beasiswa", 112), ("komparasi", "Komparasi", 94), ("akun", "Akun Saya", 96)]
        if role == "Admin":
            tabs += [("tfidf", "Eksplorasi TF-IDF", 132), ("admin", "Panel Admin", 108)]
        total_w = sum(w + 6 for _, _, w in tabs) + 8
        tx = 350
        self.rect("Tabs Wrap", tx, 20, total_w, 40, T["s100"], cornerRadius=20, stroke=T["s200"], strokeWeight=1)
        cx = tx + 5
        for key, lbl, w in tabs:
            if key == active_tab:
                self.pill("Tab " + key, cx, 24, w, 32, T["navy"], "#FFFFFF", lbl, size=10, style="SemiBold", case="original", ls=0.1)
            else:
                self.text("Tab " + key, lbl, cx, 33, w, size=10, style="SemiBold", color=T["s600"], align="center")
            cx += w + 6

        self.pill("Btn Beranda", 1106, 22, 92, 36, T["white"], T["s600"], "Beranda", size=10, style="SemiBold", border=T["s200"], case="original", ls=0.1)
        if logged_in:
            self.rect("Profile Pill", 1210, 22, 184, 36, T["s100"], cornerRadius=18, stroke=T["s200"], strokeWeight=1)
            self.ellipse("Profile Dot", 1224, 35, 9, 9, "#2563EB")
            self.text("Profile Name", name, 1240, 32, 62, size=10, style="Bold", color=T["s900"])
            self.pill("Profile Role", 1304, 29, 82, 22, T["blue100"], T["navy"], role, size=8, ls=0.2)
        else:
            self.pill("Btn Login", 1210, 22, 184, 36, T["navy"], "#FFFFFF", "Login Akun", size=10, style="SemiBold", case="original", ls=0.2)

    def footer(self, y):
        self.rect("Foot BG", 0, y, 1440, 120, T["navyDeep"])
        self.ellipse("Foot Logo", 48, y + 40, 36, 36, T["navyDeep"], stroke="#3B4A5F", strokeWeight=1)
        self.text("Foot Logo S", "S", 48, y + 47, 36, size=14, family="Playfair Display", style="Bold", color="#FFFFFF", align="center")
        self.text("Foot Brand", "SCHOLARAI — Sistem Simulasi Rekomendasi Beasiswa", 96, y + 36, 520, size=14, family="Playfair Display", style="Bold", color="#FFFFFF")
        self.text("Foot Desc", "Adaptive Hybrid Filtering (Kriteria Terstruktur + TF-IDF Sastrawi) & Rule-Based Filtering", 96, y + 60, 620, size=10, color=T["s400"])
        self.text("Foot Tech", "FastAPI  ·  MySQL  ·  TF-IDF Sastrawi  ·  Cloud LLM (Groq/Gemini) & Ollama", 740, y + 48, 650, size=10, color=T["s300"], align="right")

    def field(self, prefix, x, y, w, label, val, placeholder=False, h=38):
        self.text("Lbl " + prefix, label, x, y, w, size=9, style="Bold", color=T["s700"], letterSpacing=0.3, textCase="upper")
        self.rect("In " + prefix, x, y + 16, w, h, T["white"], cornerRadius=10, stroke=T["s300"], strokeWeight=1)
        self.text("Val " + prefix, val, x + 12, y + 27, w - 24, size=11, color=T["s400"] if placeholder else T["s900"])


def build_design_system(b: Builder):
    b.use("DS")
    b.rect("DS BG", 0, 0, 1440, 1820, T["bg"])
    b.text("DS Title", "SCHOLARAI Design System", 64, 48, 860, size=36, family="Playfair Display", style="Bold", color=T["navy"])
    b.text("DS Sub", "Panduan token visual aktual web SCHOLARAI (landing.html & index.html): 12 Beasiswa BUMN/Swasta (D3-S3), Adaptive Hybrid vs Rule-Based.", 64, 96, 980, size=12, color=T["s600"], lineHeight=18)
    b.pill("DS Owner", 1090, 56, 286, 30, T["navy"], "#FFFFFF", "SHARED DESIGN SYSTEM  ·  WEB MATCH", size=9, ls=0.6)

    b.text("Sec 1", "01 — PALET WARNA AKTUAL", 64, 152, 400, size=11, style="Bold", color=T["s400"], letterSpacing=1.3)
    swatches = [
        ("Primary Navy", T["navy"], "#002D62"),
        ("Navy Deep", T["navyDeep"], "#001733"),
        ("Navy Hover", T["navyDark"], "#001F44"),
        ("Gold Accent", T["gold"], "#FDB813"),
        ("Gold Light", T["goldLight"], "#FDE047"),
        ("App Slate BG", T["bg"], "#F8FAFC"),
        ("Surface White", T["white"], "#FFFFFF"),
        ("Border Slate", T["s200"], "#E2E8F0"),
    ]
    for i, (nm, hx, code) in enumerate(swatches):
        x = 64 + i * 166
        b.rect(f"Sw {i}", x, 180, 150, 88, hx, cornerRadius=14, stroke=T["s200"], strokeWeight=1)
        b.text(f"SwN {i}", nm, x, 276, 150, size=11, style="SemiBold", color=T["s800"])
        b.text(f"SwC {i}", code, x, 294, 150, size=10, color=T["s500"])

    sem = [("Lolos / Valid", T["emerald"], "#059669"), ("Tidak Lolos / Keluar", T["rose"], "#E11D48"), ("Peringatan / Prestasi", T["amber700"], "#B45309"), ("Info / TF-IDF", "#2563EB", "#2563EB")]
    for i, (nm, hx, code) in enumerate(sem):
        x = 64 + i * 332
        b.rect(f"Sem {i}", x, 326, 316, 34, hx, cornerRadius=12)
        b.text(f"SemT {i}", f"{nm}  ({code})", x + 14, 336, 288, size=11, style="SemiBold", color="#FFFFFF")

    b.text("Sec 2", "02 — TIPOGRAFI AKTUAL (PLAYFAIR DISPLAY + PLUS JAKARTA SANS / INTER)", 64, 392, 680, size=11, style="Bold", color=T["s400"], letterSpacing=1.3)
    typos = [
        ("Hero Display 36px", "Simulasi Rekomendasi Beasiswa Mahasiswa Perguruan Tinggi", 30, "Playfair Display", "Bold"),
        ("Section Heading 24px", "Cari & Eksplorasi Beasiswa", 22, "Playfair Display", "Bold"),
        ("Subheading 16px", "Formulir Profil Mahasiswa · D3, D4, S1, S2 & S3", 16, "Playfair Display", "Bold"),
        ("Body UI 13px", "Sistem memadukan verifikasi kriteria terstruktur dengan kemiripan teks TF-IDF Sastrawi.", 13, "Inter", "Regular"),
        ("Caption / Label 10px", "STATUS PENDAFTARAN: TIDAK DIPANTAU · VERIFIKASI SUMBER RESMI", 10, "Inter", "Bold"),
    ]
    for i, (lbl, sample, sz, fam, st) in enumerate(typos):
        y = 424 + i * 48
        b.text(f"TyS {i}", sample, 64, y, 880, size=sz, family=fam, style=st, color=T["s900"])
        b.text(f"TyL {i}", lbl, 960, y + 6, 416, size=10, color=T["s500"], align="right")
        b.rect(f"TyD {i}", 64, y + 40, 1312, 1, T["s200"])

    b.text("Sec 3", "03 — TOMBOL, INPUT & BADGE STATUS AKTUAL", 64, 690, 500, size=11, style="Bold", color=T["s400"], letterSpacing=1.3)
    b.pill("Btn P", 64, 722, 232, 42, T["navy"], "#FFFFFF", "Jalankan Kalkulasi Rekomendasi", size=10, case="original", ls=0.1)
    b.pill("Btn G", 312, 722, 160, 42, T["gold"], T["navyDeep"], "Coba Simulasi", size=11, case="original", ls=0.1)
    b.pill("Btn S", 488, 722, 190, 42, T["blue50"], T["navy"], "Ketentuan & Link Resmi", size=10, border=T["blue200"], case="original", ls=0.1)
    b.pill("Btn E", 694, 722, 230, 42, T["emerald"], "#FFFFFF", "Lihat Ringkasan Syarat & Situs Resmi", size=10, case="original", ls=0.1)
    b.pill("Btn D", 940, 722, 140, 42, T["rose"], "#FFFFFF", "Keluar (Logout)", size=10, case="original", ls=0.1)

    b.field("DSF1", 64, 788, 300, "Jenjang Pendidikan", "D4 (Sarjana Terapan)")
    b.field("DSF2", 384, 788, 220, "Jenis Perguruan Tinggi", "Perguruan Tinggi Negeri (PTN)")
    b.field("DSF3", 624, 788, 160, "IPK Terakhir", "3.65")
    b.field("DSF4", 804, 788, 160, "Semester / Usia", "Smt 4  /  20 Thn")
    b.field("DSF5", 984, 788, 392, "Judul / Tema Proposal Penelitian", "Kajian Tiga Ranah Pancasila / Riset Sains...", placeholder=True)

    badges = [
        ("Sangat Direkomendasikan", "#D1FAE5", "#065F46", T["emerald200"], 190),
        ("Adaptive Hybrid", T["blue100"], T["navy"], T["blue200"], 136),
        ("100% Rule-Based", T["blue50"], T["navy"], T["blue200"], 136),
        ("Tidak Direkomendasikan", T["rose50"], T["rose"], T["rose200"], 176),
        ("Tidak Dipantau", T["s100"], T["s600"], T["s200"], 124),
        ("Prestasi & Kepemimpinan", T["amber50"], T["amber700"], T["amber200"], 182),
        ("Afirmasi / UKT", T["blue50"], T["navy"], T["blue200"], 130),
    ]
    bx = 64
    for i, (txt, bg, fg, bd, w) in enumerate(badges):
        b.pill(f"Bdg {i}", bx, 874, w, 28, bg, fg, txt, size=9, border=bd, case="original", ls=0.1)
        bx += w + 12

    b.text("Sec 4", "04 — ARSITEKTUR PEMBAGIAN MOCKUP UI/UX TIM (MADANIA & SALMA)", 64, 934, 720, size=11, style="Bold", color=T["s400"], letterSpacing=1.3)
    b.rect("Card M", 64, 968, 640, 260, T["white"], cornerRadius=20, stroke=T["navy"], strokeWeight=2)
    b.pill("Tag M", 92, 994, 240, 26, T["navy"], "#FFFFFF", "BAGIAN MADANIA (madaniaaldanita-blip)", size=9, ls=0.4)
    b.text("M List",
           "• Frame M1: Tab Simulasi Asli (Hero Banner, Form Kiri, Kartu Top #1, 11 Checklist, Transparansi & AI)\n"
           "• Frame M2: Modal Detail & Ketentuan Resmi Beasiswa (di atas Grid Katalog Cari Beasiswa)\n"
           "• Frame M3: Tab Akun Saya (Profil, Ubah Password, Riwayat Saya) & Panel Admin (Hero, Stats, CRUD)",
           92, 1036, 584, size=12, color=T["s700"], lineHeight=22)

    b.rect("Card S", 736, 968, 640, 260, T["white"], cornerRadius=20, stroke=T["gold"], strokeWeight=2)
    b.pill("Tag S", 764, 994, 220, 26, T["gold"], T["navyDeep"], "BAGIAN SALMA (salma12-blip)", size=9, ls=0.4)
    b.text("S List",
           "• Frame S1: Landing Page Publik Asli (Hero Rata Kiri, 2 CTA, Stats 12/5/2, Galeri, Cara Kerja, FAQ)\n"
           "• Frame S2: Autentikasi Publik (Login, Daftar Email Umum, OTP 6-Digit, Lupa Password 3-Langkah)\n"
           "• Frame S3: Form Proposal (S2/S3), Tab Cari Beasiswa (Filter + 2x2 Card), Komparasi & TF-IDF Admin",
           764, 1036, 594, size=12, color=T["s700"], lineHeight=22)

    b.text("Sec 5", "05 — KARTU KATALOG ASLI (GRID 2x2) & STATISTIK MASTER DATA (12 PROGRAM)", 64, 1264, 760, size=11, style="Bold", color=T["s400"], letterSpacing=1.3)
    sample_cards = [
        ("Beasiswa Djarum Plus", "Djarum Foundation", "Prestasi & Kepemimpinan", "IPK >= 3.00", "Semester 4", "Rp 1.000.000/bulan", "Cek situs resmi"),
        ("Pertamina Sobat Bumi", "Pertamina Foundation", "Prestasi & Kepemimpinan", "IPK >= 3.00", "Smt 2-6 (D3 s.d 4)", "UKT + Biaya Hidup", "Periode Tahunan"),
        ("Yayasan Dana Darma Pancasila", "Yayasan DDP", "Prestasi & Kepemimpinan", "IPK >= 3.00", "S2 / S3", "Rp 10 Jt - Rp 17,5 Jt", "Cek situs resmi"),
    ]
    for i, (nm, prov, cat, ipk, smt, nom, jdw) in enumerate(sample_cards):
        cx = 64 + i * 448
        b.rect(f"SC {i}", cx, 1296, 416, 224, T["white"], cornerRadius=20, stroke=T["s200"], strokeWeight=1)
        b.pill(f"SC S {i}", cx + 20, 1314, 104, 20, T["s100"], T["s600"], "Tidak Dipantau", size=8, case="original", ls=0.1)
        b.pill(f"SC P {i}", cx + 130, 1314, 152, 20, T["amber50"], T["amber700"], cat, size=8, border=T["amber200"], case="original", ls=0.1)
        b.text(f"SC T {i}", nm, cx + 20, 1344, 376, size=15, family="Playfair Display", style="Bold", color=T["s900"])
        b.text(f"SC Pr {i}", prov, cx + 20, 1368, 376, size=10, color=T["s500"])
        b.rect(f"SC G1 {i}", cx + 20, 1392, 182, 34, T["s50"], cornerRadius=8)
        b.text(f"SC G1T {i}", f"MIN. IPK: {ipk}", cx + 28, 1403, 166, size=9, style="Bold", color=T["s800"])
        b.rect(f"SC G2 {i}", cx + 214, 1392, 182, 34, T["s50"], cornerRadius=8)
        b.text(f"SC G2T {i}", f"SMT: {smt}", cx + 222, 1403, 166, size=9, style="Bold", color=T["s800"])
        b.rect(f"SC G3 {i}", cx + 20, 1432, 182, 34, T["s50"], cornerRadius=8)
        b.text(f"SC G3T {i}", nom, cx + 28, 1443, 166, size=9, style="Bold", color=T["navy"])
        b.rect(f"SC G4 {i}", cx + 214, 1432, 182, 34, T["s50"], cornerRadius=8)
        b.text(f"SC G4T {i}", jdw, cx + 222, 1443, 166, size=9, color=T["s700"])
        b.pill(f"SC B1 {i}", cx + 20, 1478, 250, 30, T["blue50"], T["navy"], "Ketentuan & Link Resmi", size=9, border=T["blue200"], case="original", ls=0.1)
        b.pill(f"SC B2 {i}", cx + 280, 1478, 116, 30, T["navy"], "#FFFFFF", "Simulasi", size=9, case="original", ls=0.1)

    b.rect("Info Strip", 64, 1552, 1312, 108, T["navy"], cornerRadius=20)
    kpis = [("12 Program", "Master Beasiswa BUMN & Swasta"), ("5 Jenjang", "D3, D4, S1, S2 & S3"), ("Adaptive", "Hybrid 60/40 & Rule-Based 100%"), ("Dual AI", "Cloud Groq/Gemini + Ollama")]
    for i, (v, l) in enumerate(kpis):
        kx = 104 + i * 316
        b.text(f"KPI V {i}", v, kx, 1576, 280, size=24, family="Playfair Display", style="Bold", color=T["gold"])
        b.text(f"KPI L {i}", l, kx, 1610, 280, size=11, color=T["s200"])

    b.footer(1700)


def build_madania_frames(b: Builder):
    # M1: Tab 1 Asli — Hero Banner Simulasi + Formulir Kiri + Hasil Kanan (11 Checklist, Transparansi, AI, Other Rankings)
    b.use("M1")
    b.rect("M1 BG", 0, 0, 1440, 1720, T["bg"])
    b.app_navbar("simulasi", True, "Mahasiswa", "Madania")
    b.pill("M1 Owner", 48, 92, 420, 24, T["navy"], "#FFFFFF", "MOCKUP MADANIA (M1) — SIMULASI REKOMENDASI & HASIL HYBRID", size=9, ls=0.5)

    # Hero Value Proposition Banner (exact match index.html:169-182)
    b.rect("M1 Hero", 48, 128, 1344, 214, T["navy"], cornerRadius=24)
    b.pill("M1 HB", 84, 156, 254, 26, "#143D6F", T["gold"], "HYBRID RECOMMENDATION ENGINE", size=9, border="#3B5D8A", ls=0.7)
    b.text("M1 H1", "Simulasi Rekomendasi Beasiswa", 84, 194, 960, size=36, family="Playfair Display", color="#FFFFFF")
    b.text("M1 H2", "Mahasiswa Perguruan Tinggi", 84, 238, 960, size=36, family="Playfair Display", style="Italic", color=T["goldLight"])
    b.text("M1 HSub",
           "Sistem menggunakan Adaptive Hybrid Filtering: verifikasi kriteria terstruktur + kemiripan teks TF-IDF Sastrawi "
           "untuk beasiswa bersyarat esai/proposal, serta Rule-Based Filtering untuk beasiswa tanpa syarat esai.",
           84, 294, 1240, size=12, color=T["s200"], lineHeight=18)

    # Left Column (5/12 = ~540px): Formulir Profil Mahasiswa exact match index.html:188-326
    b.rect("M1 Form", 48, 366, 536, 864, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("M1 FT", "Formulir Profil Mahasiswa", 76, 392, 340, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.rect("M1 FD", 76, 426, 480, 1, T["s100"])
    b.field("M1NM", 76, 442, 480, "Nama Mahasiswa", "Madania Aldanita")
    b.field("M1PR", 76, 510, 480, "Jenjang Pendidikan", "D4 (Sarjana Terapan)")
    b.field("M1PT", 76, 578, 480, "Jenis Perguruan Tinggi", "Perguruan Tinggi Negeri (PTN)")
    b.field("M1IP", 76, 646, 150, "IPK Terakhir", "3.78")
    b.field("M1SM", 241, 646, 150, "Semester", "4")
    b.field("M1US", 406, 646, 150, "Usia (Thn)", "20")

    b.rect("M1 Adm", 76, 718, 480, 232, T["s50"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
    b.text("M1 AdmT", "STATUS ADMINISTRATIF & KUALIFIKASI RESMI", 94, 732, 444, size=9, style="Bold", color=T["s700"], letterSpacing=0.5)
    b.field("M1BB", 94, 756, 444, "Sedang menerima beasiswa lain?", "Tidak — Bebas beasiswa lain", h=32)
    b.field("M1SK", 94, 818, 214, "Punya SKTM / Prasejahtera?", "Tidak / Belum ada", h=32)
    b.field("M1OR", 324, 818, 214, "Aktif berorganisasi?", "Ya — Aktif organisasi", h=32)
    b.field("M1PS", 94, 880, 214, "Punya sertifikat prestasi?", "Ya — Nasional / Internasional", h=32)
    b.field("M1ID", 324, 880, 214, "Bersedia ikatan dinas BUMN?", "Ya — Bersedia ikatan dinas", h=32)

    b.text("M1 EsL", "RENCANA, PENGALAMAN & MOTIVASI (ESAI) (Opsional)", 76, 968, 380, size=9, style="Bold", color=T["s700"])
    b.text("M1 EsC", "142 karakter", 456, 968, 100, size=9, color=T["s400"], align="right")
    b.rect("M1 EsB", 76, 988, 480, 150, T["white"], cornerRadius=12, stroke=T["s300"], strokeWeight=1)
    b.text("M1 EsT", "Saya aktif memimpin organisasi teknologi kampus, mengembangkan aplikasi layanan pendidikan berbasis web, serta siap berkontribusi bagi masyarakat melalui program lingkungan dan kepemimpinan mahasiswa.", 92, 1002, 448, size=11, color=T["s700"], lineHeight=18)
    b.pill("M1 Sub", 76, 1158, 480, 46, T["navy"], "#FFFFFF", "JALANKAN KALKULASI REKOMENDASI  →", size=10, case="original", ls=0.4)

    # Right Column (7/12 = ~780px): Top 1 Recommendation Spotlight Card (exact match index.html:385-502)
    b.rect("M1 Top", 608, 366, 784, 720, T["white"], cornerRadius=24, stroke=T["navy"], strokeWeight=2)
    b.pill("M1 Rk", 636, 392, 112, 26, T["navy"], "#FFFFFF", "PERINGKAT #1", size=9, ls=0.6)
    b.pill("M1 St", 756, 392, 178, 26, "#D1FAE5", "#065F46", "Sangat Direkomendasikan", size=9, border=T["emerald200"], case="original", ls=0.1)
    b.pill("M1 Mt", 942, 392, 128, 26, T["blue100"], T["navy"], "Adaptive Hybrid", size=9, case="original", ls=0.1)
    b.text("M1 Score", "7/7", 1220, 380, 144, size=30, style="Bold", color=T["navy"], align="right")
    b.text("M1 ScoreL", "SYARAT TERPENUHI", 1220, 416, 144, size=9, style="Bold", color=T["s400"], align="right", letterSpacing=0.5)
    b.rect("M1 TDiv", 636, 434, 728, 1, T["s100"])

    b.text("M1 Title", "Beasiswa Pertamina Sobat Bumi", 636, 448, 660, size=22, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("M1 Meta", "Pertamina Foundation  ·  UKT + Biaya Hidup + Aksi Sobat Bumi  ·  Hingga Semester 8", 636, 478, 720, size=11, color=T["s500"])

    # Score Breakdown Grid (NO BOBOT 60%/40% label, exact match index.html:413-428)
    b.rect("M1 Break", 636, 504, 728, 76, T["s50"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
    b.text("M1 B1L", "KRITERIA TERSTRUKTUR", 654, 518, 260, size=9, style="Bold", color=T["s400"], letterSpacing=0.5)
    b.text("M1 B1V", "100%", 654, 538, 72, size=18, style="Bold", color=T["s800"])
    b.text("M1 B1S", "7/7 Syarat Lolos", 726, 543, 180, size=10, style="SemiBold", color=T["emerald"])
    b.text("M1 B2L", "TEXT SIMILARITY ESAI", 1016, 518, 260, size=9, style="Bold", color=T["s400"], letterSpacing=0.5)
    b.text("M1 B2V", "54.2%", 1016, 538, 76, size=18, style="Bold", color=T["s800"])
    b.text("M1 B2S", "TF-IDF Sastrawi", 1094, 543, 180, size=10, style="SemiBold", color=T["navy"])

    # Verification Checklist: 11 items exact match index.html:432-467
    b.text("M1 CL", "VERIFIKASI PERSYARATAN RESMI BASIS DATA:", 636, 594, 420, size=9, style="Bold", color=T["s700"])
    checks11 = [
        ("✓ IPK Memenuhi", T["emerald"]), ("✓ Semester Sesuai", T["emerald"]), ("✓ Prodi Sesuai", T["emerald"]),
        ("✓ Kampus PTN Sesuai", T["emerald"]), ("— Usia: Bebas", T["s500"]), ("✓ Bebas Beasiswa Lain", T["emerald"]),
        ("— Ekonomi: Tidak Wajib", T["s500"]), ("✓ Aktif Organisasi OK", T["emerald"]), ("— Sertifikat: Opsional", T["s500"]),
        ("— Ikatan Dinas: Tidak", T["s500"]), ("— Proposal: Tidak Wajib", T["s500"]),
    ]
    for i, (txt, col) in enumerate(checks11):
        cx = 636 + (i % 3) * 244
        cy = 616 + (i // 3) * 22
        b.text(f"M1 C {i}", txt, cx, cy, 236, size=10, style="SemiBold", color=col)

    # Transparansi Alasan & Perhitungan box (exact match index.html:470-478)
    b.rect("M1 Tr", 636, 712, 728, 128, T["s50"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
    b.text("M1 TrT", "Transparansi Alasan & Perhitungan", 654, 726, 400, size=11, style="Bold", color=T["navy"])
    b.text("M1 TrB",
           "Direkomendasikan karena seluruh 7/7 syarat resmi cocok (IPK, Semester, Jenjang/Prodi, Jenis PT, Bebas Beasiswa Lain, Aktif Organisasi, Draf Esai).",
           654, 748, 692, size=10, color=T["s700"], lineHeight=15)
    chips = [("IPK >= 3.00 ✓", 654, 110), ("Smt D4 2-6 ✓", 772, 110), ("PTN/PTS ✓", 890, 96), ("Organisasi ✓", 994, 110), ("Mode Hybrid 60/40", 1112, 134)]
    for i, (ct, cx, cw) in enumerate(chips):
        b.pill(f"M1 Ch {i}", cx, 796, cw, 24, T["emerald50"] if i < 4 else T["blue50"], T["emerald"] if i < 4 else T["navy"], ct, size=9, border=T["emerald200"] if i < 4 else T["blue200"], case="original", ls=0.1)

    # AI Qualitative Feedback Section (exact match index.html:481-492)
    b.rect("M1 AI", 636, 854, 728, 144, T["blue50"], cornerRadius=16, stroke=T["blue100"], strokeWeight=1)
    b.text("M1 AIT", "Ulasan AI Evaluator", 654, 870, 320, size=11, style="Bold", color=T["navy"])
    b.pill("M1 AIB", 1254, 868, 92, 22, T["blue100"], T["navy"], "Kualitatif", size=9, case="original", ls=0.1)
    b.text("M1 AIBody",
           '"Draf esai sudah menonjolkan kepemimpinan dan pengembangan teknologi kampus. Untuk memperkuat peluang di Beasiswa Pertamina Sobat Bumi, tambahkan rencana aksi nyata kepedulian lingkungan atau energi bersih."',
           654, 898, 692, size=11, style="Italic", color=T["s700"], lineHeight=18)
    b.text("M1 AINote", "* Ulasan opsional oleh Cloud LLM (Groq/Gemini) atau Ollama lokal; tidak memengaruhi skor inti.", 654, 968, 692, size=9, color=T["s500"])

    # Green CTA exact match index.html:496-499
    b.pill("M1 CTA", 636, 1016, 728, 46, T["emerald"], "#FFFFFF", "Lihat Ringkasan Syarat & Situs Resmi", size=11, case="original", ls=0.2)

    # Other Recommendation Rankings (exact match index.html:505-514)
    b.rect("M1 Other", 608, 1106, 784, 434, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("M1 OT", "Peringkat Beasiswa Lainnya", 636, 1132, 420, size=16, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("M1 OC", "Total 12 Beasiswa Dianalisis", 1120, 1136, 244, size=10, color=T["s400"], align="right")
    b.rect("M1 OD", 636, 1164, 728, 1, T["s100"])
    others = [
        ("#2", "Beasiswa Djarum Plus", "Sangat Direkomendasikan", "#D1FAE5", "#065F46", "100% Rule-Based · Djarum Foundation · Rp 1.000.000/bln", "6/6 Syarat"),
        ("#3", "Beasiswa BSI Scholarship (Inspirasi)", "Sangat Direkomendasikan", "#D1FAE5", "#065F46", "100% Rule-Based · BSI Maslahat · UKT + Uang Saku", "5/5 Syarat"),
        ("#4", "BRILiaN Scholarship Program (BSP)", "Beasiswa Direkomendasikan", T["blue100"], "#1E40AF", "Adaptive Hybrid · BRI · UKT + Uang Saku + Rekrutmen", "7/7 Syarat"),
        ("#5", "Beasiswa Bakti BCA", "Tidak Direkomendasikan", T["rose50"], T["rose"], "Syarat prodi tidak cocok (khusus S1 Non-Vokasi PTN)", "5/6 Syarat"),
    ]
    for i, (rk, nm, st, bg, fg, meta, sc) in enumerate(others):
        ry = 1180 + i * 86
        b.rect(f"M1 R {i}", 636, ry, 728, 74, T["white"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
        b.ellipse(f"M1 RE {i}", 652, ry + 20, 32, 32, T["navy"])
        b.text(f"M1 RET {i}", rk, 652, ry + 28, 32, size=10, style="Bold", color="#FFFFFF", align="center")
        b.text(f"M1 RN {i}", nm, 698, ry + 14, 300, size=12, style="Bold", color=T["s900"])
        b.pill(f"M1 RS {i}", 1002, ry + 12, 178, 22, bg, fg, st, size=8, case="original", ls=0.1)
        b.text(f"M1 RM {i}", meta, 698, ry + 40, 520, size=10, color=T["s500"])
        b.text(f"M1 RSc {i}", sc, 1210, ry + 28, 136, size=11, style="Bold", color=T["navy"], align="right")

    b.footer(1600)

    # M2: Modal Detail & Ketentuan Resmi Beasiswa (di atas latar Tab Cari Beasiswa asli)
    b.use("M2")
    b.rect("M2 BG", 0, 0, 1440, 1020, T["bg"])
    b.app_navbar("katalog", True, "Mahasiswa", "Madania")
    b.pill("M2 Owner", 48, 92, 450, 24, T["navy"], "#FFFFFF", "MOCKUP MADANIA (M2) — MODAL DETAIL & KETENTUAN RESMI", size=9, ls=0.5)
    # Faint background catalog cards behind overlay (realistic web feel)
    for i in range(3):
        b.rect(f"M2 BgC {i}", 48 + i * 456, 144, 432, 240, T["white"], cornerRadius=20, stroke=T["s200"], strokeWeight=1)
        b.rect(f"M2 BgC2 {i}", 48 + i * 456, 412, 432, 240, T["white"], cornerRadius=20, stroke=T["s200"], strokeWeight=1)
    b.rect("M2 Dim", 0, 126, 1440, 774, "#000000", opacity=0.6)

    # Exact Modal 0 (index.html:1032-1105)
    b.rect("M2 Modal", 336, 144, 768, 736, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.pill("M2 Cat", 374, 178, 186, 24, T["amber50"], T["amber700"], "PRESTASI & KEPEMIMPINAN", size=9, border=T["amber200"], ls=0.4)
    b.ellipse("M2 Close", 1038, 176, 32, 32, T["s100"])
    b.text("M2 CloseX", "×", 1038, 182, 32, size=15, style="Bold", color=T["s500"], align="center")
    b.text("M2 Title", "Dexa Award Science Scholarship (DASS)", 374, 212, 640, size=24, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("M2 Prov", "PT Dexa Medica (Dexa Group)", 374, 246, 640, size=12, color=T["s500"])
    b.rect("M2 Src", 374, 272, 692, 34, T["s50"], cornerRadius=10, stroke=T["s200"], strokeWeight=1)
    b.text("M2 SrcT", "Sumber kurasi manual · Status pendaftaran: Tidak Dipantau · Periksa situs resmi sebelum mendaftar.", 388, 283, 664, size=10, color=T["s600"])

    tiles = [
        ("MIN. IPK", "Fleksibel / Sesuai Proposal", T["s900"]),
        ("TARGET SEMESTER", "S1 Akhir / S2", T["s900"]),
        ("BATAS GAJI ORTU", "Tidak ada ambang angka", T["s900"]),
        ("BANTUAN DANA", "Hibah Riset + S2", T["navy"]),
    ]
    for i, (tl, tv, col) in enumerate(tiles):
        tx = 374 + i * 176
        b.rect(f"M2 Tile {i}", tx, 324, 164, 74, T["s50"], cornerRadius=14, stroke=T["s100"], strokeWeight=1)
        b.text(f"M2 TL {i}", tl, tx + 12, 338, 140, size=9, style="Bold", color=T["s400"], letterSpacing=0.3)
        b.text(f"M2 TV {i}", tv, tx + 12, 356, 140, size=11, style="Bold", color=col, lineHeight=15)

    b.text("M2 D1", "Deskripsi & Benefit Program", 374, 418, 400, size=12, style="Bold", color=T["s900"])
    b.rect("M2 DB1", 374, 442, 692, 86, T["s50"], cornerRadius=16, stroke=T["s100"], strokeWeight=1)
    b.text("M2 DT1",
           "Program kompetisi proposal penelitian & beasiswa S2 di bidang kesehatan, farmasi, dan sains terapan dari PT Dexa Medica bagi WNI lulusan S1 atau mahasiswa S1 tingkat akhir.",
           392, 458, 656, size=11, color=T["s600"], lineHeight=18)

    b.text("M2 D2", "Ringkasan Syarat & Sumber Resmi", 374, 546, 400, size=12, style="Bold", color=T["s900"])
    b.rect("M2 DB2", 374, 570, 692, 174, T["s50"], cornerRadius=16, stroke=T["s100"], strokeWeight=1)
    b.text("M2 DT2",
           "• WNI mahasiswa S1 tingkat akhir atau lulusan S1 yang belum menempuh pendidikan S2\n"
           "• Wajib mengajukan proposal riset di bidang sains, kesehatan, atau farmasi\n"
           "• Terbuka untuk mahasiswa PTN maupun PTS tanpa batas penghasilan orang tua\n"
           "• Tidak sedang menerima pendanaan beasiswa ikatan dinas serupa\n"
           "• Situs resmi: https://www.dexascholarship.com",
           392, 586, 656, size=11, color=T["s700"], lineHeight=24)

    b.rect("M2 FDiv", 374, 766, 692, 1, T["s100"])
    b.pill("M2 Web", 374, 788, 296, 44, T["emerald"], "#FFFFFF", "Kunjungi Website Resmi Pendaftaran ↗", size=11, case="original", ls=0.1)
    b.pill("M2 Tutup", 760, 788, 96, 44, T["s100"], T["s600"], "Tutup", size=11, case="original", ls=0.1)
    b.pill("M2 Sim", 868, 788, 198, 44, T["navy"], "#FFFFFF", "Simulasikan Profil Ini", size=11, case="original", ls=0.1)
    b.footer(900)

    # M3: Akun Saya Lengkap (Profil + Password + Riwayat Pribadi) & Panel Admin Lengkap (Hero Banner + Stats + CRUD + Modal + Log)
    b.use("M3")
    b.rect("M3 BG", 0, 0, 1440, 2260, T["bg"])
    b.app_navbar("akun", True, "Admin", "Madania")
    b.pill("M3 Owner", 48, 92, 490, 24, T["navy"], "#FFFFFF", "MOCKUP MADANIA (M3) — TAB AKUN SAYA & TAB PANEL ADMIN", size=9, ls=0.5)

    # 1) AKUN SAYA (exact match index.html:847-1025)
    b.rect("M3 Banner", 48, 128, 1344, 106, T["navy"], cornerRadius=24)
    b.rect("M3 Av", 76, 153, 56, 56, T["gold"], cornerRadius=16)
    b.text("M3 AvT", "MA", 76, 169, 56, size=20, family="Playfair Display", style="Bold", color=T["navyDeep"], align="center")
    b.text("M3 Name", "Madania Aldanita", 150, 154, 240, size=22, family="Playfair Display", style="Bold", color="#FFFFFF")
    b.pill("M3 RoleP", 354, 156, 102, 22, "#1D4A7E", T["goldLight"], "MAHASISWA", size=9, border="#3B6DA6")
    b.pill("M3 VerP", 464, 156, 108, 22, "#065F46", "#A7F3D0", "Terverifikasi", size=8, border=T["emerald"], case="original")
    b.text("M3 Mail", "madania@gmail.com", 150, 188, 420, size=11, color=T["s300"])
    b.pill("M3 GoSim", 1110, 163, 136, 36, "#1D4A7E", "#FFFFFF", "Ke Simulasi", size=10, case="original")
    b.pill("M3 Out", 1260, 163, 100, 36, T["rose"], "#FFFFFF", "Keluar", size=10, case="original")

    b.rect("M3 Prof", 48, 254, 780, 370, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("M3 PT", "Profil Akademik Tersimpan", 76, 280, 420, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("M3 PS", "Data ini otomatis mengisi formulir Simulasi Rekomendasi agar Anda tidak perlu mengetik ulang.", 76, 308, 720, size=10, color=T["s500"])
    b.field("M3FN", 76, 338, 352, "Nama Lengkap", "Madania Aldanita")
    b.field("M3FE", 448, 338, 352, "Email Akun", "madania@gmail.com")
    b.field("M3FNim", 76, 406, 352, "NIM (Opsional)", "3.34.24.0.12")
    b.field("M3FJ", 448, 406, 352, "Jenjang Pendidikan", "D4 Teknik Informatika")
    b.field("M3FI", 76, 474, 352, "IPK Terakhir", "3.78")
    b.field("M3FS", 448, 474, 352, "Semester Aktif", "4")
    b.pill("M3 PSave", 462, 558, 338, 42, T["navy"], "#FFFFFF", "Simpan Profil & Sinkronkan ke Simulasi", size=10, case="original", ls=0.1)

    b.rect("M3 Pwd", 852, 254, 540, 370, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("M3 PwdT", "Ubah Password", 880, 280, 360, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.field("M3CP", 880, 338, 484, "Password Saat Ini", "••••••••••")
    b.field("M3NP", 880, 406, 484, "Password Baru", "Min. 6 karakter (huruf + angka/simbol)", placeholder=True)
    b.field("M3KP", 880, 474, 484, "Konfirmasi Password Baru", "Ketik ulang password baru", placeholder=True)
    b.pill("M3 PBtn", 880, 558, 484, 42, T["s900"], "#FFFFFF", "Perbarui Password", size=10, case="original", ls=0.3)

    # Tabel Riwayat Simulasi Saya (Data Isolation - exact match index.html:991-1023)
    b.rect("M3 Riw", 48, 644, 1344, 240, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("M3 RiwT", "Riwayat Simulasi Saya", 76, 668, 320, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.pill("M3 RiwC", 290, 670, 34, 22, T["blue50"], T["navy"], "3", size=10, border=T["blue100"])
    b.text("M3 RiwS", "Hanya menampilkan riwayat simulasi milik akun Anda sendiri (Data Isolation).", 76, 698, 560, size=10, color=T["s500"])
    b.pill("M3 RiwR", 1252, 668, 112, 32, T["white"], T["s600"], "Muat Ulang", size=9, border=T["s200"], case="original")
    b.rect("M3 RTH", 76, 728, 1288, 34, T["s50"], cornerRadius=8)
    for lbl, x in [("TANGGAL", 92), ("PROFIL AKADEMIK", 260), ("REKOMENDASI #1", 560), ("SKOR AKHIR", 860), ("STATUS", 1020), ("AKSI", 1260)]:
        b.text("RT " + lbl, lbl, x, 739, 200, size=9, style="Bold", color=T["s500"])
    riw_rows = [
        ("13/12/2026 20:40", "D4 Teknik Informatika · IPK 3.78 · Smt 4", "Beasiswa Pertamina Sobat Bumi", "81.7%", "Sangat Direkomendasikan", "Lihat Detail"),
        ("12/12/2026 15:10", "D4 Teknik Informatika · IPK 3.78 · Smt 4", "Beasiswa Djarum Plus", "100.0%", "Sangat Direkomendasikan", "Lihat Detail"),
    ]
    for i, (dt, pr, rk, sc, st, ak) in enumerate(riw_rows):
        ry = 770 + i * 48
        b.rect(f"M3 RWD {i}", 76, ry + 42, 1288, 1, T["s100"])
        b.text(f"M3 RW1 {i}", dt, 92, ry + 14, 160, size=10, color=T["s500"])
        b.text(f"M3 RW2 {i}", pr, 260, ry + 14, 290, size=10, color=T["s800"])
        b.text(f"M3 RW3 {i}", rk, 560, ry + 14, 290, size=10, style="Bold", color=T["navy"])
        b.text(f"M3 RW4 {i}", sc, 860, ry + 14, 120, size=10, style="Bold", color=T["s900"])
        b.pill(f"M3 RW5 {i}", 1020, ry + 9, 174, 22, "#D1FAE5", "#065F46", st, size=8, case="original", ls=0.1)
        b.text(f"M3 RW6 {i}", ak, 1250, ry + 14, 96, size=10, style="Bold", color=T["navy"], align="right")

    # 2) PANEL ADMINISTRATOR (exact match index.html:700-842)
    b.rect("M3 AdmSep", 48, 906, 1344, 1, T["s200"])
    b.rect("M3 AdmHero", 48, 924, 1344, 184, T["navy"], cornerRadius=24)
    b.pill("M3 AdmB", 84, 950, 260, 26, "#2C486C", T["gold"], "ADMINISTRATOR CONTROL CENTER", size=9, border="#6B5C3B", ls=0.6)
    b.text("M3 AdmH1", "Pusat Kendali & Master Data", 84, 988, 800, size=32, family="Playfair Display", color="#FFFFFF")
    b.text("M3 AdmH2", "Master Data Beasiswa", 84, 1026, 800, size=32, family="Playfair Display", style="Italic", color=T["goldLight"])
    b.text("M3 AdmS", "Kelola data beasiswa, perbarui kriteria kualifikasi IPK, semester, nominal bantuan, serta pantau statistik dan riwayat simulasi.", 84, 1072, 1000, size=11, color=T["s200"])

    adm_stats = [
        ("TOTAL MASTER BEASISWA", "12", "Data master database", T["navy"]),
        ("MAHASISWA TERDAFTAR", "24", "Akun role mahasiswa", T["navy"]),
        ("TOTAL SIMULASI", "38", "Tercatat di database", T["purple"]),
        ("TOP REKOMENDASI #1", "Pertamina Sobat Bumi", "Paling sering peringkat #1", T["amber700"]),
    ]
    for i, (l, v, s, col) in enumerate(adm_stats):
        ax = 48 + i * 342
        b.rect(f"M3 AS {i}", ax, 1128, 318, 110, T["white"], cornerRadius=20, stroke=T["s200"], strokeWeight=1)
        b.text(f"M3 ASL {i}", l, ax + 20, 1146, 278, size=9, style="Bold", color=T["s400"], letterSpacing=0.4)
        b.text(f"M3 ASV {i}", v, ax + 20, 1168, 278, size=17 if len(v) > 6 else 26, family="Playfair Display", style="Bold", color=col)
        b.text(f"M3 ASS {i}", s, ax + 20, 1208, 278, size=10, color=T["s500"])

    # Tabel Master Beasiswa + Modal Tambah/Edit
    b.rect("M3 Tbl", 48, 1258, 830, 840, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("M3 TblT", "Kelola Master Data Beasiswa", 76, 1284, 420, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.rect("M3 ASr", 494, 1280, 180, 36, T["white"], cornerRadius=10, stroke=T["s300"], strokeWeight=1)
    b.text("M3 ASrT", "Cari nama / instansi...", 508, 1291, 152, size=10, color=T["s400"])
    b.pill("M3 AddB", 684, 1280, 166, 36, T["navy"], "#FFFFFF", "+ Tambah Beasiswa", size=10, case="original", ls=0.1)
    b.rect("M3 TH", 76, 1332, 774, 36, T["s50"], cornerRadius=10)
    for lbl, x in [("NAMA & PENYELENGGARA", 92), ("SYARAT IPK & SMT", 360), ("CAKUPAN PT", 494), ("BANTUAN FINANSIAL", 604), ("AKSI", 766)]:
        b.text("TH " + lbl, lbl, x, 1344, 180, size=9, style="Bold", color=T["s500"])

    adm_rows = [
        ("1. Beasiswa Djarum Plus", "Djarum Foundation", "3.00 / Smt 4", "PTN/PTS", "Rp 1.000.000/bulan", "Edit | Hapus"),
        ("2. BRILiaN Scholarship (BSP)", "PT Bank Rakyat Indonesia", "3.25 / Smt 5-8", "PTN/PTS", "UKT + Uang Saku", "Edit | Hapus"),
        ("3. Pertamina Sobat Bumi", "Pertamina Foundation", "3.00 / Smt 2-6", "PTN/PTS", "UKT + Biaya Hidup", "Edit | Hapus"),
        ("4. Beasiswa Bakti BCA", "PT Bank Central Asia", "3.30 / Smt 3", "Khusus PTN", "Uang Saku + Pelatihan", "Edit | Hapus"),
        ("5. Beasiswa BCA Finance", "PT BCA Finance", "3.20 / PTS 3.40", "PTN/PTS", "Rp 3.500.000/smt", "Edit | Hapus"),
        ("6. Yayasan Dana Darma Pancasila", "Yayasan DDP", "3.00 / S2-S3", "PTN/PTS", "Rp 10–17,5 Jt Riset", "Edit | Hapus"),
        ("7. Dexa Award (DASS)", "PT Dexa Medica", "Fleksibel / S1-S2", "PTN/PTS", "Hibah Rp 20 Jt + S2", "Edit | Hapus"),
    ]
    for i, (nm, pv, ipk, pt, nom, ak) in enumerate(adm_rows):
        ry = 1380 + i * 64
        b.rect(f"M3 RD {i}", 76, ry + 56, 774, 1, T["s100"])
        b.text(f"M3 RN {i}", nm, 92, ry + 10, 256, size=11, style="SemiBold", color=T["s900"])
        b.text(f"M3 RP {i}", pv, 92, ry + 28, 256, size=9, color=T["s500"])
        b.text(f"M3 RI {i}", ipk, 360, ry + 18, 124, size=10, color=T["s700"])
        b.text(f"M3 RT {i}", pt, 494, ry + 18, 100, size=10, style="SemiBold", color=T["navy"])
        b.text(f"M3 RNo {i}", nom, 604, ry + 18, 154, size=10, color=T["s700"])
        b.text(f"M3 RA {i}", ak, 766, ry + 18, 84, size=10, style="SemiBold", color=T["amber700"])

    b.rect("M3 LogMini", 76, 1852, 774, 214, T["s50"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
    b.text("M3 LogMT", "Log Riwayat Simulasi Mahasiswa (38 Sesi Tercatat)", 96, 1872, 620, size=13, style="Bold", color=T["s900"])
    b.text("M3 LogMR",
           "• 13/12 20:40  |  Madania (D4 TI · IPK 3.78)  →  Pertamina Sobat Bumi  (81.7% · Sangat Direkomendasikan)\n"
           "• 12/12 19:15  |  Budi S. (S2 Ilmu Politik · IPK 3.55)  →  Yayasan DDP  (84.0% · Sangat Direkomendasikan)\n"
           "• 11/12 14:22  |  Siti A. (D3 Akuntansi · IPK 3.60)  →  Beasiswa DataPrint  (79.2% · Beasiswa Direkomendasikan)",
           96, 1906, 734, size=10, color=T["s700"], lineHeight=26)

    b.rect("M3 Mod", 902, 1258, 490, 840, T["white"], cornerRadius=24, stroke=T["navy"], strokeWeight=2)
    b.text("M3 ModT", "Modal Tambah / Edit Beasiswa", 930, 1284, 420, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.field("M3MN", 930, 1326, 434, "Nama Beasiswa", "Dexa Award Science Scholarship (DASS)")
    b.field("M3MP", 930, 1396, 434, "Penyelenggara", "PT Dexa Medica")
    b.field("M3MI", 930, 1466, 134, "Min. IPK", "0.00")
    b.field("M3MS1", 1080, 1466, 134, "Min. Smt (1-14)", "1")
    b.field("M3MS2", 1230, 1466, 134, "Max. Smt (1-14)", "8")
    b.field("M3MPTS", 930, 1536, 134, "Min. IPK PTS", "Opsional", placeholder=True)
    b.field("M3MUS", 1080, 1536, 134, "Batas Usia Maks", "Opsional", placeholder=True)
    b.field("M3MPT", 1230, 1536, 134, "Cakupan Kampus", "PTN & PTS")
    b.field("M3MPr", 930, 1606, 434, "Program Studi yang Diizinkan", "Semua Program Studi (S1/S2)")

    b.rect("M3 ChkBox", 930, 1682, 434, 162, T["s50"], cornerRadius=14, stroke=T["s200"], strokeWeight=1)
    b.text("M3 ChkT", "Persyaratan Administratif & Proposal", 948, 1696, 398, size=10, style="Bold", color=T["s800"])
    b.text("M3 Flg",
           "[✓] Wajib Esai (Hybrid)        [✓] Wajib Bebas Beasiswa Lain\n"
           "[  ] Wajib SKTM / Ekonomi      [  ] Wajib Aktif Organisasi\n"
           "[  ] Wajib Sertifikat Prestasi  [  ] Wajib Ikatan Dinas BUMN\n"
           "[✓] Wajib Proposal Penelitian (S2/S3 & DASS)",
           948, 1724, 398, size=10, color=T["s700"], lineHeight=24)
    b.field("M3MKw", 930, 1862, 434, "Kata Kunci Esai / Proposal (TF-IDF)", "farmasi, kesehatan, penelitian, riset ilmiah, inovasi sains")
    b.pill("M3 MCan", 1070, 2024, 110, 42, T["s100"], T["s600"], "Batal", size=10, case="original")
    b.pill("M3 MSav", 1194, 2024, 170, 42, T["navy"], "#FFFFFF", "Simpan Data", size=10, case="original")

    b.footer(2140)


def build_salma_frames(b: Builder):
    # S1: Landing Page Publik Asli (exact match landing.html:685-960 — Hero rata kiri, 2 CTA, Stats 12/5/2, Galeri 3 card, Tentang, FAQ)
    b.use("S1")
    b.rect("S1 BG", 0, 0, 1440, 1780, T["white"])
    # Hero area with dark navy gradient background + fixed navbar on top
    b.rect("S1 HeroBG", 0, 0, 1440, 720, T["navyDeep"])
    b.rect("S1 Nav", 0, 0, 1440, 80, T["navyDeep"])
    b.rect("S1 LBox", 80, 18, 44, 44, T["white"], cornerRadius=13)
    b.rect("S1 LInner", 87, 25, 30, 30, T["white"], cornerRadius=7, stroke=T["navy"], strokeWeight=2)
    b.text("S1 LS", "S", 87, 29, 30, size=15, family="Playfair Display", style="Bold", color=T["navy"], align="center")
    b.text("S1 Brand", "SCHOLARAI", 136, 20, 160, size=18, style="Bold", color="#FFFFFF")
    b.text("S1 Sub", "SCHOLARSHIP SIMULATION HUB", 136, 44, 240, size=9, style="SemiBold", color=T["s300"], letterSpacing=1.4)
    for i, nm in enumerate(["Beranda", "Beasiswa", "Cara Kerja", "FAQ"]):
        b.text(f"S1 N {i}", nm, 540 + i * 112, 31, 96, size=13, style="SemiBold", color="#E2E8F0", align="center")
    b.pill("S1 Tent", 1070, 20, 114, 40, T["navyDeep"], "#FFFFFF", "Tentang", size=11, border="#5A7290", case="original", ls=0.1)
    b.pill("S1 CTA", 1196, 20, 164, 40, T["gold"], T["navyDeep"], "Coba Simulasi", size=11, case="original", ls=0.1)

    b.pill("S1 Owner", 80, 96, 390, 24, T["gold"], T["navyDeep"], "MOCKUP SALMA (S1) — LANDING PAGE PUBLIK ASLI", size=9, ls=0.5)

    # Left-aligned Hero exact match landing.html:738-785
    b.pill("S1 HB", 130, 148, 300, 32, "#19365A", "#FFFFFF", "●  SISTEM REKOMENDASI BEASISWA", size=10, border="#6B829D", ls=1.2)
    b.text("S1 H1", "Temukan beasiswa yang paling", 130, 198, 940, size=50, style="Bold", color="#FFFFFF", lineHeight=56)
    b.text("S1 H2", "cocok dengan profilmu", 130, 254, 940, size=50, style="Bold", color=T["gold"], lineHeight=56)
    b.text("S1 HLead",
           "SCHOLARAI memeringkat beasiswa untuk mahasiswa perguruan tinggi dengan menggabungkan kriteria akademik dan kemiripan esai TF-IDF. Ulasan AI bersifat opsional dan tidak menentukan skor inti.",
           130, 324, 780, size=14, color=T["s200"], lineHeight=22)

    # 2 White Hero Cards left-aligned
    b.rect("S1 HC1", 130, 394, 410, 100, T["white"], cornerRadius=18)
    b.rect("S1 HC1I", 150, 418, 50, 50, T["blue50"], cornerRadius=14)
    b.text("S1 HC1IT", "∑", 150, 428, 50, size=22, style="Bold", color=T["navy"], align="center")
    b.text("S1 HC1T", "Coba Simulasi", 216, 416, 260, size=16, style="Bold", color=T["navy"])
    b.text("S1 HC1D", "Isi profil & draf esaimu, dapatkan rekomendasi beserta skor simulasi.", 216, 442, 270, size=11, color=T["s500"], lineHeight=16)
    b.text("S1 HC1A", "→", 500, 434, 24, size=16, style="Bold", color=T["navy"])

    b.rect("S1 HC2", 564, 394, 410, 100, T["white"], cornerRadius=18)
    b.rect("S1 HC2I", 584, 418, 50, 50, T["blue50"], cornerRadius=14)
    b.ellipse("S1 HC2IC", 600, 432, 16, 16, T["blue50"], stroke=T["navy"], strokeWeight=2)
    b.rect("S1 HC2IL", 613, 446, 8, 2, T["navy"], rotation=45)
    b.text("S1 HC2T", "Jelajahi Beasiswa", 650, 416, 260, size=16, style="Bold", color=T["navy"])
    b.text("S1 HC2D", "Lihat katalog master data dan ringkasan syarat dari sumber resmi.", 650, 442, 270, size=11, color=T["s500"], lineHeight=16)
    b.text("S1 HC2A", "→", 934, 434, 24, size=16, style="Bold", color=T["navy"])

    # Stats Panel left-aligned 3 cols
    b.rect("S1 StP", 130, 520, 844, 102, "#0B2444", cornerRadius=18, stroke="#244267", strokeWeight=1)
    lstats = [("12", "Program di Master Data"), ("5", "Jenjang (D3, D4, S1, S2 & S3)"), ("2", "Metode (Rule-Based & TF-IDF)")]
    for i, (n, l) in enumerate(lstats):
        sx = 156 + i * 276
        b.text(f"S1 SN {i}", n, sx, 536, 236, size=30, style="Bold", color=T["gold"])
        b.text(f"S1 SL {i}", l, sx, 578, 246, size=11, color=T["s200"])
    b.text("S1 Note", "TF-IDF mengukur kemiripan kata pada esai atau ringkasan proposal, bukan prediksi kelolosan. SCHOLARAI bukan portal pendaftaran resmi.", 130, 642, 920, size=11, color=T["s300"])

    # Galeri Katalog Section (exact match landing.html:789-816)
    b.pill("S1 GTag", 130, 754, 150, 24, T["amber50"], T["amber700"], "KATALOG BEASISWA", size=9, border=T["amber200"])
    b.text("S1 GT", "Program beasiswa yang dirujuk oleh SCHOLARAI", 130, 786, 860, size=28, style="Bold", color=T["s900"])
    b.text("S1 GS", "Katalog diambil dari master data aplikasi, mencakup program yayasan dan perusahaan. Status pendaftaran tidak dipantau real-time.", 130, 824, 920, size=12, color=T["s500"])

    b.rect("S1 GC1", 130, 864, 580, 310, T["navy"], cornerRadius=20)
    b.pill("S1 GC1C", 154, 888, 128, 26, T["gold"], T["navyDeep"], "Djarum Plus", size=10, case="original")
    b.text("S1 GC1T", "Beasiswa prestasi dari Djarum Foundation untuk mahasiswa S1/D4 semester 4", 154, 1112, 532, size=13, style="SemiBold", color="#FFFFFF")

    b.rect("S1 GC2", 730, 864, 580, 145, T["navyDark"], cornerRadius=20)
    b.pill("S1 GC2C", 754, 884, 174, 24, T["gold"], T["navyDeep"], "Pertamina Sobat Bumi", size=9, case="original")
    b.text("S1 GC2T", "Beasiswa BUMN Pertamina Foundation untuk mahasiswa D3, D4, dan S1", 754, 962, 532, size=12, style="SemiBold", color="#FFFFFF")

    b.rect("S1 GC3", 730, 1029, 580, 145, "#10315B", cornerRadius=20)
    b.pill("S1 GC3C", 754, 1049, 118, 24, T["gold"], T["navyDeep"], "Bakti BCA", size=9, case="original")
    b.text("S1 GC3T", "Program CSR PT Bank Central Asia Tbk untuk mahasiswa S1 berprestasi di PTN", 754, 1126, 532, size=12, style="SemiBold", color="#FFFFFF")

    # Cara Kerja & FAQ
    b.rect("S1 About", 130, 1204, 580, 380, T["s50"], cornerRadius=20, stroke=T["s200"], strokeWeight=1)
    b.pill("S1 AbTag", 158, 1228, 110, 22, T["blue50"], T["navy"], "CARA KERJA", size=9)
    b.text("S1 AbT", "Apa itu SCHOLARAI?", 158, 1258, 520, size=22, style="Bold", color=T["s900"])
    b.text("S1 AbP",
           "Sistem simulasi rekomendasi beasiswa berbasis web. Menghitung skor hybrid dari verifikasi kriteria resmi terstruktur di database dan kemiripan draf esai/proposal terhadap karakteristik program.",
           158, 1296, 524, size=12, color=T["s600"], lineHeight=19)
    chips = [("Rule-Based Filtering", 158, 1384, 166), ("TF-IDF Sastrawi", 336, 1384, 146), ("Cosine Similarity", 494, 1384, 156), ("Ulasan AI Opsional (Cloud LLM / Ollama)", 158, 1424, 290)]
    for i, (t, cx, cy, cw) in enumerate(chips):
        b.pill(f"S1 Ch {i}", cx, cy, cw, 30, T["gold"] if i == 3 else T["white"], T["navyDeep"], t, size=9, border=T["s200"] if i < 3 else None, case="original", ls=0.1)

    b.rect("S1 FAQ", 730, 1204, 580, 380, T["s50"], cornerRadius=20, stroke=T["s200"], strokeWeight=1)
    b.text("S1 FQT", "Pertanyaan yang Sering Diajukan (FAQ)", 758, 1232, 520, size=20, style="Bold", color=T["s900"])
    faqs = [
        "1. Apakah SCHOLARAI portal pendaftaran resmi?  — Bukan, hanya simulasi.",
        "2. Bagaimana perhitungan skornya?  — Kriteria Terstruktur + TF-IDF adaptif.",
        "3. Apakah evaluasi esai wajib AI?  — Tidak, ulasan AI opsional.",
        "4. Apakah wajib login sebelum simulasi?  — Ya, agar riwayat tersimpan.",
    ]
    for i, fq in enumerate(faqs):
        b.rect(f"S1 FQB {i}", 758, 1276 + i * 70, 524, 56, T["white"], cornerRadius=12, stroke=T["s200"], strokeWeight=1)
        b.text(f"S1 FQT {i}", fq, 776, 1296 + i * 70, 488, size=11, style="SemiBold", color=T["s800"])

    b.footer(1660)

    # S2: Autentikasi Publik, OTP 6-Digit, Lupa Password 3-Langkah (exact match index.html:1109-1362 & landing.html:990-1112)
    b.use("S2")
    b.rect("S2 BG", 0, 0, 1440, 980, T["bg"])
    b.rect("S2 Top", 0, 0, 1440, 76, T["navyDeep"])
    b.text("S2 TopT", "SCHOLARAI — Modal Autentikasi Publik, Verifikasi OTP Email & Lupa Password 3-Langkah", 48, 26, 980, size=18, family="Playfair Display", style="Bold", color="#FFFFFF")
    b.pill("S2 Owner", 48, 92, 460, 24, T["gold"], T["navyDeep"], "MOCKUP SALMA (S2) — LOGIN, DAFTAR, OTP & LUPA PASSWORD", size=9, ls=0.5)

    b.rect("S2 P1", 48, 134, 424, 680, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.ellipse("S2 P1L", 76, 162, 40, 40, T["navy"])
    b.text("S2 P1LS", "S", 76, 170, 40, size=18, family="Playfair Display", style="Bold", color="#FFFFFF", align="center")
    b.text("S2 P1H", "Masuk ke Akun SCHOLARAI", 130, 162, 300, size=16, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("S2 P1S", "Satu pintu login untuk Mahasiswa & Administrator", 130, 186, 300, size=10, color=T["s500"])
    b.rect("S2 P1Tab", 76, 222, 368, 38, T["s100"], cornerRadius=12)
    b.pill("S2 P1T1", 80, 226, 178, 30, T["white"], T["navy"], "Masuk Akun", size=10, case="original")
    b.text("S2 P1T2", "Daftar Mahasiswa", 264, 234, 174, size=10, style="SemiBold", color=T["s500"], align="center")
    b.rect("S2 P1Inf", 76, 276, 368, 48, T["blue50"], cornerRadius=12, stroke=T["blue200"], strokeWeight=1)
    b.text("S2 P1IT", "Gunakan email aktif Anda (Gmail, Yahoo, atau email kampus) untuk menerima kode verifikasi OTP 6 digit.", 90, 287, 340, size=10, color=T["navy"], lineHeight=15)
    b.field("S2N", 76, 340, 368, "Nama Lengkap", "Salma Adinda Aishella")
    b.field("S2E", 76, 412, 368, "Email Aktif", "salmaadinda@gmail.com")
    b.field("S2P", 76, 484, 368, "Password Akun", "••••••••••")
    b.field("S2KP", 76, 556, 368, "Konfirmasi Password", "••••••••••")
    b.pill("S2 P1Btn", 76, 638, 368, 44, T["navy"], "#FFFFFF", "Daftar & Kirim Kode OTP", size=11, case="original")
    b.text("S2 P1F", "Kombinasikan minimal 2 jenis karakter (huruf + angka atau simbol).", 76, 700, 368, size=10, color=T["s500"], align="center", lineHeight=15)

    b.rect("S2 P2", 508, 134, 424, 680, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("S2 P2H", "Verifikasi OTP Email", 536, 166, 368, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("S2 P2S", "Masukkan 6 digit kode OTP dari email Anda", 536, 194, 368, size=11, color=T["s500"])
    b.rect("S2 P2To", 536, 232, 368, 66, T["s50"], cornerRadius=14, stroke=T["s200"], strokeWeight=1)
    b.text("S2 P2To1", "Kode OTP 6 digit telah dikirim ke:", 552, 246, 336, size=10, color=T["s500"], align="center")
    b.text("S2 P2To2", "salmaadinda@gmail.com", 552, 266, 336, size=13, style="Bold", color=T["navy"], align="center")
    b.rect("S2 P2Hint", 536, 314, 368, 72, T["amber50"], cornerRadius=14, stroke=T["amber200"], strokeWeight=1)
    b.text("S2 P2H1", "Mode Demo Lokal (SMTP belum dikonfigurasi):", 552, 328, 336, size=10, style="Bold", color=T["amber700"])
    b.text("S2 P2H2", "Gunakan kode OTP simulasi:  4 8 2 9 1 0", 552, 350, 336, size=11, style="Bold", color=T["s900"])
    b.text("S2 P2OL", "MASUKKAN 6 DIGIT KODE OTP", 536, 412, 368, size=10, style="Bold", color=T["s700"], align="center")
    b.rect("S2 P2OBox", 536, 434, 368, 62, T["white"], cornerRadius=14, stroke=T["navy"], strokeWeight=2)
    b.text("S2 P2OV", "4  8  2  9  1  0", 536, 449, 368, size=24, style="Bold", color=T["navy"], align="center", letterSpacing=6)
    b.pill("S2 P2Btn", 536, 524, 368, 44, T["emerald"], "#FFFFFF", "Verifikasi & Masuk ke Simulasi", size=11, case="original")
    b.text("S2 P2Lks", "← Kembali ke Login          |          Kirim Ulang OTP", 536, 588, 368, size=11, style="SemiBold", color=T["navy"], align="center")

    b.rect("S2 P3", 968, 134, 424, 680, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("S2 P3H", "Lupa Password (3 Langkah)", 996, 166, 368, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("S2 P3S", "Reset token HMAC-SHA256 aman setelah OTP valid", 996, 194, 368, size=11, color=T["s500"])
    steps3 = [
        ("LANGKAH 1 — INPUT EMAIL TERDAFTAR", "Masukkan email akun untuk menerima OTP reset.", "Email: salmaadinda@gmail.com", "Kirim Kode OTP Reset Password"),
        ("LANGKAH 2 — VERIFIKASI OTP RESET", "Cek validitas OTP 6 digit & terbitkan reset_token.", "Kode OTP: 7 1 9 4 0 5", "Verifikasi Kode OTP"),
        ("LANGKAH 3 — BUAT PASSWORD BARU", "Kode OTP terverifikasi — atur password baru Anda.", "Password Baru: ••••••••••", "Simpan Password Baru"),
    ]
    for i, (st_t, st_d, val, bt) in enumerate(steps3):
        sy = 232 + i * 184
        b.rect(f"S2 S3C {i}", 996, sy, 368, 166, T["s50"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
        b.text(f"S2 S3T {i}", st_t, 1014, sy + 14, 332, size=9, style="Bold", color=T["navy"], letterSpacing=0.4)
        b.text(f"S2 S3D {i}", st_d, 1014, sy + 32, 332, size=10, color=T["s600"])
        b.rect(f"S2 S3I {i}", 1014, sy + 58, 332, 36, T["white"], cornerRadius=10, stroke=T["s300"], strokeWeight=1)
        b.text(f"S2 S3V {i}", val, 1026, sy + 69, 308, size=10, color=T["s800"])
        b.pill(f"S2 S3B {i}", 1014, sy + 108, 332, 36, T["emerald"] if i == 2 else T["navy"], "#FFFFFF", bt, size=10, case="original")

    b.footer(860)

    # S3: Form Proposal (S2/S3) + Cari Beasiswa Asli (Portal Eksplorasi, Urutkan, Pilihan Cepat, Card 2x2) + Komparasi + TF-IDF
    b.use("S3")
    b.rect("S3 BG", 0, 0, 1440, 1980, T["bg"])
    b.app_navbar("katalog", True, "Admin", "Salma")
    b.pill("S3 Owner", 48, 92, 560, 24, T["gold"], T["navyDeep"], "MOCKUP SALMA (S3) — FORM PROPOSAL, CARI BEASISWA, KOMPARASI & TF-IDF", size=9, ls=0.5)

    # Left: Form Profil Mahasiswa dengan Proposal Penelitian aktif (exact match index.html:188-326)
    b.rect("S3 Form", 48, 128, 512, 920, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("S3 FT", "Formulir Profil Mahasiswa", 76, 154, 450, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.rect("S3 FD", 76, 188, 456, 1, T["s100"])
    b.field("S3NM", 76, 204, 456, "Nama Mahasiswa", "Salma Adinda Aishella")
    b.field("S3PR", 76, 272, 220, "Jenjang Pendidikan", "S2 (Magister)")
    b.field("S3PT", 312, 272, 220, "Jenis Perguruan Tinggi", "Perguruan Tinggi Negeri (PTN)")
    b.field("S3IP", 76, 340, 140, "IPK Terakhir", "3.55")
    b.field("S3SM", 234, 340, 140, "Semester (1-10)", "2")
    b.field("S3US", 392, 340, 140, "Usia (Thn)", "23")

    b.rect("S3 Adm", 76, 412, 456, 314, T["s50"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
    b.text("S3 AdmT", "STATUS ADMINISTRATIF & KUALIFIKASI RESMI", 94, 426, 420, size=9, style="Bold", color=T["s700"])
    b.field("S3BB", 94, 448, 420, "Sedang menerima beasiswa lain?", "Tidak — Bebas beasiswa lain", h=30)
    b.field("S3SK", 94, 506, 202, "Punya SKTM?", "Tidak / Belum ada", h=30)
    b.field("S3OR", 312, 506, 202, "Aktif berorganisasi?", "Ya — Aktif organisasi", h=30)
    b.rect("S3 PrDiv", 94, 566, 420, 1, T["s200"])
    b.field("S3 PrS", 94, 578, 420, "Punya proposal penelitian? (Khusus S2/S3 & Riset)", "Ya — Lolos sidang proposal", h=30)
    b.field("S3 PrR", 94, 636, 420, "Judul / Tema Proposal Penelitian (Untuk TF-IDF)", "Kajian Tiga Ranah Pancasila dalam ekonomi kerakyatan", h=34)

    b.field("S3 Es", 76, 744, 456, "Rencana, Pengalaman & Motivasi (Esai)", "Aktif penelitian sosial dan pengembangan masyarakat...", h=126)
    b.pill("S3 Sub", 76, 976, 456, 46, T["navy"], "#FFFFFF", "JALANKAN KALKULASI REKOMENDASI  →", size=10, case="original", ls=0.4)

    # Right Top: Cari & Eksplorasi Beasiswa (exact match index.html:522-611)
    b.rect("S3 Kat", 584, 128, 808, 560, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.pill("S3 KBadge", 612, 152, 180, 22, T["blue50"], T["navy"], "Portal Eksplorasi Beasiswa", size=9, border=T["blue200"], case="original")
    b.text("S3 KT", "Cari & Eksplorasi Beasiswa", 612, 182, 420, size=22, family="Playfair Display", style="Bold", color=T["s900"])
    b.rect("S3 KSr", 1076, 178, 288, 36, T["white"], cornerRadius=18, stroke=T["s300"], strokeWeight=1)
    b.text("S3 KSrT", "Cari nama beasiswa, instansi...", 1094, 189, 252, size=10, color=T["s400"])

    # Filter & Urutkan Panel
    b.rect("S3 KFil", 612, 224, 752, 174, T["s50"], cornerRadius=18, stroke=T["s200"], strokeWeight=1)
    b.text("S3 KFT", "Filter & Kriteria Pencarian", 632, 240, 200, size=11, style="Bold", color=T["s800"])
    b.pill("S3 KFB", 814, 236, 130, 22, T["s100"], T["s600"], "Semua Ditampilkan", size=8, case="original")
    b.text("S3 KUr", "Urutkan:  [ Urutan Master Data ▾ ]", 1120, 240, 226, size=10, style="SemiBold", color=T["s700"], align="right")
    b.field("S3 F1", 632, 270, 224, "Status Pendaftaran", "Tidak Dipantau", h=32)
    b.field("S3 F2", 876, 270, 224, "Jenjang Pendidikan", "D3 / D4 / S1 / S2 / S3", h=32)
    b.field("S3 F3", 1120, 270, 224, "Kategori Program", "Semua Kategori", h=32)
    b.text("S3 QTag", "Pilihan Cepat:", 632, 366, 90, size=10, color=T["s500"])
    b.pill("S3 Q1", 726, 360, 166, 24, T["white"], T["s600"], "Prestasi & Kepemimpinan", size=8, border=T["s200"], case="original")
    b.pill("S3 Q2", 900, 360, 144, 24, T["white"], T["s600"], "Bantuan KIP/Afirmasi", size=8, border=T["s200"], case="original")
    b.text("S3 QRst", "↺ Reset Filter", 1250, 366, 94, size=10, style="Bold", color=T["rose"], align="right")

    # 3 Katalog Cards exact 2x2 grid (matching index.html:2945-3015)
    kcards = [
        ("Yayasan Dana Darma Pancasila", "Yayasan DDP", "IPK >= 3.00", "S2 / S3", "Rp 10–17,5 Jt", "Cek situs resmi"),
        ("Dexa Award (DASS)", "PT Dexa Medica", "Fleksibel", "S1 Akhir / S2", "Hibah Rp 20 Jt", "Cek situs resmi"),
        ("CIMB ASEAN Scholarship", "CIMB Group", "IPK >= 3.25", "S1 / S2", "Tuition & Living", "Cek situs resmi"),
    ]
    for i, (cn, cp, ipk, smt, nom, jdw) in enumerate(kcards):
        cx = 612 + i * 256
        b.rect(f"S3 KC {i}", cx, 418, 240, 248, T["white"], cornerRadius=18, stroke=T["s200"], strokeWeight=1)
        b.pill(f"S3 KCS {i}", cx + 12, 432, 92, 18, T["s100"], T["s600"], "Tidak Dipantau", size=7, case="original")
        b.pill(f"S3 KCB {i}", cx + 108, 432, 118, 18, T["amber50"], T["amber700"], "Prestasi", size=7, border=T["amber200"], case="original")
        b.text(f"S3 KCT {i}", cn, cx + 12, 456, 216, size=12, family="Playfair Display", style="Bold", color=T["s900"])
        b.text(f"S3 KCD {i}", cp, cx + 12, 492, 216, size=9, color=T["s500"])
        b.rect(f"S3 KG1 {i}", cx + 12, 514, 104, 34, T["s50"], cornerRadius=8)
        b.text(f"S3 KG1T {i}", ipk, cx + 18, 525, 92, size=8, style="Bold", color=T["s800"])
        b.rect(f"S3 KG2 {i}", cx + 124, 514, 104, 34, T["s50"], cornerRadius=8)
        b.text(f"S3 KG2T {i}", smt, cx + 130, 525, 92, size=8, style="Bold", color=T["s800"])
        b.rect(f"S3 KG3 {i}", cx + 12, 554, 104, 34, T["s50"], cornerRadius=8)
        b.text(f"S3 KG3T {i}", nom, cx + 18, 565, 92, size=8, style="Bold", color=T["navy"])
        b.rect(f"S3 KG4 {i}", cx + 124, 554, 104, 34, T["s50"], cornerRadius=8)
        b.text(f"S3 KG4T {i}", jdw, cx + 130, 565, 92, size=8, color=T["s700"])
        b.pill(f"S3 KCA {i}", cx + 12, 616, 134, 30, T["blue50"], T["navy"], "Ketentuan & Link", size=8, border=T["blue200"], case="original")
        b.pill(f"S3 KCSm {i}", cx + 152, 616, 76, 30, T["navy"], "#FFFFFF", "Simulasi", size=8, case="original")

    # Right Middle: Komparasi Antar Beasiswa
    b.rect("S3 Cmp", 584, 708, 808, 340, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("S3 CT", "Komparasi Antar Beasiswa", 612, 732, 420, size=18, family="Playfair Display", style="Bold", color=T["s900"])
    b.field("S3 CA", 612, 768, 366, "Beasiswa A", "Beasiswa Djarum Plus", h=32)
    b.field("S3 CB", 998, 768, 366, "Beasiswa B", "BRILiaN Scholarship Program (BSP)", h=32)
    comp_rows = [
        ("Penyelenggara", "Djarum Foundation", "PT Bank Rakyat Indonesia (Persero) Tbk"),
        ("Syarat IPK & Smt", "IPK >= 3.00  ·  Smt 4", "IPK >= 3.25  ·  Smt 5–8"),
        ("Ikatan Dinas / Rekrutmen", "Tidak ada ikatan dinas", "Ya (Wajib Ikatan Dinas)"),
        ("Metode Seleksi Esai", "Tanpa Esai (Rule-Based)", "Wajib Esai (Adaptive Hybrid)"),
        ("Status Pendaftaran", "Tidak Dipantau", "Tidak Dipantau"),
    ]
    for i, (ind, va, vb) in enumerate(comp_rows):
        cy = 832 + i * 38
        b.rect(f"S3 CD {i}", 612, cy + 32, 752, 1, T["s100"])
        b.text(f"S3 CI {i}", ind, 612, cy + 8, 210, size=10, style="Bold", color=T["s500"])
        b.text(f"S3 CVA {i}", va, 836, cy + 8, 250, size=10, color=T["s900"])
        b.text(f"S3 CVB {i}", vb, 1102, cy + 8, 262, size=10, color=T["navy"])

    # Bottom Full Width: Eksplorasi Kata Kunci TF-IDF Sastrawi (Admin-Only)
    b.rect("S3 TF", 48, 1074, 1344, 720, T["white"], cornerRadius=24, stroke=T["s200"], strokeWeight=1)
    b.text("S3 TFT", "Eksplorasi Kata Kunci TF-IDF Sastrawi", 80, 1104, 760, size=22, family="Playfair Display", style="Bold", color=T["s900"])
    b.text("S3 TFS", "Pahami cara kerja pemrosesan teks Sastrawi (Stopword Removal + Stemmer) dan daftar kata kunci esai (khusus Administrator).", 80, 1138, 860, size=11, color=T["s500"])

    b.rect("S3 TF1", 80, 1178, 620, 156, T["s50"], cornerRadius=16, stroke=T["s200"], strokeWeight=1)
    b.text("S3 TF1T", "Tahap 1 & 2: Sastrawi Stemmer Pipeline", 104, 1198, 572, size=14, family="Playfair Display", style="Bold", color=T["navy"])
    b.text("S3 TF1B",
           '• "memimpin"  →  pimpin   (Cocok dengan "kepemimpinan")\n'
           '• "mengembangkan"  →  kembang   (Cocok dengan "pengembangan")\n'
           '• "kemahasiswaan"  →  mahasiswa',
           104, 1232, 572, size=11, color=T["s700"], lineHeight=26)

    b.rect("S3 TF2", 740, 1178, 620, 156, T["indigo50"], cornerRadius=16, stroke="#C7D2FE", strokeWeight=1)
    b.text("S3 TF2T", "Tahap 3 & 4: Vektorisasi & Cosine Similarity", 764, 1198, 572, size=14, family="Playfair Display", style="Bold", color=T["indigo"])
    b.text("S3 TF2B",
           "• Mode Hybrid (Beasiswa Wajib Esai): Kombinasi skor Kriteria Terstruktur & kemiripan TF-IDF Sastrawi\n"
           "• Mode Rule-Based (Tanpa Esai): Evaluasi langsung dari kriteria administratif resmi tanpa penalti teks\n"
           "• Pembobotan otomatis menyesuaikan apakah penyelenggara mensyaratkan esai/proposal atau tidak.",
           764, 1232, 572, size=11, color=T["s700"], lineHeight=22)

    b.text("S3 KWT", "Kata Kunci Karakteristik Beasiswa (12 Master Data)", 80, 1364, 600, size=15, family="Playfair Display", style="Bold", color=T["s900"])
    kws = [
        ("BRILiaN Scholarship Program (BSP)", "perbankan, inovasi digital, teknologi, kepemimpinan, prestasi"),
        ("Beasiswa Pertamina Sobat Bumi", "lingkungan, energi terbarukan, sosial masyarakat, kepemimpinan"),
        ("Yayasan Dana Darma Pancasila (DDP)", "pancasila, ketuhanan, kemanusiaan, persatuan, demokrasi, keadilan sosial"),
        ("Dexa Award Science Scholarship (DASS)", "farmasi, kesehatan, obat, laboratorium, riset ilmiah, inovasi sains"),
        ("Beasiswa Bakti BCA", "kepemimpinan, organisasi, kontribusi sosial, prestasi akademik"),
        ("CIMB ASEAN Scholarship", "perbankan, kepemimpinan global, regional asean, kolaborasi, inovasi"),
    ]
    for i, (kn, kw) in enumerate(kws):
        kx = 80 + (i % 2) * 650
        ky = 1404 + (i // 2) * 118
        b.rect(f"S3 KWB {i}", kx, ky, 630, 102, T["s50"], cornerRadius=14, stroke=T["s200"], strokeWeight=1)
        b.text(f"S3 KWN {i}", kn, kx + 18, ky + 16, 594, size=12, style="Bold", color=T["navy"])
        b.text(f"S3 KWV {i}", kw, kx + 18, ky + 44, 594, size=11, color=T["s600"], lineHeight=18)

    b.footer(1860)


def main():
    pass1 = [
        {"command": "page.rename", "params": {"name": "00 - Design System (Bersama)"}},
        {"command": "node.create", "params": {"type": "frame", "name": "00_Design_System_SCHOLARAI", "x": 0, "y": 0, "width": 1440, "height": 1820}},
        {"command": "page.add", "params": {"name": "01 - Bagian Madania (madaniaaldanita-blip)"}},
        {"command": "node.create", "params": {"type": "frame", "name": "M1_Hasil_Simulasi_Hybrid_Breakdown", "x": 0, "y": 0, "width": 1440, "height": 1720}},
        {"command": "node.create", "params": {"type": "frame", "name": "M2_Detail_Katalog_Modal", "x": 1520, "y": 0, "width": 1440, "height": 1020}},
        {"command": "node.create", "params": {"type": "frame", "name": "M3_Akun_Saya_dan_Panel_Admin", "x": 3040, "y": 0, "width": 1440, "height": 2260}},
        {"command": "page.add", "params": {"name": "02 - Bagian Salma (salma12-blip)"}},
        {"command": "node.create", "params": {"type": "frame", "name": "S1_Landing_Page_Publik", "x": 0, "y": 0, "width": 1440, "height": 1780}},
        {"command": "node.create", "params": {"type": "frame", "name": "S2_Auth_Login_OTP_Reset_Password", "x": 1520, "y": 0, "width": 1440, "height": 980}},
        {"command": "node.create", "params": {"type": "frame", "name": "S3_Form_Simulasi_Katalog_Komparasi_TFIDF", "x": 3040, "y": 0, "width": 1440, "height": 1980}},
    ]
    step_keys = [None, "DS", None, "M1", "M2", "M3", None, "S1", "S2", "S3"]

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f1:
        json.dump(pass1, f1)
        p1_path = f1.name

    try:
        r1 = subprocess.run([FIGCRAFT_CLI, "run", "--out", OUT_FIGCRAFT, p1_path], capture_output=True, text=True, check=True)
    finally:
        os.remove(p1_path)

    frame_ids = {}
    for line in r1.stdout.strip().splitlines():
        res = json.loads(line)
        key = step_keys[res["step"]]
        if key:
            frame_ids[key] = res["result"]["id"]

    builder = Builder(frame_ids)
    build_design_system(builder)
    build_madania_frames(builder)
    build_salma_frames(builder)

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f2:
        json.dump(builder.cmds, f2)
        p2_path = f2.name

    try:
        r2 = subprocess.run([FIGCRAFT_CLI, "run", "--in", OUT_FIGCRAFT, "--out", OUT_FIGCRAFT, p2_path], capture_output=True, text=True)
        if r2.returncode != 0:
            print("PASS2 STDOUT:", r2.stdout[-1500:])
            print("PASS2 STDERR:", r2.stderr)
            raise RuntimeError(f"Pass 2 failed with code {r2.returncode}")
    finally:
        os.remove(p2_path)

    os.makedirs(PREVIEW_DIR, exist_ok=True)
    for page_name in ["00 - Design System (Bersama)", "01 - Bagian Madania (madaniaaldanita-blip)", "02 - Bagian Salma (salma12-blip)"]:
        subprocess.run([FIGCRAFT_CLI, "export", "--page", page_name, "--out", PREVIEW_DIR, OUT_FIGCRAFT], capture_output=True, text=True, check=True)

    print(f"Generated {OUT_FIGCRAFT} with {len(builder.cmds)} commands and exported PNGs to {PREVIEW_DIR}")


if __name__ == "__main__":
    main()
