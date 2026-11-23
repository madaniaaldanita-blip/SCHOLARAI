from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="mahasiswa")  # 'mahasiswa' atau 'admin'
    is_verified = Column(Boolean, nullable=False, default=True)
    otp_code = Column(String(10), nullable=True)
    otp_expires_at = Column(DateTime, nullable=True)
    nama_lengkap = Column(String(100), nullable=False)
    nim = Column(String(30), nullable=True)
    ipk = Column(Numeric(3, 2), nullable=True, default=0.00)
    semester = Column(Integer, nullable=True, default=1)
    prodi = Column(String(100), nullable=True)
    penghasilan_ortu = Column(Integer, nullable=True, default=0)
    created_at = Column(DateTime, server_default=func.now())
