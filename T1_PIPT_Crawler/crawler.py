import requests
from bs4 import BeautifulSoup

main_url = "https://news.kompas.com"

response = requests.get(main_url)
soup = BeautifulSoup(response.text, "html.parser")

links = soup.find_all("a")

article_links = []

for link in links:
    href = link.get("href")
    
    if href and "kompas.com/read" in href:
        if href not in article_links:
            article_links.append(href)

article_links = article_links[:25]

file = open("1_CRAWL_KAYLA.txt","w", encoding="ascii", errors="ignore")

count = 1

for url in article_links:
    
    article = requests.get(url)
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

    file.write("<DOC>\n")
    file.write("<ID>KAY-" + str(count) + "</ID>\n")
    file.write("<NIM>235150200111021</NIM>\n")
    file.write("<TITLE>" + title + "</TITLE>\n")
    file.write("<URL>" + url + "</URL>\n")
    file.write("<TEXT>\n")
    file.write(text)
    file.write("</TEXT>\n")
    file.write("</DOC>\n\n")

    count += 1

file.close()

print("Crawling selesai. 25 artikel berhasil disimpan.")