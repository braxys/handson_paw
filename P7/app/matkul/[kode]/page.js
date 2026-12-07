"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { BATAS_SKS, useKrs } from "../../../components/KrsContext";

export default function DetailMatkul() {
  const { kode } = useParams();
  const { daftarMatkul, diambil, memuat, galat, totalSks, toggleAmbil } =
    useKrs();

  if (memuat) {
    return (
      <main>
        <p>Memuat mata kuliah...</p>
      </main>
    );
  }

  if (galat) {
    return (
      <main>
        <p role="alert">{galat}</p>
        <Link href="/">Kembali ke beranda</Link>
      </main>
    );
  }

  const matkul = daftarMatkul.find((m) => m.kode === kode);

  if (!matkul) {
    return (
      <main>
        <h1>Mata kuliah tidak ditemukan</h1>
        <p>Kode {kode} tidak tersedia.</p>
        <Link href="/">Kembali ke beranda</Link>
      </main>
    );
  }

  const sudahDiambil = diambil.includes(matkul.kode);
  const disabled = !sudahDiambil && totalSks + matkul.sks > BATAS_SKS;

  return (
    <main>
      <h1>{matkul.nama}</h1>
      <p>Kode: {matkul.kode}</p>
      <p>SKS: {matkul.sks}</p>
      {disabled && <p role="alert">Batas SKS tercapai</p>}
      <p>
        <button
          type="button"
          onClick={() => toggleAmbil(matkul)}
          disabled={disabled}
        >
          {sudahDiambil ? "Batal ambil" : "Ambil mata kuliah"}
        </button>
      </p>
      <Link href="/">Kembali ke beranda</Link>
    </main>
  );
}
