import argparse
import csv
import json
import os
import re
import time
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

FILE = "data_makanan_bali.csv"
WIKI = "https://id.wikipedia.org/wiki/Daftar_hidangan_Bali"
kolom = ["nama", "deskripsi", "resep", "sejarah", "sumber"]

POLA_RESEP = r"\b(bahan|bumbu|terbuat|dibuat|diolah|dimasak|digoreng|direbus|dikukus|dipanggang|dibakar|campuran)\b"
POLA_SEJARAH = r"\b(sejarah|asal[- ]usul|berasal|dahulu|dulunya|awalnya|zaman|leluhur|turun[- ]temurun|kerajaan)\b"
POLA_NOMOR = r"^(?:\d+\s*[.)]\s*)+"
POLA_JUDUL_RESEP = r"\b(bahan|bumbu|cara membuat|cara memasak|langkah)\b"
POLA_JUDUL_SAMPAH = r"(baca juga|artikel terkait|berita terkait|komentar|related|bagikan|terpopuler)"

RRI = "https://rri.co.id/denpasar/kuliner/"
DETIK = "https://www.detik.com/bali/kuliner/"
IDN = "https://www.idntimes.com/food/"
JAWAPOS = "https://www.jawapos.com/kuliner/"

sumber_data = [
    WIKI,
    "https://inivie.com/discover-bali/makanan-tradisional-bali",
    "https://inivie.com/discover-bali/jajanan-khas-bali-yang-wajib-dicoba",
    "https://www.mysantika.com/blog/makanan-khas-bali-yang-wajib-dicoba",
    DETIK + "d-6371471/25-makanan-khas-bali-yang-enak-dan-wajib-dicoba-saat-berlibur",
    DETIK + "d-6379637/12-minuman-khas-bali-yang-enak-dan-menyegarkan",
    DETIK + "d-7516682/5-makanan-khas-buleleng-cita-rasa-yang-tak-boleh-dilewatkan",
    DETIK + "d-8089091/sensasi-pedas-dan-gurih-menjelajahi-7-makanan-khas-bali-yang-bikin-ketagihan",
    DETIK + "d-6111471/resep-ayam-betutu-khas-bali-nikmat-pedasnya-menggugah-selera",
    DETIK + "d-6480238/6-sambal-khas-bali-lengkap-dengan-resepnya",
    DETIK + "d-6100365/mencicipi-entil-menu-khas-pupuan-awalnya-hanya-ada-saat-galungan",
    "https://8islandadventure.com/id/blog/makanan-khas-bali",
    "https://thewonderspace.com/blog/makanan-tradisional-bali",
    "https://gosekadventurebali.com/id/journal/makanan-khas-bali",
    "https://bikinigaragebali.com/blog/makanan-khas-bali-halal/",
    IDN + "diet/minuman-khas-bali-c1c2-01-nz139-xx1nfp",
    IDN + "diet/jajanan-khas-bali-c1c2-01-wvrfk-l20z5f",
    IDN + "dining-guide/kuliner-khas-bali-untuk-traveler-00-zn1gw-ndb7ld",
    IDN + "dining-guide/makanan-khas-bali-2-00-vrjcn-gr9g21",
    IDN + "recipe/resep-bumbu-bali-2-00-z5hk4-wq29x3",
    "https://bali.idntimes.com/food/dining-guide/8-masakan-tradisional-berkuah-khas-bali-ada-yang-ekstrem-00-z9kr1-gk9zcv",
    "https://cinchy.life/id/blog/minuman-khas-bali-yang-wajib-dicoba",
    "https://www.orami.co.id/magazine/makanan-khas-bali",
    "https://www.gramedia.com/best-seller/makanan-khas-bali",
    "https://gramedia.com/best-seller/oleh-oleh-khas-bali/",
    "https://www.goodnewsfromindonesia.id/ragam/budaya/makanan-khas-bali",
    "https://www.goodnewsfromindonesia.id/2026/08/05/rekomendasi-oleh-oleh-khas-bali",
    "https://www.telkomsel.com/jelajah/jelajah-lifestyle/makanan-khas-bali-yang-wajib-kamu-coba",
    "https://kumparan.com/jendela-dunia/7-rekomendasi-jajanan-enak-di-bali-1ywFO7Qn1Nm",
    JAWAPOS + "2606150271/7-rekomendasi-kuliner-tradisional-khas-bali-yang-wajib-dicicipi-saat-berkunjung",
    JAWAPOS + "2606030235/10-kuliner-khas-bali-yang-wajib-dicoba-dari-ayam-betutu-hingga-sate-plecing",
    JAWAPOS + "2601060089/10-kuliner-andalan-wisatawan-wajib-dicoba-saat-liburan-ke-bali",
    JAWAPOS + "2610210425/resep-sate-lilit-ayam-dan-ikan-khas-bali-dengan-sambal-matah",
    JAWAPOS + "2610280458/bikin-makan-makin-lahap-ini-resep-sambal-matah-khas-bali-yang-wajib-dicoba",
    "https://www.traveloka.com/id-id/explore/culinary/8-rekomendasi-minuman-khas-bali-acc/83356",
    "https://mamikos.com/info/oleh-oleh-makanan-khas-bali-gnr/",
    "https://www.cnnindonesia.com/gaya-hidup/20220208155735-275-756577/9-rekomendasi-oleh-oleh-khas-bali-yang-perlu-dibeli/amp",
    "https://www.popmama.com/life/health/oleh-oleh-khas-bali-dan-harganya-00-1pn9s-zn0snh/amp",
    "https://momsmoney.kontan.co.id/news/bingung-cari-oleh-oleh-dari-bali-intip-dulu-beberapa-inspirasinya-berikut-ini",
    "https://www.bola.com/ragam/read/4616939/4-cara-membuat-masakan-bali-mudah-dan-halal",
    "https://www.merdeka.com/jabar/resep-masakan-khas-bali-yang-pedas-enak-dan-mudah-dibuat-kln.html",
    "https://www.kompas.tv/article/68709/menu-mudah-membuat-ayam-betutu-kuah-bali",
    "https://www.fimela.com/food/read/5518545/resep-ayam-betutu-khas-bali",
    "https://www.merahputih.com/post/read/resep-ayam-betutu-khas-bali",
    RRI + "2622420/ragam-jajanan-pasar-khas-bali-dengan-siraman-gula-merah-hingga-olahan-tumbuk",
    RRI + "2622335/menikmati-kelezatan-jajanan-ketan-hitam-khas-bali",
    RRI + "2622688/dedikasi-para-perajin-lokal-menjaga-keaslian-jaje-begina",
    "https://www.kompas.com/food/read/2021/03/14/211300275/15-sambal-khas-bali-wajib-dicoba-para-pencinta-pedas",
    "https://www.liputan6.com/regional/read/5219143/tak-hanya-sambal-matah-ini-ragam-sambal-khas-bali",
    "https://deweezz.com/makanan-khas-bali/",
    "https://inspirilo.com/makanan-khas-bali/",
    "https://sunbalitrans.com/article/40-makanan-khas-bali-yang-wajib-kamu-cicipi-saat-liburan",
    # URL tambahan
    "https://kumparan.com/kumparanfood/5-kuliner-khas-bali-yang-mulai-langka-pernah-coba-1ra7ymZvlY6",
    "https://www.goodnewsfromindonesia.id/indonesiana/wisata/rekomendasi-makanan-bali",
    RRI + "2462684/jaje-iwel-kuliner-legendaris-bali-yang-mulai-langka",
    RRI + "2462678/jaje-batun-bedil-camilan-masa-kecil-yang-bikin-rindu",
    "https://rri.co.id/singaraja/kuliner/2609923/pesona-jukut-undis-sup-kacang-hitam-legendaris-khas-buleleng-bali",
    "https://rri.co.id/nasional/2498248/hari-raya-galungan-dan-kuningan-intip-filosofi-dan-daftar-hidangan-tradisi-mebat",
    "https://www.grab.com/id/blog/laklak-jajanan-khas-bali-yang-selalu-membuat-datang-kembali/",
    "https://bali.viva.co.id/lifestyle/1117-makanan-khas-bali-yang-jarang-ditemui-di-restoran-tapi-dicari-wisatawan?page=all",
    "https://www.dejava.net/debali/makanan-khas-buleleng",
    "https://hotelier.id/makanan-khas-buleleng-bali/",
    "https://hartotrans.com/6-makanan-khas-buleleng-bali-yang-terkenal-lezat/",
    "https://www.liputan6.com/lifestyle/read/6045915/makan-malam-enak-di-kabupaten-buleleng-yang-wajib-dicoba",
    "https://www.liputan6.com/lifestyle/read/4835353/3-resep-sambal-nikmat-khas-bali-selain-sambal-matah",
    IDN.replace("www.", "bali.") + "recipe/resep-7-sambal-khas-bali-yang-bikin-lidah-bergoyang-00-lm183-728kfd",
    "https://www.kompas.tv/article/230423/lengkapi-perayaan-hari-raya-galungan-6-kuliner-khas-bali-ini-mesti-ada",
    "https://www.djkn.kemenkeu.go.id/kanwil-balinusra/baca-artikel/13538/Mengenal-Loloh-Cemcem-Minuman-Tradisional-Khas-Pulau-Dewata.html",
    "https://www.vacationindo.com/rahasia-masakan-bali/", 
    "https://www.liputan6.com/lifestyle/read/6273490/cara-bikin-sate-lilit-ayam-ala-bali-di-rumah-yang-gurih-dan-anti-lepas",
    "https://www.fimela.com/food/read/4675789/resep-sate-lilit-ayam-bali",
    "https://www.idntimes.com/food/recipe/resep-lawar-ayam-khas-bali-00-mw8d5-11zyw3",
    "https://rri.co.id/singaraja/kuliner/863723/lawar-makanan-khas-bali-super-lezat-dan-nikmat",
    "https://www.orami.co.id/magazine/resep-lawar-khas-bali",
    "https://www.idntimes.com/food/recipe/resep-membuat-tum-ayam-khas-bali-00-819v4-4zzds6/amp",
    "https://jawapos.com/kuliner/2505040311/menggugah-selera-resep-ayam-sere-lemo-khas-bali-yang-wajib-dicoba",
]


