import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import json

URL = "https://www.isro.gov.in/Science.html"

response = requests.get(
    URL,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

article_links = []

for a in soup.find_all("a", href=True):

    link = urljoin(URL, a["href"])

    title = a.get_text(strip=True)

    if title and link.startswith("https://www.isro.gov.in/"):

        article_links.append({
            "title": title,
            "url": link
        })

# Remove duplicate URLs
unique_links = {
    item["url"]: item
    for item in article_links
}

article_links = list(unique_links.values())

# Save links
with open("isro_article_urls.json", "w", encoding="utf-8") as file:

    json.dump(
        article_links,
        file,
        indent=4,
        ensure_ascii=False
    )

print("Total links found:", len(article_links))

for article in article_links:
    print(article["title"], ":", article["url"])