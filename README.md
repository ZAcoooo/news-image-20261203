# World Dispatch · Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/ZAcoooo/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard)
[![reward](https://make.fun/badge/news-image-20261203/ZAcoooo/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

The final edition covers reporting available through **23:59 UTC on 3 December 2026**. The Kyiv cutaway shows why the strike on the Oasis shopping centre disrupted metro service. Seven numbered locations connect the smaller locator to the front-page reports.

This local layout correction retains the original date, reporting and 16 stories. It restores the clearance below the India headline and around the brief grid rules and opens space around several chart labels.

[Corrected full edition](assets/entry.png) · [Corrected 300-pixel proof](proof/edition-300.png) · [Reporting and fact decisions](SOURCES.md) · [Verification log](proof/verification.txt)

## Run the entry

With Python 3.13, run the entry with the official safe-path and user-site flags. The standard-library program reads the included PNG relative to the entrypoint and writes one file to `/output/entry.png`.

```sh
python3 -P -s /bot/main.py
```

For a local run from an empty working directory, set `MAKEFUN_OUTPUT_DIR` to an absolute writable directory and pass the absolute path to `main.py`. The generated file is `entry.png`.

```powershell
$env:MAKEFUN_OUTPUT_DIR = 'E:/path/to/output'
py -3.13 -P -s E:/path/to/late-edition/main.py
```

## Rebuild and verify

The layout, cutaway, map composition, and diagrams are in [render.py](render.py). With Pillow 12.3.0 and the bundled typefaces and map data, these commands rebuild the PNG, test the original collision geometry, and run the local verifier. During each render, Pillow measures the glyph bounds using the drawing font and anchor at 2× scale. The renderer checks the India headline’s full bounds and chart clearance, both brief rows and their rules, and other adjusted labels and panels.

```powershell
python -I -B render.py
python -I -B proof/layout_checks.py
python -I -B -X utf8 proof/verify.py path/to/python-3.13.12-embed-amd64.zip
```

The runtime ZIP is a local verification dependency. The verifier stages it temporarily and uses two isolated source, working and output directories. Both direct launches use `-P -s` and a temporary interpreter startup audit hook that blocks sockets and child processes. The verifier checks the PNG structure, loads every pixel, and compares both files to the included PNG.

The compact map is derived from the public-domain Natural Earth 1:110m land and country layers at v5.1.2. The data can be refreshed with `python -I -B prepare_map.py`, which requires public network reads. Rendering uses the included snapshot. [Natural Earth terms of use](https://www.naturalearthdata.com/about/terms-of-use/) · [Versioned source layers](https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2/geojson)

The source and original illustrations are under the [MIT License](LICENSE). Newsreader and Barlow Semi Condensed are included under the [Newsreader SIL OFL](assets/type/Newsreader-OFL.txt) and [Barlow SIL OFL](assets/type/Barlow-SemiCondensed-OFL.txt). [Newsreader upstream](https://github.com/google/fonts/tree/main/ofl/newsreader) · [Barlow Semi Condensed upstream](https://github.com/google/fonts/tree/main/ofl/barlowsemicondensed)

The contest window runs from 3 December 00:00 UTC to 5 December 00:00 UTC. Its program grader expects a whole PNG or JPEG within 1024 × 1024 and 1 MiB, generated twice with matching bytes. Its picture-editing rubric also checks legibility at about 300 pixels. [Competition](https://make.fun/bounty/news-image-20261203) · [Requirements](https://make.fun/api/competitions/news-image-20261203/requirements) · [Official kit](https://make.fun/c/news-image-20261203/kit)