def header(url):
    if url.startswith(WIKI):  # Wikipedia meminta User-Agent yang jelas
        return {"User-Agent": "PengumpulDataMakananBali/1.0 (tugas belajar)"}
    return {"User-Agent": "Mozilla/5.0"}


def rapikan(teks):
    return " ".join(str(teks).split())


def bersih(el):
    return rapikan(el.get_text())


def ambil_kalimat(teks, pola):
    kalimat = re.split(r"(?<=[.!?])\s+", teks)
    return " ".join(k for k in kalimat if re.search(pola, k, re.IGNORECASE))


def diizinkan(url):
    """Cek robots.txt, yaitu aturan situs tentang halaman yang boleh diambil."""
    try:
        r = requests.get(urljoin(url, "/robots.txt"), headers=header(url), timeout=10)
    except requests.RequestException:
        return True
    if r.status_code != 200:
        return True
    aturan = RobotFileParser()
    aturan.parse(r.text.splitlines())
    return aturan.can_fetch(header(url)["User-Agent"], url)


def ambil_html(url, pakai_browser):
    params = {"single": 1} if "detik.com" in url else None

    if pakai_browser:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            halaman = browser.new_page()
            alamat = requests.Request("GET", url, params=params).prepare().url
            respons = halaman.goto(alamat, wait_until="domcontentloaded", timeout=30000)
            if respons and respons.status >= 400:
                raise ValueError(f"HTTP {respons.status}")
            halaman.wait_for_timeout(3000)
            html = halaman.content()
            browser.close()
        return html

    r = requests.get(url, params=params, headers=header(url), timeout=15)
    r.raise_for_status()
    if "html" not in r.headers.get("content-type", "").lower():
        raise ValueError("bukan halaman HTML (misalnya PDF)")
    return r.content


