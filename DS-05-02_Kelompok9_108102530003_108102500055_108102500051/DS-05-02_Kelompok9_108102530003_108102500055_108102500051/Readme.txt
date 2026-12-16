TUGAS BESAR REASONING - FUZZY SYSTEMS (Semester Ganjil 2026-2027)
Kasus 2: Seleksi Beasiswa UKT (10 terbaik dari 50 pendaftar)
=====================================================================

ISI FOLDER
  fuzzy_beasiswa_ukt.py       Program utama (fuzzification, inferensi, defuzzification)
  beasiswa_ukt.xlsx           Data input (50 pendaftar: ID, IPK, Penghasilan orang tua)
  peringkat.xlsx              Output: 10 pendaftar terbaik (hasil program)
  Laporan_Tugas_Besar_Fuzzy_Beasiswa_UKT.pdf   Laporan (versi .docx untuk diedit)
  buat_grafik.py + grafik/    (Opsional) pembuat grafik untuk laporan
  detail_semua_pendaftar.xlsx (Opsional) rincian derajat keanggotaan & skor 50 data

KEBUTUHAN
  - Python 3.8 atau lebih baru
  - Library: openpyxl           ->  pip install openpyxl
  - (hanya untuk buat_grafik.py) matplotlib, numpy  ->  pip install matplotlib numpy
  Program TIDAK memakai library fuzzy (scikit-fuzzy, simpful, dsb).

CARA MENJALANKAN
  1. Letakkan fuzzy_beasiswa_ukt.py dan beasiswa_ukt.xlsx di folder yang sama.
  2. Buka terminal/CMD pada folder tersebut, lalu jalankan:

         python fuzzy_beasiswa_ukt.py

     Program membaca beasiswa_ukt.xlsx, menampilkan 10 terbaik di layar,
     dan menyimpan peringkat.xlsx.

  Opsi lain:
         python fuzzy_beasiswa_ukt.py <file_input.xlsx> <file_output.xlsx>
         python fuzzy_beasiswa_ukt.py beasiswa_ukt.xlsx peringkat.xlsx --detail
     (--detail juga menulis detail_semua_pendaftar.xlsx)

  Untuk membuat ulang grafik laporan:   python buat_grafik.py

DESAIN SINGKAT
  Sistem Mamdani; input IPK dan Penghasilan (masing-masing Rendah/Sedang/Tinggi);
  output skor kelayakan 0-100 (5 label); 9 aturan IF-THEN; AND = min;
  agregasi = max; defuzzification = centroid (integrasi numerik, langkah 0,01).
  Seluruh parameter ada di bagian "KONFIGURASI" pada awal fuzzy_beasiswa_ukt.py.

FUNGSI UTAMA
  baca_data()        membaca Excel
  fuzzifikasi()      nilai tegas -> derajat keanggotaan
  inferensi()        evaluasi 9 aturan
  defuzzifikasi()    centroid -> skor
  simpan_output()    menulis peringkat.xlsx
  urutkan_peringkat() pemeringkatan; skor sama -> penghasilan lebih kecil,
                     lalu IPK lebih tinggi

FORMAT peringkat.xlsx
  Peringkat | ID | IPK | Penghasilan orang tua (juta rupiah/bulan) | Skor (hasil defuzzification)
