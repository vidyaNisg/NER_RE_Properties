import feedparser
import json
# https://www.thehindu.com/sci-tech/feeder/default.rss
# https://www.thehindu.com/sci-tech/technology/feeder/default.rss
RSS_URL = "https://deepmind.google/blog/rss.xml"
# RSS_URL = "https://www.thehindu.com/news/national/feeder/default.rss"

MAX_ARTICLES = 100

feed = feedparser.parse(RSS_URL)

articles = []

for entry in feed.entries:

    article = {
        "title": entry.get("title", ""),
        "url": entry.get("link", ""),
        "published": entry.get("published", "")
    }

    articles.append(article)

    if len(articles) >= MAX_ARTICLES:
        break

with open("article_urls_deepmind.json", "w", encoding="utf-8") as file:
    json.dump(articles, file, indent=4, ensure_ascii=False)

print("Total articles collected:", len(articles))