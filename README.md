# Seleksi Beasiswa UKT dengan Sistem Fuzzy Mamdani

Tugas Besar Subclo-2 (Reasoning): **Fuzzy Systems** — S1 Data Science, Semester Ganjil 2026-2027.
**Kasus 2:** memilih 10 dari 50 pendaftar beasiswa UKT berdasarkan prestasi akademik (IPK) dan kemampuan ekonomi keluarga (penghasilan orang tua).

> Seluruh proses fuzzification, inferensi, dan defuzzification ditulis sendiri dengan Python murni.
> Library yang dipakai hanya `openpyxl` (baca/tulis Excel). Tidak memakai scikit-fuzzy, simpful, dan sejenisnya.

---

## Daftar isi
1. [Deskripsi masalah](#1-deskripsi-masalah)
2. [Data](#2-data)
3. [Desain sistem fuzzy](#3-desain-sistem-fuzzy)
4. [Cara kerja program](#4-cara-kerja-program)
5. [Cara menjalankan](#5-cara-menjalankan)
6. [Hasil](#6-hasil)
7. [Analisis](#7-analisis)
8. [Verifikasi](#8-verifikasi)
9. [Struktur repository](#9-struktur-repository)
10. [Keterbatasan](#10-keterbatasan)
11. [Anggota kelompok](#11-anggota-kelompok)

---

## 1. Deskripsi masalah
Kampus memiliki kuota **10 beasiswa UKT** untuk **50 pendaftar**. Pendaftar yang paling layak adalah yang **IPK-nya tinggi** dan **penghasilan orang tuanya rendah**. Penilaian seperti "IPK cukup tinggi" atau "penghasilan agak rendah" tidak hitam-putih, sehingga dimodelkan dengan logika fuzzy: setiap nilai punya derajat keanggotaan bertingkat, dan keputusan dijelaskan lewat aturan IF–THEN.

**Aturan seri (tie-break):** bila skor sama, utamakan penghasilan orang tua yang lebih kecil, lalu IPK yang lebih tinggi.

## 2. Data
File `beasiswa_ukt.xlsx` berisi 50 pendaftar (ID `M01`–`M50`):

| Kolom | Keterangan | Rentang data |
|---|---|---|
| `ID` | Identitas pendaftar | M01–M50 |
| `IPK` | Indeks prestasi kumulatif | 2,68 – 3,99 |
| `Penghasilan orang tua (juta rupiah/bulan)` | Penghasilan per bulan | 1,4 – 16,5 |

Tidak ada nilai kosong maupun ID ganda. Data tidak memuat skor kelayakan; skor dihasilkan oleh sistem fuzzy.

## 3. Desain sistem fuzzy

**Tipe:** Mamdani · **AND / implikasi:** min · **Agregasi:** max · **Defuzzification:** centroid.

### 3.1 Fungsi keanggotaan input
Bentuk bahu-kiri (trapesium), segitiga, dan bahu-kanan (trapesium) yang membentuk partisi Ruspini (jumlah derajat keanggotaan di setiap titik = 1). Parameter trapesium `(a, b, c, d)`.

**IPK (semesta 0–4)**

| Label | Bentuk | Parameter |
|---|---|---|
| Rendah | Bahu kiri | (0, 0, 2,75, 3,25) |
| Sedang | Segitiga | (2,75, 3,25, 3,25, 3,75) |
| Tinggi | Bahu kanan | (3,25, 3,75, 4,0, 4,0) |

**Penghasilan orang tua, juta rupiah/bulan (semesta 0–20)**

| Label | Bentuk | Parameter |
|---|---|---|
| Rendah | Bahu kiri | (0, 0, 3, 7,5) |
| Sedang | Segitiga | (3, 7,5, 7,5, 12) |
| Tinggi | Bahu kanan | (7,5, 12, 20, 20) |

### 3.2 Fungsi keanggotaan output
Skor kelayakan 0–100 dengan 5 label berbentuk segitiga berjarak sama (puncak di 0, 25, 50, 75, 100; kedua ujung berupa bahu):
`Tidak Layak`, `Kurang Layak`, `Cukup Layak`, `Layak`, `Sangat Layak`.

### 3.3 Basis aturan (9 aturan)

| IPK \ Penghasilan | Rendah | Sedang | Tinggi |
|---|---|---|---|
| **Tinggi** | Sangat Layak | Layak | Cukup Layak |
| **Sedang** | Layak | Cukup Layak | Kurang Layak |
| **Rendah** | Cukup Layak | Kurang Layak | Tidak Layak |

Contoh: `IF IPK is Tinggi AND Penghasilan is Rendah THEN Kelayakan is Sangat Layak`.
Prinsipnya: IPK tinggi menaikkan kelayakan, penghasilan tinggi menurunkannya, dan kedua kriteria berbobot sama.

### 3.4 Inferensi dan defuzzification
- Kekuatan penyulutan aturan: `α_k = min(μ_IPK, μ_Penghasilan)`.
- Output tiap aturan dipotong setinggi `α_k`, aturan dengan label sama digabung dengan `max`, lalu seluruh label digabung (agregasi max): `μ_agg(z) = max_L min(α_L, μ_L(z))`.
- Skor akhir dengan **centroid**, diintegrasikan numerik (aturan trapesium, langkah 0,01):

```
        Σ z · μ_agg(z)
z*  =  ─────────────────
          Σ μ_agg(z)
```

Alasan memilih centroid: memakai seluruh bentuk hasil agregasi sehingga semua aturan yang menyala ikut berpengaruh, dan keluarannya kontinu sehingga pemeringkatan lebih halus.

## 4. Cara kerja program
Setiap proses diimplementasikan sebagai fungsi tersendiri di `fuzzy_beasiswa_ukt.py`:

| Proses | Fungsi |
|---|---|
| Membaca data | `baca_data()` |
| Fuzzification | `fuzzifikasi()` |
| Inferensi | `inferensi()` |
| Defuzzification | `defuzzifikasi()` |
| Menyimpan output | `simpan_output()` |
| Pendukung | `fungsi_keanggotaan()`, `proses_semua()`, `urutkan_peringkat()`, `main()` |

Alur: `baca_data → fuzzifikasi → inferensi → defuzzifikasi → urutkan_peringkat → simpan_output`.
Seluruh parameter desain (batas MF dan aturan) ada di bagian **KONFIGURASI** pada awal berkas, sehingga mudah diubah.

## 5. Cara menjalankan

**Kebutuhan:** Python 3.8+ dan `openpyxl`.

```bash
pip install openpyxl
```

**Jalankan** (pastikan `fuzzy_beasiswa_ukt.py` dan `beasiswa_ukt.xlsx` berada di folder yang sama):

```bash
python fuzzy_beasiswa_ukt.py
```

Program menampilkan 10 terbaik di layar dan menyimpan `peringkat.xlsx`.

Opsi lain:

```bash
# memakai berkas lain
python fuzzy_beasiswa_ukt.py file_input.xlsx file_output.xlsx

# sekaligus menulis rincian derajat keanggotaan seluruh 50 pendaftar
python fuzzy_beasiswa_ukt.py beasiswa_ukt.xlsx peringkat.xlsx --detail

# membuat ulang grafik untuk laporan (butuh: pip install matplotlib numpy)
python buat_grafik.py
```

Format `peringkat.xlsx`: `Peringkat | ID | IPK | Penghasilan orang tua (juta rupiah/bulan) | Skor (hasil defuzzification)`.

## 6. Hasil
10 pendaftar terbaik (terurut dari skor terbesar):

| Peringkat | ID | IPK | Penghasilan (juta) | Skor |
|---:|---|---:|---:|---:|
| 1 | M42 | 3,90 | 1,4 | 91,6667 |
| 2 | M49 | 3,82 | 1,5 | 91,6667 |
| 3 | M24 | 3,86 | 1,7 | 91,6667 |
| 4 | M41 | 3,94 | 2,0 | 91,6667 |
| 5 | M46 | 3,92 | 2,4 | 91,6667 |
| 6 | M03 | 3,90 | 3,3 | 88,2896 |
| 7 | M12 | 3,59 | 2,3 | 80,8141 |
| 8 | M30 | 3,48 | 3,1 | 76,5411 |
| 9 | M26 | 3,27 | 2,9 | 75,0197 |
| 10 | M45 | 3,73 | 7,4 | 73,5810 |

## 7. Analisis
- **Skor yang sama.** Lima pendaftar teratas (M42, M49, M24, M41, M46) sama-sama berskor 91,6667. Kelimanya IPK ≥ 3,75 dan penghasilan ≤ 3 juta, sehingga hanya aturan "Sangat Layak" yang menyala penuh dan centroid selalu `75 + ⅔·25 = 91,6667`. Urutannya ditentukan aturan tie-break (penghasilan lebih kecil): M42 → M49 → M24 → M41 → M46.
- **Batas peringkat 10 dan 11.** M45 (73,5810) hanya unggul 0,16 poin dari M06 (73,4190), sehingga posisi ini sensitif.
- **Uji sensitivitas.** Batas MF digeser (IPK ±0,10; penghasilan ×0,8 dan ×1,2, dan lainnya) serta defuzzification diganti weighted average. Delapan pendaftar (M42, M49, M24, M41, M46, M03, M12, M30) **selalu terpilih**; peringkat 9–10 bergantian dengan M06, M01, M37, dan M04.
- **Kasus menarik.** M48 (IPK 3,99, tertinggi) hanya peringkat 26 karena penghasilan 11,6 juta; M21 (IPK 2,68; 13,4 juta) paling bawah dengan skor 8,33.

Analisis lengkap dan grafik ada di laporan PDF.

## 8. Verifikasi
- Perhitungan manual untuk M45 (lihat laporan, Bab 3.1).
- Centroid analitik segitiga bahu kanan: `(75+100+100)/3 = 91,6667`, sama dengan keluaran program.
- Seluruh 50 skor dibandingkan dengan library fuzzy pihak ketiga **hanya sebagai pembanding di luar program**: selisih terbesar < 0,0001 dan 10 besar identik.

## 9. Struktur repository

```
.
├── fuzzy_beasiswa_ukt.py                          # program utama
├── beasiswa_ukt.xlsx                              # data input (50 pendaftar)
├── peringkat.xlsx                                 # output: 10 terbaik
├── detail_semua_pendaftar.xlsx                    # rincian 50 pendaftar (opsional)
├── buat_grafik.py                                 # pembuat grafik laporan (opsional)
├── grafik/                                        # gambar fungsi keanggotaan, defuzzification, dll.
├── Laporan_Tugas_Besar_Fuzzy_Beasiswa_UKT.pdf     # laporan
├── Laporan_Tugas_Besar_Fuzzy_Beasiswa_UKT.docx    # laporan (dapat diedit)
└── Readme.txt                                     # petunjuk singkat
```

## 10. Keterbatasan
- Batas fungsi keanggotaan dan bobot kedua kriteria adalah **keputusan perancang**, bukan standar resmi kampus. Sebaiknya divalidasi dengan golongan UKT atau kebijakan beasiswa yang sebenarnya.
- Bahu MF yang lebar membuat plato skor: pendaftar yang "sepenuhnya layak" tidak dapat dibedakan oleh skor.
- Hanya dua atribut yang dipakai; faktor lain (jumlah tanggungan, prestasi non-akademik) belum dimodelkan.

## 11. Anggota kelompok
| Nama | NIM | Peran |
|---|---|---|
| _isi_ | _isi_ | _isi_ |
| _isi_ | _isi_ | _isi_ |
| _isi_ | _isi_ | _isi_ |
| _isi_ | _isi_ | _isi_ |

**Penggunaan AI (level AI-4):** sebagian pekerjaan dibantu AI dan dievaluasi kritis oleh kelompok; prompt, output, dan evaluasinya ada di Lampiran A laporan.
