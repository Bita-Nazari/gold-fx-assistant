
import re
import uuid


class ArticleChunker:
    """
    Splits article content into chunks with a maximum character size
    and controlled overlap.
    """

    def __init__(self, chunk_size=800, chunk_overlap=120):

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Separators are checked from highest to lowest priority.
        self.separators = [
            "\n\n",
            "\n",
            "۔",
            ".",
            "؟",
            "?",
            "!",
            "؛",
            ";",
            "،",
            ",",
            " "
        ]

    def _split_recursive(self, text, separators=None):
        """
        Recursively splits long text while preserving separators.
        """

        if len(text) <= self.chunk_size:
            return [text] if text else []

        if separators is None:
            separators = self.separators

        if not separators:
            return [
                text[i:i + self.chunk_size]
                for i in range(0, len(text), self.chunk_size)
            ]

        separator = separators[0]

        if separator not in text:
            return self._split_recursive(
                text,
                separators[1:]
            )

        parts = text.split(separator)

        pieces = []

        for index, part in enumerate(parts):

            # Keep the separator attached to the preceding text.
            if index < len(parts) - 1:
                part += separator

            if not part:
                continue

            if len(part) > self.chunk_size:

                pieces.extend(
                    self._split_recursive(
                        part,
                        separators[1:]
                    )
                )

            else:
                pieces.append(part)

        return pieces

    def _get_overlap(self, text, max_length):
        """
        Returns an overlap from the end of the previous chunk.
        Tries to preserve complete words.
        """

        if max_length <= 0 or not text:
            return ""

        overlap = text[-min(
            self.chunk_overlap,
            max_length
        ):]

        # Avoid starting the overlap in the middle of a word.
        first_space = overlap.find(" ")

        if first_space != -1:
            overlap = overlap[first_space + 1:]

        return overlap

    def _merge_chunks(self, pieces):
        """
        Merges small pieces into chunks without exceeding chunk_size.
        Adds overlap between consecutive chunks.
        """

        chunks = []
        current = ""

        for piece in pieces:

            if not piece:
                continue

            # Safety check: no individual piece may exceed the limit.
            if len(piece) > self.chunk_size:
                raise ValueError(
                    "A text piece exceeds the configured chunk_size."
                )

            if len(current) + len(piece) <= self.chunk_size:
                current += piece
                continue

            if current.strip():
                chunks.append(current.strip())

            max_overlap_length = self.chunk_size - len(piece)

            overlap = self._get_overlap(
                current,
                max_overlap_length
            )

            current = overlap + piece

        if current.strip():
            chunks.append(current.strip())

        return chunks

    def chunk_article(self, article):
        """
        Converts one article into a list of chunks with metadata.
        """

        content = article.get("cleaned_content", "")

        if not isinstance(content, str) or not content.strip():
            return []

        article_id = article.get("id")

        if not article_id:
            raise ValueError(
                "Article must contain a valid 'id'."
            )

        content = content.strip()

        # Step 1: Split the article into smaller pieces.
        pieces = self._split_recursive(content)

        # Step 2: Merge pieces into chunks with overlap.
        texts = self._merge_chunks(pieces)

        chunks = []

        for index, text in enumerate(texts):

            # Deterministic UUID: the same article chunk
            # receives the same ID when processed again.
            chunk_id = str(
                uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"{article_id}:{index}:{text}"
                )
            )

            chunk = {
                "chunk_id": chunk_id,
                "article_id": article_id,
                "chunk_index": index,
                "text": text,
                "title": article.get("title"),
                "source": article.get("source"),
                "category": article.get("category"),
                "url": article.get("url"),
                "published_at": article.get("published_at"),
                "content_type": article.get("content_type"),
                "content_hash": article.get("content_hash"),
            }

            chunks.append(chunk)

        return chunks
