
# Sistem Seleksi Beasiswa UKT Menggunakan Metode Fuzzy Mamdani

## Deskripsi Proyek

Proyek ini merupakan implementasi sistem pendukung keputusan untuk menentukan penerima beasiswa Uang Kuliah Tunggal (UKT) menggunakan metode **Fuzzy Mamdani**. Sistem dirancang untuk membantu proses seleksi penerima beasiswa berdasarkan dua kriteria utama, yaitu Indeks Prestasi Kumulatif (IPK) dan penghasilan orang tua setiap bulan.

Studi kasus yang digunakan memiliki kuota sebanyak 10 penerima beasiswa dari total 50 pendaftar. Proses seleksi dilakukan dengan mempertimbangkan bahwa pendaftar dengan IPK lebih tinggi dan penghasilan orang tua lebih rendah memiliki tingkat kelayakan yang lebih besar.

Metode Fuzzy Mamdani digunakan karena mampu menangani penilaian yang bersifat tidak tegas melalui derajat keanggotaan. Dengan demikian, penilaian tidak hanya bergantung pada batas nilai tertentu, tetapi juga mempertimbangkan tingkat keanggotaan suatu data dalam kategori linguistik.

Hasil akhir sistem berupa skor kelayakan setiap pendaftar dengan rentang 0–100. Pendaftar kemudian diurutkan berdasarkan skor tersebut untuk menentukan 10 kandidat yang memperoleh peringkat tertinggi.

## Latar Belakang

Dalam proses seleksi beasiswa, penentuan penerima tidak selalu dapat dilakukan menggunakan batas penilaian yang bersifat mutlak. Sebagai contoh, perbedaan IPK 3,49 dan 3,51 tidak selalu menunjukkan perbedaan kemampuan akademik yang signifikan. Hal serupa juga berlaku pada penghasilan orang tua, misalnya Rp4,9 juta dan Rp5,1 juta per bulan.

Penggunaan batas kriteria yang terlalu kaku dapat menyebabkan perubahan kategori secara drastis meskipun perbedaan nilai sebenarnya relatif kecil.

Oleh karena itu, diperlukan pendekatan yang mampu merepresentasikan penilaian secara lebih fleksibel. Logika fuzzy memungkinkan suatu nilai memiliki derajat keanggotaan pada kategori tertentu sehingga proses penilaian dapat dilakukan secara bertahap dan lebih halus.

Pada proyek ini, metode Fuzzy Mamdani diterapkan untuk mengolah data IPK dan penghasilan orang tua menjadi skor kelayakan yang digunakan dalam proses pemeringkatan penerima beasiswa UKT.

## Tujuan

Tujuan dari proyek ini adalah:

1. Menerapkan metode Fuzzy Mamdani pada kasus seleksi penerima beasiswa UKT.
2. Mengolah kriteria IPK dan penghasilan orang tua menggunakan fungsi keanggotaan fuzzy.
3. Membangun basis aturan (rule base) untuk menentukan tingkat kelayakan pendaftar.
4. Menghasilkan skor kelayakan menggunakan metode defuzzifikasi Centroid.
5. Menentukan 10 pendaftar dengan tingkat kelayakan tertinggi dari 50 data pendaftar.
6. Mengevaluasi hasil seleksi berdasarkan hasil perhitungan dan pengujian sensitivitas parameter.

## Data dan Variabel Sistem

Sistem menggunakan 50 data pendaftar beasiswa dengan dua variabel input dan satu variabel output.

### 1. Variabel Input

| Variabel | Domain | Keterangan |
|---|---|---|
| IPK | 0–4 | Indeks Prestasi Kumulatif pendaftar |
| Penghasilan Orang Tua | 0–20 juta | Penghasilan orang tua per bulan dalam juta rupiah |

Masing-masing variabel input memiliki tiga kategori linguistik:

- **Rendah**
- **Sedang**
- **Tinggi**

### 2. Variabel Output

Variabel output berupa skor kelayakan dengan domain 0–100. Skor tersebut dibagi menjadi lima kategori linguistik:

- Tidak Layak
- Kurang Layak
- Cukup Layak
- Layak
- Sangat Layak

Semakin tinggi skor yang diperoleh, semakin tinggi pula tingkat kelayakan pendaftar berdasarkan rancangan sistem.

## Metode Fuzzy Mamdani

Metode yang digunakan dalam proyek ini adalah Fuzzy Mamdani dengan dua variabel input, satu variabel output, dan sembilan aturan fuzzy.

