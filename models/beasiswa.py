from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean
from database import Base

class Beasiswa(Base):
    __tablename__ = "beasiswa"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    nama = Column(String(100), nullable=False)
    penyelenggara = Column(String(100), nullable=False)
    min_ipk = Column(Numeric(3, 2), nullable=False)
    min_semester = Column(Integer, nullable=False)
    max_semester = Column(Integer, nullable=False)
    max_penghasilan_ortu = Column(Integer, nullable=True)
    prodi_diizinkan = Column(Text, nullable=False)
    wajib_esai = Column(Boolean, nullable=False, default=True)
    untuk_mahasiswa_aktif = Column(Boolean, nullable=False, default=True)
    keywords_esai = Column(Text, nullable=True, default="")
    nominal_bantuan = Column(String(100), nullable=False)
    periode = Column(String(50), nullable=False)

