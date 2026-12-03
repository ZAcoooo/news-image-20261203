"""Rasterize the original illustrations and type for the December 3 early edition."""

import argparse
from functools import lru_cache
from pathlib import Path

import aggdraw
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
SCALE = 3

PAPER = "#F6F1E7"
INK = "#19292E"
NAVY = "#142B39"
BLUE = "#254A5B"
RED = "#AA3F2C"
RULE = "#A8A69A"
GOLD = "#F3CE77"
CREAM = "#FBF0D9"


@lru_cache
def get_font(face, size, weight):
    font = ImageFont.truetype(
        str(FONTS / face), size * SCALE, layout_engine=ImageFont.Layout.BASIC
    )
    if weight is not None:
        font.set_variation_by_axes([weight])
    return font


class Canvas:
    def __init__(self, width, height, background):
        self.image = Image.new("RGB", (width * SCALE, height * SCALE), background)
        self.draw = ImageDraw.Draw(self.image)

    def rect(self, box, color):
        self.draw.rectangle(tuple(value * SCALE for value in box), fill=color)

    def line(self, points, color, width=1):
        self.draw.line(
            [(x * SCALE, y * SCALE) for x, y in points],
            fill=color,
            width=round(width * SCALE),
        )

    def oval(self, box, color, outline=None, width=1):
        self.draw.ellipse(
            tuple(value * SCALE for value in box),
            fill=color,
            outline=outline,
            width=round(width * SCALE),
        )

    def shape(self, commands, fill=None, stroke=None, width=1):
        path = aggdraw.Path()
        for command, *values in commands:
            scaled = [value * SCALE for value in values]
            if command == "M":
                path.moveto(*scaled)
            elif command == "L":
                path.lineto(*scaled)
            elif command == "C":
                path.curveto(*scaled)
            elif command == "Z":
                path.close()
            else:
                raise ValueError(command)
        draw = aggdraw.Draw(self.image)
        brush = aggdraw.Brush(fill) if fill else None
        pen = aggdraw.Pen(stroke, width * SCALE) if stroke else None
        draw.path(path, brush, pen)
        draw.flush()

    def poly(self, points, fill):
        self.draw.polygon([(x * SCALE, y * SCALE) for x, y in points], fill=fill)

    def text(self, value, x, top, size, color=INK, *, style="headline",
             align="left", weight=650, max_width=None):
        if style == "headline":
            font = get_font("BarlowCondensed-ExtraBold.ttf", size, None)
        else:
            font = get_font("Atkinson.ttf", size, weight)
        left, upper, right, _ = font.getbbox(value, anchor="la")
        ink_width = right - left
        if max_width is not None and ink_width > max_width * SCALE:
            raise ValueError(f"{value!r} needs {ink_width / SCALE:.1f} px, has {max_width}")
        start = x * SCALE - left
        if align == "right":
            start -= ink_width
        elif align == "center":
            start -= ink_width / 2
        self.draw.text((start, top * SCALE - upper), value, font=font, fill=color, anchor="la")

    def paste(self, canvas, x, y):
        self.image.paste(canvas.image, (x * SCALE, y * SCALE))


