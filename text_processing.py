import re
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
