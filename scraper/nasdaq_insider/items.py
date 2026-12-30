import re

import scrapy
from itemloaders.processors import MapCompose, TakeFirst
from scrapy.loader import ItemLoader

FOOTNOTE_RE = re.compile(r"\[\w+\]")


def clean_text(value):
    if not isinstance(value, str):
        return value
    cleaned = FOOTNOTE_RE.sub("", value)
    cleaned = " ".join(cleaned.split())
    return cleaned or None


def format_cik(value):
    if value is None:
        return None
    digits = "".join(c for c in str(value) if c.isdigit())
    return digits.zfill(10) if digits else None


class BaseLoader(ItemLoader):
    default_input_processor = MapCompose(clean_text)
    default_output_processor = TakeFirst()


class CompanyItem(scrapy.Item):
    ticker = scrapy.Field(input_processor=MapCompose(clean_text, str.upper))
    name = scrapy.Field()
    isin = scrapy.Field()
    industry = scrapy.Field()
    subsector = scrapy.Field()
    source = scrapy.Field()
    source_url = scrapy.Field()
    scraped_at = scrapy.Field()


class SecTickerItem(scrapy.Item):
    ticker = scrapy.Field(input_processor=MapCompose(clean_text, str.upper))
    cik = scrapy.Field(input_processor=MapCompose(format_cik))
    sec_title = scrapy.Field()
    source = scrapy.Field()
    source_url = scrapy.Field()
    scraped_at = scrapy.Field()
