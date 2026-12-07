"use client";

import { createContext, useContext, useEffect, useReducer } from "react";

export const BATAS_SKS = 22;

const KrsContext = createContext(null);

const initialState = {
  daftarMatkul: [],
  diambil: [],
  memuat: true,
  galat: "",
};

function krsReducer(state, action) {
  switch (action.type) {
    case "MULAI_MUAT":
      return { ...state, memuat: true, galat: "" };
    case "BERHASIL_MUAT":
      return { ...state, memuat: false, daftarMatkul: action.payload };
    case "GAGAL_MUAT":
      return { ...state, memuat: false, galat: action.payload };
    case "TOGGLE_AMBIL": {
      const matkul = action.payload;
      const sudahAda = state.diambil.includes(matkul.kode);
      if (sudahAda) {
        return {
          ...state,
          diambil: state.diambil.filter((k) => k !== matkul.kode),
        };
      }
      const totalSks = state.daftarMatkul
        .filter((m) => state.diambil.includes(m.kode))
        .reduce((jumlah, m) => jumlah + m.sks, 0);
      if (totalSks + matkul.sks > BATAS_SKS) {
        return state;
      }
      return {
        ...state,
        diambil: [...state.diambil, matkul.kode],
      };
    }
    case "TAMBAH_MATKUL":
      return {
        ...state,
        daftarMatkul: [...state.daftarMatkul, action.payload],
      };
    default:
      return state;
  }
}

export function KrsProvider({ children }) {
  const [state, dispatch] = useReducer(krsReducer, initialState);

  useEffect(() => {
    let aktif = true;
    dispatch({ type: "MULAI_MUAT" });

    fetch("http://localhost:8000/matkul")
      .then((res) => {
        if (!res.ok) {
          throw new Error("Gagal memuat data mata kuliah");
        }
        return res.json();
      })
      .then((data) => {
        if (aktif) {
          dispatch({ type: "BERHASIL_MUAT", payload: data });
        }
      })
      .catch((err) => {
        if (aktif) {
          dispatch({
            type: "GAGAL_MUAT",
            payload: err.message || "Terjadi kesalahan saat memuat data",
          });
        }
      });

    return () => {
      aktif = false;
    };
  }, []);

  const totalSks = state.daftarMatkul
    .filter((m) => state.diambil.includes(m.kode))
    .reduce((jumlah, m) => jumlah + m.sks, 0);

  const toggleAmbil = (matkul) => {
    dispatch({ type: "TOGGLE_AMBIL", payload: matkul });
  };

  const tambahMatkul = async (matkul) => {
    try {
      const res = await fetch("http://localhost:8000/matkul", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(matkul),
      });

      if (res.status === 422) {
        const { detail } = await res.json();
        const kesalahan = {};
        for (const item of detail) {
          const kolom = item.loc[item.loc.length - 1];
          if (!kesalahan[kolom]) {
            kesalahan[kolom] = item.msg;
          }
        }
        return { ok: false, kesalahan };
      }

      if (res.status === 409) {
        const { detail } = await res.json();
        return { ok: false, kesalahan: { kode: detail } };
      }

      if (!res.ok) {
        return { ok: false, kesalahan: { umum: "Gagal menyimpan mata kuliah" } };
      }

      const data = await res.json();
      dispatch({ type: "TAMBAH_MATKUL", payload: data });
      return { ok: true };
    } catch {
      return { ok: false, kesalahan: { umum: "Gagal terhubung ke server API" } };
    }
  };

  return (
    <KrsContext.Provider
      value={{
        daftarMatkul: state.daftarMatkul,
        diambil: state.diambil,
        memuat: state.memuat,
        galat: state.galat,
        totalSks,
        toggleAmbil,
        tambahMatkul,
      }}
    >
      {children}
    </KrsContext.Provider>
  );
}

export function useKrs() {
  const ctx = useContext(KrsContext);
  if (!ctx) {
    throw new Error("useKrs harus dipakai di dalam KrsProvider");
  }
  return ctx;
}