def baris_data(nama, paragraf, url, resep=""):
    semua = " ".join(paragraf)
    return {
        "nama": nama,
        "deskripsi": " ".join(paragraf[:3]),
        "resep": resep or ambil_kalimat(semua, POLA_RESEP),
        "sejarah": ambil_kalimat(semua, POLA_SEJARAH),
        "sumber": url,
    }


def teks_langkah(d):
    if isinstance(d, str):
        return [rapikan(BeautifulSoup(d, "html.parser").get_text(" "))]
    if isinstance(d, list):
        return [t for x in d for t in teks_langkah(x)]
    if isinstance(d, dict):
        return teks_langkah(d.get("itemListElement") or d.get("text") or [])
    return []


def dari_jsonld(soup, url):
    """Banyak situs resep menyimpan data rapi dalam format JSON-LD."""
    hasil = []
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            antrian = [json.loads(tag.string or "")]
        except ValueError:
            continue
        while antrian:
            d = antrian.pop(0)
            if isinstance(d, list):
                antrian += d
                continue
            if not isinstance(d, dict):
                continue
            antrian += [v for v in d.values() if isinstance(v, (list, dict))]
            tipe = d.get("@type")
            if "Recipe" not in (tipe if isinstance(tipe, list) else [tipe]):
                continue
            bahan = "; ".join(teks_langkah(d.get("recipeIngredient") or []))
            langkah = " ".join(teks_langkah(d.get("recipeInstructions") or []))
            if d.get("name") and (bahan or langkah):
                deskripsi = teks_langkah(d.get("description") or "")
                resep = f"Bahan: {bahan} | Langkah: {langkah}"
                hasil.append(baris_data(rapikan(d["name"]), deskripsi, url, resep))
    return hasil


