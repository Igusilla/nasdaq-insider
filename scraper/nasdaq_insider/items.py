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


class BaseLoader(ItemLoader):
    default_input_processor = MapCompose(clean_text)
    default_output_processor = TakeFirst()


class CompanyItem(scrapy.Item):
    ticker = scrapy.Field()
    name = scrapy.Field()
    isin = scrapy.Field()
    industry = scrapy.Field()
    subsector = scrapy.Field()
    source = scrapy.Field()
    source_url = scrapy.Field()
    scraped_at = scrapy.Field()
