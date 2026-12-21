import re
from typing import List, Optional, Set
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

factory = StopWordRemoverFactory()
stopword_remover = factory.create_stop_word_remover()
stemmer = StemmerFactory().create_stemmer()

def preprocess_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = stopword_remover.remove(text)
    text = stemmer.stem(text)
    return ' '.join(text.split())

def hitung_text_similarity(draf_esai: str, keywords_beasiswa: list) -> float:
    if not draf_esai.strip():
        return 0.0
    
    teks_referensi = " ".join(keywords_beasiswa)
    clean_esai = preprocess_text(draf_esai)
    clean_ref = preprocess_text(teks_referensi)
    
    if not clean_esai:
        return 0.0
        
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform([clean_esai, clean_ref])
    
    sim_score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return float(round(sim_score * 100, 2))


def analisis_kata_kunci_esai(
    draf_esai: str,
    keywords_beasiswa: List[str],
    esai_stems: Optional[Set[str]] = None,
) -> dict:
    """Mendeteksi kata kunci resmi beasiswa yang sudah muncul vs belum muncul berdasarkan stemming Sastrawi."""
    clean_keywords = [k.strip() for k in (keywords_beasiswa or []) if k and k.strip()]
    if not clean_keywords:
        return {"cocok": [], "saran": []}

    has_text = bool((draf_esai or "").strip())
    if not has_text and not esai_stems:
        return {"cocok": [], "saran": clean_keywords}

    stems = esai_stems if esai_stems is not None else set(preprocess_text(draf_esai).split())
    if not stems:
        return {"cocok": [], "saran": clean_keywords}

    cocok: List[str] = []
    saran: List[str] = []
    for kw in clean_keywords:
        kw_stems = preprocess_text(kw).split()
        if kw_stems and all(tok in stems for tok in kw_stems):
            cocok.append(kw)
        else:
            saran.append(kw)

    return {"cocok": cocok, "saran": saran}
