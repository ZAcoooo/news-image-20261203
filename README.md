# 2026 年 12 月 3 日世界新闻早版

[![make.fun - 3 December world news](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/ZAcoooo/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard)
[![Reward](https://make.fun/badge/news-image-20261203/ZAcoooo/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

事实截点为 2026 年 12 月 3 日 05:30 UTC（北京时间 13:30）。`assets/edition.png` 是定稿。`main.py` 用 Python 3.13 标准库将定稿的原始字节复制到 `/output/entry.png`。在本机运行时，可按官方 starter 的约定用 `MAKEFUN_OUTPUT_DIR` 指向现有的空目录。

```powershell
New-Item -ItemType Directory -Force -Path out | Out-Null
$env:MAKEFUN_OUTPUT_DIR = (Resolve-Path out).Path
python -I -B main.py
```

需要编辑画面或文字时，从解压后的源码根目录重新导出。制作环境使用 Python 3.12 及固定版本的 Pillow 和 aggdraw。两套字体已随包附带，字体各自采用 SIL Open Font License 1.1，许可文本在 `authoring/fonts` 下。其余原创新图、源码及文档采用根目录的 MIT 许可。

```powershell
python -m pip install -r authoring/requirements.txt
python authoring/render.py assets/edition.png
```

日期、正文和插画都定义在 `authoring/render.py`。固定版面制作完成后，参赛入口只读取随包 PNG。

新闻依据为[美联社的韩国法院报道](https://apnews.com/article/874fa43cb39ad60ebffcd7fc0a6b8951)、[南澳乡村消防局定日公告](https://cfs.sa.gov.au/news-media/media/media-releases/cfs-fire-ban-and-fire-danger-rating-issued-02-december-1630-2026/)、[阿根廷杯官方终场记录](https://www.copaargentina.org/es/partido/3716_Boca-vs-Platense.html)及[美联社亚洲股市盘中报道](https://apnews.com/article/17c2269d42045d58402e51f85057f3de)。
