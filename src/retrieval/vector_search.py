import csv
import json
from pathlib import Path
from datetime import datetime, timezone

from qdrant_client import QdrantClient
from FlagEmbedding import BGEM3FlagModel


class VectorSearch:

    def __init__(
        self,
        model_path,
        collection_name="market_knowledge",
        qdrant_url="http://localhost:6333",
        device="cpu",
        top_k=5
    ):
        self.collection_name = collection_name
        self.top_k = top_k

        self.project_root = Path(__file__).resolve().parents[2]

        # Load embedding model
        self.model = BGEM3FlagModel(
            str(model_path),
            use_fp16=(device == "cuda")
        )

        # Connect to Qdrant
        self.client = QdrantClient(url=qdrant_url)

        # Verify collection
        collections = [
            item.name
            for item in self.client.get_collections().collections
        ]

        if collection_name not in collections:
            raise ValueError(
                f"Qdrant collection '{collection_name}' does not exist."
            )

    def _embed_query(self, query):

        result = self.model.encode(
            [query],
            batch_size=1,
            max_length=512
        )

        return result["dense_vecs"][0].tolist()

    def search(self, query, top_k=None):

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        limit = top_k or self.top_k

        query_vector = self._embed_query(query)

        response = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit,
            with_payload=True,
            with_vectors=False
        )

        results = []

        for point in response.points:

            payload = point.payload or {}

            results.append({
                "point_id": str(point.id),
                "score": float(point.score),
                "text": payload.get("text", ""),
                "article_id": payload.get("article_id"),
                "chunk_id": payload.get("chunk_id"),
                "title": payload.get("title"),
                "source": payload.get("source"),
                "category": payload.get("category"),
                "url": payload.get("url"),
                "content_hash": payload.get("content_hash"),
                "crawled_at": payload.get("crawled_at")
            })

        return results

    def run_evaluation(
        self,
        questions,
        output_path=None,
        top_k=None
    ):

        if output_path is None:
            output_path = (
                self.project_root
                / "reports"
                / "phase-0-vector-retrieval.csv"
            )

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = [
            "test_id",
            "question",
            "rank",
            "point_id",
            "article_id",
            "chunk_id",
            "title",
            "source",
            "category",
            "url",
            "score",
            "retrieved_text",
            "content_hash",
            "crawled_at",
            "test_date"
        ]

        file_exists = output_path.exists()

        with open(
            output_path,
            "a",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            if not file_exists or output_path.stat().st_size == 0:
                writer.writeheader()

            for index, question in enumerate(questions, start=1):

                results = self.search(
                    question,
                    top_k=top_k
                )

                test_date = datetime.now(
                    timezone.utc
                ).isoformat()

                if not results:

                    writer.writerow({
                        "test_id": index,
                        "question": question,
                        "rank": "",
                        "point_id": "",
                        "article_id": "",
                        "chunk_id": "",
                        "title": "",
                        "source": "",
                        "category": "",
                        "url": "",
                        "score": "",
                        "retrieved_text": "",
                        "content_hash": "",
                        "crawled_at": "",
                        "test_date": test_date
                    })

                    print(f"\nQuestion: {question}")
                    print("No results found.")
                    continue

                print(f"\nQuestion: {question}")

                for rank, result in enumerate(results, start=1):

                    writer.writerow({
                        "test_id": index,
                        "question": question,
                        "rank": rank,
                        "point_id": result["point_id"],
                        "article_id": result["article_id"],
                        "chunk_id": result["chunk_id"],
                        "title": result["title"],
                        "source": result["source"],
                        "category": result["category"],
                        "url": result["url"],
                        "score": result["score"],
                        "retrieved_text": result["text"],
                        "content_hash": result["content_hash"],
                        "crawled_at": result["crawled_at"],
                        "test_date": test_date
                    })

                    print(
                        f"\nRank: {rank}"
                        f"\nScore: {result['score']:.4f}"
                        f"\nSource: {result['source']}"
                        f"\nTitle: {result['title']}"
                        f"\nText: {result['text'][:300]}"
                    )

        print(f"\nEvaluation report saved to: {output_path}")


if __name__ == "__main__":

    MODEL_PATH =  r"G:\AI_Models\models--BAAI--bge-m3\snapshots\5617a9f61b028005a4858fdac845db406aefb181"

    search_engine = VectorSearch(
        model_path=MODEL_PATH,
        collection_name="market_knowledge",
        qdrant_url="http://localhost:6333",
        device="cpu",
        top_k=5
    )

    test_questions = [
        "طلای ۱۸ عیار چند درصد طلای خالص دارد؟",
        "چگونه عیار ۱۸ طلا را به عیار ۲۴ تبدیل کنیم؟",
        "فرمول محاسبه قیمت طلا چیست؟",
        "ارز چیست؟",
        "طلا چه ویژگی‌ها و کاربردهایی دارد؟"
    ]

    search_engine.run_evaluation(test_questions)
