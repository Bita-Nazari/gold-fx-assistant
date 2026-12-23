import json
from pathlib import Path
from urllib.parse import urlparse, urldefrag

class url_manager :
    
    def __init__(self, config_path=None):
        
        if config_path is None:
            config_path = Path(__file__).resolve().parents[2] / "config" / "urls.json"

        self.config_path = Path(config_path)
        
    def _is_valid(self, url):
        try:
            parsed = urlparse(url)
    
            return (
                parsed.scheme in ("http", "https")
                and bool(parsed.netloc)
            )
    
        except Exception:
            return False
        
    def get_urls(self):
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"URL config not found: {self.config_path}"
            )
        with self.config_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        urls = data.get("urls", [])
        valid_urls = []
        seen = set()
        
        for item in urls:

            url = item.get("url", "").strip()

            if not self._is_valid(url):
                continue

            normalized_url = urldefrag(url).url

            if normalized_url in seen:
                continue

            seen.add(normalized_url)

            valid_urls.append({
                "url": normalized_url,
                "category": item.get("category", "general"),
                "source": item.get("source", "unknown")
            })

        return valid_urls
