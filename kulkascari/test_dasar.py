from app.data import bangun
from app.search import Mesin
bangun("data/contoh", "data/contoh.json")
m = Mesin("data/contoh.json")
judul = lambda q: [r["judul"] for r in m.hasil(q)["hasil"]]
assert judul("") == [] and judul("ganti oli motor") == []
assert not any("Terasi" in j for j in judul("nasi goreng tanpa udang"))
assert not any("Santan" in j for j in judul("ayam tanpa santan"))
assert "Tahu" in judul("tahu gereng kecap")[0]
print("semua tes lolos")