def court_illustration():
    art = Canvas(362, 354, NAVY)
    art.poly([(0, 281), (362, 179), (362, 354), (0, 354)], "#102532")
    art.poly([(0, 303), (362, 200), (362, 219), (0, 322)], "#172E3B")
    for offset in (0, 15, 30):
        art.line([(14, 25 + offset), (344, -69 + offset)], "#2A4754")
    art.line([(0, 271), (362, 169)], "#365461")

    # A hinge, velvet insert, and folded page give the two objects different materials.
    art.poly([(50, 215), (265, 157), (346, 267), (171, 328), (95, 315)], "#0D202B")
    art.shape(
        [("M", 49, 161), ("L", 39, 73), ("C", 39, 65, 42, 59, 49, 57),
         ("L", 199, 28), ("C", 205, 27, 212, 29, 216, 35),
         ("L", 235, 121), ("L", 49, 161), ("Z",)],
        "#527181", "#081D2A", 3,
    )
    art.shape(
        [("M", 60, 146), ("L", 52, 76), ("C", 51, 70, 54, 68, 59, 67),
         ("L", 193, 41), ("C", 198, 40, 201, 43, 202, 47),
         ("L", 217, 113), ("Z",)],
        "#254758", "#7A97A0", 1.6,
    )
    art.shape(
        [("M", 60, 96), ("C", 91, 103, 168, 67, 202, 66),
         ("L", 214, 111), ("C", 169, 124, 101, 135, 65, 141), ("Z",)],
        "#214150",
    )
    art.shape(
        [("M", 60, 86), ("C", 96, 88, 168, 58, 198, 58)],
        stroke="#355767", width=1.5,
    )
    art.line([(58, 64), (197, 36), (204, 37)], "#A2AFA5", 1.25)
    art.poly([(191, 191), (282, 166), (325, 199), (344, 307), (219, 331)], "#C4B08A")
    art.poly([(188, 183), (279, 158), (322, 192), (340, 299), (216, 323)], CREAM)
    art.poly([(279, 158), (286, 199), (322, 192)], "#D3C09A")
    art.line([(285, 202), (319, 195)], "#E9DBC0", 2)
    for x, y, length in ((210, 198, 51), (212, 208, 47), (226, 294, 86)):
        art.line([(x, y), (x + length, y - length * 0.22)], "#C4B08A", 1.4)
    art.text("5", 271, 222, 82, RED, align="center")

    art.poly([(45, 159), (226, 119), (272, 155), (272, 180), (89, 221), (44, 181)], "#183646")
    art.poly([(45, 155), (225, 116), (272, 151), (89, 195)], "#5D7D89")
    art.poly([(59, 156), (223, 122), (257, 149), (91, 186)], "#183644")
    art.shape(
        [("M", 68, 156), ("C", 110, 154, 185, 131, 222, 131),
         ("C", 228, 135, 238, 143, 241, 146),
         ("C", 191, 154, 147, 172, 92, 177), ("Z",)],
        "#294D5E",
    )
    art.poly([(45, 155), (89, 195), (89, 216), (45, 177)], "#305468")
    art.poly([(89, 195), (272, 151), (272, 174), (89, 216)], "#365C70")
    art.line([(90, 196), (271, 152)], "#8F9E9C", 1.6)
    art.line([(91, 212), (271, 170)], "#284B5E", 1.6)
    art.poly([(163, 181), (181, 177), (181, 184), (163, 188)], "#C19C58")

    # A generic necklace is drawn draping over the rim, with a faceted pendant.
    strand = [("M", 104, 150), ("C", 112, 157, 129, 170, 156, 170),
              ("C", 175, 170, 178, 184, 179, 204),
              ("C", 181, 227, 200, 244, 213, 255),
              ("C", 219, 249, 223, 234, 222, 216),
              ("C", 221, 194, 215, 178, 216, 161),
              ("C", 217, 152, 231, 151, 227, 141),
              ("C", 221, 129, 196, 138, 187, 142)]
    art.shape(strand, stroke="#0B1B24", width=5.8)
    art.shape(strand, stroke="#AB773F", width=3.9)
    art.shape(strand, stroke="#EAC67B", width=1.9)
    for left, top in ((107, 151), (138, 167), (156, 169), (179, 196),
                      (188, 229), (223, 210), (217, 181), (225, 146)):
        art.oval((left - 1.6, top - 1.6, left + 1.6, top + 1.6), CREAM)
    art.oval((208, 251, 216, 260), None, GOLD, 1.8)
    art.poly([(211, 257), (222, 265), (219, 278), (210, 284),
              (200, 274), (201, 265)], "#CF9E53")
    art.poly([(211, 259), (220, 266), (218, 274), (210, 281),
              (202, 272), (203, 266)], "#F7EACB")
    art.poly([(211, 260), (218, 269), (210, 279), (206, 269)], "#FFF8E1")
    art.poly([(210, 279), (218, 269), (220, 267), (217, 276)], "#C7A975")
    return art


