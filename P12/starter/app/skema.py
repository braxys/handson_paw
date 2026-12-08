from pydantic import BaseModel, ConfigDict, Field

class KategoriIn(BaseModel):
    nama: str = Field(min_length=1, max_length=50)

class KategoriOut(KategoriIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class TanamanIn(BaseModel):
    judul: str = Field(min_length=1, max_length=100)
    kategori_id: int
    nama_latin: str = Field(min_length=1, max_length=100)
    frekuensi_siram: str = Field(min_length=1, max_length=50)
    kebutuhan_cahaya: str = Field(pattern=r"^(Rendah|Sedang|Tinggi)$")

class TanamanOut(TanamanIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class SaranIn(BaseModel):
    judul: str = Field(min_length=1, max_length=100)
    nama_latin: str = Field(min_length=1, max_length=100)

class SaranOut(BaseModel):
    kategori_id: int
    kategori: str
    yakin: float
    perlu_dipilih_manual: bool