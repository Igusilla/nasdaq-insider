from datetime import datetime, timezone
import scrapy
from nasdaq_insider.items import BaseLoader, SecTickerItem


class SecTickersSpider(scrapy.Spider):
    name = "sec_tickers"
    start_urls = ["https://www.sec.gov/files/company_tickers.json"]

    def parse(self, response):
        scraped_at = datetime.now(timezone.utc).isoformat()
        payload = response.json()

        for entry in payload.values():
            loader = BaseLoader(item=SecTickerItem())
            loader.add_value("ticker", entry.get("ticker"))
            loader.add_value("cik", entry.get("cik_str"))
            loader.add_value("sec_title", entry.get("title"))
            loader.add_value("source", self.name)
            loader.add_value("source_url", response.url)
            loader.add_value("scraped_at", scraped_at)
            yield loader.load_item()
