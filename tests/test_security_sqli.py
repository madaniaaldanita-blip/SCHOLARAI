import sys
import unittest
from pathlib import Path
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import main  # noqa: E402
from services.auth_service import create_session_token  # noqa: E402
from database import SessionLocal  # noqa: E402
from models.user import User  # noqa: E402
from models.riwayat import RiwayatSimulasi  # noqa: E402


class DefensiveSQLiAndInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_cm = TestClient(main.app)
        cls.client = cls.client_cm.__enter__()

        db = SessionLocal()
        try:
            admin = db.query(User).filter(User.role == "admin").first()
            mhs = db.query(User).filter(User.role == "mahasiswa", User.is_verified.is_(True)).first()
            cls.admin_token = create_session_token(admin.id, admin.username, admin.role) if admin else ""
            cls.mhs_token = create_session_token(mhs.id, mhs.username, mhs.role) if mhs else ""
        finally:
            db.close()

    @classmethod
    def tearDownClass(cls):
        cls.client_cm.__exit__(None, None, None)

    def test_login_handles_special_sql_chars_safely(self):
        inputs = ["' OR '1'='1", "admin'--", '"; DROP TABLE users; --', "user\\test%"]
        for sample in inputs:
            res = self.client.post("/api/auth/login", json={"username": sample, "password": "x"})
            self.assertEqual(res.status_code, 401, f"Expected 401 for {sample}, got {res.status_code}")

    def test_register_and_forgot_reject_special_chars_as_invalid_email(self):
        samples = ["' OR 1=1 --", "test'@gmail.com; --", "user\"@example.com"]
        for sample in samples:
            r_reg = self.client.post("/api/auth/register", json={
                "nama_lengkap": "Uji Karakter",
                "email": sample,
                "password": "password123",
                "confirm_password": "password123"
            })
            self.assertEqual(r_reg.status_code, 400, f"Register should return 400 for {sample}")

            r_fg = self.client.post("/api/auth/forgot-password", json={"email": sample})
            self.assertIn(r_fg.status_code, (400, 404), f"Forgot should return 400/404 for {sample}")

    def test_admin_search_escapes_wildcards_and_special_chars(self):
        if not self.admin_token:
            self.skipTest("Admin user not available")
        headers = {"Authorization": f"Bearer {self.admin_token}"}

        # Wildcard '%' literal should not match all scholarships
        res_pct = self.client.get("/api/admin/beasiswa?q=%25", headers=headers)
        self.assertEqual(res_pct.status_code, 200)
        self.assertEqual(res_pct.json()["total"], 0)

        # Special SQL punctuation should return 200 with 0 matches (never 500)
        for sample in ["'", '"; --', "Djarum' OR '1'='1"]:
            res = self.client.get("/api/admin/beasiswa", params={"q": sample}, headers=headers)
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.json()["total"], 0)

    def test_simulasi_requires_auth_and_handles_special_chars(self):
        res_guest = self.client.post("/api/simulasi-rekomendasi", json={
            "nama": "Tamu", "nim": "001", "ipk": 3.5, "semester": 4,
            "prodi": "D3 Teknik Informatika", "penghasilan_ortu": 3000000, "draf_esai": ""
        })
        self.assertEqual(res_guest.status_code, 401)

        if not self.mhs_token:
            self.skipTest("Verified mahasiswa user not available")

        res_auth = self.client.post(
            "/api/simulasi-rekomendasi",
            headers={"Authorization": f"Bearer {self.mhs_token}"},
            json={
                "nama": "Uji ' ; --",
                "nim": "3.34.24.0.12",
                "ipk": 3.5,
                "semester": 4,
                "prodi": "S1 'Teknik'; --",
                "penghasilan_ortu": 3000000,
                "draf_esai": "Esai dengan karakter ' \" ; -- % _"
            }
        )
        self.assertEqual(res_auth.status_code, 200)
        data = res_auth.json()
        self.assertGreater(len(data.get("hasil", [])), 0)

        sim_id = data.get("simulasi_id")
        if sim_id:
            db = SessionLocal()
            try:
                db.query(RiwayatSimulasi).filter(RiwayatSimulasi.id == sim_id).delete(synchronize_session=False)
                db.commit()
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
