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
    matched_keywords: Optional[List[str]] = None,
    missing_keywords: Optional[List[str]] = None,
) -> str:
    kw_text = ", ".join([k.strip() for k in (keywords_esai or []) if k.strip()])
    matched_text = ", ".join([k.strip() for k in (matched_keywords or []) if k.strip()])
    missing_text = ", ".join([k.strip() for k in (missing_keywords or []) if k.strip()])
    has_esai = bool((draf_esai or "").strip())
    has_proposal = bool(wajib_proposal and (ringkasan_proposal or "").strip())

    parts = [
        "Bertindaklah sebagai reviewer beasiswa profesional.",
        f"Evaluasi berkas pendaftaran untuk beasiswa '{nama_beasiswa}'.",
    ]
    if kw_text:
        parts.append(f"Kata kunci / fokus resmi beasiswa: {kw_text}.")
    if has_esai and matched_text:
        parts.append(f"Tema yang sudah terdeteksi TF-IDF Sastrawi di esai: {matched_text}.")
    if has_esai and missing_text:
        parts.append(f"Fokus tema resmi yang belum muncul di esai (prioritas penguatan): {missing_text}.")

    if has_esai:
        parts.append(f'\nDraf Esai Mahasiswa:\n"{draf_esai.strip()}"')
        parts.append(
            "\nBerikan evaluasi esai dengan format 3 bagian terstruktur berikut (ringkas, jelas, dan langsung pada inti):\n"
            "Sudah Baik: Sebutkan bagian atau kalimat dari esai yang sudah kuat dan relevan.\n"
            "Bagian yang Perlu Diubah: Kutip langsung kalimat/bagian asli dari esai mahasiswa yang masih lemah atau belum menyentuh fokus beasiswa.\n"
            "Saran Kalimat Pengganti: Berikan kalimat perbaikan yang siap pakai (dan bila relevan, sisipkan fokus tema resmi yang belum muncul) agar mahasiswa dapat langsung mengganti bagian tersebut."
        )

    if has_proposal:
        parts.append(f'\nJudul / Tema Proposal Mahasiswa:\n"{ringkasan_proposal.strip()}"')
        parts.append(
            "\nTambahkan 1 bagian evaluasi judul/tema proposal:\n"
            "Kesesuaian Tema Proposal: Jelaskan secara langsung bagaimana keselarasan judul/tema proposal mahasiswa terhadap syarat tema resmi beasiswa tersebut (tanpa menulis label perlu atau tidak perlu perbaikan)."
        )

    return "\n".join(parts)


def _offline_tfidf_feedback(
    nama_beasiswa: str,
    has_esai: bool,
    has_proposal: bool,
    matched_keywords: Optional[List[str]] = None,
    missing_keywords: Optional[List[str]] = None,
) -> str:
    """Fallback terstruktur berbasis analisis kata kunci TF-IDF Sastrawi saat layanan AI eksternal tidak tersedia."""
    matched = [k.strip() for k in (matched_keywords or []) if k and k.strip()]
    missing = [k.strip() for k in (missing_keywords or []) if k and k.strip()]
    lines = [f"Ulasan AI cloud sedang tidak tersedia — ringkasan evaluasi tema TF-IDF Sastrawi untuk {nama_beasiswa}:"]
    if has_esai:
        lines.append(
            f"Sudah Baik: Esai Anda sudah memuat fokus {', '.join(matched)}."
            if matched
            else "Sudah Baik: Draf esai sudah terisi dan siap dipertajam dengan kata kunci resmi beasiswa."
        )
        lines.append(
            f"Bagian yang Perlu Diubah: Draf esai belum menyinggung topik {', '.join(missing[:4])}."
            if missing
            else "Bagian yang Perlu Diubah: Pertajam contoh pengalaman konkret dan dampak kontribusi Anda."
        )
        lines.append(
            f"Saran Kalimat Pengganti: \"Melalui pengalaman saya di bidang {', '.join(missing[:3])}, saya berkomitmen memberikan dampak nyata bersama {nama_beasiswa}.\""
            if missing
            else f"Saran Kalimat Pengganti: Tambahkan indikator capaian terukur yang selaras dengan visi {nama_beasiswa}."
        )
    if has_proposal:
        lines.append(
            f"Kesesuaian Tema Proposal: Ringkasan proposal Anda sudah dicek terhadap syarat tema resmi {nama_beasiswa}; pastikan kata kunci riset utama tercantum jelas pada judul."
        )
    return "\n".join(lines)


def _call_gemini(prompt: str, api_key: str, model: str, custom_url: str) -> str:
    url = custom_url or f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    res = requests.post(
        url,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=25,
    )
    if res.status_code != 200:
        return ""
    candidates = res.json().get("candidates") or []
    parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
    return (parts[0].get("text") or "").strip() if parts else ""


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
        return ""
    choices = res.json().get("choices") or []
    return (choices[0].get("message") or {}).get("content", "").strip() if choices else ""


def _call_ollama(prompt: str, model: str, url: str) -> str:
    res = requests.post(
        url,
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=30,
    )
    if res.status_code == 200:
        return (res.json().get("response") or "").strip()
    return ""


def evaluasi_esai_ollama(
    draf_esai: str,
    nama_beasiswa: str,
    keywords_esai: Optional[List[str]] = None,
    ringkasan_proposal: str = "",
    wajib_proposal: bool = False,
    matched_keywords: Optional[List[str]] = None,
    missing_keywords: Optional[List[str]] = None,
) -> str:
    """Evaluasi draf esai & tema proposal melalui API LLM Cloud (Groq/Gemini via .env) atau fallback TF-IDF/Ollama lokal."""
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
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
    )
    api_key = os.getenv("LLM_API_KEY", "").strip()
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()
    custom_model = os.getenv("LLM_MODEL", "").strip()
    custom_url = os.getenv("LLM_API_URL", "").strip()

    try:
        if api_key and provider != "ollama":
            selected = provider or ("gemini" if api_key.startswith(("AIza", "AQ.")) else "groq")
            if selected == "gemini":
                out = _call_gemini(prompt, api_key, custom_model or DEFAULT_GEMINI_MODEL, custom_url)
            else:
                out = _call_openai_compatible(
                    prompt,
                    api_key,
                    custom_model or DEFAULT_GROQ_MODEL,
                    custom_url or DEFAULT_GROQ_URL,
                )
            if out:
                return out
            return _offline_tfidf_feedback(nama_beasiswa, has_esai, has_proposal, matched_keywords, missing_keywords)

        out = _call_ollama(
            prompt,
            custom_model or DEFAULT_OLLAMA_MODEL,
            custom_url or DEFAULT_OLLAMA_URL,
        )
        if out:
            return out
        return _offline_tfidf_feedback(nama_beasiswa, has_esai, has_proposal, matched_keywords, missing_keywords)
    except Exception:
        return _offline_tfidf_feedback(nama_beasiswa, has_esai, has_proposal, matched_keywords, missing_keywords)
