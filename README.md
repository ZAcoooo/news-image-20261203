# World Dispatch · 2026 年 12 月 3 日早版

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/ZAcoooo/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard)
[![reward](https://make.fun/badge/news-image-20261203/ZAcoooo/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

新闻截点为 2026 年 12 月 3 日 05:30 UTC。画面为本次制作的英文新闻早版。

## 本地运行

将 Python 3.13 用于仓库根目录的 `main.py`。生成器用标准库绘制、排字并编码 PNG。

- Windows 从根目录运行 `py -3.13 main.py`，成品写入 [output/entry.png](output/entry.png)。
- 正式评测在 Python 3.13 容器中执行 `python3 -P -s /bot/main.py`，成品写入 `/output/entry.png`。入口根据自身文件的位置加载同目录的 `press.py`。
- Windows 上运行 `py -3.13 proof/verify.py` 可复核。脚本先用审计钩子阻止联网并运行两次，随后以 `python3.13 -P -s` 加入口的绝对路径直跑两次。每次均使用独立源目录、空工作目录和移除 `PYTHONPATH` 的子进程环境。审计包装器直接执行入口文件。脚本检查完整的 PNG 数据，并逐字节对照交付图和核对其预期 SHA-256。

源码遵循 [MIT 许可证](LICENSE)。字形轮廓来自 [Instrument Serif](https://github.com/google/fonts/tree/main/ofl/instrumentserif) 和 [DM Sans](https://github.com/google/fonts/tree/main/ofl/dmsans)，随包附有各自的 SIL OFL 许可证。

## 校样

[初版](proof/first-edition.png)和[初版 300 像素校样](proof/first-300.png)保留了现场检查的版本。初版缩小后，比分和火禁地区名偏小，行情折线容易让人误读为分时数据。修订把比分放入球场记分牌，加大地区名，并把行情改成同尺度、共用零点的涨跌条。头条也明确写出了刑期维持和案由。另附[最终 300 像素校样](proof/final-300.png)和[离线与正式参数直跑日志](proof/verification.txt)。

## 新闻来源

- 韩国最高法院维持前第一夫人金建希在奢侈礼品案中的五年刑期。[美联社](https://apnews.com/article/874fa43cb39ad60ebffcd7fc0a6b8951)
- 南澳大利亚的 Murraylands 和 Riverland 在当地时间 12 月 3 日实施全面火禁。[南澳大利亚乡村消防局](https://cfs.sa.gov.au/news-media/media/media-releases/cfs-fire-ban-and-fire-danger-rating-issued-02-december-1630-2026/)
- 博卡青年在圣地亚哥-德尔埃斯特罗以 3–0 击败普拉滕斯。比赛在 12 月 2 日 23:00 UTC 开球，12 月 3 日 UTC 结束。[阿根廷杯官方赛果](https://www.copaargentina.org/es/partido/3716_Boca-vs-Platense.html)
- 行情栏采用 05:25 UTC 美联社早稿的盘中读数。日经 225 涨 1.6% 至 61,571.19 点，恒生指数跌 1.0% 至 22,433.48 点。Yahoo Finance 原转载地址目前显示同日另一篇行情稿，Local 10 的美联社转载保留了这组数字。[Yahoo Finance 原转载地址](https://finance.yahoo.com/markets/world-indices/articles/asian-stocks-mixed-nvidia-inquiry-052536701.html) · [Local 10 转载的美联社早稿](https://www.local10.com/business/2026/12/03/asian-stocks-are-mixed-as-the-nvidia-inquiry-widens-in-the-us/)
- 美联社官网的另一版本记录了不同的盘中读数。日经 225 涨 1.6% 至 61,609.90 点，恒生指数跌 0.5% 至 22,558.15 点。[美联社官网版本](https://apnews.com/article/17c2269d42045d58402e51f85057f3de)

本地程序按 [官方要求](https://make.fun/api/competitions/news-image-20261203/requirements) 和 [工具包](https://make.fun/c/news-image-20261203/kit) 的程序规格制作。
