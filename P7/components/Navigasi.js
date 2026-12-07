"use client";

import Link from "next/link";
import { BATAS_SKS, useKrs } from "./KrsContext";

export default function Navigasi() {
  const { totalSks } = useKrs();

  return (
    <nav>
      <div>
        <Link href="/">Beranda</Link>
        <Link href="/krs">KRS</Link>
      </div>
      <span>
        Total SKS: <strong>{totalSks}</strong> / {BATAS_SKS}
      </span>
    </nav>
  );
}
