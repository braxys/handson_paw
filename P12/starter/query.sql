INSERT INTO mahasiswa (nim, nama)
VALUES ('124140128', 'Bagas Hari Muthi');

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, mk.id, 3
FROM mahasiswa m, matkul mk
WHERE m.nim = '124140128'
  AND mk.kode IN ('IF25-22014', 'IF25-22017', 'IF25-21012');