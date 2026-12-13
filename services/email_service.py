import html
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
load_dotenv()


def send_otp_email(
    to_email: str,
    nama_lengkap: str,
    otp_code: str,
    expires_minutes: int = 10,
    purpose: str = "register"
) -> Dict[str, Any]:
    """
    Mengirim kode OTP 6 digit ke email Polines melalui SMTP.
    purpose: "register" (aktivasi akun) atau "reset_password" (lupa password).
    Jika konfigurasi SMTP belum diisi di .env, otomatis menggunakan mode fallback lokal.
    """
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587").strip() or "587")
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    smtp_from = os.getenv("SMTP_FROM", smtp_user or "noreply@polines.ac.id").strip()

    is_reset = purpose == "reset_password"
    label_log = "RESET PASSWORD" if is_reset else "OTP"

    if not smtp_host or not smtp_user or not smtp_pass:
        print(
            f"[SCHOLARAI {label_log} - MODE LOKAL] Tujuan: {to_email} ({nama_lengkap}) | "
            f"Kode OTP: {otp_code} (berlaku {expires_minutes} menit)",
            flush=True,
        )
        return {
            "sent": False,
            "mode": "dev_fallback",
            "detail": "SMTP belum dikonfigurasi di .env; OTP ditampilkan dalam mode simulasi lokal."
        }

    msg = EmailMessage()
    msg["Subject"] = (
        f"[SCHOLARAI] Kode Reset Password: {otp_code}"
        if is_reset
        else f"[SCHOLARAI] Kode Verifikasi OTP: {otp_code}"
    )
    msg["From"] = f"SCHOLARAI <{smtp_from}>"
    msg["To"] = to_email

    subtitle = (
        "Permintaan Reset Password Akun SCHOLARAI"
        if is_reset
        else "Verifikasi Akun Mahasiswa SCHOLARAI"
    )
    intro_text = (
        "Kami menerima permintaan untuk mereset password akun SCHOLARAI Anda. "
        "Masukkan kode OTP berikut pada form Reset Password di web SCHOLARAI:"
        if is_reset
        else "Gunakan kode OTP berikut untuk mengaktifkan akun mahasiswa SCHOLARAI Anda:"
    )
    ignore_text = (
        "Abaikan email ini jika Anda tidak meminta reset password."
        if is_reset
        else "Abaikan email ini jika Anda tidak merasa mendaftar."
    )

    plain_body = (
        f"Halo {nama_lengkap},\n\n"
        f"{intro_text}\n\n"
        f"    {otp_code}\n\n"
        f"Kode ini berlaku selama {expires_minutes} menit. Jangan bagikan kode ini kepada siapa pun.\n"
        f"{ignore_text}\n\n"
        f"Salam,\n"
        f"Tim SCHOLARAI"
    )
    html_body = f"""
    <div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 520px; margin: auto; border: 1px solid #e2e8f0; border-radius: 16px; overflow: hidden;">
      <div style="background: #002D62; color: #ffffff; padding: 20px 24px;">
        <h2 style="margin: 0; font-size: 18px;">SCHOLAR<span style="color: #FDB813;">AI</span></h2>
        <p style="margin: 4px 0 0; font-size: 12px; color: #cbd5e1;">{subtitle}</p>
      </div>
      <div style="padding: 24px; color: #0f172a; font-size: 14px; line-height: 1.6;">
        <p>Halo <strong>{html.escape(nama_lengkap)}</strong>,</p>
        <p>{intro_text}</p>
        <div style="text-align: center; margin: 22px 0;">
          <span style="display: inline-block; font-size: 28px; font-weight: 800; letter-spacing: 8px; padding: 12px 24px; background: #f8fafc; border: 2px dashed #002D62; border-radius: 12px; color: #002D62;">
            {otp_code}
          </span>
        </div>
        <p style="font-size: 12px; color: #475569;">Kode ini berlaku selama <strong>{expires_minutes} menit</strong>. {ignore_text}</p>
      </div>
    </div>
    """

    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")

    try:
        if smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10) as server:
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        print(f"[SCHOLARAI {label_log} - SMTP] Kode OTP berhasil dikirim ke {to_email}", flush=True)
        return {"sent": True, "mode": "smtp", "detail": f"Kode OTP dikirim ke {to_email}."}
    except Exception as e:
        print(f"[SCHOLARAI {label_log} - SMTP GAGAL] ({e}) Fallback lokal untuk {to_email} | Kode OTP: {otp_code}", flush=True)
        return {
            "sent": False,
            "mode": "dev_fallback",
            "detail": f"Pengiriman SMTP gagal ({e}); beralih ke mode simulasi lokal."
        }
