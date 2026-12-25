import requests
from pathlib import Path

class RateScraper:

    def __init__(self, timeout: int = 20):
        self.timeout = timeout

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            )
        })
        
    def save_fixture(self, url: str, fixture_path: Path) -> None:
        html = self.fetch(url)
    
        fixture_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )
    
        fixture_path.write_text(
            html,
            encoding="utf-8"
        )
    
        print(f"Fixture saved: {fixture_path}")

    def fetch(self, url: str) -> str:
        response = self.session.get(
            url,
            timeout=self.timeout
        )

        response.raise_for_status()
        response.encoding = response.apparent_encoding

        return response.text