def area_utama(soup):
    def panjang(el):
        return sum(len(p.get_text(strip=True)) for p in el.find_all("p"))

    badan = soup.body or soup
    calon = max(soup.find_all(["article", "main"]), key=panjang, default=None)
    if calon and panjang(calon) >= panjang(badan) * 0.5:
        return calon
    return badan


def potong_bagian(area):
    """Kelompokkan paragraf dan poin daftar di bawah judulnya masing-masing."""
    bagian = []
    for el in area.find_all(["h2", "h3", "p", "li"]):
        if el.name == "li" and el.find(["h2", "h3", "p", "li"]):
            continue
        teks = bersih(el)
        if el.name in ("h2", "h3"):
            bagian.append((teks, []))
        elif bagian and teks and not teks.lower().startswith("baca juga"):
            bagian[-1][1].append(teks)
    return bagian


def urai_wiki(soup, url):
    """Halaman Wikipedia ini berisi daftar nama saja, tanpa deskripsi."""
    isi = soup.select_one("div.mw-parser-output") or soup
    for x in isi.select("table, .navbox, .reflist, .toc"):
        x.decompose()
    return [{"nama": bersih(li), "sumber": url} for li in isi.find_all("li")]


def urai(html, url):
    soup = BeautifulSoup(html, "html.parser")
    if url == WIKI:
        return urai_wiki(soup, url)

    resep = dari_jsonld(soup, url)
    if resep:
        return resep

    h1 = soup.find("h1")
    judul = bersih(h1) if h1 else (bersih(soup.title) if soup.title else url)

    for sampah in soup(["script", "style", "nav", "header", "footer", "aside", "form", "noscript"]):
        sampah.decompose()
    area = area_utama(soup)
    bagian = [
        (nama, isi)
        for nama, isi in potong_bagian(area)
        if nama and not re.search(POLA_JUDUL_SAMPAH, nama, re.IGNORECASE)
    ]

    # 1. Artikel daftar bernomor
    bernomor = [
        baris_data(re.sub(POLA_NOMOR, "", nama), isi[:6], url)
        for nama, isi in bagian
        if re.match(POLA_NOMOR, nama) and isi
    ]
    if len(bernomor) >= 2:
        return bernomor

    # 2. Halaman satu resep (ada judul "Bahan" atau "Cara Membuat")
    isi_resep = [
        f"{nama}: {'; '.join(isi)}"
        for nama, isi in bagian
        if re.search(POLA_JUDUL_RESEP, nama, re.IGNORECASE) and isi
    ]
    semua_p = [bersih(p) for p in area.find_all("p") if bersih(p)]
    if isi_resep:
        return [baris_data(judul, semua_p[:6], url, " | ".join(isi_resep))]

    # 3. Daftar tanpa nomor, satu baris per subjudul
    per_judul = [baris_data(nama, isi[:6], url) for nama, isi in bagian if isi]
    if per_judul:
        return per_judul

    # 4. Halaman tanpa subjudul, satu baris untuk seluruh halaman
    return [baris_data(judul, semua_p, url)] if semua_p else []


