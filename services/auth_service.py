import os
import time
import json
import base64
import hmac
import hashlib
import secrets
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from fastapi import Request, HTTPException, status, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from database import get_db
from models.user import User

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
load_dotenv()

SECRET_KEY_VALUE = os.getenv("SECRET_KEY")
if not SECRET_KEY_VALUE:
    raise RuntimeError("SECRET_KEY belum dikonfigurasi di file .env")
SECRET_KEY = SECRET_KEY_VALUE.encode("utf-8")

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
    return f"{salt}${hashed}"

def verify_password(plain_password: str, stored_hash: str) -> bool:
    try:
        salt, hashed = stored_hash.split("$", 1)
        test_hash = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
        return hmac.compare_digest(hashed, test_hash)
    except Exception:
        return False

def create_session_token(user_id: int, username: str, role: str, expires_hours: int = 24) -> str:
    payload = {
        "user_id": user_id,
        "username": username,
        "role": role,
        "exp": int(time.time()) + (expires_hours * 3600)
    }
    raw_json = json.dumps(payload, separators=(",", ":"))
    b64_payload = base64.urlsafe_b64encode(raw_json.encode("utf-8")).decode("utf-8").rstrip("=")
    signature = hmac.new(SECRET_KEY, b64_payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{b64_payload}.{signature}"

def verify_session_token(token: str) -> Optional[dict]:
    if not token or "." not in token:
        return None
    try:
        b64_payload, signature = token.split(".", 1)
        expected_sig = hmac.new(SECRET_KEY, b64_payload.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected_sig):
            return None
        
        # Padding
        padded = b64_payload + "=" * (-len(b64_payload) % 4)
        raw_json = base64.urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8")
        payload = json.loads(raw_json)
        
        if payload.get("exp", 0) < time.time():
            return None
        if payload.get("purpose") == "reset_password":
            return None
        return payload
    except Exception:
        return None


def create_reset_token(user_id: int, email: str, expires_minutes: int = 10) -> str:
    payload = {
        "user_id": user_id,
        "email": email,
        "purpose": "reset_password",
        "exp": int(time.time()) + (expires_minutes * 60)
    }
    raw_json = json.dumps(payload, separators=(",", ":"))
    b64_payload = base64.urlsafe_b64encode(raw_json.encode("utf-8")).decode("utf-8").rstrip("=")
    signature = hmac.new(SECRET_KEY, b64_payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{b64_payload}.{signature}"


def verify_reset_token(token: str) -> Optional[dict]:
    if not token or "." not in token:
        return None
    try:
        b64_payload, signature = token.split(".", 1)
        expected_sig = hmac.new(SECRET_KEY, b64_payload.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected_sig):
            return None
        padded = b64_payload + "=" * (-len(b64_payload) % 4)
        raw_json = base64.urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8")
        payload = json.loads(raw_json)
        if payload.get("purpose") != "reset_password" or payload.get("exp", 0) < time.time():
            return None
        return payload
    except Exception:
        return None

def get_current_user_optional(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    # Prioritaskan header Authorization (Bearer token)
    auth_header = request.headers.get("Authorization")
    token = None
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ", 1)[1].strip()
        
    # Fallback ke cookie browser
    if not token:
        token = request.cookies.get("scholarai_token")
            
    if not token:
        return None
        
    payload = verify_session_token(token)
    if not payload:
        return None
        
    user = db.query(User).filter(User.id == payload.get("user_id")).first()
    return user

def require_auth(request: Request, db: Session = Depends(get_db)) -> User:
    user = get_current_user_optional(request, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Silakan login terlebih dahulu.")
    return user

def require_role(required_role: str):
    def role_checker(user: User = Depends(require_auth)) -> User:
        if user.role != required_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Akses ditolak: role tidak sesuai.")
        return user
    return role_checker
