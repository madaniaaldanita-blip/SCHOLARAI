import os
import re
import logging
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from urllib.parse import urlparse, urlunparse

# Memuat konfigurasi .env
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:@localhost/db_simulasi_beasiswa")
sqlite_fallback_url = f"sqlite:///{Path(__file__).resolve().parent}/scholarai.db"

Base = declarative_base()

def get_engine():
    # Jika menggunakan MySQL, periksa ketersediaan server dan auto-create DB
    if DATABASE_URL.startswith("mysql"):
        try:
            parsed = urlparse(DATABASE_URL)
            db_name = parsed.path.lstrip("/") or "db_simulasi_beasiswa"
            if not re.fullmatch(r"[A-Za-z0-9_]+", db_name):
                raise ValueError(f"Nama database tidak valid: {db_name}")
            server_url = urlunparse((parsed.scheme, parsed.netloc, "", "", "", ""))

            # Ping server & auto-create DB (lewati jika user cloud tidak punya izin CREATE DATABASE)
            try:
                temp_engine = create_engine(
                    server_url,
                    pool_pre_ping=True,
                    connect_args={"connect_timeout": 3}
                )
                with temp_engine.connect() as conn:
                    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"))
                    conn.commit()
                temp_engine.dispose()
            except Exception:
                pass

            # Koneksi ke DB MySQL utama (dukung SSL otomatis untuk cloud MySQL jika perlu)
            connect_args = {"connect_timeout": 5}
            if parsed.hostname and parsed.hostname not in ("localhost", "127.0.0.1"):
                connect_args["ssl"] = {}
            db_engine = create_engine(
                DATABASE_URL,
                pool_pre_ping=True,
                connect_args=connect_args
            )
            with db_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print(f"[SCHOLARAI] Terhubung ke MySQL Database: {db_name}")
            return db_engine
        except Exception as e:
            print(f"[SCHOLARAI] MySQL tidak aktif atau tidak dapat dijangkau ({e}). Beralih otomatis ke SQLite.")
            return create_engine(sqlite_fallback_url, connect_args={"check_same_thread": False})

    return create_engine(DATABASE_URL)

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
