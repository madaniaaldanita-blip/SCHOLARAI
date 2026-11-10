from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from pydantic import BaseModel, EmailStr
from typing import Optional
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services.auth_service import (
    hash_password,
    verify_password,
    create_session_token,
    get_current_user_optional,
    require_auth
)

router = APIRouter(prefix="/api/auth", tags=["Autentikasi"])

class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterMahasiswaRequest(BaseModel):
    username: str  # NIM atau username unik
    nama_lengkap: str
    email: str
    password: str
    nim: Optional[str] = None
    ipk: Optional[float] = 0.00
    semester: Optional[int] = 1
    prodi: Optional[str] = "D3 Teknik Informatika"
    penghasilan_ortu: Optional[int] = 0

@router.post("/login")
def login(req: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == req.username.strip()).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah."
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
        "user": {
            "id": user.id,
            "username": user.username,
            "nama_lengkap": user.nama_lengkap,
            "role": user.role,
            "email": user.email,
            "nim": user.nim or user.username
        }
    }

@router.post("/register")
def register(req: RegisterMahasiswaRequest, response: Response, db: Session = Depends(get_db)):
    # Cek duplikasi username
    if db.query(User).filter(User.username == req.username.strip()).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username/NIM sudah terdaftar."
        )

    # Cek duplikasi email
    if db.query(User).filter(User.email == req.email.strip()).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email sudah terdaftar."
        )

    new_user = User(
        username=req.username.strip(),
        nama_lengkap=req.nama_lengkap.strip(),
        email=req.email.strip(),
        password_hash=hash_password(req.password),
        role="mahasiswa",
        nim=req.nim or req.username.strip(),
        ipk=req.ipk or 0.00,
        semester=req.semester or 1,
        prodi=req.prodi or "D3 Teknik Informatika",
        penghasilan_ortu=req.penghasilan_ortu or 0
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_session_token(new_user.id, new_user.username, new_user.role)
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
        "message": "Registrasi berhasil!",
        "token": token,
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "nama_lengkap": new_user.nama_lengkap,
            "role": new_user.role,
            "email": new_user.email
        }
    }

@router.get("/me")
def me(current_user: User = Depends(require_auth)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "nama_lengkap": current_user.nama_lengkap,
        "email": current_user.email,
        "role": current_user.role,
        "nim": current_user.nim,
        "ipk": float(current_user.ipk) if current_user.ipk else 0.0,
        "semester": current_user.semester,
        "prodi": current_user.prodi,
        "penghasilan_ortu": current_user.penghasilan_ortu
    }

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="scholarai_token", path="/")
    return {"success": True, "message": "Berhasil logout."}