def baca_csv():
    """Baca judul kolom, pemisah, dan baris yang sudah ada."""
    if not os.path.exists(FILE) or os.path.getsize(FILE) == 0:
        return None, ",", []
    with open(FILE, newline="", encoding="utf-8-sig") as f:
        pemisah = ";" if ";" in f.readline() else ","
        f.seek(0)
        pembaca = csv.DictReader(f, delimiter=pemisah)
        return pembaca.fieldnames, pemisah, list(pembaca)


def tambah_ke_csv(hasil):
    judul_lama, pemisah, lama = baca_csv()

    # Hanya melewati baris yang sama persis, supaya tidak dobel saat dijalankan ulang
    ada = {tuple(b.get(k) or "" for k in kolom) for b in lama}
    tambahan = []
    for b in hasil:
        isi = tuple(b.get(k) or "" for k in kolom)
        if isi not in ada:
            ada.add(isi)
            tambahan.append(b)

    fields = list(judul_lama or kolom)
    kurang = [k for k in kolom if k not in fields]
    tulis_ulang = judul_lama is None or bool(kurang)  # perlu kolom baru
    fields += kurang

    perlu_enter = False
    if judul_lama is not None:
        with open(FILE, "rb") as f:
            f.seek(-1, os.SEEK_END)
            perlu_enter = f.read(1) not in (b"\r", b"\n")

    mode, sandi = ("w", "utf-8-sig") if tulis_ulang else ("a", "utf-8")
    with open(FILE, mode, newline="", encoding=sandi) as f:
        if perlu_enter and not tulis_ulang:
            f.write("\r\n")
        w = csv.DictWriter(f, fieldnames=fields, delimiter=pemisah, extrasaction="ignore")
        if tulis_ulang:
            w.writeheader()
            w.writerows(lama)
        w.writerows(tambahan)
    return len(lama), len(tambahan)


def rapi_url(u):
    return u.split("#")[0].rstrip("/")


def url_belum_diambil():
    _, _, baris = baca_csv()
    sudah = {rapi_url(u) for b in baris for u in (b.get("sumber") or "").split(" ; ")}
    daftar = [u for u in sumber_data if rapi_url(u) not in sudah]
    print(len(sumber_data) - len(daftar), "URL sudah ada di CSV (dilewati),",
          len(daftar), "URL akan diambil.")
    return daftar


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url", nargs="*")
    parser.add_argument("--browser", action="store_true")
    args, _ = parser.parse_known_args()
    daftar = [u for u in args.url if u.startswith("http")] or url_belum_diambil()

    semua = []
    gagal = []

    for url in daftar:
        try:
            if not diizinkan(url):
                gagal.append((url, "dilarang oleh robots.txt"))
                continue
            hasil = urai(ambil_html(url, args.browser), url)
        except Exception as e:  # satu situs gagal tidak menghentikan yang lain
            gagal.append((url, e))
            continue

        print(len(hasil), "data dari", url)
        if not hasil:
            gagal.append((url, "tidak ada teks, coba --browser"))
        semua += hasil
        time.sleep(2)

    try:
        lama, baru = tambah_ke_csv(semua)
    except PermissionError:
        print("Tutup dulu file CSV di Excel, lalu jalankan lagi.")
        return
    print("Data lama:", lama, "| ditambahkan:", baru, "| total:", lama + baru)

    if gagal:
        print("\nBelum berhasil:")
        for url, sebab in gagal:
            print("-", url, "->", sebab)


if __name__ == "__main__":
    main()