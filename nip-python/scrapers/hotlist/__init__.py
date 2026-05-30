from .zhihu import ZhihuScraper
from .tieba import TiebaScraper
from .weibo import WeiboScraper
from .toutiao import ToutiaoScraper
from .douyin import DouyinScraper
from .xiaohongshu import XiaohongshuScraper

HOTLIST_SCRAPERS = [
    ZhihuScraper(),
    TiebaScraper(),
    WeiboScraper(),
    ToutiaoScraper(),
    DouyinScraper(),
    XiaohongshuScraper(),
]
