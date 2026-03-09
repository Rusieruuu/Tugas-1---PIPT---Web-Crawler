import requests
from bs4 import BeautifulSoup

MAIN_URL = "https://bola.kompas.com" #kategori beda permahasiswa
OUTPUT_FILE = "1_CRAWL_KAYLA.txt" #ganti sesuai nama sendiri
NIM = "235150200111021" #ganti


def get_article_links():
    response = requests.get(MAIN_URL, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")

    links = soup.find_all("a")
    article_links = []

    for link in links:
        href = link.get("href")
        if href and "kompas.com/read" in href:
            if href not in article_links:
                article_links.append(href)
    return article_links[:25]


def extract_article(url):
    article = requests.get(url, timeout=10)
    soup = BeautifulSoup(article.text, "html.parser")

    title = soup.find("h1").text
    paragraphs = soup.find_all("p")

    text = ""

    for p in paragraphs:
        paragraph = p.text.strip()
        if (
            paragraph != title
            and "Baca juga" not in paragraph
            and "Copyright" not in paragraph
            and "Kompas.com" not in paragraph
            and len(paragraph) > 30
        ):
            text += paragraph + "\n"
    return title, text


def save_articles():
    article_links = get_article_links()

    with open(OUTPUT_FILE, "w", encoding="ascii", errors="ignore") as file:
        for i, url in enumerate(article_links, start=1):
            try:
                title, text = extract_article(url)
                file.write("<DOC>\n")
                file.write(f"<ID>KAY-{i}</ID>\n")
                file.write(f"<NIM>{NIM}</NIM>\n")
                file.write(f"<TITLE>{title}</TITLE>\n")
                file.write(f"<URL>{url}</URL>\n")
                file.write("<TEXT>\n")
                file.write(text)
                file.write("</TEXT>\n")
                file.write("</DOC>\n\n")
            except Exception as e:
                print(f"Gagal mengambil artikel: {url}")
                print(e)


save_articles()

print("Crawling selesai. 25 artikel berhasil disimpan.")
