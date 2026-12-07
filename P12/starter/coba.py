from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Matkul

with Session(engine) as db:
    q = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
    for m in db.scalars(q):
        print(m.kode, "-", m.nama, "-", m.sks, "sks")

KODE_BARU = "IF25-41031"

with Session(engine) as db:
    ada = db.scalar(select(Matkul).where(Matkul.kode == KODE_BARU))
    if ada is None:
        db.add(Matkul(kode=KODE_BARU, nama="Kapita Selekta", sks=3))
        db.commit()
        print("DITAMBAHKAN:", KODE_BARU, "Kapita Selekta")
    else:
        print("SUDAH ADA:", ada.kode, "-", ada.nama, "-", ada.sks, "sks")