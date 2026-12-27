from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from .search import Mesin
from .summary import ringkas

app = FastAPI(title="KulkasCari")
mesin = Mesin()

@app.get("/")
def beranda():
    return FileResponse("static/index.html")

@app.get("/favicon.svg")
def favicon():
    return FileResponse("static/favicon.svg", media_type="image/svg+xml")

@app.get("/api/search")
def search(q: str = Query("", max_length=200), mulai: int = Query(0, ge=0), model: str = "M2"):
    return mesin.hasil(q, model, mulai)

@app.get("/api/summary")
def summary(q: str = Query("", max_length=200)):
    top = mesin.hasil(q, jumlah=3)["hasil"]
    return {"ringkasan": ringkas(q, top), "sumber": top}
