from datetime import datetime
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


def parse_int(value):
    if value is None:
        return None
    cleaned = str(value).replace(",", "").replace("$", "").replace("+", "").strip()
    if not cleaned:
        return None
    try:
        return int(float(cleaned))
    except ValueError:
        return None


def parse_float(value):
    if value is None:
        return None
    cleaned = str(value).replace(",", "").replace("$", "").replace("+", "").strip()
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_date(value):
    if not isinstance(value, str):
        return value
    text = value.strip()
    for fmt in ("%Y-%m-%d", "%b %d '%y", "%b %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return text or None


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


class InsiderTradeItem(scrapy.Item):
    ticker = scrapy.Field(input_processor=MapCompose(clean_text, str.upper))
    insider_name = scrapy.Field()
    relationship = scrapy.Field()
    trade_date = scrapy.Field(input_processor=MapCompose(clean_text, parse_date))
    transaction_type = scrapy.Field()
    price = scrapy.Field(input_processor=MapCompose(parse_float))
    shares = scrapy.Field(input_processor=MapCompose(parse_int))
    value_usd = scrapy.Field(input_processor=MapCompose(parse_float))
    shares_owned_after = scrapy.Field(input_processor=MapCompose(parse_int))
    filing_date = scrapy.Field()
    sec_form_url = scrapy.Field()
    sec_accession_no = scrapy.Field()
    source = scrapy.Field()
    source_url = scrapy.Field()
    scraped_at = scrapy.Field()
