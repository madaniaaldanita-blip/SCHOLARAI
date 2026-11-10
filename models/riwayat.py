from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, ForeignKey, func
from database import Base

class RiwayatSimulasi(Base):
    __tablename__ = "riwayat_simulasi"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, nullable=True, index=True)
    nama = Column(String(100), nullable=False)
    nim = Column(String(30), nullable=False, index=True)
    ipk = Column(Numeric(3, 2), nullable=False)
    semester = Column(Integer, nullable=False)
    prodi = Column(String(100), nullable=False)
    penghasilan_ortu = Column(Integer, nullable=False)
    draf_esai = Column(Text, nullable=True)
    top_rekomendasi = Column(String(100), nullable=False)
    top_score_hybrid = Column(Numeric(5, 2), nullable=False)
    top_status = Column(String(50), nullable=False)
    hasil_lengkap_json = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
