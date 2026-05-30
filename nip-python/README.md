# NIP — News Intelligence Platform (Python Edition)

每日早上 7:30 自动抓取 16 个中文网站头条/热搜 → 飞书群机器人推送。

## 项目结构

```
nip-python/
├── main.py              # 入口: scheduler + 一次性运行
├── config.py            # 飞书Webhook + 调度时间 + 抓取配置
├── feishu_pusher.py     # 飞书 post 格式构建 + HMAC签名
├── scraper_base.py      # 基础爬虫 (HTTP, JSON, 去重)
├── scrapers/
│   ├── finance/         # 5 金融网站
│   ├── tech/            # 4 科技网站
│   ├── ai_dev/          # 4 AI/开发者社区
│   └── hotlist/         # 6 热搜榜
└── requirements.txt
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置飞书

编辑 `config.py` 或设置环境变量:

```bash
# 方式A: 环境变量 (推荐)
export FEISHU_WEBHOOK="https://open.feishu.cn/open-apis/bot/v2/hook/YOUR_KEY"

# 如果机器人设置了自定义关键词:
export FEISHU_KEYWORD="新闻"

# 如果机器人设置了签名校验:
export FEISHU_SIGNING_SECRET="your-secret-here"
```

### 3. 测试飞书连接
```bash
python main.py --test
```

### 4. 立即运行一次
```bash
python main.py --now
```

### 5. 启动定时服务
```bash
python main.py
# 每天早上 7:30 自动推送 (Asia/Shanghai)
```

## 数据源清单 (16 个网站)

### 💹 财经金融
| 网站 | 方法 | 说明 |
|------|------|------|
| 东方财富 | API + HTML | JSON行情API + 首页头条 |
| 金融界 | HTML | 首页要闻链接 |
| 中金在线 | HTML | 财经要闻 |
| 雪球 | API | 热门文章API (需cookie) |
| 新浪财经 | HTML | 财经头条 |

### 🔧 科技互联网
| 网站 | 方法 | 说明 |
|------|------|------|
| 中国科技网 | HTML | 首页新闻 |
| 36氪 | API + HTML | 快讯API 优先，HTML回退 |
| IT之家 | HTML | 首页头条 |
| 网易科技 | HTML | 科技频道 |

### 🤖 AI & 开发者
| 网站 | 方法 | 说明 |
|------|------|------|
| Gitee | HTML | 热门仓库 |
| 硅基流动 | HTML | 官方博客 |
| 掘金 | API + HTML | 推荐API 优先 |
| 牛客网 | HTML | 讨论区热门 |

### 🔥 热搜榜
| 网站 | 方法 | 说明 |
|------|------|------|
| 知乎热榜 | JSON API | `/api/v3/feed/topstory/hot-lists/total` |
| 贴吧热议 | HTML | 百度贴吧热榜 |
| 微博热搜 | JSON API | `/ajax/side/hotSearch` |
| 今日头条 | JSON API | `/hot-event/hot-board/` |
| 抖音热榜 | JSON API | `/aweme/v1/web/hot/search/list/` |
| 小红书 | HTML | 探索页 (需cookie) |

## 部署方案

### 方案 A: systemd (Linux)

```ini
# /etc/systemd/system/nip.service
[Unit]
Description=NIP News Intelligence Platform
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/nip-python
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable nip
sudo systemctl start nip
```

### 方案 B: Windows Task Scheduler

```powershell
# 每天 7:30 运行
schtasks /create /tn "NIP-NewsBot" /tr "python C:\path\to\nip-python\main.py --now" /sc daily /st 07:30
```

### 方案 C: Docker (需额外配置)

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

## 自定义

### 修改推送时间
编辑 `config.py`:
```python
PUSH_TIME_HOUR = 7     # 早上7点
PUSH_TIME_MINUTE = 30  # 30分
```

### 修改每源抓取数量
```python
MAX_ITEMS_PER_SOURCE = 5  # 每个网站最多5条
```

### 添加新网站
1. 在 `scrapers/` 对应目录创建爬虫文件
2. 继承 `BaseScraper`，实现 `scrape()` 方法
3. 在 `__init__.py` 中注册
4. 在 `main.py` 的 `ALL_SCRAPERS` 中添加
