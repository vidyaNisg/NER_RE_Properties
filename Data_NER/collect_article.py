# # # # import feedparser
# # # # import json
# # # # # https://www.thehindu.com/sci-tech/feeder/default.rss
# # # # # https://www.thehindu.com/sci-tech/technology/feeder/default.rss
# # # # # RSS_URL = "https://deepmind.google/blog/rss.xml"
# # # # RSS_URL = "https://indiatechnologynews.in/category/devices/page/2/"

# # # # # RSS_URL = "https://www.thehindu.com/news/national/feeder/default.rss"

# # # # MAX_ARTICLES = 100

# # # # feed = feedparser.parse(RSS_URL)

# # # # articles = []

# # # # for entry in feed.entries:

# # # #     article = {
# # # #         "title": entry.get("title", ""),
# # # #         "url": entry.get("link", ""),
# # # #         "published": entry.get("published", "")
# # # #     }

# # # #     articles.append(article)

# # # #     if len(articles) >= MAX_ARTICLES:
# # # #         break

# # # # with open("article_urls_india_device1.json", "w", encoding="utf-8") as file:
# # # #     json.dump(articles, file, indent=4, ensure_ascii=False)

# # # # print("Total articles collected:", len(articles))

# # # import requests
# # # import json

# # # from bs4 import BeautifulSoup
# # # from urllib.parse import urljoin, urlparse

# # # # Page 2
# # # URL = "https://indiatechnologynews.in/category/devices/page/2/"

# # # MAX_ARTICLES = 100

# # # response = requests.get(
# # #     URL,
# # #     headers={"User-Agent": "Mozilla/5.0"},
# # #     timeout=30
# # # )

# # # response.raise_for_status()

# # # print("Status code:", response.status_code)
# # # print("Final URL:", response.url)

# # # soup = BeautifulSoup(response.text, "html.parser")

# # # articles = []
# # # seen_urls = set()

# # # # Extract links from heading tags
# # # for heading in soup.find_all(["h2", "h3"]):

# # #     link_tag = heading.find("a", href=True)

# # #     if not link_tag:
# # #         continue

# # #     title = link_tag.get_text(strip=True)

# # #     article_url = urljoin(URL, link_tag["href"])

# # #     # Keep only internal article links
# # #     parsed_url = urlparse(article_url)

# # #     if parsed_url.netloc not in ["indiatechnologynews.in", "www.indiatechnologynews.in"]:
# # #         continue

# # #     if not title or article_url in seen_urls:
# # #         continue

# # #     article = {
# # #         "title": title,
# # #         "url": article_url,
# # #         "published": ""
# # #     }

# # #     articles.append(article)
# # #     seen_urls.add(article_url)

# # #     if len(articles) >= MAX_ARTICLES:
# # #         break


# # # # Save JSON
# # # with open(
# # #     "article_urls_india_device2.json",
# # #     "w",
# # #     encoding="utf-8"
# # # ) as file:

# # #     json.dump(
# # #         articles,
# # #         file,
# # #         indent=4,
# # #         ensure_ascii=False
# # #     )

# # # print("\nTotal articles collected:", len(articles))

# # # for article in articles:
# # #     print(article["title"])
# # #     print(article["url"])
# # #     print("-" * 50)

# # import requests
# # import json
# # from bs4 import BeautifulSoup
# # from urllib.parse import urljoin

# # URL = "https://www.orfonline.org/forums"

# # headers = {
# #     "User-Agent": "Mozilla/5.0"
# # }

# # response = requests.get(URL, headers=headers, timeout=30)
# # response.raise_for_status()

# # soup = BeautifulSoup(response.text, "html.parser")

# # articles = []
# # seen_urls = set()

# # for link in soup.find_all("a", href=True):
# #     title = link.get_text(" ", strip=True)
# #     article_url = urljoin(URL, link["href"])

# #     if "/forums/" not in article_url:
# #         continue

# #     if not title or article_url in seen_urls:
# #         continue

# #     articles.append({
# #         "title": title,
# #         "url": article_url
# #     })

# #     seen_urls.add(article_url)

# # with open("article_urls_orf_forums.json", "w", encoding="utf-8") as file:
# #     json.dump(articles, file, indent=4, ensure_ascii=False)

# # print("Total forum URLs collected:", len(articles))

# import requests
# from bs4 import BeautifulSoup
# from urllib.parse import urljoin

# URL = "https://indiaai.gov.in/articles/all"

# headers = {
#     "User-Agent": "Mozilla/5.0"
# }

