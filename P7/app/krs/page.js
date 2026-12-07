"use client";

import { useState } from "react";
import Link from "next/link";
import { BATAS_SKS, useKrs } from "../../components/KrsContext";

export default function HalamanKrs() {
  const {
    daftarMatkul,
    diambil,
    memuat,
    galat,
    totalSks,
    toggleAmbil,
    tambahMatkul,
  } = useKrs();

  const [kode, setKode] = useState("");
  const [nama, setNama] = useState("");
  const [sks, setSks] = useState("3");
  const [kesalahan, setKesalahan] = useState({});

  function validasi() {
    const err = {};
    const kodeRapi = kode.trim().toUpperCase();
    const namaRapi = nama.trim();
    const nilaiSks = Number(sks);

    if (!/^IF\d{2}-\d{5}$/.test(kodeRapi)) {
      err.kode = "Kode harus berpola IF00-00000 (contoh: IF25-22014)";
    } else if (daftarMatkul.some((m) => m.kode === kodeRapi)) {
      err.kode = "Kode mata kuliah sudah ada";
    }

    if (namaRapi.length < 3) {
      err.nama = "Nama mata kuliah minimal 3 karakter";
    }

    if (!Number.isInteger(nilaiSks) || nilaiSks < 1 || nilaiSks > 6) {
      err.sks = "SKS harus bilangan bulat antara 1 sampai 6";
    }

    return err;
  }

  function handleSubmit(e) {
    e.preventDefault();
    const err = validasi();
    setKesalahan(err);
    if (Object.keys(err).length > 0) {
      return;
    }

    tambahMatkul({
      kode: kode.trim().toUpperCase(),
      nama: nama.trim(),
      sks: Number(sks),
    });
    setKode("");
    setNama("");
    setSks("3");
    setKesalahan({});
  }

  return (
    <main>
      <h1>Daftar Mata Kuliah KRS</h1>

      {memuat && <p>Memuat mata kuliah...</p>}
      {galat && <p role="alert">{galat}</p>}

      {!memuat && !galat && (
        <table>
          <thead>
            <tr>
              <th>Kode</th>
              <th>Nama</th>
              <th>SKS</th>
              <th>Status</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            {daftarMatkul.map((m) => {
              const sudahDiambil = diambil.includes(m.kode);
              const disabled = !sudahDiambil && totalSks + m.sks > BATAS_SKS;
              return (
                <tr key={m.kode}>
                  <td>{m.kode}</td>
                  <td>
                    <Link href={`/matkul/${m.kode}`}>{m.nama}</Link>
                  </td>
                  <td>{m.sks}</td>
                  <td>{sudahDiambil ? "Diambil" : "Belum diambil"}</td>
                  <td>
                    <button
                      type="button"
                      onClick={() => toggleAmbil(m)}
                      disabled={disabled}
                    >
                      {sudahDiambil ? "Batal ambil" : "Ambil"}
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}

      <h2>Tambah Mata Kuliah</h2>
      <form onSubmit={handleSubmit} noValidate>
        <div>
          <label htmlFor="kode">Kode Mata Kuliah</label>
          <input
            id="kode"
            type="text"
            value={kode}
            placeholder="IF25-22015"
            onChange={(e) => setKode(e.target.value)}
          />
          {kesalahan.kode && <span role="alert">{kesalahan.kode}</span>}
        </div>

        <div>
          <label htmlFor="nama">Nama Mata Kuliah</label>
          <input
            id="nama"
            type="text"
            value={nama}
            placeholder="Pemrograman Lanjut"
            onChange={(e) => setNama(e.target.value)}
          />
          {kesalahan.nama && <span role="alert">{kesalahan.nama}</span>}
        </div>

        <div>
          <label htmlFor="sks">SKS</label>
          <input
            id="sks"
            type="number"
            min="1"
            max="6"
            value={sks}
            onChange={(e) => setSks(e.target.value)}
          />
          {kesalahan.sks && <span role="alert">{kesalahan.sks}</span>}
        </div>

        <div>
          <button type="submit">Tambah mata kuliah</button>
        </div>
      </form>
    </main>
  );
}
