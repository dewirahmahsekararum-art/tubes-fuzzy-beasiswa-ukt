# -*- coding: utf-8 -*-
"""
TUGAS BESAR SUBCLO-2 (REASONING): FUZZY SYSTEMS
Kasus 2 - Seleksi Beasiswa UKT
------------------------------------------------------------------------------
Memilih 10 dari 50 pendaftar beasiswa UKT berdasarkan dua atribut:
    1) IPK
    2) Penghasilan orang tua (juta rupiah/bulan)
dengan sistem inferensi fuzzy tipe MAMDANI dan defuzzification CENTROID.
Skor kelayakan terbesar = peringkat terbaik.

Seluruh proses fuzzy (fuzzification, inferensi, defuzzification) ditulis
sendiri dengan Python murni. Library yang dipakai hanya `openpyxl` untuk
membaca/menulis file Excel (diizinkan pada soal); TIDAK memakai
scikit-fuzzy, simpful, dsb.

Cara menjalankan (lihat juga Readme.txt):
    python fuzzy_beasiswa_ukt.py
    python fuzzy_beasiswa_ukt.py beasiswa_ukt.xlsx peringkat.xlsx
    python fuzzy_beasiswa_ukt.py beasiswa_ukt.xlsx peringkat.xlsx --detail

Alur program:
    baca_data -> (untuk tiap pendaftar) fuzzifikasi -> inferensi
              -> defuzzifikasi -> urutkan_peringkat -> simpan_output
"""

import sys
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter


# =============================================================================
# 1. KONFIGURASI SISTEM (satu-satunya tempat yang perlu diubah bila desain
#    fuzzy diubah; laporan mengacu pada nilai-nilai di bawah ini)
# =============================================================================

JUMLAH_TERPILIH = 10        # kuota beasiswa
PRESISI_SKOR = 4            # skor dibulatkan 4 desimal; skor sama = sama pada 4 desimal
RESOLUSI_CENTROID = 0.01    # jarak antar titik sampel pada integrasi numerik centroid

NAMA_ATRIBUT_1 = "IPK"
NAMA_ATRIBUT_2 = "Penghasilan orang tua (juta rupiah/bulan)"

# Domain (semesta pembicaraan) tiap variabel: (minimum, maksimum)
DOMAIN_IPK = (0.0, 4.0)
DOMAIN_PENGHASILAN = (0.0, 20.0)     # data maksimum 16,5 juta -> diberi ruang sampai 20
DOMAIN_OUTPUT = (0.0, 100.0)         # skor kelayakan 0-100

# Fungsi keanggotaan dinyatakan sebagai trapesium (a, b, c, d):
#   mu = 0 di x <= a, naik linear a->b, mu = 1 di b..c, turun linear c->d, 0 di x >= d.
#   Segitiga adalah kasus khusus b == c.
#   Bahu kiri  : a == b  (mu = 1 sejak awal domain sampai c)
#   Bahu kanan : c == d  (mu = 1 dari b sampai akhir domain)

# --- Input 1: IPK (3 nilai linguistik) ---------------------------------------
MF_IPK = {
    "Rendah": (0.00, 0.00, 2.75, 3.25),   # bahu kiri
    "Sedang": (2.75, 3.25, 3.25, 3.75),   # segitiga, puncak 3,25
    "Tinggi": (3.25, 3.75, 4.00, 4.00),   # bahu kanan
}

# --- Input 2: Penghasilan orang tua, juta rupiah/bulan (3 nilai linguistik) --
MF_PENGHASILAN = {
    "Rendah": (0.0, 0.0, 3.0, 7.5),       # bahu kiri
    "Sedang": (3.0, 7.5, 7.5, 12.0),      # segitiga, puncak 7,5
    "Tinggi": (7.5, 12.0, 20.0, 20.0),    # bahu kanan
}

# --- Output: Skor kelayakan 0-100 (5 nilai linguistik) -----------------------
MF_OUTPUT = {
    "Tidak Layak":  (0, 0, 0, 25),        # bahu kiri
    "Kurang Layak": (0, 25, 25, 50),      # segitiga, puncak 25
    "Cukup Layak":  (25, 50, 50, 75),     # segitiga, puncak 50
    "Layak":        (50, 75, 75, 100),    # segitiga, puncak 75
    "Sangat Layak": (75, 100, 100, 100),  # bahu kanan
}

