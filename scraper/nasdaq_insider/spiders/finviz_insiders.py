from datetime import datetime, timezone
import scrapy
from nasdaq_insider.items import BaseLoader, InsiderTradeItem
from nasdaq_insider.utils import load_tickers

INSIDER_TABLE_XPATH = "//table[(.//tr[1]/th[normalize-space()='Insider Trading']) and not(.//table)]"


class FinvizInsidersSpider(scrapy.Spider):
    name = "finviz_insiders"
    allowed_domains = ["finviz.com"]

    def __init__(self, tickers=None, tickers_file=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tickers = load_tickers(tickers=tickers, tickers_file=tickers_file)

    async def start(self):
        for ticker in self.tickers:
            url = f"https://finviz.com/quote.ashx?t={ticker}"
            yield scrapy.Request(url, callback=self.parse, cb_kwargs={"ticker": ticker})

    def parse(self, response, ticker):
        scraped_at = datetime.now(timezone.utc).isoformat()
        table = response.xpath(INSIDER_TABLE_XPATH)

        for row in table.xpath("./tbody/tr[td] | ./tr[td]"):
            loader = BaseLoader(item=InsiderTradeItem(), selector=row)
            loader.add_value("ticker", ticker)
            loader.add_xpath("insider_name", "string(td[1])")
            loader.add_xpath("relationship", "string(td[2])")
            loader.add_xpath("trade_date", "string(td[3])")
            loader.add_xpath("transaction_type", "string(td[4])")
            loader.add_xpath("price", "string(td[5])")
            loader.add_xpath("shares", "string(td[6])")
            loader.add_xpath("value_usd", "string(td[7])")
            loader.add_xpath("shares_owned_after", "string(td[8])")
            loader.add_xpath("filing_date", "string(td[9])")
            loader.add_xpath("sec_form_url", "td[9]//a/@href")
            loader.add_value("source", self.name)
            loader.add_value("source_url", response.url)
            loader.add_value("scraped_at", scraped_at)
            yield loader.load_item()
