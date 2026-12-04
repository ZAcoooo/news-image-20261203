"""Show that the renderer rejects the two original collision geometries."""

import json
from pathlib import Path
import runpy
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


def expect_collision(draw, page, args, old_geometry, expected):
    with patch.dict(draw.__globals__, old_geometry):
        try:
            draw(page, *args)
        except ValueError as error:
            if not str(error).startswith(expected):
                raise
            print(f"PASS: original geometry rejected. {error}")
        else:
            raise AssertionError(f"Original geometry was accepted for {expected}")


def main():
    renderer = runpy.run_path(str(ROOT / "render.py"))
    sheet = renderer["Sheet"]
    paper = renderer["PAPER"]
    data = json.loads((ROOT / "assets" / "map.json").read_text(encoding="ascii"))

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
