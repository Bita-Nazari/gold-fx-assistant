
import json
import os
import tempfile
from pathlib import Path


class ChunkStorage:


    def __init__(self, file_path):

        project_root = Path(__file__).resolve().parents[2]


        self.file_path = Path(file_path)

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.file_path.exists():
            self.file_path.touch()

    def _validate_chunk(self, chunk, article_id):

        if not isinstance(chunk, dict):
            raise TypeError("Each chunk must be a dictionary.")

        required_fields = [
            "chunk_id",
            "article_id",
            "chunk_index",
            "text"
        ]

        for field in required_fields:
            if field not in chunk or chunk[field] is None:
                raise ValueError(
                    f"Chunk is missing required field: {field}"
                )

        if chunk["article_id"] != article_id:
            raise ValueError(
                "Chunk article_id does not match the requested article_id."
            )

        if not isinstance(chunk["text"], str) or not chunk["text"].strip():
            raise ValueError("Chunk text cannot be empty.")

        if not isinstance(chunk["chunk_index"], int):
            raise ValueError("chunk_index must be an integer.")

    def _read_existing_chunks(self):


        chunks = []

        with self.file_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            for line_number, line in enumerate(file, start=1):

                if not line.strip():
                    continue

                try:
                    chunk = json.loads(line)

                except json.JSONDecodeError as error:
                    raise ValueError(
                        f"Invalid JSON at line {line_number} "
                        f"in {self.file_path}"
                    ) from error

                if not isinstance(chunk, dict):
                    raise ValueError(
                        f"Invalid chunk structure at line {line_number}."
                    )

                chunks.append(chunk)

        return chunks

    def save_article_chunks(self, article_id, chunks):


        if not article_id:
            raise ValueError("article_id cannot be empty.")

        if not isinstance(chunks, list):
            raise TypeError("chunks must be a list.")

        # Validate and remove duplicate IDs from the incoming data.
        unique_chunks = []
        seen_ids = set()

        for chunk in chunks:

            self._validate_chunk(chunk, article_id)

            chunk_id = chunk["chunk_id"]

            if chunk_id in seen_ids:
                continue

            seen_ids.add(chunk_id)
            unique_chunks.append(chunk)

        # Read existing data and remove old chunks of this article.
        existing_chunks = self._read_existing_chunks()

        remaining_chunks = [
            chunk
            for chunk in existing_chunks
            if chunk.get("article_id") != article_id
        ]

        updated_chunks = remaining_chunks + unique_chunks

        # Write to a temporary file before replacing the original.
        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=self.file_path.parent,
                suffix=".tmp",
                delete=False
            ) as temp_file:

                temp_path = Path(temp_file.name)

                for chunk in updated_chunks:
                    temp_file.write(
                        json.dumps(
                            chunk,
                            ensure_ascii=False
                        ) + "\n"
                    )

            # Atomically replace the original JSONL file.
            os.replace(
                temp_path,
                self.file_path
            )

        finally:
            if temp_path and temp_path.exists():
                temp_path.unlink()

        return len(unique_chunks)

    def load_chunks(self, article_id=None):
        """
        Loads all chunks or only chunks belonging to one article.
        """

        chunks = self._read_existing_chunks()

        if article_id is None:
            return chunks

        return [
            chunk
            for chunk in chunks
            if chunk.get("article_id") == article_id
        ]

    def count_chunks(self):
        """
        Returns the total number of stored chunks.
        """

        return len(self._read_existing_chunks())
