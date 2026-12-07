from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/matkul", tags=["matkul"])

class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)

class MatkulOut(MatkulIn):
    id: int

@router.post("", response_model=MatkulOut, status_code=201)
def tambah(m: MatkulIn):
    for item in DATA:
        if item["kode"] == m.kode:
            raise HTTPException(status_code=409,
                                detail="Kode mata kuliah sudah ada")
    baru = {"id": len(DATA) + 1, **m.model_dump()}
    DATA.append(baru)
    return baru

@router.put("/{kode}", response_model=MatkulOut)
def ubah(kode: str, m: MatkulIn):
    for i, item in enumerate(DATA):
        if item["kode"] == kode:
            DATA[i] = {"id": item.get("id", i + 1), **m.model_dump()}
            return DATA[i]
    raise HTTPException(status_code=404,
                        detail="Mata kuliah tidak ditemukan")

@router.delete("/{kode}", status_code=204)
def hapus(kode: str):
    for i, item in enumerate(DATA):
        if item["kode"] == kode:
            DATA.pop(i)
            return
    raise HTTPException(status_code=404,
                        detail="Mata kuliah tidak ditemukan")

DATA = [
    {"id": 1, "kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"id": 2, "kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"id": 3, "kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

@router.get("")
def daftar(sks: int | None = None, batas: int = 13):
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]

@router.get("/{kode}")
def detail(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404,
                        detail="Mata kuliah tidak ditemukan")