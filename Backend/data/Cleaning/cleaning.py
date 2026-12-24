"""
Cara pakai:  py cleaning_makanan_bali.py [file_input] [folder_output]

Isi kosong diambil berurutan dari: duplikat -> baris judul artikel -> isi_manual.csv
"""
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

FILE_INPUT = "../Data-Collection/data_makanan_bali.csv"
FOLDER_OUTPUT = "."
FILE_MANUAL = "isi_manual.csv"          # diisi sendiri, disimpan di folder output
KOLOM = ["deskripsi", "resep", "sejarah"]

# Nama berbeda tetapi makanan yang sama. Tambahkan setelah kamu cek sendiri.
ALIAS = {
    "Cara Bikin Sate Lilit Ayam": "Sate Lilit",
    "Sate Lilit Ayam Bali": "Sate Lilit",
    "Jukut Srombotan": "Serombotan",
    "Bebek atau Ayam Betutu": "Bebek dan Ayam Betutu",
    "Sate Languan/Pusut": "Sate Languan",
    "Sate Pelecing": "Sate Plecing",
    "Rujak Kuah Pindang dan Rujak Bulung": "Rujak Bulung dan Rujak Kuah Pindang",
}

# Bukan makanan -> dibuang (dicek pada nama, huruf kecil)
BUKAN_MAKANAN = [
    r"^(tags|take a deeper read|berita terbaru lainnya|saksikan video pilihan berikut ini|website djkn)\s*:?$",
    r"^video\s*:",
    r"^\d+\s+[a-z]",                                    # "25 Makanan Khas Bali"
    r"teknik memasak|tips memasak|kunci utama|wajib dicoba|yang menggugah selera",
    r"\b(topeng|udeng|iket kepala|kain|kaos|baju|kebaya|rotan|perhiasan|perak|ukiran|lukisan|kerajinan|gantungan kunci)\b",
    r"\b(promo|diskon|harga emas|pasar modal|perekonomian|mudik|bsu|cuaca|shio|smartphone|trading|senam|paud"
    r"|kesehatan|lapas|warga binaan|penerbangan|pelestarian|sekolah rakyat|pola makan|camilan asin|pistachio"
    r"|seorang ibu|gula darah)\b",
    r"\bsunda\b|bolognese|udon",
    r"\b(warung|resto|bakery|food corner|tanjung alam)\b",
    r"^(bahan-bahan|tumis|tuang|rebus|kukus|campur tumisan)\b",   # langkah resep
]
# Baris terbuang yang isinya tentang satu makanan: potongan judul -> nama makanan
PINDAHKAN = {
    "resep sambal matah": "Sambal Matah",
    "website djkn": "Loloh Cemcem",
    "sate lilit bali dan tumis": "Sate Lilit",
}
TAKARAN = re.compile(r"\d\s*(gr|gram|kg|sdt|sdm|siung|butir|buah|batang|lembar|ruas|ml|liter|ekor|sendok)\b", re.I)
SAMPAH_TEKS = re.compile(
    r"^(term of use|memuat berita|anda menyukai artikel|jangan sampai ketinggalan)"
    r"|^\w+,\s*\d{1,2}\s+\w+\s+\d{4}\s*\|\s*\d{1,2}[.:]\d{2}\s*WIB$", re.I)
EJAAN = {"jaja": "jaje", "jajak": "jaje", "jajan": "jaje", "srombotan": "serombotan",
         "urab": "urap", "jenggo": "jinggo", "pelecing": "plecing", "sambel": "sambal", "ketipat": "tipat"}


def teks(x):
    if not isinstance(x, str):
        return ""
    x = re.sub(r"[\u200b-\u200d\u2060\ufeff]", "", unicodedata.normalize("NFKC", x))
    x = re.sub(r"\s+", " ", x).strip()
    return "" if SAMPAH_TEKS.search(x) else x


def rapikan_nama(n):
    n = re.sub(r"^\d+\s*[.)]\s*", "", n)
    if n not in ALIAS:
        n = re.split(r"\s*[,:|(]\s*|\s+[–—-]\s+|\s+/\s+", n)[0]
    n = re.sub(r"^(resep|makanan tradisional khas bali|makanan khas bali|masakan nikmat|camilan unik)\s+", "", n, flags=re.I)
    n = re.split(r"\s+(?:ala|untuk)\s+", n, flags=re.I)[0]
    n = re.sub(r"\s+(masakan khas bali|camilan khas bali|khas bali|dari bali)$", "", n, flags=re.I).strip(" .")
    n = " ".join(k if k in ("dan", "atau") or not k.islower() else k.capitalize()
                 for k in n.replace(" & ", " dan ").split())
    return ALIAS.get(n, n)


def kunci(nama):
    kata = [EJAAN.get(w, w) for w in re.findall(r"[a-z0-9]+", nama.lower()) if w not in ("khas", "bali")]
    if len(kata) > 1 and kata[0] == "jaje":
        kata = kata[1:]
    return "".join(kata) or nama.lower()


