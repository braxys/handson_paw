"use client";

import { useRef, useState } from "react";

const API = "http://127.0.0.1:8000";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [status, setStatus] = useState("");
  const [galat, setGalat] = useState("");
  const [hasil, setHasil] = useState(null);
  const kendali = useRef(null);

  const panjangSah = teks.trim().length >= 50 && teks.trim().length <= 4800;

  async function ringkas() {
    setGalat("");
    setHasil(null);
    setMemuat(true);
    setStatus("Mengirim ke layanan AI, biasanya 5–15 detik…");

    const ac = new AbortController();
    kendali.current = ac;
    const jamMulai = Date.now();

    try {
      const r = await fetch(`${API}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks: teks.trim() }),
        signal: ac.signal,
      });

      if (r.status === 422) {
        setGalat("Teks harus 50 sampai 4800 karakter.");
        return;
      }
      if (r.status === 502) {
        setGalat(
          "Layanan AI gagal menjawab. Coba lagi atau tulis ringkasan sendiri.",
        );
        return;
      }
      if (!r.ok) {
        setGalat(`Permintaan gagal (${r.status}).`);
        return;
      }

      const data = await r.json();
      setHasil({ poin: data.poin.join("\n"), kategori: data.kategori });
      setStatus(
        `Selesai dalam ${Math.round((Date.now() - jamMulai) / 1000)} detik.`,
      );
    } catch (e) {
      if (e.name === "AbortError") {
        setStatus("Dibatalkan. Tidak ada hasil yang ditampilkan.");
      } else {
        setGalat("Tidak dapat menghubungi server. Pastikan API berjalan.");
      }
    } finally {
      setMemuat(false);
      kendali.current = null;
    }
  }

  function batalkan() {
    kendali.current?.abort();
  }

  return (
    <main>
      <h1>Ringkas pengumuman</h1>

      <label htmlFor="teks">Teks pengumuman</label>
      <textarea
        id="teks"
        rows={8}
        value={teks}
        onChange={(e) => setTeks(e.target.value)}
        disabled={memuat}
        placeholder="Tempel pengumuman kampus di sini (minimal 50 karakter)…"
      />
      <p style={{ fontSize: 13, color: "#555" }}>
        {teks.trim().length} / 4800 karakter
      </p>

      <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
        <button onClick={ringkas} disabled={memuat || !panjangSah}>
          {memuat ? "Meringkas…" : "Ringkas"}
        </button>
        <button onClick={batalkan} disabled={!memuat}>
          Batalkan
        </button>
      </div>

      {status && <p role="status">{status}</p>}
      {galat && <p role="alert">{galat}</p>}

      {hasil && (
        <section style={{ marginTop: 24 }}>
          <p style={{ fontSize: 13, fontStyle: "italic", color: "#8C1515" }}>
            Dibuat AI, periksa dulu sebelum dipakai.
          </p>

          <label htmlFor="poin">Poin ringkasan (bisa diedit)</label>
          <textarea
            id="poin"
            rows={5}
            value={hasil.poin}
            onChange={(e) => setHasil({ ...hasil, poin: e.target.value })}
          />

          <p>
            <strong>Kategori:</strong> {hasil.kategori}
          </p>
        </section>
      )}
    </main>
  );
}