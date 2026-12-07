"use client";

import KartuMatkul from "../components/KartuMatkul";
import { BATAS_SKS, useKrs } from "../components/KrsContext";

export default function Beranda() {
  const { daftarMatkul, diambil, memuat, galat, totalSks, toggleAmbil } =
    useKrs();

  const adaYangTerblokir = daftarMatkul.some(
    (m) => !diambil.includes(m.kode) && totalSks + m.sks > BATAS_SKS
  );
  const batasTercapai = totalSks >= BATAS_SKS || adaYangTerblokir;

  return (
    <main>
      <h1>Mata kuliah</h1>
      <p>
        Total SKS: <strong>{totalSks}</strong> / {BATAS_SKS}
      </p>

      {memuat && <p>Memuat mata kuliah...</p>}
      {galat && <p role="alert">{galat}</p>}
      {batasTercapai && <p role="alert">Batas SKS tercapai</p>}

      {!memuat &&
        !galat &&
        daftarMatkul.map((m) => {
          const sudahDiambil = diambil.includes(m.kode);
          const disabled = !sudahDiambil && totalSks + m.sks > BATAS_SKS;
          return (
            <KartuMatkul
              key={m.kode}
              kode={m.kode}
              nama={m.nama}
              sks={m.sks}
              sudahDiambil={sudahDiambil}
              disabled={disabled}
              onAmbil={() => toggleAmbil(m)}
            />
          );
        })}
    </main>
  );
}
