import Link from "next/link";

export default function Beranda() {
  return (
    <main>
      <h1>Ringkas pengumuman</h1>
      <p>
        <Link href="/ringkas">Buka halaman ringkas →</Link>
      </p>
    </main>
  );
}