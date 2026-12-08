from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import ai
from .database import get_db
from .models import Kategori, Matkul, Tanaman
from .skema import KategoriIn, KategoriOut, SaranIn, SaranOut, TanamanIn, TanamanOut

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)

class MatkulOut(MatkulIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

DB = Annotated[Session, Depends(get_db)]

@app.get("/matkul", response_model=list[MatkulOut])
def daftar(db: DB):
    return db.scalars(select(Matkul)).all()

@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah(m: MatkulIn, db: DB):
    baru = Matkul(**m.model_dump())
    db.add(baru)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Kode mata kuliah sudah ada")
    db.refresh(baru)
    return baru

@app.get("/kategori", response_model=list[KategoriOut])
def daftar_kategori(db: DB):
    return db.scalars(select(Kategori).order_by(Kategori.nama)).all()

@app.post("/kategori", response_model=KategoriOut, status_code=201)
def tambah_kategori(k: KategoriIn, db: DB):
    baru = Kategori(**k.model_dump())
    db.add(baru)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Nama kategori sudah ada")
    db.refresh(baru)
    return baru

@app.put("/kategori/{kategori_id}", response_model=KategoriOut)
def ubah_kategori(kategori_id: int, k: KategoriIn, db: DB):
    kategori = db.get(Kategori, kategori_id)
    if kategori is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    kategori.nama = k.nama
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Nama kategori sudah ada")
    db.refresh(kategori)
    return kategori

@app.delete("/kategori/{kategori_id}", status_code=204)
def hapus_kategori(kategori_id: int, db: DB):
    kategori = db.get(Kategori, kategori_id)
    if kategori is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    dipakai = db.scalar(
        select(func.count()).select_from(Tanaman).where(Tanaman.kategori_id == kategori_id)
    )
    if dipakai:
        raise HTTPException(409, "Kategori masih dipakai tanaman")
    db.delete(kategori)
    db.commit()

@app.get("/tanaman", response_model=list[TanamanOut])
def daftar_tanaman(db: DB, kategori_id: int | None = None):
    q = select(Tanaman).order_by(Tanaman.judul)
    if kategori_id is not None:
        q = q.where(Tanaman.kategori_id == kategori_id)
    return db.scalars(q).all()

@app.get("/tanaman/{tanaman_id}", response_model=TanamanOut)
def detail_tanaman(tanaman_id: int, db: DB):
    tanaman = db.get(Tanaman, tanaman_id)
    if tanaman is None:
        raise HTTPException(404, "Tanaman tidak ditemukan")
    return tanaman

@app.post("/tanaman", response_model=TanamanOut, status_code=201)
def tambah_tanaman(t: TanamanIn, db: DB):
    if db.get(Kategori, t.kategori_id) is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    baru = Tanaman(**t.model_dump())
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return baru

@app.put("/tanaman/{tanaman_id}", response_model=TanamanOut)
def ubah_tanaman(tanaman_id: int, t: TanamanIn, db: DB):
    tanaman = db.get(Tanaman, tanaman_id)
    if tanaman is None:
        raise HTTPException(404, "Tanaman tidak ditemukan")
    if db.get(Kategori, t.kategori_id) is None:
        raise HTTPException(404, "Kategori tidak ditemukan")
    for kunci, nilai in t.model_dump().items():
        setattr(tanaman, kunci, nilai)
    db.commit()
    db.refresh(tanaman)
    return tanaman

@app.delete("/tanaman/{tanaman_id}", status_code=204)
def hapus_tanaman(tanaman_id: int, db: DB):
    tanaman = db.get(Tanaman, tanaman_id)
    if tanaman is None:
        raise HTTPException(404, "Tanaman tidak ditemukan")
    db.delete(tanaman)
    db.commit()

@app.post("/saran-kategori", response_model=SaranOut)
async def saran_kategori(m: SaranIn, db: DB):
    """Saran kategori dari layanan AI. Hasilnya saran, bukan keputusan."""
    daftar = list(db.scalars(select(Kategori.nama).order_by(Kategori.nama)).all())
    if not daftar:
        raise HTTPException(503, "Belum ada kategori di database")

    try:
        saran = await ai.saran_kategori(m.judul, m.nama_latin, daftar)
    except httpx.HTTPError:
        raise HTTPException(502, "Layanan AI tidak dapat dihubungi")
    except ValueError as e:
        raise HTTPException(502, str(e))

    kategori = db.scalar(select(Kategori).where(Kategori.nama == saran.kategori))
    if kategori is None:
        raise HTTPException(502, "Kategori saran tidak ada di database")

    return SaranOut(
        kategori_id=kategori.id,
        kategori=saran.kategori,
        yakin=saran.yakin,
        perlu_dipilih_manual=saran.yakin < ai.AMBANG,
    )