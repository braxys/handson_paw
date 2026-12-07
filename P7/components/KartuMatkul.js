import Link from "next/link";
import styles from "./kartu.module.css";

export default function KartuMatkul({
  kode,
  nama,
  sks,
  sudahDiambil = false,
  disabled = false,
  onAmbil,
}) {
  return (
    <article className={styles.kartu}>
      <h2 className={styles.judul}>
        <Link href={`/matkul/${kode}`}>{nama}</Link>
      </h2>
      <p className={styles.info}>
        {kode} &middot; {sks} SKS
      </p>
      {onAmbil && (
        <button type="button" onClick={onAmbil} disabled={disabled}>
          {sudahDiambil ? "Batal ambil" : "Ambil mata kuliah"}
        </button>
      )}
    </article>
  );
}
