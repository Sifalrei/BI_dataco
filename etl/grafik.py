"""Pengaturan tampilan grafik untuk laporan (gambar PNG)."""
import matplotlib

matplotlib.use("Agg")   # menyimpan gambar ke file tanpa membuka jendela
import matplotlib.pyplot as plt

from etl import config

BIRU = "#257de0"        # warna utama (satu seri)
ORANYE = "#f47230"      # warna seri kedua
ABU = "#c4c4c4"         # warna pembanding yang tidak disorot
TEKS = "#191919"
TEKS_2 = "#666666"
GARIS_BANTU = "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.edgecolor": GARIS_BANTU,
    "axes.labelcolor": TEKS_2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GARIS_BANTU,
    "grid.linewidth": 0.8,
    "xtick.color": TEKS_2,
    "ytick.color": TEKS_2,
    "text.color": TEKS,
    "legend.frameon": False,
})


def folder_gambar():
    folder = config.FOLDER_OUTPUT / "analitik"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def simpan(fig, nama_file):
    lokasi = folder_gambar() / nama_file
    fig.tight_layout()
    fig.savefig(lokasi, facecolor="white")
    plt.close(fig)
    return lokasi


def format_ribuan(ax, sumbu="y", awalan=""):
    """Menampilkan angka sumbu dengan pemisah ribuan, misalnya $1.000.000."""
    fmt = matplotlib.ticker.FuncFormatter(lambda x, _: f"{awalan}{x:,.0f}".replace(",", "."))
    (ax.yaxis if sumbu == "y" else ax.xaxis).set_major_formatter(fmt)
