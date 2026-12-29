from datetime import datetime, timezone
import scrapy
from nasdaq_insider.items import BaseLoader, CompanyItem


class Nasdaq100WikiSpider(scrapy.Spider):
    name = "nasdaq100_wiki"
    start_urls = ["https://en.wikipedia.org/wiki/List_of_NASDAQ-100_companies"]

    def parse(self, response):
        scraped_at = datetime.now(timezone.utc).isoformat()

        for row in response.css("table#constituents tbody tr"):
            if not row.css("td"):
                continue

            loader = BaseLoader(item=CompanyItem(), selector=row)
            loader.add_xpath("ticker", "string(td[1])")
            loader.add_xpath("name", "string(td[2])")
            loader.add_xpath("isin", "string(td[3])")
            loader.add_xpath("industry", "string(td[4])")
            loader.add_xpath("subsector", "string(td[5])")
            loader.add_value("source", self.name)
            loader.add_value("source_url", response.url)
            loader.add_value("scraped_at", scraped_at)
            yield loader.load_item()
