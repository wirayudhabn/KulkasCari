# KulkasCari
    pip install -r requirements.txt
    # salin 8 CSV ke data/raw/
    python -m app.data
    uvicorn app.main:app --reload      # buka http://127.0.0.1:8000
    python test_dasar.py

Coba tanpa data asli: `python -m app.data data/contoh` (resep karangan, hanya untuk uji).

Ringkasan AI (opsional): set environment variable LLM_API_KEY, LLM_BASE_URL, LLM_MODEL.
Tanpa itu muncul checklist otomatis. Saat AI aktif, kueri dan 3 resep teratas dikirim ke penyedia LLM.

Evaluasi: `python evaluate.py pool`, isi kolom nilai di qrels.csv, lalu `python evaluate.py skor`.
