"""
Analisis data calon TNI (refactor).
- Membaca data dari "calon_tni.csv" di folder kerja.
- Jika tidak ada, akan fallback ke file CSV yang diunggah (jalankan apa adanya).
- Output disusun agar sama dengan contoh/gambar.
"""

from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd


# =========================
# Util
# =========================
def _first_existing_path(candidates: list[str]) -> Path:
    for c in candidates:
        p = Path(c)
        if p.exists():
            return p
    raise FileNotFoundError(
        "Tidak menemukan file CSV pada kandidat path: " + ", ".join(candidates)
    )


def load_dataset() -> pd.DataFrame:
    """
    Membaca dataset dan merapikan nama kolom agar: nama, alamat, tinggi.
    """
    candidates = [
        "calon_tni.csv",  # nama standar di folder kerja
        "/mnt/data/e79d4f64-e798-413c-812d-c86a09a009d4.csv",  # fallback (file yang diunggah)
    ]
    csv_path = _first_existing_path(candidates)
    df = pd.read_csv(csv_path)

    df.columns = df.columns.str.strip().str.lower()
    expected = {"nama", "alamat", "tinggi"}
    if not expected.issubset(df.columns):
        raise ValueError(
            f"Kolom wajib {expected} tidak lengkap. Kolom yang ada: {list(df.columns)}"
        )

    # kembalikan hanya kolom yang diperlukan dan urutkan
    return df[["nama", "alamat", "tinggi"]]


def add_categories(df: pd.DataFrame) -> pd.DataFrame:
    """
    Kategori seperti pada contoh:
      - Pendek : tinggi < 170
      - Sedang : 170 <= tinggi <= 178
      - Tinggi : tinggi > 178
    """
    out = df.copy()
    conditions = [
        out["tinggi"] < 170,
        (out["tinggi"] >= 170) & (out["tinggi"] <= 178),
        out["tinggi"] > 178,
    ]
    choices = ["Pendek", "Sedang", "Tinggi"]
    out["kategori"] = np.select(conditions, choices, default="Sedang")
    return out


# =========================
# Main
# =========================
def main() -> None:
    df = load_dataset()

    # === Data Calon TNI ===
    print("=== Data Calon TNI ===")
    print(df.to_string(index=True))

    # Statistik dasar (describe() pakai std sampel, sesuai contoh)
    stats = df["tinggi"].describe()
    print("\n=== Statistik Dasar Tinggi Badan ===")
    print(stats)

    # Di atas rata-rata
    mean_h = stats["mean"]
    above_mean = df[df["tinggi"] > mean_h]
    print(f"\n=== Calon di atas rata-rata tinggi ({mean_h:.2f} cm) ===")
    print(above_mean.to_string(index=True))

    # Urut tertinggi → terendah
    sorted_df = df.sort_values("tinggi", ascending=False)
    print("\n=== Urutan dari Tertinggi ke Terendah ===")
    print(sorted_df.to_string(index=True))

    # Tambah kategori & hitung
    with_cat = add_categories(df)
    print("\n=== Data dengan Kategori ===")
    print(with_cat.to_string(index=True))

    print("\n=== Jumlah Calon per Kategori ===")
    counts = with_cat["kategori"].value_counts()
    print(counts)

    # Statistik lanjutan (standar deviasi & variansi sampel: ddof=1)
    std_sample = df["tinggi"].std(ddof=1)
    var_sample = df["tinggi"].var(ddof=1)
    print("\n=== Statistik Lanjutan Tinggi Badan ===")
    print(f"Standar Deviasi: {std_sample:.2f}")
    print(f"Variansi: {var_sample:.2f}")

    # Calon tertinggi
    top_row = sorted_df.iloc[0]
    print("\n=== Calon dengan Tinggi Badan Tertinggi ===")
    print(f"Nama: {top_row['nama']}")
    print(f"Alamat: {top_row['alamat']}")
    print(f"Tinggi: {top_row['tinggi']} cm")


if __name__ == "__main__":
    main()