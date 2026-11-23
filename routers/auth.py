import re
import hmac
import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services.auth_service import (
    hash_password,
    verify_password,
    create_session_token,
    require_auth
)
from services.email_service import send_otp_email

router = APIRouter(prefix="/api/auth", tags=["Autentikasi"])

ALLOWED_MAHASISWA_DOMAIN = "@mhs.polines.ac.id"
NIM_DIGITS_IN_EMAIL_REGEX = re.compile(r"(\d{8})")
OTP_EXPIRE_MINUTES = 10


class LoginRequest(BaseModel):
    username: str  # Email Polines (@mhs.polines.ac.id / @polines.ac.id) atau username/NIM
    password: str


class RegisterMahasiswaRequest(BaseModel):
    nama_lengkap: str
    email: str  # Wajib @mhs.polines.ac.id (contoh: salma.33424021@mhs.polines.ac.id)
    password: str
    confirm_password: Optional[str] = None


class VerifyOtpRequest(BaseModel):
    email: str
    otp_code: str


class ResendOtpRequest(BaseModel):
    email: str


def _generate_otp() -> str:
    return f"{secrets.randbelow(900000) + 100000}"


def _extract_nim_from_email(email: str) -> Optional[str]:
    """Ekstrak format NIM Polines (contoh: 33424021 -> 3.34.24.0.21) jika terdapat 8 digit angka pada email."""
    local_part = email.split("@", 1)[0]
    match = NIM_DIGITS_IN_EMAIL_REGEX.search(local_part)
    if not match:
        return None
    d = match.group(1)
    return f"{d[0]}.{d[1:3]}.{d[3:5]}.{d[5]}.{d[6:8]}"


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "nama_lengkap": user.nama_lengkap,
        "role": user.role,
        "email": user.email,
        "nim": user.nim or "",
        "ipk": float(user.ipk) if user.ipk else 0.0,
        "semester": user.semester or 0,
        "prodi": user.prodi or "",
        "penghasilan_ortu": user.penghasilan_ortu or 0,
        "is_verified": bool(user.is_verified),
    }


def _validate_mahasiswa_email(email: str) -> str:
    clean_email = email.strip().lower()
    if "@" not in clean_email or not clean_email.endswith(ALLOWED_MAHASISWA_DOMAIN):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pendaftaran khusus mahasiswa Polines: gunakan email resmi @mhs.polines.ac.id (contoh: salma.33424021@mhs.polines.ac.id)."
        )
    local_part = clean_email.split("@", 1)[0]
    if not local_part or " " in local_part:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format alamat email Polines tidak valid."
        )
    return clean_email


@router.post("/login")
def login(req: LoginRequest, response: Response, db: Session = Depends(get_db)):
    identifier = req.username.strip()
    identifier_lower = identifier.lower()

    # Satu pintu login: menerima Email Polines (@mhs.polines.ac.id / @polines.ac.id) atau username/NIM
    user = db.query(User).filter(
        (func.lower(User.email) == identifier_lower) | (User.username == identifier)
    ).first()

    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email Polines atau password salah."
        )

    if not user.is_verified:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "detail": "Akun belum diverifikasi. Silakan masukkan kode OTP yang dikirim ke email @mhs.polines.ac.id Anda.",
                "requires_otp": True,
                "email": user.email,
            }
        )

    token = create_session_token(user.id, user.username, user.role)
    response.set_cookie(
        key="scholarai_token",
        value=token,
        httponly=True,
        max_age=86400,
        path="/",
        samesite="lax"
    )

    return {
        "success": True,
        "message": f"Selamat datang, {user.nama_lengkap}!",
        "token": token,
        "user": _serialize_user(user)
    }


