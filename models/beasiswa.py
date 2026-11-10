from sqlalchemy import Column, Integer, String, Text, Numeric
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
    keywords_esai = Column(Text, nullable=False)
    nominal_bantuan = Column(String(100), nullable=False)
    periode = Column(String(50), nullable=False)

