"""Preprocessing: sama untuk resep dan kueri."""
import re
from functools import lru_cache
try:
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
    _stemmer = StemmerFactory().create_stemmer()
except ImportError:
    _stemmer = None

SINONIM = {"bamer": "bawang merah", "baput": "bawang putih", "telor": "telur",
           "cabe": "cabai", "sereh": "serai", "laos": "lengkuas"}
STOP = set("yg yang dan atau di ke dari untuk tuk dgn dengan sdm sdt gr gram kg ml liter buah butir siung batang lembar ruas secukupnya sedikit aku saya cuma ada menu masakan masak resep lauk buat pas anak kos ganti".split())

@lru_cache(maxsize=100_000)
def stem(w):
    return _stemmer.stem(w) if _stemmer else w

def tokens(teks, sinonim=True, stop=True):
    hasil = []
    for w in re.findall(r"[a-z]+", teks.lower()):
        for k in (SINONIM.get(w, w) if sinonim else w).split():
            if not (stop and k in STOP):
                hasil.append(stem(k) if stop else k)
    return hasil