Secara umum, proses pengolahan data terdiri dari beberapa tahapan berikut.

### 1. Fuzzification

Fuzzification merupakan proses mengubah nilai input yang bersifat tegas (crisp) menjadi derajat keanggotaan pada himpunan fuzzy.

Setiap nilai IPK dan penghasilan orang tua dihitung derajat keanggotaannya terhadap kategori Rendah, Sedang, dan Tinggi.

Fungsi keanggotaan yang digunakan berbentuk trapesium dan segitiga.

**Fungsi Keanggotaan IPK**

| Kategori | Parameter (a, b, c, d) |
|---|---|
| Rendah | (0, 0, 2.75, 3.25) |
| Sedang | (2.75, 3.25, 3.25, 3.75) |
| Tinggi | (3.25, 3.75, 4, 4) |

**Fungsi Keanggotaan Penghasilan Orang Tua**

| Kategori | Parameter (a, b, c, d) |
|---|---|
| Rendah | (0, 0, 3, 7.5) |
| Sedang | (3, 7.5, 7.5, 12) |
| Tinggi | (7.5, 12, 20, 20) |

Parameter tersebut digunakan untuk menentukan derajat keanggotaan masing-masing data terhadap setiap kategori fuzzy.

### 2. Inference

Tahap inference merupakan proses evaluasi aturan fuzzy berdasarkan derajat keanggotaan dari kedua variabel input.

Sistem menggunakan sembilan aturan IF–THEN yang mengombinasikan kategori IPK dan penghasilan orang tua.

| Rule | IPK | Penghasilan Orang Tua | Output |
|---|---|---|---|
| R1 | Tinggi | Rendah | Sangat Layak |
| R2 | Tinggi | Sedang | Layak |
| R3 | Tinggi | Tinggi | Cukup Layak |
| R4 | Sedang | Rendah | Layak |
| R5 | Sedang | Sedang | Cukup Layak |
| R6 | Sedang | Tinggi | Kurang Layak |
| R7 | Rendah | Rendah | Cukup Layak |
| R8 | Rendah | Sedang | Kurang Layak |
| R9 | Rendah | Tinggi | Tidak Layak |

Operator **AND** yang digunakan adalah MIN, yaitu mengambil nilai derajat keanggotaan terkecil dari kondisi dalam suatu aturan.

Dengan aturan tersebut, sistem dapat menentukan konsekuensi fuzzy berdasarkan kombinasi kondisi akademik dan ekonomi setiap pendaftar.

### 3. Aggregation

Aggregation merupakan proses menggabungkan seluruh hasil aturan fuzzy yang telah dievaluasi.

Pada tahap ini digunakan operator MAX untuk menggabungkan keluaran dari setiap aturan sehingga diperoleh satu himpunan fuzzy output yang merepresentasikan tingkat kelayakan pendaftar.

### 4. Defuzzification

Tahap defuzzification mengubah hasil agregasi fuzzy menjadi nilai tegas (crisp) berupa skor kelayakan.

Metode yang digunakan adalah **Centroid (Center of Gravity)**, yaitu menentukan titik pusat dari luas daerah himpunan fuzzy hasil agregasi.

Domain output yang digunakan adalah 0–100 dengan resolusi perhitungan numerik sebesar 0,01.

Hasil defuzzifikasi menjadi skor akhir yang digunakan untuk menentukan peringkat setiap pendaftar.

## Proses Seleksi dan Pemeringkatan

Setelah seluruh data pendaftar melalui tahapan Fuzzy Mamdani, sistem memperoleh skor kelayakan untuk masing-masing pendaftar.

Selanjutnya, seluruh pendaftar diurutkan berdasarkan ketentuan berikut:

1. Skor kelayakan tertinggi memperoleh peringkat terbaik.
2. Jika terdapat skor yang sama, pendaftar dengan penghasilan orang tua lebih rendah diprioritaskan.
3. Jika penghasilan juga sama, pendaftar dengan IPK lebih tinggi diprioritaskan.
4. ID pendaftar digunakan sebagai pengurutan terakhir agar hasil tetap deterministik.

Dari 50 pendaftar yang diproses, sistem memilih 10 pendaftar dengan peringkat tertinggi sebagai kandidat penerima beasiswa UKT.

## Hasil Seleksi

Berdasarkan hasil pengolahan menggunakan metode Fuzzy Mamdani, diperoleh 10 pendaftar dengan skor kelayakan tertinggi sebagai berikut.