# --- Basis aturan (rule base): IF IPK is A AND Penghasilan is B THEN Kelayakan is C
#     Operator AND = min. Terdapat 3 x 3 = 9 aturan (kombinasi lengkap).
RULES = [
    # (IPK,     Penghasilan, Kelayakan)
    ("Tinggi", "Rendah", "Sangat Layak"),   # R1
    ("Tinggi", "Sedang", "Layak"),          # R2
    ("Tinggi", "Tinggi", "Cukup Layak"),    # R3
    ("Sedang", "Rendah", "Layak"),          # R4
    ("Sedang", "Sedang", "Cukup Layak"),    # R5
    ("Sedang", "Tinggi", "Kurang Layak"),   # R6
    ("Rendah", "Rendah", "Cukup Layak"),    # R7
    ("Rendah", "Sedang", "Kurang Layak"),   # R8
    ("Rendah", "Tinggi", "Tidak Layak"),    # R9
]


# =============================================================================
# 2. FUNGSI KEANGGOTAAN
# =============================================================================

def fungsi_keanggotaan(x, params):
    """Derajat keanggotaan x pada himpunan trapesium (a, b, c, d).

    Segitiga (b == c) dan bahu (a == b atau c == d) ditangani oleh rumus yang
    sama, selama pembagian dengan nol dihindari lewat urutan pengecekan.
    """
    a, b, c, d = params
    if x < a or x > d:
        return 0.0
    if b <= x <= c:                 # bagian datar (puncak)
        return 1.0
    if x < b:                       # sisi naik (di sini pasti b > a)
        return (x - a) / (b - a)
    return (d - x) / (d - c)        # sisi turun (di sini pasti d > c)


# =============================================================================
# 3. PROSES 1 - MEMBACA DATA
# =============================================================================

def baca_data(path_file):
    """Membaca file Excel (sheet pertama): kolom ID, IPK, Penghasilan.

    Mengembalikan list of dict: {"id", "ipk", "penghasilan"}.
    Baris kosong dilewati; nilai tidak valid memunculkan ValueError agar
    kesalahan data tidak diam-diam menghasilkan skor yang salah.
    """
    wb = load_workbook(path_file, data_only=True)
    ws = wb.worksheets[0]
    baris = list(ws.iter_rows(values_only=True))
    if len(baris) < 2:
        raise ValueError("File tidak berisi data.")

    data = []
    ids_terlihat = set()
    for nomor, r in enumerate(baris[1:], start=2):      # baris 1 = header
        if r is None or all(v is None for v in r[:3]):
            continue                                    # lewati baris kosong
        id_, ipk, peng = r[0], r[1], r[2]
        try:
            ipk, peng = float(ipk), float(peng)
        except (TypeError, ValueError):
            raise ValueError(f"Baris {nomor}: IPK/penghasilan bukan angka ({ipk!r}, {peng!r}).")
        if not (DOMAIN_IPK[0] <= ipk <= DOMAIN_IPK[1]):
            raise ValueError(f"Baris {nomor}: IPK {ipk} di luar rentang 0-4.")
        if peng < 0:
            raise ValueError(f"Baris {nomor}: penghasilan negatif ({peng}).")
        if id_ in ids_terlihat:
            raise ValueError(f"Baris {nomor}: ID {id_!r} duplikat.")
        ids_terlihat.add(id_)
        data.append({"id": str(id_), "ipk": ipk, "penghasilan": peng})
    return data


# =============================================================================
# 4. PROSES 2 - FUZZIFICATION
# =============================================================================

def _jepit(x, domain):
    """Batasi x ke dalam domain (mis. penghasilan > 20 juta dianggap 20 juta)."""
    return max(domain[0], min(domain[1], x))


def fuzzifikasi(ipk, penghasilan):
    """Mengubah nilai tegas (crisp) menjadi derajat keanggotaan tiap label.

    Return: (mu_ipk, mu_penghasilan), masing-masing dict {label: derajat}.
    """
    ipk = _jepit(ipk, DOMAIN_IPK)
    penghasilan = _jepit(penghasilan, DOMAIN_PENGHASILAN)
    mu_ipk = {lab: fungsi_keanggotaan(ipk, p) for lab, p in MF_IPK.items()}
    mu_peng = {lab: fungsi_keanggotaan(penghasilan, p) for lab, p in MF_PENGHASILAN.items()}
    return mu_ipk, mu_peng


# =============================================================================
# 5. PROSES 3 - INFERENSI (Mamdani: AND = min, agregasi antar-aturan = max)
# =============================================================================

