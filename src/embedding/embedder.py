from typing import Iterator
import numpy as np
import torch

from FlagEmbedding import BGEM3FlagModel


class BGEM3Embedder:


    VECTOR_SIZE = 1024
    MAX_LENGTH = 8192

    def __init__(
        self,
        model_name_or_path="BAAI/bge-m3",
        batch_size=16,
        max_length=8192,
        use_fp16=None
    ):

        if batch_size <= 0:
            raise ValueError("batch_size must be greater than zero.")

        if not 1 <= max_length <= self.MAX_LENGTH:
            raise ValueError(
                f"max_length must be between 1 and {self.MAX_LENGTH}."
            )

        self.batch_size = batch_size
        self.max_length = max_length

        self.device = (
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        if use_fp16 is None:
            use_fp16 = self.device == "cuda"

        if use_fp16 and self.device != "cuda":
            raise ValueError(
                "FP16 is only supported by this configuration on CUDA."
            )

        self.use_fp16 = use_fp16

        print(f"Loading BGE-M3 model: {model_name_or_path}")
        print(f"Device: {self.device}")
        print(f"FP16: {self.use_fp16}")

        self.model = BGEM3FlagModel(
            r"G:\AI_Models\models--BAAI--bge-m3\snapshots\5617a9f61b028005a4858fdac845db406aefb181",
            use_fp16=True
        )

        print("BGE-M3 model loaded successfully.")

    def embed_texts(self, texts):
        """
        Converts a list of texts into normalized dense vectors.
        Returns a list of 1024-dimensional vectors.
        """

        if not isinstance(texts, list):
            raise TypeError("texts must be a list.")

        if not texts:
            return []

        for index, text in enumerate(texts):

            if not isinstance(text, str) or not text.strip():
                raise ValueError(
                    f"Invalid or empty text at index {index}."
                )

        result = self.model.encode(
            texts,
            batch_size=self.batch_size,
            max_length=self.max_length,
            return_dense=True,
            return_sparse=False,
            return_colbert_vecs=False
        )

        vectors = np.asarray(
            result["dense_vecs"],
            dtype=np.float32
        )

        if vectors.ndim != 2:
            raise ValueError(
                "Unexpected embedding output dimensions."
            )

        if vectors.shape != (len(texts), self.VECTOR_SIZE):
            raise ValueError(
                f"Expected shape ({len(texts)}, {self.VECTOR_SIZE}), "
                f"but received {vectors.shape}."
            )

        if not np.isfinite(vectors).all():
            raise ValueError(
                "Embedding output contains invalid numeric values."
            )

        # Normalize vectors for cosine similarity.
        norms = np.linalg.norm(
            vectors,
            axis=1,
            keepdims=True
        )

        if np.any(norms == 0):
            raise ValueError(
                "One or more embeddings have zero magnitude."
            )

        vectors = vectors / norms

        return vectors.tolist()

    def iter_embedded_chunks(
        self,
        chunks,
        batch_size=None
    ) -> Iterator[list]:
        """
        Processes chunks in batches.

        Each yielded item is a list of chunks containing
        an additional 'vector' field.

        This allows large datasets to be processed
        without loading all embeddings into memory.
        """

        if batch_size is None:
            batch_size = self.batch_size

        if batch_size <= 0:
            raise ValueError(
                "batch_size must be greater than zero."
            )

        batch = []

        for chunk in chunks:

            if not isinstance(chunk, dict):
                raise TypeError(
                    "Each chunk must be a dictionary."
                )

            text = chunk.get("text")

            if not isinstance(text, str) or not text.strip():
                raise ValueError(
                    "Every chunk must contain non-empty text."
                )

            batch.append(chunk)

            if len(batch) >= batch_size:

                yield self._embed_chunk_batch(batch)

                batch = []

        if batch:
            yield self._embed_chunk_batch(batch)

    def _embed_chunk_batch(self, chunks):
        """
        Embeds one batch and attaches vectors to chunk records.
        """

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        vectors = self.embed_texts(texts)

        embedded_chunks = []

        for chunk, vector in zip(chunks, vectors):

            embedded_chunk = {
                **chunk,
                "vector": vector
            }

            embedded_chunks.append(embedded_chunk)

        return embedded_chunks
