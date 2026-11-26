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

        # D4 non-TI (IPK 3.35, smt 4) harus lolos BCA (PTN 3.30) & Djarum (tanpa esai 100% rule-based)
        r_d4 = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa D4 Akuntansi",
            "nim": "4.41.24.0.01",
            "ipk": 3.35,
            "semester": 4,
            "prodi": "D4 Akuntansi Manajerial",
            "penghasilan_ortu": 3500000,
            "draf_esai": "",
        })
        self.assertEqual(r_d4.status_code, 200)
        hasil_d4 = {x["nama_beasiswa"]: x for x in r_d4.json()["hasil"]}
        self.assertFalse(hasil_d4["Beasiswa Djarum Plus"]["wajib_esai"])
        self.assertEqual(hasil_d4["Beasiswa Djarum Plus"]["score_hybrid"], 100.0)
        self.assertEqual(hasil_d4["Beasiswa BCA Finance"]["score_hybrid"], 100.0)
        self.assertTrue(hasil_d4["Beasiswa Bank Indonesia (GenBI)"]["wajib_esai"])
        self.assertTrue(hasil_d4["Beasiswa Karya Salemba Empat (KSE)"]["wajib_esai"])

        # D3 mahasiswa hanya lolos prodi untuk GenBI, tidak lolos prodi untuk Djarum/BCA/KSE/Unggulan
        r_d3 = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Mahasiswa D3 Akuntansi",
            "nim": "3.41.24.0.01",
            "ipk": 3.60,
            "semester": 4,
            "prodi": "D3 Akuntansi",
            "penghasilan_ortu": 3500000,
            "draf_esai": "",
        })
        self.assertEqual(r_d3.status_code, 200)
        hasil_d3 = {x["nama_beasiswa"]: x for x in r_d3.json()["hasil"]}
        self.assertTrue(hasil_d3["Beasiswa Bank Indonesia (GenBI)"]["detail_evaluasi"]["prodi_ok"])
        self.assertFalse(hasil_d3["Beasiswa Djarum Plus"]["detail_evaluasi"]["prodi_ok"])
        self.assertFalse(hasil_d3["Beasiswa BCA Finance"]["detail_evaluasi"]["prodi_ok"])
        self.assertFalse(hasil_d3["Beasiswa Karya Salemba Empat (KSE)"]["detail_evaluasi"]["prodi_ok"])
        self.assertFalse(hasil_d3["Beasiswa Unggulan"]["detail_evaluasi"]["prodi_ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