| Peringkat | ID Pendaftar | IPK | Penghasilan (Juta/Bulan) | Skor Kelayakan |
|---:|---|---:|---:|---:|
| 1 | M42 | 3.90 | 1.4 | 91.6667 |
| 2 | M49 | 3.82 | 1.5 | 91.6667 |
| 3 | M24 | 3.86 | 1.7 | 91.6667 |
| 4 | M41 | 3.94 | 2.0 | 91.6667 |
| 5 | M46 | 3.92 | 2.4 | 91.6667 |
| 6 | M03 | 3.90 | 3.3 | 88.2896 |
| 7 | M12 | 3.59 | 2.3 | 80.8141 |
| 8 | M30 | 3.48 | 3.1 | 76.5411 |
| 9 | M26 | 3.27 | 2.9 | 75.0197 |
| 10 | M45 | 3.73 | 7.4 | 73.5810 |

Lima pendaftar teratas memperoleh skor yang sama, yaitu 91.6667. Kondisi ini terjadi karena keluaran fuzzy berada pada wilayah kelayakan yang sama. Oleh sebab itu, urutan peringkat ditentukan menggunakan aturan tambahan berupa penghasilan orang tua, kemudian IPK.

Hasil tersebut menunjukkan bahwa sistem mampu menggabungkan pertimbangan akademik dan ekonomi untuk menghasilkan pemeringkatan kelayakan penerima beasiswa.

## Evaluasi dan Analisis

Pengujian sensitivitas dilakukan untuk melihat pengaruh perubahan batas fungsi keanggotaan terhadap hasil seleksi.

Berdasarkan pengujian yang dilakukan, terdapat delapan pendaftar yang secara konsisten masuk dalam daftar 10 kandidat terpilih pada variasi parameter yang diuji, yaitu:

- M42
- M49
- M24
- M41
- M46
- M03
- M12
- M30

Sementara itu, posisi peringkat ke-9 dan ke-10 lebih sensitif terhadap perubahan batas fungsi keanggotaan. Hal ini menunjukkan bahwa perubahan parameter pada sistem fuzzy dapat memengaruhi hasil seleksi, terutama pada pendaftar yang berada di sekitar batas kuota penerimaan.

## Keterbatasan Sistem

Sistem yang dikembangkan masih memiliki beberapa keterbatasan, antara lain:

1. Penentuan batas fungsi keanggotaan masih menggunakan asumsi dan perlu disesuaikan dengan kebijakan beasiswa atau golongan UKT yang sebenarnya.
2. Penggunaan dua variabel input, yaitu IPK dan penghasilan orang tua, belum mencakup seluruh aspek yang mungkin memengaruhi kelayakan penerima beasiswa.
3. Terdapat beberapa pendaftar dengan skor yang sama sehingga diperlukan aturan tambahan untuk menentukan urutan peringkat.
4. Hasil seleksi, khususnya pada peringkat yang mendekati batas kuota, dapat dipengaruhi oleh perubahan parameter fungsi keanggotaan.

Pengembangan selanjutnya dapat mempertimbangkan penambahan kriteria lain, seperti jumlah tanggungan keluarga dan prestasi non-akademik, serta melakukan validasi parameter berdasarkan kebijakan beasiswa yang berlaku.

## Kesimpulan

Berdasarkan implementasi dan pengujian yang telah dilakukan, metode Fuzzy Mamdani dapat diterapkan untuk membantu proses seleksi penerima beasiswa UKT berdasarkan kriteria IPK dan penghasilan orang tua.

Sistem memproses 50 data pendaftar melalui tahapan fuzzification, inference, aggregation, dan defuzzification menggunakan metode Centroid untuk menghasilkan skor kelayakan pada rentang 0–100.

Dengan menggunakan sembilan aturan fuzzy, sistem berhasil menghasilkan pemeringkatan dan menentukan 10 pendaftar dengan skor kelayakan tertinggi.

Hasil pengujian juga menunjukkan bahwa delapan pendaftar teratas secara konsisten terpilih pada variasi parameter yang diuji, sedangkan posisi peringkat ke-9 dan ke-10 masih dipengaruhi oleh batas fungsi keanggotaan.

Secara keseluruhan, proyek ini menunjukkan bahwa penerapan logika fuzzy dapat digunakan untuk membangun sistem pendukung keputusan yang lebih fleksibel dalam proses seleksi beasiswa UKT.
