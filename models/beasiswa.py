from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean
from database import Base

class Beasiswa(Base):
    __tablename__ = "beasiswa"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    nama = Column(String(100), nullable=False)
    penyelenggara = Column(String(100), nullable=False)
    min_ipk = Column(Numeric(3, 2), nullable=False)
    min_ipk_pts = Column(Numeric(3, 2), nullable=True)
    min_semester = Column(Integer, nullable=False)
    max_semester = Column(Integer, nullable=False)
    max_usia = Column(Integer, nullable=True)
    max_penghasilan_ortu = Column(Integer, nullable=True)
    prodi_diizinkan = Column(Text, nullable=False)
    jenis_pt_diizinkan = Column(String(20), nullable=False, default="PTN/PTS")
    wajib_esai = Column(Boolean, nullable=False, default=True)
    untuk_mahasiswa_aktif = Column(Boolean, nullable=False, default=True)
    wajib_bebas_beasiswa = Column(Boolean, nullable=False, default=True)
    wajib_sktm = Column(Boolean, nullable=False, default=False)
    wajib_organisasi = Column(Boolean, nullable=False, default=False)
    wajib_sertifikat_prestasi = Column(Boolean, nullable=False, default=False)
    wajib_ikatan_dinas = Column(Boolean, nullable=False, default=False)
    wajib_proposal_penelitian = Column(Boolean, nullable=False, default=False)
    keywords_esai = Column(Text, nullable=True, default="")
    nominal_bantuan = Column(String(100), nullable=False)
    periode = Column(String(50), nullable=False)

