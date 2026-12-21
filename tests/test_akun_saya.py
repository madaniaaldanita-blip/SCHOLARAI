import os
import sys
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import main  # noqa: E402
from database import Base, get_db  # noqa: E402
from models.user import User  # noqa: E402
from models.beasiswa import Beasiswa  # noqa: E402
from services.auth_service import hash_password  # noqa: E402


class AkunSayaAndSessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp_fd, cls.tmp_path = tempfile.mkstemp(suffix=".db")
        os.close(cls.tmp_fd)
        cls.test_engine = create_engine(
            f"sqlite:///{cls.tmp_path}",
            connect_args={"check_same_thread": False},
        )
        cls.TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=cls.test_engine)
        Base.metadata.create_all(bind=cls.test_engine)

        def override_get_db():
            db = cls.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        main.app.dependency_overrides[get_db] = override_get_db

        db = cls.TestingSessionLocal()
        try:
            db.add(User(
                username="admin_uji",
                email="admin_uji@polines.ac.id",
                password_hash=hash_password("Admin123"),
                role="admin",
                is_verified=True,
                nama_lengkap="Admin Penguji",
            ))
            db.add(User(
                username="mhs_a@gmail.com",
                email="mhs_a@gmail.com",
                password_hash=hash_password("Pass123"),
                role="mahasiswa",
                is_verified=True,
                nama_lengkap="Mahasiswa A",
                nim="",
                ipk=0.0,
                semester=0,
                prodi="",
                penghasilan_ortu=0,
            ))
            db.add(User(
                username="mhs_b@gmail.com",
                email="mhs_b@gmail.com",
                password_hash=hash_password("Pass123"),
                role="mahasiswa",
                is_verified=True,
                nama_lengkap="Mahasiswa B",
            ))
            db.add(User(
                username="mhs_pwd@gmail.com",
                email="mhs_pwd@gmail.com",
                password_hash=hash_password("Pass123"),
                role="mahasiswa",
                is_verified=True,
                nama_lengkap="Mahasiswa Password",
            ))
            for b in main.DATA_BEASISWA_DEFAULT:
                db.add(Beasiswa(**b))
            db.commit()
        finally:
            db.close()

        cls.client = TestClient(main.app)

    @classmethod
    def tearDownClass(cls):
        main.app.dependency_overrides.clear()
        cls.test_engine.dispose()
        if os.path.exists(cls.tmp_path):
            os.remove(cls.tmp_path)

    def setUp(self):
        self.client.cookies.clear()

    def _login(self, email, password):
        return self.client.post("/api/auth/login", json={"username": email, "password": password})

    def test_frontend_pages_contain_akun_saya_and_session_ui(self):
        r_land = self.client.get("/")
        self.assertEqual(r_land.status_code, 200)
        for token in ("landingAccountWrap", "handleLandingLogout", "checkLandingSession"):
            self.assertIn(token, r_land.text)

        r_app = self.client.get("/app")
        self.assertEqual(r_app.status_code, 200)
        for token in (
            "tab-btn-akun",
            "tab-content-akun",
            "accountDropdownMenu",
            "handleLogout",
            "handleProfilSubmit",
            "handleChangePasswordSubmit",
            "loadMahasiswaRiwayat",
            "riwayatDetailModal",
        ):
            self.assertIn(token, r_app.text)

    def test_session_persists_across_landing_and_clears_on_logout(self):
        res_login = self._login("mhs_a@gmail.com", "Pass123")
        self.assertEqual(res_login.status_code, 200)
        self.assertIn("scholarai_token", self.client.cookies)

        # Visiting landing page (Beranda) must NOT log out the session
        res_land = self.client.get("/")
        self.assertEqual(res_land.status_code, 200)
        res_me = self.client.get("/api/auth/me")
        self.assertEqual(res_me.status_code, 200)
        self.assertTrue(res_me.json()["authenticated"])
        self.assertEqual(res_me.json()["user"]["email"], "mhs_a@gmail.com")

        # Explicit logout clears cookie
        res_out = self.client.post("/api/auth/logout")
        self.assertEqual(res_out.status_code, 200)
        res_me_after = self.client.get("/api/auth/me")
        self.assertEqual(res_me_after.status_code, 401)

    def test_profil_crud_validation_and_rbac(self):
        # Admin cannot access mahasiswa profil endpoint
        self.assertEqual(self._login("admin_uji@polines.ac.id", "Admin123").status_code, 200)
        self.assertEqual(self.client.get("/api/mahasiswa/profil").status_code, 403)

        # Mahasiswa A logs in and checks clean empty defaults
        self.assertEqual(self._login("mhs_a@gmail.com", "Pass123").status_code, 200)
        r_init = self.client.get("/api/mahasiswa/profil")
        self.assertEqual(r_init.status_code, 200)
        self.assertEqual(r_init.json()["prodi"], "")
        self.assertEqual(r_init.json()["semester"], 0)

        # Reject invalid inputs
        self.assertEqual(self.client.put("/api/mahasiswa/profil", json={"ipk": 4.5}).status_code, 400)
        self.assertEqual(self.client.put("/api/mahasiswa/profil", json={"semester": 0}).status_code, 400)
        self.assertEqual(self.client.put("/api/mahasiswa/profil", json={"prodi": "   "}).status_code, 400)

        # Save valid custom prodi & profile
        r_upd = self.client.put("/api/mahasiswa/profil", json={
            "nama_lengkap": "Mahasiswa A Update",
            "nim": "3.34.24.0.99",
            "prodi": "S1 Sistem Informasi",
            "ipk": 3.72,
            "semester": 4,
            "penghasilan_ortu": 3000000,
        })
        self.assertEqual(r_upd.status_code, 200)
        self.assertEqual(r_upd.json()["user"]["prodi"], "S1 Sistem Informasi")
        self.assertEqual(r_upd.json()["user"]["nim"], "3.34.24.0.99")

        r_check = self.client.get("/api/mahasiswa/profil")
        self.assertEqual(r_check.json()["nama_lengkap"], "Mahasiswa A Update")
        self.assertAlmostEqual(r_check.json()["ipk"], 3.72, places=2)

    def test_change_password_and_data_isolation_riwayat(self):
        self.assertEqual(self._login("mhs_pwd@gmail.com", "Pass123").status_code, 200)

        # Wrong current password
        r_bad = self.client.post("/api/auth/change-password", json={
            "current_password": "Salah123",
            "new_password": "Baru123",
            "confirm_password": "Baru123",
        })
        self.assertEqual(r_bad.status_code, 400)

        # Weak password rejected
        r_weak = self.client.post("/api/auth/change-password", json={
            "current_password": "Pass123",
            "new_password": "abcdef",
            "confirm_password": "abcdef",
        })
        self.assertEqual(r_weak.status_code, 400)

        # Valid password change
        r_ok = self.client.post("/api/auth/change-password", json={
            "current_password": "Pass123",
            "new_password": "NewPass123",
            "confirm_password": "NewPass123",
        })
        self.assertEqual(r_ok.status_code, 200)

        # Old password rejected, new password works
        self.client.cookies.clear()
        self.assertEqual(self._login("mhs_pwd@gmail.com", "Pass123").status_code, 401)
        self.assertEqual(self._login("mhs_pwd@gmail.com", "NewPass123").status_code, 200)

        # Mahasiswa Password runs simulation and sees own riwayat
        r_sim = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa Password",
            "nim": "3.34.24.0.99",
            "ipk": 3.72,
            "semester": 4,
            "prodi": "D4 Teknik Informatika",
            "penghasilan_ortu": 3000000,
            "draf_esai": "Aktif organisasi dan kepemimpinan mahasiswa.",
        })
        self.assertEqual(r_sim.status_code, 200)
        sim_id = r_sim.json()["simulasi_id"]
        self.assertIsNotNone(sim_id)

        r_hist_a = self.client.get("/api/mahasiswa/riwayat")
        self.assertEqual(r_hist_a.status_code, 200)
        self.assertEqual(r_hist_a.json()["total"], 1)
        self.assertEqual(self.client.get(f"/api/mahasiswa/riwayat/{sim_id}").status_code, 200)

        # Mahasiswa B cannot see or open Mahasiswa Password's riwayat
        self.client.cookies.clear()
        self.assertEqual(self._login("mhs_b@gmail.com", "Pass123").status_code, 200)
        r_hist_b = self.client.get("/api/mahasiswa/riwayat")
        self.assertEqual(r_hist_b.status_code, 200)
        self.assertEqual(r_hist_b.json()["total"], 0)
        self.assertEqual(self.client.get(f"/api/mahasiswa/riwayat/{sim_id}").status_code, 403)

    def test_official_rules_prodi_jenjang_djarum_and_bca(self):
        self.assertEqual(self._login("mhs_a@gmail.com", "Pass123").status_code, 200)

        # 1) PTN D4 non-TI (IPK 3.35, smt 4, usia 20, bebas beasiswa, SKTM, organisasi, sertifikat prestasi)
        r_d4 = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa D4 Akuntansi",
            "nim": "4.41.24.0.01",
            "ipk": 3.35,
            "semester": 4,
            "prodi": "D4 Akuntansi Manajerial",
            "jenis_pt": "PTN",
            "usia": 20,
            "sedang_terima_beasiswa_lain": False,
            "punya_sktm": True,
            "aktif_organisasi": True,
            "punya_sertifikat_prestasi": True,
            "draf_esai": "",
        })
        self.assertEqual(r_d4.status_code, 200)
        hasil_d4 = {x["nama_beasiswa"]: x for x in r_d4.json()["hasil"]}
        self.assertFalse(hasil_d4["Beasiswa Djarum Plus"]["wajib_esai"])
        self.assertEqual(hasil_d4["Beasiswa Djarum Plus"]["score_hybrid"], 100.0)
        self.assertEqual(hasil_d4["Beasiswa BCA Finance"]["score_hybrid"], 100.0)
        self.assertIsNone(hasil_d4["Beasiswa Djarum Plus"]["detail_evaluasi"]["ekonomi_ok"])
        self.assertTrue(hasil_d4["Beasiswa Djarum Plus"]["detail_evaluasi"]["organisasi_ok"])
        self.assertTrue(hasil_d4["Beasiswa BCA Finance"]["detail_evaluasi"]["ekonomi_ok"])

        # 2) PTS S1 (IPK 3.35, smt 4, usia 24): BCA butuh 3.50 utk PTS -> ipk_ok False; KSE khusus PTN -> pt_ok False; Djarum lolos 100%
        r_pts = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa PTS Usia 24",
            "ipk": 3.35,
            "semester": 4,
            "prodi": "S1 Sistem Informasi",
            "jenis_pt": "PTS",
            "usia": 24,
            "sedang_terima_beasiswa_lain": False,
            "punya_sktm": True,
            "aktif_organisasi": True,
            "punya_sertifikat_prestasi": False,
            "draf_esai": "",
        })
        self.assertEqual(r_pts.status_code, 200)
        hasil_pts = {x["nama_beasiswa"]: x for x in r_pts.json()["hasil"]}
        self.assertFalse(hasil_pts["Beasiswa BCA Finance"]["detail_evaluasi"]["ipk_ok"])
        self.assertEqual(hasil_pts["Beasiswa BCA Finance"]["detail_evaluasi"]["ipk_dipakai"], 3.5)
        self.assertFalse(hasil_pts["Beasiswa Karya Salemba Empat (KSE)"]["detail_evaluasi"]["pt_ok"])
        self.assertEqual(hasil_pts["Beasiswa Djarum Plus"]["score_hybrid"], 100.0)

        # 3) Tanpa SKTM & tidak aktif organisasi (smt 2, PTN): KSE gagal ekonomi_ok; Djarum gagal organisasi_ok & semester_ok
        r_no_sktm = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa Tanpa SKTM",
            "ipk": 3.50,
            "semester": 2,
            "prodi": "D4 Teknik Informatika",
            "jenis_pt": "PTN",
            "usia": 19,
            "sedang_terima_beasiswa_lain": False,
            "punya_sktm": False,
            "aktif_organisasi": False,
            "punya_sertifikat_prestasi": False,
            "draf_esai": "",
        })
        self.assertEqual(r_no_sktm.status_code, 200)
        hasil_no_sktm = {x["nama_beasiswa"]: x for x in r_no_sktm.json()["hasil"]}
        self.assertFalse(hasil_no_sktm["Beasiswa Karya Salemba Empat (KSE)"]["detail_evaluasi"]["ekonomi_ok"])
        self.assertFalse(hasil_no_sktm["Beasiswa Djarum Plus"]["detail_evaluasi"]["organisasi_ok"])

        # 4) Sedang menerima beasiswa lain -> semua beasiswa aktif gagal bebas_beasiswa_ok & status "Tidak Direkomendasikan"
        r_double = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa Double Funding",
            "ipk": 3.80,
            "semester": 4,
            "prodi": "D4 Teknik Informatika",
            "jenis_pt": "PTN",
            "usia": 20,
            "sedang_terima_beasiswa_lain": True,
            "punya_sktm": True,
            "aktif_organisasi": True,
            "punya_sertifikat_prestasi": True,
            "bersedia_ikatan_dinas": True,
            "draf_esai": "",
        })
        self.assertEqual(r_double.status_code, 200)
        for item in r_double.json()["hasil"]:
            self.assertFalse(item["detail_evaluasi"]["bebas_beasiswa_ok"])
            self.assertEqual(item["status"], "Tidak Direkomendasikan")
            self.assertIn("tidak cocok", item["detail_evaluasi"]["alasan_ringkas"].lower())
            self.assertTrue(len(item["detail_evaluasi"]["syarat_tidak_cocok"]) >= 1)

        # 5) D3 Akuntansi smt 4 usia 23 -> Pertamina Sobat Bumi D3 smt 2-4 lolos smt; DataPrint lolos 100%; Bakti BCA & D4-only ditolak prodi
        r_d3 = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa D3 Akuntansi",
            "ipk": 3.60,
            "semester": 4,
            "prodi": "D3 Akuntansi",
            "jenis_pt": "PTN",
            "usia": 23,
            "sedang_terima_beasiswa_lain": False,
            "punya_sktm": True,
            "aktif_organisasi": True,
            "punya_sertifikat_prestasi": True,
            "bersedia_ikatan_dinas": False,
            "draf_esai": "",
        })
        self.assertEqual(r_d3.status_code, 200)
        hasil_d3 = {x["nama_beasiswa"]: x for x in r_d3.json()["hasil"]}
        self.assertTrue(hasil_d3["Beasiswa Pertamina Sobat Bumi"]["detail_evaluasi"]["prodi_ok"])
        self.assertTrue(hasil_d3["Beasiswa Pertamina Sobat Bumi"]["detail_evaluasi"]["semester_ok"])
        self.assertEqual(hasil_d3["Beasiswa Pertamina Sobat Bumi"]["detail_evaluasi"]["max_semester_dipakai"], 4)
        self.assertTrue(hasil_d3["Beasiswa DataPrint"]["detail_evaluasi"]["prodi_ok"])
        self.assertEqual(hasil_d3["Beasiswa DataPrint"]["status"], "Beasiswa Direkomendasikan")
        self.assertIn("Direkomendasikan karena", hasil_d3["Beasiswa DataPrint"]["detail_evaluasi"]["alasan_ringkas"])
        self.assertFalse(hasil_d3["Beasiswa Djarum Plus"]["detail_evaluasi"]["prodi_ok"])
        self.assertFalse(hasil_d3["Beasiswa BCA Finance"]["detail_evaluasi"]["prodi_ok"])
        self.assertFalse(hasil_d3["Beasiswa Karya Salemba Empat (KSE)"]["detail_evaluasi"]["prodi_ok"])
        self.assertFalse(hasil_d3["Beasiswa Bakti BCA"]["detail_evaluasi"]["prodi_ok"])

        # 6) Mahasiswa S1 smt 3 (Bakti BCA S1 Non-Vokasi lolos) & smt 5 (BRILiaN wajib ikatan dinas)
        r_s1 = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa S1 Non-Vokasi",
            "ipk": 3.40,
            "semester": 3,
            "prodi": "S1 Teknik Informatika",
            "jenis_pt": "PTN",
            "usia": 20,
            "sedang_terima_beasiswa_lain": False,
            "punya_sktm": True,
            "aktif_organisasi": True,
            "punya_sertifikat_prestasi": False,
            "bersedia_ikatan_dinas": False,
            "draf_esai": "",
        })
        self.assertEqual(r_s1.status_code, 200)
        hasil_s1 = {x["nama_beasiswa"]: x for x in r_s1.json()["hasil"]}
        self.assertTrue(hasil_s1["Beasiswa Bakti BCA"]["detail_evaluasi"]["prodi_ok"])
        self.assertTrue(hasil_s1["Beasiswa Bakti BCA"]["detail_evaluasi"]["semester_ok"])
        self.assertEqual(hasil_s1["Beasiswa Bakti BCA"]["status"], "Beasiswa Direkomendasikan")
        self.assertFalse(hasil_s1["Beasiswa BSI Scholarship (Inspirasi)"]["wajib_esai"])
        self.assertEqual(hasil_s1["Beasiswa BSI Scholarship (Inspirasi)"]["status"], "Sangat Direkomendasikan")
        self.assertFalse(hasil_s1["BRILiaN Scholarship Program (BSP)"]["detail_evaluasi"]["ikatan_dinas_ok"])

        # 7) Smt 5 PTN D4 bersedia ikatan dinas -> BRILiaN & CIMB Niaga lolos struktur 100%
        r_bri = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa D4 Smt 5",
            "ipk": 3.40,
            "semester": 5,
            "prodi": "D4 Teknik Informatika",
            "jenis_pt": "PTN",
            "usia": 21,
            "sedang_terima_beasiswa_lain": False,
            "punya_sktm": False,
            "aktif_organisasi": True,
            "punya_sertifikat_prestasi": False,
            "bersedia_ikatan_dinas": True,
            "draf_esai": "inovasi digital perbankan teknologi kepemimpinan prestasi",
        })
        self.assertEqual(r_bri.status_code, 200)
        hasil_bri = {x["nama_beasiswa"]: x for x in r_bri.json()["hasil"]}
        self.assertTrue(hasil_bri["BRILiaN Scholarship Program (BSP)"]["detail_evaluasi"]["ikatan_dinas_ok"])
        self.assertEqual(hasil_bri["BRILiaN Scholarship Program (BSP)"]["match_rate_terstruktur"], 100.0)
        self.assertEqual(hasil_bri["Beasiswa CIMB Niaga (#KejarMimpi)"]["match_rate_terstruktur"], 100.0)
        self.assertFalse(hasil_bri["Beasiswa Bakti BCA"]["detail_evaluasi"]["prodi_ok"])

        # 8) S2 + proposal penelitian bertema Tiga Ranah Pancasila -> DDP & Dexa dicek proposal_ok adaptif
        r_s2 = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa S2 Riset",
            "ipk": 3.55,
            "semester": 2,
            "prodi": "S2 Ilmu Politik",
            "jenis_pt": "PTN",
            "usia": 24,
            "sedang_terima_beasiswa_lain": False,
            "punya_sktm": False,
            "aktif_organisasi": True,
            "punya_sertifikat_prestasi": False,
            "bersedia_ikatan_dinas": False,
            "punya_proposal_penelitian": True,
            "ringkasan_proposal": "Implementasi nilai Pancasila dan tata kelola ekonomi kerakyatan",
            "draf_esai": "tata nilai pancasila penelitian tesis",
        })
        self.assertEqual(r_s2.status_code, 200)
        hasil_s2 = {x["nama_beasiswa"]: x for x in r_s2.json()["hasil"]}
        self.assertTrue(hasil_s2["Beasiswa Yayasan Dana Darma Pancasila (DDP)"]["detail_evaluasi"]["proposal_ok"])
        self.assertFalse(hasil_s2["Dexa Award Science Scholarship (DASS)"]["detail_evaluasi"]["proposal_ok"])
        ddp_det = hasil_s2["Beasiswa Yayasan Dana Darma Pancasila (DDP)"]["detail_evaluasi"]
        self.assertIn("pancasila", ddp_det["kata_kunci_cocok"])
        self.assertTrue(len(ddp_det["kata_kunci_saran"]) >= 1)
        self.assertIn(ddp_det["keselarasan_tema"], ("Sangat Selaras", "Cukup Selaras", "Perlu Penguatan Tema"))

    def test_sync_default_beasiswa_upgrades_legacy_7_row_db(self):
        legacy_engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=legacy_engine)
        LegacySession = sessionmaker(autocommit=False, autoflush=False, bind=legacy_engine)
        legacy_db = LegacySession()
        try:
            for item in main.DATA_BEASISWA_DEFAULT[:6]:
                legacy_db.add(Beasiswa(**{**item, "wajib_esai": True, "untuk_mahasiswa_aktif": True}))
            legacy_db.add(Beasiswa(
                nama="Beasiswa Tanoto Foundation",
                penyelenggara="Tanoto Foundation",
                min_ipk=3.25,
                min_semester=1,
                max_semester=2,
                prodi_diizinkan="S1 Mitra",
                nominal_bantuan="UKT",
                periode="Selama studi",
            ))
            legacy_db.commit()

            main.sync_default_beasiswa_non_destructive(legacy_db)
            rows = {r.nama: r for r in legacy_db.query(Beasiswa).all()}
            self.assertEqual(len(rows), len(main.DATA_BEASISWA_DEFAULT) + 1)
            self.assertIn("BRILiaN Scholarship Program (BSP)", rows)
            self.assertIn("Beasiswa Yayasan Dana Darma Pancasila (DDP)", rows)
            self.assertIn("Dexa Award Science Scholarship (DASS)", rows)
            self.assertIn("CIMB ASEAN Scholarship", rows)
            self.assertTrue(rows["BRILiaN Scholarship Program (BSP)"].wajib_ikatan_dinas)
            self.assertTrue(rows["Beasiswa Yayasan Dana Darma Pancasila (DDP)"].wajib_proposal_penelitian)
            self.assertFalse(rows["Beasiswa Djarum Plus"].wajib_esai)
            self.assertFalse(rows["Beasiswa Tanoto Foundation"].untuk_mahasiswa_aktif)
        finally:
            legacy_db.close()
            legacy_engine.dispose()

    def test_llm_evaluator_supports_groq_gemini_and_ollama_fallback(self):
        from unittest.mock import patch, MagicMock
        import llm_evaluator

        self.assertIn("masih kosong", llm_evaluator.evaluasi_esai_ollama("   ", "GenBI"))

        # 1) Tanpa LLM_API_KEY -> panggil Ollama lokal
        mock_ollama = MagicMock(status_code=200)
        mock_ollama.json.return_value = {"response": "Ulasan Ollama lokal."}
        with patch.dict(os.environ, {"LLM_API_KEY": "", "LLM_PROVIDER": "", "LLM_MODEL": "", "LLM_API_URL": ""}, clear=False):
            with patch.object(llm_evaluator.requests, "post", return_value=mock_ollama) as post_mock:
                out = llm_evaluator.evaluasi_esai_ollama("Esai motivasi sosial.", "GenBI")
                self.assertEqual(out, "Ulasan Ollama lokal.")
                self.assertIn("11434/api/generate", post_mock.call_args.args[0])

        # 2) Groq API via .env
        mock_groq = MagicMock(status_code=200)
        mock_groq.json.return_value = {"choices": [{"message": {"content": "Ulasan Groq cloud."}}]}
        with patch.dict(os.environ, {"LLM_PROVIDER": "groq", "LLM_API_KEY": "gsk_dummy_test", "LLM_MODEL": ""}, clear=False):
            with patch.object(llm_evaluator.requests, "post", return_value=mock_groq) as post_mock:
                out = llm_evaluator.evaluasi_esai_ollama("Esai inovasi digital.", "BRILiaN")
                self.assertEqual(out, "Ulasan Groq cloud.")
                self.assertEqual(post_mock.call_args.args[0], llm_evaluator.DEFAULT_GROQ_URL)
                self.assertEqual(post_mock.call_args.kwargs["headers"]["Authorization"], "Bearer gsk_dummy_test")

        # 3) Gemini auto-detect (AIza...) atau LLM_PROVIDER=gemini
        mock_gemini = MagicMock(status_code=200)
        mock_gemini.json.return_value = {"candidates": [{"content": {"parts": [{"text": "Ulasan Gemini cloud."}]}}]}
        with patch.dict(os.environ, {"LLM_PROVIDER": "", "LLM_API_KEY": "AIzaDummyKeyForUnitTest", "LLM_MODEL": ""}, clear=False):
            with patch.object(llm_evaluator.requests, "post", return_value=mock_gemini) as post_mock:
                out = llm_evaluator.evaluasi_esai_ollama("Esai prestasi nasional.", "Beasiswa Unggulan")
                self.assertEqual(out, "Ulasan Gemini cloud.")
                self.assertIn("generativelanguage.googleapis.com", post_mock.call_args.args[0])
                self.assertEqual(post_mock.call_args.kwargs["headers"]["x-goog-api-key"], "AIzaDummyKeyForUnitTest")

        # 4) Kegagalan koneksi tetap fallback aman tanpa melempar exception
        with patch.dict(os.environ, {"LLM_PROVIDER": "groq", "LLM_API_KEY": "gsk_dummy_test"}, clear=False):
            with patch.object(llm_evaluator.requests, "post", side_effect=RuntimeError("network down")):
                out = llm_evaluator.evaluasi_esai_ollama("Esai uji fallback.", "KSE")
                self.assertIn("tidak tersedia", out.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
