import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
import requests

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)
load_dotenv()

DEFAULT_GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
DEFAULT_OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_OLLAMA_MODEL = "qwen2.5"


def _build_prompt(
    draf_esai: str,
    nama_beasiswa: str,
    keywords_esai: Optional[List[str]] = None,
    ringkasan_proposal: str = "",
    wajib_proposal: bool = False,
) -> str:
    kw_text = ", ".join([k.strip() for k in (keywords_esai or []) if k.strip()])
    has_esai = bool((draf_esai or "").strip())
    has_proposal = bool(wajib_proposal and (ringkasan_proposal or "").strip())

    parts = [
        "Bertindaklah sebagai reviewer beasiswa profesional.",
        f"Evaluasi berkas pendaftaran untuk beasiswa '{nama_beasiswa}'.",
    ]
    if kw_text:
        parts.append(f"Kata kunci / fokus resmi beasiswa: {kw_text}.")

    if has_esai:
        parts.append(f'\nDraf Esai Mahasiswa:\n"{draf_esai.strip()}"')
        parts.append(
            "\nBerikan evaluasi esai dengan format 3 bagian terstruktur berikut (ringkas, jelas, dan langsung pada inti):\n"
            "Sudah Baik: Sebutkan bagian atau kalimat dari esai yang sudah kuat dan relevan.\n"
            "Bagian yang Perlu Diubah: Kutip langsung kalimat/bagian asli dari esai mahasiswa yang masih lemah atau belum menyentuh fokus beasiswa.\n"
            "Saran Kalimat Pengganti: Berikan kalimat perbaikan yang siap pakai agar mahasiswa dapat langsung mengganti bagian tersebut."
        )

    if has_proposal:
        parts.append(f'\nJudul / Tema Proposal Mahasiswa:\n"{ringkasan_proposal.strip()}"')
        parts.append(
            "\nTambahkan 1 bagian evaluasi judul/tema proposal:\n"
            "Kesesuaian Tema Proposal: Jelaskan secara langsung bagaimana keselarasan judul/tema proposal mahasiswa terhadap syarat tema resmi beasiswa tersebut (tanpa menulis label perlu atau tidak perlu perbaikan)."
        )

    return "\n".join(parts)


def _call_gemini(prompt: str, api_key: str, model: str, custom_url: str) -> str:
    url = custom_url or f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    res = requests.post(
        url,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=25,
    )
    if res.status_code != 200:
        return "Layanan evaluasi AI (Gemini) sedang sibuk atau API Key belum valid."
    candidates = res.json().get("candidates") or []
    parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
    text = (parts[0].get("text") or "").strip() if parts else ""
    return text or "Gagal mendapatkan respon dari AI."


def _call_openai_compatible(prompt: str, api_key: str, model: str, url: str) -> str:
    res = requests.post(
        url,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.4,
        },
        timeout=25,
    )
    if res.status_code != 200:
        return "Layanan evaluasi AI Cloud sedang sibuk atau API Key belum valid."
    choices = res.json().get("choices") or []
    msg = (choices[0].get("message") or {}).get("content", "").strip() if choices else ""
    return msg or "Gagal mendapatkan respon dari AI."


def _call_ollama(prompt: str, model: str, url: str) -> str:
    res = requests.post(
        url,
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=30,
    )
    if res.status_code == 200:
        return res.json().get("response", "Gagal mendapatkan respon dari AI.")
    return "Model Ollama tidak merespons."


def evaluasi_esai_ollama(
    draf_esai: str,
    nama_beasiswa: str,
    keywords_esai: Optional[List[str]] = None,
    ringkasan_proposal: str = "",
    wajib_proposal: bool = False,
) -> str:
    """Evaluasi draf esai & tema proposal melalui API LLM Cloud (Groq/Gemini via .env) atau fallback ke Ollama lokal."""
    has_esai = bool((draf_esai or "").strip())
    has_proposal = bool(wajib_proposal and (ringkasan_proposal or "").strip())
    if not has_esai and not has_proposal:
        return "Draf esai masih kosong. Silakan tulis draf esai Anda untuk mendapatkan masukan."

    prompt = _build_prompt(
        draf_esai,
        nama_beasiswa,
        keywords_esai=keywords_esai,
        ringkasan_proposal=ringkasan_proposal,
        wajib_proposal=wajib_proposal,
    )
    api_key = os.getenv("LLM_API_KEY", "").strip()
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()
    custom_model = os.getenv("LLM_MODEL", "").strip()
    custom_url = os.getenv("LLM_API_URL", "").strip()

    try:
        if api_key and provider != "ollama":
            selected = provider or ("gemini" if api_key.startswith(("AIza", "AQ.")) else "groq")
            if selected == "gemini":
                return _call_gemini(prompt, api_key, custom_model or DEFAULT_GEMINI_MODEL, custom_url)
            return _call_openai_compatible(
                prompt,
                api_key,
                custom_model or DEFAULT_GROQ_MODEL,
                custom_url or DEFAULT_GROQ_URL,
            )

        return _call_ollama(
            prompt,
            custom_model or DEFAULT_OLLAMA_MODEL,
            custom_url or DEFAULT_OLLAMA_URL,
        )
    except Exception:
        if api_key and provider != "ollama":
            return "Ulasan AI esai sedang tidak tersedia sementara waktu. Perhitungan skor tetap berjalan normal."
        return "Fitur evaluasi AI offline. Pastikan Ollama 'qwen2.5' sedang berjalan di background."
