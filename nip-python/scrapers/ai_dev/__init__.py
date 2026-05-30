from .gitee import GiteeScraper
from .siliconflow import SiliconFlowScraper
from .juejin import JuejinScraper
from .nowcoder import NowcoderScraper

AI_DEV_SCRAPERS = [
    GiteeScraper(),
    SiliconFlowScraper(),
    JuejinScraper(),
    NowcoderScraper(),
]
