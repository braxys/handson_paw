"""Layanan AI untuk saran kategori tanaman.

Kunci API hanya dibaca di server dari .env, tidak pernah dikirim ke browser.
Jawaban model selalu divalidasi sebelum dipakai.
"""

import os

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

load_dotenv()

MODE = os.environ.get("LLM_MODE", "tiruan")
BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("LLM_MODEL", "llama3.2")
KUNCI = os.environ.get("LLM_API_KEY", "")

AMBANG = 0.60

SISTEM = """Kamu membantu pengguna katalog tanaman hias memilih kategori.
Balas HANYA JSON dengan bentuk: {"kategori": "...", "yakin": 0.0}
"kategori" harus salah satu dari: {daftar}.
"yakin" adalah angka 0 sampai 1 yang menyatakan keyakinanmu.
Bila nama tanaman tidak dikenal, tetap pilih kategori yang paling mungkin
tetapi beri "yakin" yang rendah. Jangan menambah penjelasan."""


class SaranKategori(BaseModel):
    kategori: str
    yakin: float = Field(ge=0, le=1)


def bangun_sistem(daftar_kategori: list[str]) -> str:
    return SISTEM.replace("{daftar}", ", ".join(daftar_kategori))


async def tanya_llm(sistem: str, isi: str) -> str:
    """Kirim satu percakapan ke layanan LLM, kembalikan isi jawabannya."""
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post(
            f"{BASE}/chat/completions",
            headers={"Authorization": f"Bearer {KUNCI}"},
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": sistem},
                    {"role": "user", "content": isi},
                ],
                "response_format": {"type": "json_object"},
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


async def saran_kategori(
    judul: str, nama_latin: str, daftar_kategori: list[str]
) -> SaranKategori:
    """Minta saran kategori, lalu pastikan hasilnya masuk daftar resmi."""
    if MODE == "tiruan":
        return SaranKategori(kategori=daftar_kategori[0], yakin=0.30)

    isi = f"Judul: {judul}\nNama latin: {nama_latin}"
    mentah = await tanya_llm(bangun_sistem(daftar_kategori), isi)

    try:
        saran = SaranKategori.model_validate_json(mentah)
    except ValidationError as e:
        raise ValueError("Jawaban AI tidak sesuai format") from e

    if saran.kategori not in daftar_kategori:
        raise ValueError("Jawaban AI memakai kategori di luar daftar")

    return saran