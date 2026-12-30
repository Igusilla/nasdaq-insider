from datetime import datetime, timezone
import scrapy
from nasdaq_insider.items import BaseLoader, DailyQuoteItem
from nasdaq_insider.utils import load_tickers


class YahooQuotesSpider(scrapy.Spider):
    name = "yahoo_quotes"
    custom_settings = {
        "ROBOTSTXT_OBEY": False,
    }

    def __init__(self, tickers=None, tickers_file=None, range="6mo", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tickers = load_tickers(tickers=tickers, tickers_file=tickers_file)
        self.range = range

    async def start(self):
        for ticker in self.tickers:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range={self.range}&interval=1d"
            yield scrapy.Request(url, callback=self.parse, cb_kwargs={"ticker": ticker})

    def parse(self, response, ticker):
        scraped_at = datetime.now(timezone.utc).isoformat()
        results = response.json().get("chart", {}).get("result") or []
        if not results:
            return

        result = results[0]
        meta = result.get("meta", {})
        timestamps = result.get("timestamp") or []
        quote = (result.get("indicators", {}).get("quote") or [{}])[0]
        adjclose_block = (result.get("indicators", {}).get("adjclose") or [{}])[0]

        opens = quote.get("open") or []
        highs = quote.get("high") or []
        lows = quote.get("low") or []
        closes = quote.get("close") or []
        volumes = quote.get("volume") or []
        adjcloses = adjclose_block.get("adjclose") or []

        for i, ts in enumerate(timestamps):
            close_val = closes[i] if i < len(closes) else None
            if close_val is None:
                continue

            loader = BaseLoader(item=DailyQuoteItem())
            loader.add_value("ticker", ticker)
            loader.add_value("trade_date", ts)
            loader.add_value("open", opens[i] if i < len(opens) else None)
            loader.add_value("high", highs[i] if i < len(highs) else None)
            loader.add_value("low", lows[i] if i < len(lows) else None)
            loader.add_value("close", close_val)
            loader.add_value("adj_close", adjcloses[i] if i < len(adjcloses) else None)
            loader.add_value("volume", volumes[i] if i < len(volumes) else None)
            loader.add_value("currency", meta.get("currency"))
            loader.add_value("exchange", meta.get("exchangeName"))
            loader.add_value("source", self.name)
            loader.add_value("source_url", response.url)
            loader.add_value("scraped_at", scraped_at)
            yield loader.load_item()
