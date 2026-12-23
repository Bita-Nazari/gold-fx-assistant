from pathlib import Path

from src.crawler.url_manager import url_manager
from src.crawler.fetcher import fetch_page
from src.crawler.parser import parse_page
from src.crawler.cleaner import clean_page
from src.database.article_database import ArticleStorage


def run_article():

    project_root = Path(__file__).resolve().parents[2]

    manager = url_manager()
    urls = manager.get_urls()

    storages = {}

    for url_data in urls:

        url = url_data["url"]
        category = url_data.get("category")

        if not category:
            print(f"Skipped URL (missing category): {url}")
            continue

        # Create storage only once for each category
        if category not in storages:

            articles_path = (
                project_root
                / "data"
                / "articles"

            )

            storages[category] = ArticleStorage(
                file_path=articles_path
            )

        storage = storages[category]

        print(f"\nProcessing: {url}")

        html,content_type = fetch_page(url)

        if not html:
            continue

        parsed = parse_page(html)

        if not parsed:
            continue

        cleaned = clean_page(parsed)

        saved = storage.save_article(
            url_data=url_data,
            raw_data=parsed,
            cleaned_data=cleaned,
            content_type = content_type
        )

        print("Article saved!" if saved else "Duplicate article!")

    print("\nCrawling completed.")

    for category in storages:
        print(f"Category '{category}': data/articles/{category}.jsonl")

