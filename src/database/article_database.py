
import json
import hashlib
import re
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit
import hashlib


class ArticleStorage:

    def __init__(self, file_path=None):

        project_root = Path(__file__).resolve().parents[2]

        self.file_path = Path(
            file_path or
            project_root / "data" / "articles"
        )

        self.file_path.mkdir(parents=True, exist_ok=True)

        # نگهداری ID مقاله‌ها به تفکیک دسته‌بندی
        self.saved_ids = {}

    def _get_file_path(self, category):

        if not isinstance(category, str) or not category.strip():
            raise ValueError("Article category is required")

        category = category.strip().lower()

        if not re.fullmatch(r"[a-z0-9_-]+", category):
            raise ValueError("Invalid article category")

        return self.file_path / f"{category}.jsonl"

    def _normalize_url(self, url):

        parts = urlsplit(url.strip())

        return urlunsplit((
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path.rstrip("/") or "/",
            parts.query,
            ""
        ))

    def _generate_id(self, url):

        normalized_url = self._normalize_url(url)

        return hashlib.sha256(
            normalized_url.encode("utf-8")
        ).hexdigest()

    def _load_existing_ids(self, category):

        ids = set()
        file_path = self._get_file_path(category)

        if not file_path.exists():
            return ids

        with open(file_path, "r", encoding="utf-8") as file:

            for line_number, line in enumerate(file, start=1):

                if not line.strip():
                    continue

                try:
                    article = json.loads(line)
                    ids.add(article["id"])

                except (json.JSONDecodeError, KeyError):
                    raise ValueError(
                        f"Invalid article data in {file_path}, "
                        f"line {line_number}"
                    )

        return ids

    def save_article(self, url_data, raw_data, cleaned_data ,content_type = None):

        url = url_data["url"]
        source = url_data.get("source")
        category = url_data.get("category")

        file_path = self._get_file_path(category)

        if category not in self.saved_ids:
            self.saved_ids[category] = self._load_existing_ids(category)

        if isinstance(raw_data, str):
            raw_data = json.loads(raw_data)

        if not isinstance(raw_data, dict):
            raise ValueError("Invalid raw article data")

        if not isinstance(cleaned_data, dict):
            raise ValueError("Invalid cleaned article data")

        article_id = self._generate_id(url)

        # Prevent duplicate articles
        if article_id in self.saved_ids[category]:
            return False

        raw_content = raw_data.get("text") or ""
        cleaned_content = cleaned_data.get("text") or ""

        if not cleaned_content.strip():
            raise ValueError("Article content is empty")
        content_hash = hashlib.sha256(
        cleaned_content.encode("utf-8")).hexdigest()
        article = {
            "schema_version": 1,
            "id": article_id,
            "url": self._normalize_url(url),
            "source": source or raw_data.get("sitename"),
            "category": category,

            "title": cleaned_data.get("title"),
            "author": cleaned_data.get("author"),
            "description": cleaned_data.get("description"),
            "published_at": raw_data.get("date"),
            "language": raw_data.get("language"),

            "raw_content": raw_content,
            "cleaned_content": cleaned_content,
            "content_type": content_type,
            "content_hash": content_hash,
            "crawled_at": datetime.now(
                timezone.utc
            ).isoformat(),
            
        }

        with open(file_path, "a", encoding="utf-8") as file:

            file.write(
                json.dumps(article, ensure_ascii=False) + "\n"
            )

        self.saved_ids[category].add(article_id)

        return True

    def load_articles(self, category=None):

        articles = []

        if category is not None:
            file_paths = [self._get_file_path(category)]
        else:
            file_paths = sorted(
                self.file_path.glob("*.jsonl")
            )

        for file_path in file_paths:

            if not file_path.exists():
                continue

            with open(file_path, "r", encoding="utf-8") as file:

                for line_number, line in enumerate(file, start=1):

                    if not line.strip():
                        continue

                    try:
                        articles.append(json.loads(line))

                    except json.JSONDecodeError:
                        raise ValueError(
                            f"Invalid JSON in {file_path}, "
                            f"line {line_number}"
                        )

        return articles