def inferensi(mu_ipk, mu_peng):
    """Mengevaluasi seluruh aturan.

    Kekuatan penyulutan (firing strength) tiap aturan:
        alpha = min( mu_IPK[A], mu_Penghasilan[B] )
    Untuk aturan-aturan yang konsekuennya sama, diambil alpha terbesar (max).

    Return:
        alpha_output : dict {label_output: alpha}  (hasil agregasi per label)
        tersulut     : list (no_aturan, alpha) untuk aturan dengan alpha > 0
    """
    alpha_output = {lab: 0.0 for lab in MF_OUTPUT}
    tersulut = []
    for no, (lab_ipk, lab_peng, lab_out) in enumerate(RULES, start=1):
        alpha = min(mu_ipk[lab_ipk], mu_peng[lab_peng])
        if alpha > 0:
            tersulut.append((no, alpha))
        alpha_output[lab_out] = max(alpha_output[lab_out], alpha)   # agregasi max
    return alpha_output, tersulut


# =============================================================================
# 6. PROSES 4 - DEFUZZIFICATION (centroid / center of gravity)
# =============================================================================

def defuzzifikasi(alpha_output):
    """Menghitung skor tegas dengan metode centroid.

    Daerah hasil agregasi:  mu_agg(z) = max_l min(alpha_l, mu_l(z))
    (implikasi min = memotong segitiga/trapesium output setinggi alpha).
    Centroid diintegrasikan secara numerik (aturan trapesium) pada titik
    z = 0, 0.01, ..., 100:
        z* = sum(w * z * mu_agg(z)) / sum(w * mu_agg(z)),
    dengan bobot w = 0.5 di kedua titik ujung dan w = 1 di titik lainnya
    (menghindari bias di tepi domain).
    """
    z_min, z_maks = DOMAIN_OUTPUT
    n_titik = int(round((z_maks - z_min) / RESOLUSI_CENTROID))
    pembilang = 0.0
    penyebut = 0.0
    for i in range(n_titik + 1):
        z = z_min + i * RESOLUSI_CENTROID
        w = 0.5 if i in (0, n_titik) else 1.0
        mu_agg = 0.0
        for lab, alpha in alpha_output.items():
            if alpha > 0:
                mu_agg = max(mu_agg, min(alpha, fungsi_keanggotaan(z, MF_OUTPUT[lab])))
        pembilang += w * z * mu_agg
        penyebut += w * mu_agg
    if penyebut == 0:                       # tidak ada aturan tersulut (tak mungkin
        return (z_min + z_maks) / 2         # pada desain ini, tetap diamankan)
    return pembilang / penyebut


# =============================================================================
# 7. PEMERINGKATAN (dengan aturan tie-break dari soal)
# =============================================================================

def proses_semua(data):
    """Menjalankan fuzzifikasi -> inferensi -> defuzzifikasi untuk semua data."""
    hasil = []
    for d in data:
        mu_ipk, mu_peng = fuzzifikasi(d["ipk"], d["penghasilan"])
        alpha_output, tersulut = inferensi(mu_ipk, mu_peng)
        skor = round(defuzzifikasi(alpha_output), PRESISI_SKOR)
        hasil.append({**d, "mu_ipk": mu_ipk, "mu_peng": mu_peng,
                      "alpha_output": alpha_output, "tersulut": tersulut,
                      "skor": skor})
    return hasil


def urutkan_peringkat(hasil):
    """Urutkan dari terbaik. Kunci pengurutan:
         1. skor terbesar,
         2. (jika skor sama) penghasilan orang tua lebih kecil,
         3. (jika masih sama) IPK lebih tinggi,
         4. (jika masih sama) ID, agar urutan deterministik.
    Mengisi field "peringkat" dan "seri" (True bila skornya sama dengan data lain).
    """
    urut = sorted(hasil, key=lambda h: (-h["skor"], h["penghasilan"], -h["ipk"], h["id"]))
    jumlah_per_skor = {}
    for h in urut:
        jumlah_per_skor[h["skor"]] = jumlah_per_skor.get(h["skor"], 0) + 1
    for i, h in enumerate(urut, start=1):
        h["peringkat"] = i
        h["seri"] = jumlah_per_skor[h["skor"]] > 1
    return urut


# =============================================================================
# 8. PROSES 5 - MENYIMPAN OUTPUT
# =============================================================================

def _gaya_header(ws, jumlah_kolom):
    isi = PatternFill("solid", start_color="1F3864")
    sisi = Side(style="thin", color="999999")
    for k in range(1, jumlah_kolom + 1):
        sel = ws.cell(row=1, column=k)
        sel.font = Font(bold=True, color="FFFFFF")
        sel.fill = isi
        sel.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        sel.border = Border(top=sisi, bottom=sisi, left=sisi, right=sisi)
    ws.row_dimensions[1].height = 36


