from fastapi import FastAPI

app = FastAPI(title="API KRS")

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}

DATA = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

@app.get("/matkul")
def daftar(sks: int | None = None, batas: int = 13):
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)