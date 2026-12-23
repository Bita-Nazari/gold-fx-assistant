
from pathlib import Path

from src.database.chunk_database import ChunkStorage
from src.database.qdrant_database import QdrantStorage
from src.embedding.embedder import BGEM3Embedder


def run_embedding_pipeline():
    project_root = Path(__file__).resolve().parents[2]


    categories = ["gold", "currency"]

    embedder = BGEM3Embedder()
    qdrant_storage = QdrantStorage()

    # Create a fresh collection
    qdrant_storage.create_collection(reset=True)

    total_chunks = 0

    for category in categories:

        chunks_path = (
            project_root
            / "data"
            / "chunks"
            / f"{category}.jsonl"
        )

        if not chunks_path.exists():
            print(f"Chunks file not found: {chunks_path}")
            continue

        chunk_storage = ChunkStorage(
            file_path=chunks_path
        )

        chunks = chunk_storage.load_chunks()

        print(
            f"\nCategory: {category} | "
            f"Loaded chunks: {len(chunks)}"
        )

        if not chunks:
            continue

        for embedded_batch in embedder.iter_embedded_chunks(chunks):

            qdrant_storage.save_chunks(embedded_batch)

            total_chunks += len(embedded_batch)

            print(
                f"Uploaded: {total_chunks} chunks"
            )

    if total_chunks == 0:
        raise RuntimeError(
            "No chunks were uploaded. Old collection was preserved."
        )



    print("\nEmbedding pipeline completed.")
    print(f"Total uploaded chunks: {total_chunks}")
    print("Collection: market_knowledge")