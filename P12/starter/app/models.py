from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class Matkul(Base):
    __tablename__ = "matkul"
    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True)
    nama: Mapped[str]
    sks: Mapped[int]
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)

class Kategori(Base):
    __tablename__ = "kategori"
    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(50), unique=True)
    tanaman: Mapped[list["Tanaman"]] = relationship(back_populates="kategori")

class Tanaman(Base):
    __tablename__ = "tanaman"
    __table_args__ = (
        CheckConstraint(
            "kebutuhan_cahaya IN ('Rendah', 'Sedang', 'Tinggi')",
            name="tanaman_cahaya_check",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    judul: Mapped[str] = mapped_column(String(100))
    nama_latin: Mapped[str] = mapped_column(String(100))
    frekuensi_siram: Mapped[str] = mapped_column(String(50))
    kebutuhan_cahaya: Mapped[str] = mapped_column(String(20))
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id", ondelete="RESTRICT"))
    kategori: Mapped["Kategori"] = relationship(back_populates="tanaman")
