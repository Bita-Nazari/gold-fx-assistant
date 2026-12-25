
"""استخراج یک نرخ مشخص از صفحه یا fixture تأییدشده."""

import csv
import json

from pathlib import Path
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from src.tools.rate_scraper import RateScraper


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CONFIG_PATH = PROJECT_ROOT / "config" / "rate_items.json"
REPORT_PATH = PROJECT_ROOT / "reports" / "phase-0-rate-extraction.csv"


def normalize_number(value: str) -> int:
    digit_map = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789"
    )

    normalized = value.translate(digit_map)
    normalized = normalized.replace(",", "").replace("٬", "").strip()

    return int(normalized)


class RateExtractor:

    def __init__(self):
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            self.config = json.load(file)

        self.scraper = RateScraper()

    def get_rate(self, item_id: str ,soup :BeautifulSoup ,source_url :str) -> dict:


        item = next(
            (
                item for item in self.config["items"]
                if item["id"] == item_id
                and item.get("enabled", True)
            ),
            None
        )

        if item is None:
            raise ValueError(
                f"Unknown or disabled rate item: {item_id}"
            )
            
        retrieved_at = datetime.now(timezone.utc).isoformat()


        result = {
            "item_id": item["id"],
            "name": item["name"],
            "category": item["category"],
            "value": None,
            "currency_unit": f"{item['currency']}/{item['unit']}",
            "source_url": source_url,
            "retrieved_at": retrieved_at,
            "parse_status": "missing"
        }

        # پیدا کردن ردیف مربوط به همان آیتم
        rows = soup.find_all(
            "tr",
            attrs={"data-market-row": item["slug"]}
        )


        if len(rows) == 0:
            return result

        # وجود چند ردیف با شناسه یکسان
        if len(rows) == 0:
            return result
        
        prices = {
            row.get("data-price")
            for row in rows
            if row.get("data-price")
        }
        
        if not prices:
            return result
        
        if len(prices) > 1:
            result["parse_status"] = "ambiguous"
            return result
        
        raw_price = prices.pop()

        if not raw_price:
            return result

        try:
            result["value"] = normalize_number(raw_price)
            result["parse_status"] = "ok"

        except (ValueError, TypeError):
            result["parse_status"] = "missing"

        return result

    def save_report(self, result: dict) -> None:

        REPORT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        fieldnames = [
            "item_id",
            "name",
            "category",
            "value",
            "currency_unit",
            "source_url",
            "retrieved_at",
            "parse_status"
        ]

        file_exists = REPORT_PATH.exists()

        with open(
            REPORT_PATH,
            "a",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            if not file_exists or REPORT_PATH.stat().st_size == 0:
                writer.writeheader()

            writer.writerow(result)
            
    def fetch_page(self) -> dict:

        source_url = self.config["source"]["homepage"]

        html = self.scraper.fetch(source_url)

        soup = BeautifulSoup(html, "html.parser")
        return soup,source_url

    def run(self, item_ids: list[str]) -> list[dict]:
        soup,source_url = self.fetch_page()
        results: list[dict] = []
        for item_id in item_ids:
            result = self.get_rate(item_id ,soup ,source_url)
            self.save_report(result)
            results.append(result)

        return results
    

if __name__ == "__main__":

    extractor = RateExtractor()
    ids = ["gold_18k" , "gold_used"]
    results = extractor.run(ids)
    print  (results)
    #for result in results :
        #print(f'{result["name"]}: {result["value"]}')