def main():
    masuk = Path(sys.argv[1] if len(sys.argv) > 1 else FILE_INPUT)
    keluar = Path(sys.argv[2] if len(sys.argv) > 2 else FOLDER_OUTPUT)
    keluar.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(masuk, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    asli = df.copy()
    for k in ["nama", "sumber"] + KOLOM:
        df[k] = df[k].map(teks)
    df["sumber"] = df["sumber"].str.replace(r"#.*$", "", regex=True)
    # teks di kolom resep dipakai sebagai deskripsi kalau deskripsinya kosong
    df.loc[df["deskripsi"] == "", "deskripsi"] = df["resep"]
    # resep hanya dianggap resep kalau punya takaran / daftar bahan / cara membuat
    df.loc[~df["resep"].map(lambda x: bool(TAKARAN.search(x) or re.search(r"bahan\s*:|cara membuat", x, re.I))), "resep"] = ""

    terima, tunda, buang = [], [], []
    for i, b in df.iterrows():
        rendah = b["nama"].lower()
        if len(rendah) < 3 or any(re.search(p, rendah) for p in BUKAN_MAKANAN) \
                or re.search(r"lokasinya berada|jam buka setiap hari", b["deskripsi"], re.I):
            buang.append(i)
            continue
        nama = rapikan_nama(b["nama"])
        kalimat = re.search(r" (merupakan|adalah) ", rendah)
        if kalimat or not nama or len(nama.split()) > 7:
            tunda.append(i)                    # judul artikel / kalimat
        else:
            terima.append((i, nama))

    t = df.loc[[i for i, _ in terima]].copy()
    t["nama"] = [n for _, n in terima]
    t["kunci"] = t["nama"].map(kunci)
    t["skor"] = t[KOLOM].ne("").sum(axis=1) * 100000 + t[KOLOM].apply(lambda c: c.str.len()).sum(axis=1)

    hasil = {}
    for k, g in t.sort_values("skor", ascending=False, kind="stable").groupby("kunci", sort=False):
        baris = {"nama": g["nama"].mode()[0], "sumber": []}
        for kol in KOLOM:                      # ambil dari duplikat pertama yang terisi
            isi = g[g[kol] != ""]
            baris[kol] = isi[kol].iloc[0] if len(isi) else ""
            if len(isi):
                baris["sumber"].append(isi["sumber"].iloc[0])
        baris["sumber"] = baris["sumber"] or [g["sumber"].iloc[0]]
        hasil[k] = baris

    def isi_kosong(k, data, sumber):
        dipakai = False
        for kol in KOLOM:
            if not hasil[k][kol] and data.get(kol):
                hasil[k][kol] = data[kol]
                dipakai = True
        if dipakai and sumber:
            hasil[k]["sumber"].append(sumber)
        return dipakai

    # Selamatkan isi dari baris judul artikel / kalimat
    selamat = 0
    for i in tunda:
        b = df.loc[i].to_dict()
        judul = re.sub(r"^\d+\s*[.)]\s*", "", b["nama"])
        cocok = [k for k, v in hasil.items()
                 if re.search(rf"\b{re.escape(v['nama'].lower())}\b", judul.lower())]
        if cocok:
            k = max(cocok, key=lambda x: len(hasil[x]["nama"]))
            if re.search(r" (merupakan|adalah) ", judul) and not b["deskripsi"]:
                b["deskripsi"] = judul
            if isi_kosong(k, b, b["sumber"]):
                selamat += 1
                continue
        buang.append(i)

    # Pindahkan isi baris terbuang ke makanan yang sesuai
    for i in list(buang):
        b = df.loc[i].to_dict()
        for potongan, nama in PINDAHKAN.items():
            k = kunci(nama)
            if potongan in b["nama"].lower() and k in hasil and isi_kosong(k, b, b["sumber"]):
                selamat += 1
                buang.remove(i)
                break

    # Deskripsi masih kosong: cari kalimat "<nama> adalah/merupakan ..." di semua baris
    for k, v in hasil.items():
        if v["deskripsi"]:
            continue
        pola = re.compile(rf"{re.escape(v['nama'])}( sendiri)?( juga)? (adalah|merupakan)\b", re.I)
        for _, b in df.iterrows():
            kalimat = next((q for kol in KOLOM for q in re.split(r"(?<=[.!?])\s+", b[kol]) if pola.match(q)), None)
            if kalimat:
                isi_kosong(k, {"deskripsi": kalimat}, b["sumber"])
                break

    # Isian manual
    manual = keluar / FILE_MANUAL
    if manual.exists():
        for b in pd.read_csv(manual, encoding="utf-8-sig", dtype=str, keep_default_na=False,
                             sep=None, engine="python").to_dict("records"):
            nama = rapikan_nama(teks(b.get("nama", "")))
            if not nama:
                continue
            data = {k: teks(b.get(k, "")) for k in KOLOM}
            k = kunci(nama)
            if k in hasil:
                isi_kosong(k, data, b.get("sumber", ""))
            else:                               # judul baru buatanmu
                hasil[k] = {"nama": nama, **data, "sumber": [b.get("sumber", "")]}

    bersih = pd.DataFrame(hasil.values())
    bersih["sumber"] = bersih["sumber"].map(lambda s: " | ".join(dict.fromkeys(x for x in s if x)))
    bersih = bersih[["nama"] + KOLOM + ["sumber"]].sort_values("nama", key=lambda s: s.str.lower())

    simpan = lambda d, n: d.to_csv(keluar / n, index=False, encoding="utf-8-sig")
    simpan(bersih, "data_makanan_bali_bersih.csv")
    simpan(bersih[bersih[KOLOM].eq("").any(axis=1)], "perlu_diisi.csv")
    simpan(asli.loc[sorted(buang)], "data_makanan_bali_dibuang.csv")

    print("Baris awal :", len(df))
    print("Judul unik :", len(bersih))
    print("Dibuang    :", len(buang), "| diselamatkan dari judul artikel:", selamat)
    for k in KOLOM:
        print(f"Kosong {k:10}: {bersih[k].eq('').sum()}")


if __name__ == "__main__":
    main()