def fire_illustration():
    art = Canvas(446, 140, "#F0DAB1")
    art.oval((273, 9, 348, 84), "#DF9D55")
    art.shape([("M", 0, 70), ("C", 100, 54, 163, 83, 236, 79),
               ("C", 297, 77, 362, 73, 447, 91), ("L", 447, 141),
               ("L", 0, 141), ("Z",)], "#D6A15C")
    art.shape([("M", 0, 100), ("C", 89, 89, 125, 87, 193, 106),
               ("C", 265, 126, 314, 91, 447, 108), ("L", 447, 141),
               ("L", 0, 141), ("Z",)], "#BC7D45")
    for x, y, lean, height in ((14, 142, 22, 29), (35, 143, 23, 40),
                                (58, 140, 28, 28), (246, 142, 27, 26),
                                (270, 140, 32, 36), (302, 143, 18, 24),
                                (358, 142, 21, 26), (377, 141, 25, 37),
                                (402, 142, 28, 31), (422, 142, 18, 39)):
        art.shape([("M", x, y), ("C", x + 5, y - height * 0.6,
                                  x + lean * 0.5, y - height * 0.8,
                                  x + lean, y - height)], stroke="#744D37", width=2)
    for x, y, length in ((39, 39, 61), (19, 49, 50), (215, 49, 36),
                         (349, 39, 71), (367, 51, 30)):
        art.line([(x, y), (x + length, y - 2)], "#D7B383", 1.5)

    art.rect((138, 77, 146, 140), "#774B36")
    art.rect((138, 84, 141, 140), "#9A6947")
    art.oval((91, 13, 195, 117), "#976645")
    art.oval((89, 10, 193, 114), "#FFFAEC", "#A93627", 7.5)
    art.shape([("M", 143, 26), ("C", 147, 39, 157, 42, 157, 55),
               ("C", 162, 49, 164, 45, 164, 42),
               ("C", 170, 59, 170, 72, 162, 82),
               ("C", 156, 89, 146, 95, 134, 92),
               ("C", 116, 89, 110, 78, 116, 65),
               ("C", 119, 59, 123, 53, 127, 49),
               ("C", 125, 60, 131, 65, 134, 58),
               ("C", 138, 50, 144, 43, 143, 26), ("Z",)], "#33302C")
    art.shape([("M", 109, 28), ("L", 173, 95)], stroke="#FFFAEC", width=12)
    art.shape([("M", 107, 26), ("L", 175, 97)], stroke="#A93627", width=8)
    return art


def cup_illustration():
    art = Canvas(446, 140, "#163D62")
    art.poly([(0, 98), (446, 26), (446, 53), (0, 126)], "#285777")
    art.poly([(0, 74), (446, 2), (446, 32), (0, 103)], "#DFAB48")
    art.poly([(0, 75), (446, 3), (446, 10), (0, 83)], "#F0C369")
    for start in (0, 18, 36):
        art.line([(0, 27 + start), (199, -5 + start)], "#396685")
        art.line([(262, 140 + start), (446, 109 + start)], "#396685")
    art.oval((148, -6, 298, 144), None, "#62809A", 1.2)
    art.oval((159, 4, 287, 133), None, "#7390A4", 1.2)
    for x, y in ((95, 41), (125, 91), (323, 42), (356, 83)):
        art.line([(x - 7, y), (x + 7, y)], "#F7D788", 1.7)
        art.line([(x, y - 7), (x, y + 7)], "#F7D788", 1.7)
    art.oval((164, 118, 287, 134), "#0F2C49")
    for side in (-1, 1):
        handle = [("M", 223 + side * 39, 31), ("L", 223 + side * 67, 34),
                  ("C", 223 + side * 65, 56, 223 + side * 57, 68,
                   223 + side * 32, 72)]
        art.shape(handle, stroke="#142D47", width=11)
        art.shape(handle, stroke="#DFAD55", width=6.5)
        art.shape(handle, stroke="#FADE90", width=2.1)

    art.shape([("M", 179, 26), ("L", 267, 26),
               ("C", 263, 56, 255, 74, 232, 86),
               ("L", 232, 101), ("L", 250, 111), ("L", 250, 120),
               ("L", 196, 120), ("L", 196, 111), ("L", 214, 101), ("L", 214, 86),
               ("C", 191, 75, 183, 56, 179, 26), ("Z",)],
              "#D9A54B", "#102D48", 3.5)
    art.shape([("M", 184, 28), ("L", 217, 28),
               ("C", 217, 53, 219, 72, 224, 86),
               ("C", 195, 77, 186, 54, 184, 28), ("Z",)], "#F7D881")
    art.shape([("M", 234, 31), ("L", 263, 31),
               ("C", 259, 55, 250, 71, 228, 83),
               ("C", 234, 65, 235, 51, 234, 31), ("Z",)], "#C48B3B")
    art.oval((178, 21, 268, 36), "#F8DB84", "#102D48", 2)
    art.oval((186, 24, 260, 32), "#674F3A")
    art.line([(192, 30), (255, 30)], "#FBE4A4", 1.3)
    art.rect((188, 117, 258, 126), "#EBC26A")
    art.line([(188, 126), (258, 126)], "#936237", 2)
    return art


