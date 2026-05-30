from .stdaily import StdailyScraper
from .kr36 import KR36Scraper
from .ithome import IthomeScraper
from .netease_tech import NeteaseTechScraper

TECH_SCRAPERS = [
    StdailyScraper(),
    KR36Scraper(),
    IthomeScraper(),
    NeteaseTechScraper(),
]
