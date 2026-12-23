
from pathlib import Path

from src.database.article_database import ArticleStorage
from src.database.chunk_database import ChunkStorage
from src.crawler.chunker import ArticleChunker


def run_chunking():

    # Project root
    project_root = Path(__file__).resolve().parents[2]

    # Load all articles
    article_storage = ArticleStorage()
    articles = article_storage.load_articles()

    # Initialize chunker
    chunker = ArticleChunker()

    # Keep a separate storage instance for each category
    storages = {}

    total_chunks = 0
    processed_articles = 0

    for article in articles:

        article_id = article.get("id")
        category = article.get("category")

        # Validate article information
        if not article_id or not category:
            print(f"Skipped article: missing id or category")
            continue

        # Create category-specific storage when needed
        if category not in storages:

            chunks_path = (
                project_root
                / "data"
                / "chunks"
                / f"{category}.jsonl"
            )

            storages[category] = ChunkStorage(
                file_path=chunks_path
            )

        # Split article into chunks
        chunks = chunker.chunk_article(article)

        if not chunks:
            continue

        # Save chunks in the corresponding category file
        storages[category].save_article_chunks(
            article_id,
            chunks
        )

        total_chunks += len(chunks)
        processed_articles += 1

        print(
            f"Processed article: {article_id} | "
            f"Category: {category} | "
            f"Chunks: {len(chunks)}"
        )

    print("\nChunking completed.")
    print(f"Processed articles: {processed_articles}")
    print(f"Generated chunks: {total_chunks}")

    for category in storages:
        print(f"Category '{category}': data/chunks/{category}.jsonl")


