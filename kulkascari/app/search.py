"""Model B1 (TF-IDF), M1 (BM25 berbobot + filter), M2 (M1 + rasio bahan)."""
import json, math, os, re
from collections import Counter, defaultdict
from .data import TURUNAN
from .text import tokens

BOBOT = {"bahan": 3.0, "judul": 2.0, "cara": 1.5, "langkah": 0.5}
ABAIKAN = {"air", "garam", "gula", "minyak"}
K1, B, ALPHA = 1.5, 0.75, 0.4

def beda_satu(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    return a[i+1:] == b[i+1:] or a[i:] == b[i+1:] or a[i+1:] == b[i:]

def urai(q):
    """Pisahkan negasi SEBELUM kata umum dibuang."""
    q = q.lower()
    pola = r"\b(?:tanpa|tidak|gak|ga|jangan)\s+(?:pakai\s+)?([a-z]+)"
    pantang = [{"telor": "telur", "pedes": "pedas", "cabe": "pedas", "cabai": "pedas"}.get(x, x)
               for x in re.findall(pola, q)]
    return tokens(re.sub(pola, " ", q)), pantang

class Mesin:
    def __init__(self, path=None):
        path = path or os.getenv("DATA", "data/resep_v1.json")
        with open(path, encoding="utf-8") as f:
            self.resep = json.load(f)
        self.tf, self.tfb1, self.kunci, self.bahan = [], [], [], set()
        for r in self.resep:
            field = {"bahan": " ".join(r["bahan_inti"]).split(), "judul": tokens(r["judul"]),
                     "cara": tokens(" ".join(r["cara"])), "langkah": tokens(" ".join(r["langkah"]))}
            tf = Counter()
            for nama, kata in field.items():
                for k in kata:
                    tf[k] += BOBOT[nama]
            self.tf.append(tf)
            self.tfb1.append(Counter(tokens(" ".join([r["judul"], *r["bahan_asli"], *r["langkah"]]), sinonim=False)))
            self.kunci.append(set(field["bahan"] + field["judul"] + field["cara"]))
            self.bahan.update(field["bahan"])
        self.n = len(self.resep)
        self.df = Counter(k for t in self.tf for k in t)
        self.dfb1 = Counter(k for t in self.tfb1 for k in t)
        self.posting = defaultdict(set)
        for i, t in enumerate(self.tf):
            for k in t:
                self.posting[k].add(i)
        self.panjang = [sum(t.values()) for t in self.tf]
        self.rata = sum(self.panjang) / self.n

    def koreksi(self, k):
        if k in self.df or len(k) < 4:
            return k
        calon = [v for v in self.df if beda_satu(k, v)]
        return max(calon, key=self.df.get) if calon else k

    def b1(self, q):
        kata = tokens(q, sinonim=False)
        skor = []
        for i, t in enumerate(self.tfb1):
            norm = math.sqrt(sum(v * v for v in t.values())) or 1
            s = sum(t[k] * math.log(self.n / self.dfb1[k]) for k in kata if k in t) / norm
            if s > 0:
                skor.append((s, i))
        return sorted(skor, reverse=True)

    def cari(self, q, model="M2", alpha=ALPHA):
        kata, pantang = urai(q)
        if model == "B1":
            ids = self.b1(q)
            return ids, kata, pantang
        kata = list(dict.fromkeys(self.koreksi(k) for k in kata))
        calon = set().union(*(self.posting.get(k, set()) for k in kata)) if kata else set()
        skor = {}
        for i in calon:
            r = self.resep[i]
            if not self.kunci[i].intersection(kata) or self.langgar(r, pantang):
                continue
            s = 0
            for k in kata:
                f = self.tf[i].get(k, 0)
                if f:
                    idf = math.log(1 + (self.n - self.df[k] + .5) / (self.df[k] + .5))
                    s += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * self.panjang[i] / self.rata))
            skor[i] = s
        if model == "M2" and self.bahan.intersection(kata) and skor:
            maks = max(skor.values())
            for i in skor:
                punya, kurang = self.cocok(self.resep[i], kata)
                rasio = len(punya) / max(1, len(punya) + len(kurang))
                skor[i] = (1 - alpha) * skor[i] / maks + alpha * rasio
        return sorted(((s, i) for i, s in skor.items() if s > 0), reverse=True), kata, pantang

    def langgar(self, r, pantang):
        teks = " ".join([r["judul"], *r["bahan_asli"], *r["langkah"]]).lower()
        return any(p in r["pantangan"] or any(re.search(rf"\b{re.escape(k)}", teks)
                   for k in TURUNAN.get(p, p).split() if k != "kecap") for p in pantang)

    def cocok(self, r, kata):
        punya, kurang = [], []
        for asli, inti in zip([b for b in r["bahan_asli"] if tokens(b)], r["bahan_inti"]):
            t = set(inti.split())
            if t & set(kata):
                punya.append(asli)
            elif not t & ABAIKAN:
                kurang.append(asli)
        return punya, kurang

    def hasil(self, q, model="M2", mulai=0, jumlah=5):
        urut, kata, pantang = self.cari(q, model)
        item = []
        for s, i in urut[mulai:mulai + jumlah]:
            r = self.resep[i]
            punya, kurang = self.cocok(r, kata)
            item.append({**{k: r[k] for k in ("id", "judul", "url", "langkah")},
                         "skor": round(s, 3), "punya": punya, "kurang": kurang})
        return {"total": len(urut), "chip": kata, "pantangan": pantang, "hasil": item}
