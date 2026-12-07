"""Skrip seed: isi tabel kategori dan tanaman dengan data koleksi UTS.

Jalankan dari folder starter:
    python seed_tanaman.py
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Kategori, Tanaman

KATEGORI = ["Daun Hias", "Bunga", "Merambat", "Sukulen"]

TANAMAN = [
    ("Monstera", "Daun Hias", "Monstera deliciosa", "1x seminggu", "Tinggi"),
    ("Lidah Mertua", "Daun Hias", "Dracaena trifasciata", "1x setiap 1-2 minggu", "Rendah"),
    ("Sirih Gading", "Merambat", "Epipremnum aureum", "1x seminggu", "Sedang"),
    ("Peace Lily", "Bunga", "Spathiphyllum wallisii", "1-2x seminggu", "Sedang"),
    ("Aglaonema", "Daun Hias", "Aglaonema commutatum", "1x seminggu", "Rendah"),
    ("Melati", "Bunga", "Jasminum sambac", "2-3x seminggu", "Tinggi"),
    ("Philodendron Heartleaf", "Merambat", "Philodendron hederaceum", "1x seminggu", "Sedang"),
    ("Karet Kebo", "Daun Hias", "Ficus elastica", "1x seminggu", "Tinggi"),
    ("Bougenville", "Bunga", "Bougainvillea spectabilis", "2-3x seminggu", "Tinggi"),
    ("Lidah Buaya", "Sukulen", "Aloe vera", "1x setiap 2-3 minggu", "Tinggi"),
]


def main() -> None:
    with Session(engine) as db:
        for nama in KATEGORI:
            if db.scalar(select(Kategori).where(Kategori.nama == nama)) is None:
                db.add(Kategori(nama=nama))
        db.commit()

        id_kategori = {k.nama: k.id for k in db.scalars(select(Kategori))}

        for judul, kategori, latin, siram, cahaya in TANAMAN:
            if db.scalar(select(Tanaman).where(Tanaman.judul == judul)) is None:
                db.add(
                    Tanaman(
                        judul=judul,
                        kategori_id=id_kategori[kategori],
                        nama_latin=latin,
                        frekuensi_siram=siram,
                        kebutuhan_cahaya=cahaya,
                    )
                )
        db.commit()

        jumlah_kategori = len(db.scalars(select(Kategori)).all())
        jumlah_tanaman = len(db.scalars(select(Tanaman)).all())

    print(f"kategori: {jumlah_kategori} baris")
    print(f"tanaman : {jumlah_tanaman} baris")


if __name__ == "__main__":
    main()
