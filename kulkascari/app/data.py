"""Gabung dan bersihkan CSV menjadi data/resep_v1.json."""
import csv, glob, hashlib, json, re, sys
from pathlib import Path
from .text import tokens

csv.field_size_limit(10**7)
TURUNAN = {"udang": "udang ebi terasi petis", "ikan": "ikan teri terasi petis kecap ikan",
           "santan": "santan kara", "telur": "telur telor mayones mayonaise",
           "pedas": "cabai cabe rawit lada merica sambal", "kacang": "kacang"}
CARA = "goreng tumis rebus kukus bakar panggang sup soto kuah rice cooker".split()

def ada(kata, teks):
    return re.search(rf"\b{re.escape(kata)}", teks) is not None

def pecah(s):
    return [x.strip() for x in re.split(r"--|\n", s or "") if x.strip() and not x.strip().endswith(":")]

def bersihkan(baris):
    judul = (baris.get("Title") or "").strip()
    bahan, langkah = pecah(baris.get("Ingredients")), pecah(baris.get("Steps"))
    if not (judul and bahan and langkah):
        return None
    inti = [" ".join(tokens(b)) for b in bahan]
    inti = [b for b in inti if b]
    semua = " ".join([judul, *bahan, *langkah]).lower()
    url = (baris.get("URL") or "").strip()
    kunci = url + judul.lower() + "|".join(sorted(inti))
    return {"id": "R" + hashlib.sha1(kunci.encode()).hexdigest()[:8], "judul": judul,
            "bahan_asli": bahan, "bahan_inti": inti, "langkah": langkah,
            "cara": [c for c in CARA if ada(c, semua)],
            "pantangan": [p for p, kata in TURUNAN.items()
                          if any(ada(k, semua) for k in kata.split() if " " not in k)],
            "url": url}

def bangun(folder="data/raw", keluaran="data/resep_v1.json"):
    unik, total = {}, 0
    for f in sorted(glob.glob(f"{folder}/*.csv")):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            for baris in csv.DictReader(fh):
                total += 1
                r = bersihkan(baris)
                if r:
                    unik.setdefault((r["judul"].lower(), tuple(sorted(r["bahan_inti"]))), r)
    if not unik:
        sys.exit(f"Tidak ada CSV yang terbaca di {folder}")
    Path(keluaran).write_text(json.dumps(list(unik.values()), ensure_ascii=False), encoding="utf-8")
    print(f"{total} baris mentah -> {len(unik)} resep unik")

if __name__ == "__main__":
    bangun(*sys.argv[1:])
