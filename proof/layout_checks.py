"""Exercise masthead constraints and the original body collision regressions."""

import json
from pathlib import Path
import runpy
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


def expect_collision(draw, page, args, geometry, expected, case="original geometry"):
    with patch.dict(draw.__globals__, geometry):
        try:
            draw(page, *args)
        except ValueError as error:
            if not str(error).startswith(expected):
                raise
            print(f"PASS: {case} rejected. {error}")
        else:
            raise AssertionError(f"{case} was accepted for {expected}")


def main():
    renderer = runpy.run_path(str(ROOT / "render.py"))
    sheet = renderer["Sheet"]
    paper = renderer["PAPER"]
    data = json.loads((ROOT / "assets" / "map.json").read_text(encoding="ascii"))

    expect_collision(
        renderer["masthead"], sheet(1024,1024,paper), (),
        {"MASTHEAD_DATE_SIZE": 36}, "Masthead date is 10.55px",
        case="undersized masthead date",
    )
    expect_collision(
        renderer["masthead"], sheet(1024,1024,paper), (),
        {"MASTHEAD_SECONDARY_TOP": 60}, "Masthead date to secondary row gap -5px",
        case="overlapping masthead rows",
    )
    expect_collision(
        renderer["masthead"], sheet(1024,1024,paper), (),
        {"MASTHEAD_BLOCK_LEFT": 601}, "Masthead title to date block gap 4.5px",
        case="date block encroaching on title whitespace",
    )
    expect_collision(
        renderer["lead"], sheet(1024,1024,paper), (),
        {"INDIA_CHART_TOP": 407}, "India headline to chart gap -2px",
    )
    expect_collision(
        renderer["bottom"], sheet(1024,1024,paper), (data,),
        {
            "BRIEF_ROW_TOPS": (799, 884),
            "BRIEF_HEAD_OFFSET": 18,
            "BRIEF_HEAD_SIZE": 22,
            "BRIEF_HEAD_STEP": 20,
            "BRIEF_SEPARATOR": 877,
        },
        "Brief first row to separator gap -2px",
    )

    gaps = {}
    renderer["make_page"](gaps).load()
    print(f"PASS: corrected geometry renders and clears {len(gaps)} named gap checks.")


if __name__ == "__main__":
    main()