def simpan_output(peringkat_terpilih, path_output):
    """Menyimpan N data terbaik ke peringkat.xlsx dengan format dari soal:
    Peringkat | ID | IPK | Penghasilan orang tua | Skor (hasil defuzzification)
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Peringkat"
    ws.append(["Peringkat", "ID", NAMA_ATRIBUT_1, NAMA_ATRIBUT_2,
               "Skor (hasil defuzzification)"])
    for h in peringkat_terpilih:
        ws.append([h["peringkat"], h["id"], h["ipk"], h["penghasilan"], h["skor"]])
    _gaya_header(ws, 5)
    for baris in range(2, ws.max_row + 1):
        for kol in range(1, 6):
            ws.cell(row=baris, column=kol).alignment = Alignment(horizontal="center")
        ws.cell(row=baris, column=3).number_format = "0.00"
        ws.cell(row=baris, column=4).number_format = "0.0"
        ws.cell(row=baris, column=5).number_format = "0." + "0" * PRESISI_SKOR
    for kol, lebar in enumerate([11, 8, 8, 24, 20], start=1):
        ws.column_dimensions[get_column_letter(kol)].width = lebar
    wb.save(path_output)


def simpan_detail(semua_terurut, path_detail):
    """(Opsional) Menyimpan seluruh 50 pendaftar beserta derajat keanggotaan,
    kekuatan penyulutan per label output, dan skor. Untuk bahan analisis."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Detail"
    kepala = ["Peringkat", "ID", "IPK", "Penghasilan (juta)",
              "IPK:Rendah", "IPK:Sedang", "IPK:Tinggi",
              "Peng:Rendah", "Peng:Sedang", "Peng:Tinggi"]
    kepala += [f"alpha {lab}" for lab in MF_OUTPUT]
    kepala += ["Skor", "Terpilih", "Skor kembar"]
    ws.append(kepala)
    for h in semua_terurut:
        ws.append([h["peringkat"], h["id"], h["ipk"], h["penghasilan"],
                   *[round(h["mu_ipk"][l], 4) for l in MF_IPK],
                   *[round(h["mu_peng"][l], 4) for l in MF_PENGHASILAN],
                   *[round(h["alpha_output"][l], 4) for l in MF_OUTPUT],
                   h["skor"], "Ya" if h["peringkat"] <= JUMLAH_TERPILIH else "Tidak",
                   "Ya" if h["seri"] else "Tidak"])
    _gaya_header(ws, len(kepala))
    for k in range(1, len(kepala) + 1):
        ws.column_dimensions[get_column_letter(k)].width = 12
    ws.freeze_panes = "C2"
    wb.save(path_detail)


# =============================================================================
# 9. PROGRAM UTAMA
# =============================================================================

def tampilkan_tabel(terpilih):
    """Mencetak tabel peringkat ke layar."""
    print(f"\n{'Peringkat':<10}{'ID':<6}{'IPK':>6}{'Penghasilan(jt)':>17}{'Skor':>12}")
    print("-" * 51)
    for h in terpilih:
        print(f"{h['peringkat']:<10}{h['id']:<6}{h['ipk']:>6.2f}"
              f"{h['penghasilan']:>17.1f}{h['skor']:>12.{PRESISI_SKOR}f}")


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    simpan_detail_semua = "--detail" in argv
    file_input = args[0] if len(args) > 0 else "beasiswa_ukt.xlsx"
    file_output = args[1] if len(args) > 1 else "peringkat.xlsx"

    # 1) baca data
    data = baca_data(file_input)
    print(f"Membaca {len(data)} pendaftar dari '{file_input}'.")

    # 2-4) fuzzifikasi, inferensi, defuzzifikasi untuk semua pendaftar
    hasil = proses_semua(data)

    # pemeringkatan + tie-break
    semua_terurut = urutkan_peringkat(hasil)
    terpilih = semua_terurut[:JUMLAH_TERPILIH]

    # tampilkan & 5) simpan
    print(f"\n{JUMLAH_TERPILIH} penerima beasiswa UKT terbaik:")
    tampilkan_tabel(terpilih)

    skor_seri = sorted({h["skor"] for h in terpilih if h["seri"]}, reverse=True)
    if skor_seri:
        print("\nCatatan: ada skor yang sama pada 10 besar:", skor_seri,
              "-> diurutkan dengan aturan tie-break (penghasilan lebih kecil, lalu IPK lebih tinggi).")
    else:
        print("\nCatatan: tidak ada skor yang sama pada 10 besar (aturan tie-break tidak dipakai).")

    simpan_output(terpilih, file_output)
    print(f"\nTersimpan: '{file_output}'")
    if simpan_detail_semua:
        file_detail = "detail_semua_pendaftar.xlsx"
        simpan_detail(semua_terurut, file_detail)
        print(f"Tersimpan: '{file_detail}' (detail 50 pendaftar)")


if __name__ == "__main__":
    main(sys.argv)