# response = requests.get(URL, headers=headers, timeout=30)
# response.raise_for_status()

# soup = BeautifulSoup(response.text, "html.parser")

# scripts = []

# # Collect inline JavaScript
# for script in soup.find_all("script"):
#     if script.string:
#         scripts.append(("INLINE SCRIPT", script.string))

# # Collect external JavaScript
# for script in soup.find_all("script", src=True):
#     js_url = urljoin(URL, script["src"])

#     try:
#         js_response = requests.get(js_url, headers=headers, timeout=30)

#         if js_response.status_code == 200:
#             scripts.append((js_url, js_response.text))

#     except requests.RequestException as error:
#         print("Could not load:", js_url, error)

# # Search for API endpoint references
# keywords = [
#     "article-all-listing",
#     "updateArticleFilter",
#     "article/filters",
#     "collection/all/articles",
#     "articles/all",
#     "article-listing"
# ]

# found = False
# for filename, content in scripts:
#     for keyword in keywords:
#         position = 0

#         while True:
#             position = content.find(keyword, position)

#             if position == -1:
#                 break

#             print("\n" + "=" * 80)
#             print("FILE:", filename)
#             print("MATCH:", keyword)
#             print("=" * 80)

#             print(content[max(0, position - 2000):position + 3000])

#             position += len(keyword)

# if not found:
#     print("No matching endpoint references found in JavaScript.")


import requests
import json
from urllib.parse import urljoin
import os
# --------------------------------
# Configuration
# --------------------------------

API_BASE = "https://api.indiaai.in"
API_URL = API_BASE + "/api/web/collection/all/articles"

OUTPUT_FILE = "article_urls_indiaai_all.json"

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Origin": "https://indiaai.gov.in",
    "Referer": "https://indiaai.gov.in/articles/all"
}

# --------------------------------
# Article filters
# Taken from the website's JavaScript
# --------------------------------

filters = {
    "tags": [],
    "searchText": "",
    "is_featured": "",
    "ignoreCollections": "",
    "reading_time": [],
    "max_rows": 6,
    "start_date": "",
    "end_date": "",
    "restrict_content": True,
    "contributors": [],
    "published_dates": []
}

# --------------------------------
# Convert article slug into URL
# --------------------------------

def get_article_url(article):

    # Check whether the API already provides a URL
    url = article.get("url") or article.get("link")

    if url:
        if url.startswith("http"):
            return url

        if url.startswith("/"):
            return urljoin("https://indiaai.gov.in", url)

    # Otherwise, use the article slug
    slug = article.get("slug")

    if slug:
        if slug.startswith("/article/"):
            return urljoin("https://indiaai.gov.in", slug)

        return "https://indiaai.gov.in/article/" + slug.strip("/")

    return None



# --------------------------------
# Save function
# --------------------------------

def save_articles():

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            articles,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Saved {len(articles)} articles to {OUTPUT_FILE}")


# --------------------------------
# Fetch all articles
# --------------------------------

session = requests.Session()
session.headers.update(headers)

articles = []
seen_urls = set()

next_url = API_URL
page_number = 1

while next_url:

    print(f"\nFetching page {page_number}...")

    try:
        response = session.post(
            next_url,
            json=filters,
            timeout=30
        )

        # If API blocks a page, stop but preserve collected articles
        if response.status_code != 200:
            print("Request failed:", response.status_code)
            print("URL:", next_url)
            print("Stopping pagination. Saving collected articles...")
            break

        result = response.json()

    except requests.RequestException as error:
        print("Request error:", error)
        print("Saving collected articles...")
        break

    except ValueError as error:
        print("Invalid JSON response:", error)
        print("Saving collected articles...")
        break

    page_articles = result.get("data", [])

    if not isinstance(page_articles, list) or not page_articles:
        print("No more articles found.")
        break

    for article in page_articles:

        title = article.get("title") or article.get("name", "")
        article_url = get_article_url(article)

        if article_url and article_url not in seen_urls:

            articles.append({
                "title": title,
                "url": article_url
            })

            seen_urls.add(article_url)

    print("Articles collected:", len(articles))

    # SAVE AFTER EVERY SUCCESSFUL PAGE
    save_articles()

    # Get next page
    next_url = result.get("links", {}).get("next")

    if next_url:
        next_url = urljoin(API_BASE + "/", next_url)

    page_number += 1


# --------------------------------
# Final save
# --------------------------------

save_articles()

print("\nScraping completed!")
print("Total articles collected:", len(articles))
print("Output location:", os.path.abspath(OUTPUT_FILE))
