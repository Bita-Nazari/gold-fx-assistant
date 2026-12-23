from src.crawler.article_pipeline import run_article
from src.crawler.chunk_pipeline import run_chunking
from src.embedding.embedder_pipeline import run_embedding_pipeline


def run_ingestion_pipeline():

    print("\n========== ARTICLE CRAWLING ==========")
    run_article()

    print("\n========== ARTICLE CHUNKING ==========")
    run_chunking()

    print("\n========== EMBEDDING & QDRANT ==========")
    run_embedding_pipeline()

    print("\n========== INGESTION COMPLETED ==========")


if __name__ == "__main__":
    run_ingestion_pipeline()