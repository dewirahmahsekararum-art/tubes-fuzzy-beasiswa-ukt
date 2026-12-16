# -*- coding: utf-8 -*-
"""
Pembuat grafik untuk laporan (BUKAN bagian proses fuzzy utama).
Membaca desain MF/rule langsung dari fuzzy_beasiswa_ukt.py sehingga grafik
selalu konsisten dengan kode program. Hasil disimpan di folder grafik/.

Jalankan:  python buat_grafik.py     (butuh matplotlib)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import fuzzy_beasiswa_ukt as F

OUT = "grafik"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})
WARNA_IN = {"Rendah": "#4C78A8", "Sedang": "#F58518", "Tinggi": "#54A24B"}
WARNA_OUT = ["#C7E9C0", "#A1D99B", "#74C476", "#31A354", "#006D2C"]


def kurva(params, xs):
    return [F.fungsi_keanggotaan(x, params) for x in xs]


def grafik_mf_input(data):
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    spek = [(axs[0], F.MF_IPK, np.linspace(0, 4, 801), "IPK", (2.4, 4.0),
             [h["ipk"] for h in data]),
            (axs[1], F.MF_PENGHASILAN, np.linspace(0, 20, 801),
             "Penghasilan orang tua (juta rupiah/bulan)", (0, 18),
             [h["penghasilan"] for h in data])]
    for ax, mf, xs, label, xlim, nilai in spek:
        for lab, p in mf.items():
            ax.plot(xs, kurva(p, xs), lw=2.4, color=WARNA_IN[lab], label=lab)
        ax.plot(nilai, [-0.05] * len(nilai), "|", color="#444", ms=9, alpha=.7,
                label="data (50)")
        ax.set_xlim(*xlim); ax.set_ylim(-0.1, 1.08)
        ax.set_xlabel(label); ax.set_ylabel("derajat keanggotaan μ")
        ax.grid(alpha=.25)
    axs[0].set_title("(a) Fungsi keanggotaan IPK", loc="left", fontsize=10.5)
    axs[1].set_title("(b) Fungsi keanggotaan penghasilan", loc="left", fontsize=10.5)
    axs[1].legend(loc="center right", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig1_mf_input.png", dpi=200); plt.close(fig)


def grafik_mf_output():
    zs = np.linspace(0, 100, 1001)
    fig, ax = plt.subplots(figsize=(8.4, 3.3))
    for (lab, p), w in zip(F.MF_OUTPUT.items(), WARNA_OUT):
        ax.plot(zs, kurva(p, zs), lw=2.4, color=w, label=lab)
        ax.fill_between(zs, kurva(p, zs), color=w, alpha=.18)
    ax.set_xlabel("Skor kelayakan"); ax.set_ylabel("derajat keanggotaan μ")
    ax.set_ylim(0, 1.05); ax.set_xlim(0, 100); ax.grid(alpha=.25)
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.22), frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig2_mf_output.png", dpi=200); plt.close(fig)


def _agregasi(alpha, zs):
    return np.array([max([min(a, F.fungsi_keanggotaan(z, F.MF_OUTPUT[l]))
                          for l, a in alpha.items() if a > 0] or [0]) for z in zs])


def grafik_defuzz(hasil_per_id):
    zs = np.linspace(0, 100, 1001)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for ax, id_ in zip(axs, ["M45", "M06"]):
        h = hasil_per_id[id_]
        mu = _agregasi(h["alpha_output"], zs)
        for (lab, p), w in zip(F.MF_OUTPUT.items(), WARNA_OUT):
            ax.plot(zs, kurva(p, zs), color=w, lw=1, ls=":")
        ax.fill_between(zs, mu, color="#31A354", alpha=.45, label="hasil agregasi")
        ax.plot(zs, mu, color="#006D2C", lw=1.8)
        ax.axvline(h["skor"], color="#C0392B", lw=2)
        ax.text(h["skor"] - 1.5, 1.0, f"centroid = {h['skor']:.2f}", color="#C0392B",
                fontsize=9.5, va="top", ha="right")
        ax.set_title(f"{id_}  (IPK {h['ipk']:.2f}; penghasilan {h['penghasilan']:.1f} jt)",
                     loc="left", fontsize=10.5)
        ax.set_xlabel("Skor kelayakan"); ax.set_xlim(0, 100); ax.set_ylim(0, 1.05)
        ax.grid(alpha=.25)
    axs[0].set_ylabel("derajat keanggotaan μ")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig3_defuzzifikasi.png", dpi=200); plt.close(fig)


def grafik_peta(semua):
    F.RESOLUSI_CENTROID = 0.25         # resolusi kasar hanya untuk peta (cepat)
    gi = np.linspace(2.6, 4.0, 57)
    gp = np.linspace(0, 18, 73)
    Z = np.zeros((len(gp), len(gi)))
    for r, p in enumerate(gp):
        for c, i in enumerate(gi):
            a, _ = F.inferensi(*F.fuzzifikasi(i, p))
            Z[r, c] = F.defuzzifikasi(a)
    fig, ax = plt.subplots(figsize=(8, 5.6))
    cs = ax.contourf(gi, gp, Z, levels=np.linspace(0, 100, 21), cmap="Greens")
    fig.colorbar(cs, ax=ax, label="Skor kelayakan (defuzzification)")
    ter = [h for h in semua if h["peringkat"] <= F.JUMLAH_TERPILIH]
    lain = [h for h in semua if h["peringkat"] > F.JUMLAH_TERPILIH]
    ax.scatter([h["ipk"] for h in lain], [h["penghasilan"] for h in lain], s=26,
               facecolors="white", edgecolors="#555", lw=1, label="tidak terpilih")
    ax.scatter([h["ipk"] for h in ter], [h["penghasilan"] for h in ter], s=34,
               color="#C0392B", label="terpilih (10 besar)", zorder=3)
    geser = {"M42": (3, -11), "M49": (-22, -10), "M24": (-26, 4),     # label yang berdesakan
             "M41": (6, -3), "M46": (6, 3)}
    for h in ter:
        ax.annotate(h["id"], (h["ipk"], h["penghasilan"]), xytext=geser.get(h["id"], (4, 4)),
                    textcoords="offset points", fontsize=7.5, color="#7B1E14",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=.8))
    ax.set_xlabel("IPK"); ax.set_ylabel("Penghasilan orang tua (juta rupiah/bulan)")
    ax.legend(loc="upper left", frameon=True, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig4_peta_skor.png", dpi=200); plt.close(fig)
    F.RESOLUSI_CENTROID = 0.01


def grafik_top(semua):
    top = semua[:12]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ys = np.arange(len(top))[::-1]
    warna = ["#006D2C" if h["peringkat"] <= F.JUMLAH_TERPILIH else "#B8B8B8" for h in top]
    ax.barh(ys, [h["skor"] for h in top], color=warna, height=.68)
    for y, h in zip(ys, top):
        ax.text(h["skor"] + .6, y, f"{h['skor']:.2f}", va="center", fontsize=8.5)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{h['peringkat']}. {h['id']}" for h in top])
    ax.axhline(len(top) - F.JUMLAH_TERPILIH - .5, color="#C0392B", ls="--", lw=1.2)
    ax.text(99, len(top) - F.JUMLAH_TERPILIH - .35, "batas kuota 10", color="#C0392B", fontsize=8.5, ha="right", va="top")
    ax.set_xlim(0, 100); ax.set_xlabel("Skor kelayakan")
    ax.grid(axis="x", alpha=.25)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig5_top12.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    data = F.baca_data("beasiswa_ukt.xlsx")
    semua = F.urutkan_peringkat(F.proses_semua(data))
    grafik_mf_input(data)
    grafik_mf_output()
    grafik_defuzz({h["id"]: h for h in semua})
    grafik_peta(semua)
    grafik_top(semua)
    print("Grafik tersimpan di folder:", OUT)