@router.post("/register")
def register(req: RegisterMahasiswaRequest, db: Session = Depends(get_db)):
    clean_nama = req.nama_lengkap.strip()
    clean_email = _validate_mahasiswa_email(req.email)

    if len(clean_nama) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nama lengkap minimal 3 karakter."
        )
    if len(req.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password minimal 6 karakter."
        )
    if req.confirm_password is not None and req.password != req.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Konfirmasi password tidak cocok dengan password akun."
        )

    extracted_nim = _extract_nim_from_email(clean_email)
    existing_by_email = db.query(User).filter(func.lower(User.email) == clean_email).first()

    otp_code = _generate_otp()
    otp_expires = datetime.utcnow() + timedelta(minutes=OTP_EXPIRE_MINUTES)

    # Jika akun dengan email sama sudah dibuat tapi BELUM diverifikasi OTP, perbarui & kirim ulang OTP
    if existing_by_email and not existing_by_email.is_verified:
        existing_by_email.nama_lengkap = clean_nama
        existing_by_email.password_hash = hash_password(req.password)
        if extracted_nim:
            existing_by_email.nim = extracted_nim
        existing_by_email.otp_code = otp_code
        existing_by_email.otp_expires_at = otp_expires
        db.commit()
        delivery = send_otp_email(clean_email, clean_nama, otp_code, OTP_EXPIRE_MINUTES)
        return {
            "success": True,
            "requires_otp": True,
            "email": clean_email,
            "delivery_mode": delivery["mode"],
            "dev_otp": otp_code if delivery["mode"] == "dev_fallback" else None,
            "message": f"Kode OTP baru telah dibuat untuk {clean_email}. Silakan verifikasi akun Anda."
        }

    if existing_by_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email Polines tersebut sudah terdaftar. Silakan langsung masuk di tab Masuk Akun."
        )

    new_user = User(
        username=clean_email,
        nama_lengkap=clean_nama,
        email=clean_email,
        password_hash=hash_password(req.password),
        role="mahasiswa",
        is_verified=False,
        otp_code=otp_code,
        otp_expires_at=otp_expires,
        nim=extracted_nim,
        ipk=0.00,
        semester=0,
        prodi="",
        penghasilan_ortu=0
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    delivery = send_otp_email(clean_email, clean_nama, otp_code, OTP_EXPIRE_MINUTES)

    return {
        "success": True,
        "requires_otp": True,
        "email": clean_email,
        "delivery_mode": delivery["mode"],
        "dev_otp": otp_code if delivery["mode"] == "dev_fallback" else None,
        "message": (
            f"Kode OTP 6 digit telah dikirim ke {clean_email}."
            if delivery["mode"] == "smtp"
            else f"Registrasi berhasil! Masukkan kode OTP verifikasi untuk mengaktifkan akun {clean_email}."
        )
    }


@router.post("/verify-otp")
def verify_otp(req: VerifyOtpRequest, response: Response, db: Session = Depends(get_db)):
    clean_email = req.email.strip().lower()
    clean_otp = req.otp_code.strip()

    user = db.query(User).filter(func.lower(User.email) == clean_email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Akun dengan email tersebut tidak ditemukan."
        )

    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Akun sudah terverifikasi. Silakan langsung login."
        )

    if not user.otp_code or not user.otp_expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kode OTP tidak tersedia. Silakan kirim ulang kode OTP."
        )

    if datetime.utcnow() > user.otp_expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kode OTP sudah kedaluwarsa. Silakan klik Kirim Ulang OTP."
        )

    if not hmac.compare_digest(user.otp_code, clean_otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kode OTP salah. Periksa kembali 6 digit kode Anda."
        )

    user.is_verified = True
    user.otp_code = None
    user.otp_expires_at = None
    db.commit()
    db.refresh(user)

    token = create_session_token(user.id, user.username, user.role)
    response.set_cookie(
        key="scholarai_token",
        value=token,
        httponly=True,
        max_age=86400,
        path="/",
        samesite="lax"
    )

    return {
        "success": True,
        "message": f"Verifikasi email berhasil! Selamat datang, {user.nama_lengkap}.",
        "token": token,
        "user": _serialize_user(user)
    }


@router.post("/resend-otp")
def resend_otp(req: ResendOtpRequest, db: Session = Depends(get_db)):
    clean_email = req.email.strip().lower()
    user = db.query(User).filter(func.lower(User.email) == clean_email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Akun dengan email tersebut tidak ditemukan."
        )
    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Akun sudah terverifikasi. Silakan login."
        )

    otp_code = _generate_otp()
    user.otp_code = otp_code
    user.otp_expires_at = datetime.utcnow() + timedelta(minutes=OTP_EXPIRE_MINUTES)
    db.commit()

    delivery = send_otp_email(user.email, user.nama_lengkap, otp_code, OTP_EXPIRE_MINUTES)
    return {
        "success": True,
        "email": user.email,
        "delivery_mode": delivery["mode"],
        "dev_otp": otp_code if delivery["mode"] == "dev_fallback" else None,
        "message": f"Kode OTP baru berhasil dikirim untuk {user.email}."
    }


@router.get("/me")
def me(current_user: User = Depends(require_auth)):
    return {
        "authenticated": True,
        "user": _serialize_user(current_user),
        **_serialize_user(current_user)
    }


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="scholarai_token", path="/")
    return {"success": True, "message": "Berhasil logout."}