def render():
    page = Canvas(1024, 1024, PAPER)
    page.rect((48, 37, 975, 40), INK)
    page.text("WORLD NEWS", 48, 53, 35, BLUE)
    page.text("3 DECEMBER 2026", 46, 89, 83, max_width=679)
    page.line([(748, 65), (748, 145)], RULE)
    page.text("EARLY EDITION", 976, 72, 33, BLUE, align="right", max_width=214)
    page.text("05:30 UTC", 976, 109, 41, align="right", max_width=214)
    page.rect((48, 163, 975, 165), INK)

    page.paste(court_illustration(), 614, 187)
    page.text("SOUTH KOREA", 48, 196, 39, RED)
    page.text("Kim Keon Hee", 45, 239, 85, max_width=545)
    page.text("Supreme Court upholds", 47, 319, 62, max_width=550)
    page.text("5-year prison term", 47, 382, 67, max_width=550)
    page.rect((48, 462, 115, 465), RED)
    page.text("Former first lady’s", 47, 477, 39, style="body", max_width=545)
    page.text("luxury gifts case", 47, 516, 39, style="body", max_width=545)
    page.rect((48, 558, 975, 559), RULE)

    page.paste(fire_illustration(), 48, 577)
    page.paste(cup_illustration(), 530, 577)
    page.line([(512, 577), (512, 875)], RULE)
    page.text("SOUTH AUSTRALIA", 48, 729, 34, RED, max_width=445)
    page.text("Total fire bans", 47, 774, 56, max_width=445)
    page.text("Murraylands & Riverland", 47, 833, 37, style="body", max_width=445)
    page.text("COPA ARGENTINA", 530, 729, 34, BLUE, max_width=445)
    page.text("Boca Juniors win", 529, 774, 56, max_width=445)
    page.text("3–0 over Platense", 529, 827, 46, max_width=445)

    page.rect((48, 896, 975, 985), NAVY)
    page.line([(344, 910), (344, 972)], "#546B75")
    page.line([(660, 910), (660, 972)], "#546B75")
    page.text("ASIA INTRADAY", 67, 909, 37, CREAM, max_width=254)
    page.text("AP 05:25 UTC", 67, 948, 31, "#C0CED0", max_width=254)
    page.text("Nikkei 225", 367, 910, 35, CREAM, max_width=266)
    page.text("+1.6%", 367, 945, 43, "#A9E0C2", max_width=266)
    page.text("Hang Seng", 684, 910, 35, CREAM, max_width=266)
    page.text("−1.0%", 684, 945, 43, "#FFB7A4", max_width=266)
    return page.image.resize((1024, 1024), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render().save(args.output, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
