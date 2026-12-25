"""1) python evaluate.py pool  2) isi kolom nilai 0/1/2 di qrels.csv  3) python evaluate.py skor"""
import csv, math, sys, time
from app.search import Mesin

KUERI = ["telur tahu kecap","ayam kunyit serai","tempe cabe hijau","mie instan telur",
 "nasi goreng tanpa udang","lauk ayam tanpa santan","sup hangat tidak pedas","camilan tanpa telur",
 "menu sahur cepat hemat anak kos","masakan kuah hangat pas hujan","lauk simpel bekal kantor","masakan tumis praktis buat malam",
 "bamer baput telor kecap","tahu gereng kecap","ganti oli motor","reset password wifi"]
LUAR = KUERI[-2:]
m = Mesin()
def top(q, model, k):
    return [m.resep[i] for _, i in m.cari(q, model)[0][:k]]

if sys.argv[1:] == ["pool"]:
    with open("qrels.csv", "x", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["kueri", "id", "judul", "bahan", "nilai"])
        for q in KUERI:
            gab = {r["id"]: r for md in ("B1", "M1", "M2") for r in top(q, md, 10)}
            for i, r in sorted(gab.items()):
                w.writerow([q, i, r["judul"], "; ".join(r["bahan_asli"]), ""])
else:
    nilai = {(b["kueri"], b["id"]): int(b["nilai"]) for b in csv.DictReader(open("qrels.csv", encoding="utf-8")) if b["nilai"]}
    dcg = lambda g: sum((2**x - 1) / math.log2(i + 2) for i, x in enumerate(g))
    for md in ("B1", "M1", "M2"):
        jum, bocor, tampil, belum, t0 = [0, 0, 0, 0], 0, 0, 0, time.time()
        uji = [q for q in KUERI if q not in LUAR]
        for q in uji:
            res = top(q, md, 5)
            belum += sum((q, r["id"]) not in nilai for r in res)
            g = [nilai.get((q, r["id"]), 0) for r in res]
            semua = sorted((v for (k, _), v in nilai.items() if k == q), reverse=True)
            rel = sum(v > 0 for v in semua)
            jum[0] += sum(x > 0 for x in g) / 5
            jum[1] += sum(x > 0 for x in g) / rel if rel else 0
            jum[2] += dcg(g) / dcg(semua[:5]) if rel else 0
            jum[3] += next((1 / (i + 1) for i, x in enumerate(g) if x > 0), 0)
            pantang = m.cari(q, "M2")[2]
            if pantang:
                tampil += len(res); bocor += sum(m.langgar(r, pantang) for r in res)
        p, r, n, mrr = (x / len(uji) for x in jum)
        kosong = sum(not top(q, md, 1) for q in LUAR)
        print(f"{md}: P@5={p:.3f} R@5={r:.3f} nDCG@5={n:.3f} MRR={mrr:.3f} bocor={bocor/max(1,tampil):.1%} "
              f"kosong={kosong}/2 waktu={(time.time()-t0)/len(uji):.3f}s belum_dinilai={belum}")
