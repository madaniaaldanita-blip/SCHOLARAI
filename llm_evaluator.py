import requests

def evaluasi_esai_ollama(draf_esai: str, nama_beasiswa: str) -> str:
    """Mengirim draf esai ke Ollama Qwen 2.5 untuk mendapatkan umpan balik perbaikan"""
    if not draf_esai.strip():
        return "Draf esai masih kosong. Silakan tulis draf esai Anda untuk mendapatkan masukan."
        
    prompt = f"""
    Bertindaklah sebagai reviewer beasiswa profesional.
    Evaluasi draf esai mahasiswa berikut untuk pendaftaran '{nama_beasiswa}':
    
    Esai Mahasiswa:
    "{draf_esai}"
    
    Berikan umpan balik singkat dalam 2-3 kalimat yang mencakup:
    1. Kekuatan utama dari esai ini.
    2. Saran perbaikan spesifik agar lebih relevan dengan {nama_beasiswa}.
    """
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5",
                "prompt": prompt,
                "stream": False
            },
            timeout=15
        )
        if response.status_code == 200:
            return response.json().get("response", "Gagal mendapatkan respon dari AI.")
        return "Model Ollama tidak merespons."
    except Exception as e:
        return "Fitur evaluasi AI offline. Pastikan Ollama 'qwen2.5' sedang berjalan di background."
