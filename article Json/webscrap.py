import json
import trafilatura

from pathlib import Path
from datetime import datetime


# --------------------------------
# 1. Configuration
# --------------------------------
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "article_urls_tech.json"

OUTPUT_FILE = BASE_DIR / "scraped_articles.json"

# --------------------------------
# 2. Load article URLs
# --------------------------------

def load_article_urls():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        articles = json.load(file)

    if not isinstance(articles, list):
        raise ValueError("article_urls.json must contain a JSON list.")

    urls = []
    seen = set()

    for article in articles:

        if not isinstance(article, dict):
            continue

        url = article.get("url")

        if url and url not in seen:

            urls.append(url)
            seen.add(url)

    print("Total unique article URLs:", len(urls))

    return urls


# --------------------------------
# 3. Scrape article
# --------------------------------

def scrape_article(url):

    print("\nScraping:", url)

    downloaded = trafilatura.fetch_url(url)

    if downloaded is None:
        raise ValueError("Unable to download article.")

    # Extract article text
    article_text = trafilatura.extract(
        downloaded,
        include_comments=False,
        include_tables=True,
        favor_precision=True
    )

    if not article_text:
        raise ValueError("Unable to extract article text.")

    # Extract article metadata
    metadata = trafilatura.extract_metadata(downloaded)

    title = metadata.title if metadata else None

    date = metadata.date if metadata else None

    print("Article extracted successfully.")

    return {
        "url": url,
        "title": title,
        "date": date,
        "scraped_data": article_text,
        "status": "success",
        "scraped_at": datetime.now().isoformat()
    }


# --------------------------------
# 4. Save JSON
# --------------------------------

def save_json(filename, data):

    with open(filename, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


# --------------------------------
# 5. Complete scraping pipeline
# --------------------------------

def main():

    article_urls = load_article_urls()

    # Load previously scraped articles
    # This allows the script to resume after interruption.

    if OUTPUT_FILE.exists():

        with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
            results = json.load(file)

    else:

        results = []

    # Identify successfully scraped URLs
    completed_urls = {
        item["url"]
        for item in results
        if item.get("status") == "success"
    }

    total_articles = len(article_urls)

    for index, url in enumerate(article_urls, start=1):

        print("\n" + "=" * 60)

        print(f"ARTICLE {index}/{total_articles}")

        print(url)

        print("=" * 60)

        # Skip already scraped articles
        if url in completed_urls:

            print("Already scraped. Skipping.")

            continue

        try:

            article_data = scrape_article(url)

            results.append(article_data)

            print("Saved successfully.")

        except Exception as error:

            print("Scraping failed:", error)

            results.append({
                "url": url,
                "title": None,
                "date": None,
                "scraped_data": None,
                "status": "failed",
                "error": str(error),
                "scraped_at": datetime.now().isoformat()
            })

        # Save progress after every article
        save_json(OUTPUT_FILE, results)

        print("\nTotal processed:", len(results))

        print(
            "Successfully scraped:",
            sum(1 for item in results if item.get("status") == "success")
        )

        print(
            "Failed:",
            sum(1 for item in results if item.get("status") == "failed")
        )

    # --------------------------------
    # 6. Final results
    # --------------------------------

    successful = sum(
        1 for item in results
        if item.get("status") == "success"
    )

    failed = sum(
        1 for item in results
        if item.get("status") == "failed"
    )

    print("\n" + "=" * 60)

    print("WEB SCRAPING COMPLETED")

    print("=" * 60)

    print("Total URLs:", total_articles)

    print("Successfully scraped:", successful)

    print("Failed:", failed)

    print("\nOutput file:", OUTPUT_FILE)


# --------------------------------
# 7. Run program
# --------------------------------

if __name__ == "__main__":

    main()