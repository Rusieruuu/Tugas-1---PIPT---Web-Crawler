import requests
from bs4 import BeautifulSoup
import time
import os

print("=== PROGRAM CRAWLER KOMPAS OTOMATIS TUGAS 1 PIPT ===")
print("Silakan isi data berikut sesuai dengan bagianmu di kelompok.\n")

# ==========================================
# INPUT INTERAKTIF USER
# ==========================================
kategori = input("1. Masukkan kategori (pilihan: nasional, regional, megapolitan, global, tekno, edukasi, money, bola, otomotif, lifestyle, health, travel, properti, lestari): ").strip().lower()
MAIN_URL = f"https://{kategori}.kompas.com"

urutan = input("2. Kamu anggota ke-berapa? (1/2/3/4/5): ")
nama_panggilan = input("3. Masukkan nama (untuk nama file): ").upper()
NIM = input("4. Masukkan NIM kamu: ")
INISIAL = input("5. Masukkan 3 huruf inisial namamu: ").upper()

# 1. Deteksi otomatis di mana folder tempat file crawler.py ini berada
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Format nama file output
NAMA_FILE = f"{urutan}_CRAWL_{nama_panggilan}.txt"

# 3. File akan selalu tersimpan berdampingan dengan crawler.py
OUTPUT_FILE = os.path.join(BASE_DIR, NAMA_FILE)

# HEADERS: Penyamaran agar tidak terdeteksi sebagai bot dan terkena 403 ERROR
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_article_links():
    print(f"\nMencari daftar artikel dari {MAIN_URL}...")
    try:
        response = requests.get(MAIN_URL, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        links = soup.find_all("a")
        article_links = []

        for link in links:
            href = link.get("href")
            # Memastikan link menuju ke halaman baca artikel Kompas
            if href and "kompas.com/read" in href:
                if href not in article_links:
                    article_links.append(href)

        return article_links # Mengembalikan semua link yang ada di halaman depan
    except Exception as e:
        print(f"Gagal mengakses {MAIN_URL}. Error: {e}")
        return []

def extract_article(url):
    article = requests.get(url, headers=HEADERS, timeout=10)

    # Cek apakah akses ditolak (403 Forbidden)
    if article.status_code == 403:
        raise Exception("Akses ditolak (403 ERROR) oleh server Kompas.")

    soup = BeautifulSoup(article.text, "html.parser")

    title_tag = soup.find("h1")
    title = title_tag.text.strip() if title_tag else "Tanpa Judul"

    paragraphs = soup.find_all("p")
    text = ""

    for p in paragraphs:
        paragraph = p.text.strip()

        # Filter teks iklan, footer, promosi, dan KETERANGAN FOTO
        if (
            paragraph != title
            and "Baca juga" not in paragraph
            and "Copyright" not in paragraph
            and "Kompas.com" not in paragraph
            and "Lestari KG Media" not in paragraph
            and "Selengkapnya" not in paragraph
            and "Berkelanjutan" not in paragraph
            and "Dapatkan update berita" not in paragraph
            and "Grup Telegram" not in paragraph
            and "WhatsApp Channel" not in paragraph
            and "Artikel ini telah tayang" not in paragraph
            and "video pilihan" not in paragraph
            and "KOMPAS.com/" not in paragraph
            and "KOMPAS.COM/" not in paragraph
            and "Foto:" not in paragraph
            and not paragraph.startswith("Dok.")
            and not paragraph.startswith("dok.")
            and not paragraph.startswith("Gridoto")
            # --------------------------------------------
            and len(paragraph) > 30  # Filter baris kosong & teks pendek
        ):
            text += paragraph + "\n"
    return title, text

def save_articles():
    article_links = get_article_links()

    if not article_links:
        print("\n[GAGAL] Tidak ada link artikel yang ditemukan.")
        return

    print("\nMemulai proses ekstraksi dan penyimpanan...\n")

    berhasil_disimpan = 0 # Menghitung jumlah artikel yang sukses

    # WAJIB: encoding ASCII dan line ending Windows (CR+LF)
    with open(OUTPUT_FILE, "w", encoding="ascii", errors="ignore", newline='\r\n') as file:

        for url in article_links:
            # Berhenti kalau sudah genap 25 artikel
            if berhasil_disimpan >= 25:
                break

            try:
                print(f"Mencoba mengambil -> {url}")
                title, text = extract_article(url)

                # Jika judul tidak kosong dan bukan Error, baru kita simpan
                if title and title != "Tanpa Judul" and text.strip() != "":
                    berhasil_disimpan += 1
                    print(f"[SUKSES {berhasil_disimpan}/25] Tersimpan: {title[:30]}...")

                    # Format penulisan tag sesuai instruksi [cite: 55-63]
                    file.write("<DOC>\n")
                    file.write(f"<ID>{INISIAL}-{berhasil_disimpan}</ID>\n")
                    file.write(f"<NIM>{NIM}</NIM>\n")
                    file.write(f"<TITLE>\n{title}\n</TITLE>\n")
                    file.write(f"<URL>{url}</URL>\n")
                    file.write("<TEXT>\n")
                    file.write(f"{text}")
                    file.write("</TEXT>\n")
                    file.write("</DOC>\n")

                else:
                    print(f"[SKIP] Artikel kosong atau bermasalah.")

            except Exception as e:
                print(f"[GAGAL] Error: {e}")

    # Pengecekan akhir
    if berhasil_disimpan == 25:
        print(f"\n=== SELESAI!! ===")
        print(f"Genap 25 artikel berhasil disimpan di file: {OUTPUT_FILE}")
    else:
        print(f"\n=== PERINGATAN ===")
        print(f"Hanya berhasil menyimpan {berhasil_disimpan} artikel dari target 25.")
        print("Saran: Coba jalankan lagi dan pilih kategori berita yang lebih populer (seperti 'nasional' atau 'regional').")

# Jalankan program utama
save_articles()