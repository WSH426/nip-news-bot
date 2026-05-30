from .eastmoney import EastMoneyScraper
from .jrj import JRJScraper
from .cnfol import CnfolScraper
from .xueqiu import XueqiuScraper
from .sina_finance import SinaFinanceScraper

FINANCE_SCRAPERS = [
    EastMoneyScraper(),
    JRJScraper(),
    CnfolScraper(),
    XueqiuScraper(),
    SinaFinanceScraper(),
]
