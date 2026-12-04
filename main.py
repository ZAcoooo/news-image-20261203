"""Render the 3 December 2026 early edition with Python 3.13."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, sqrt
from os import name as platform
from pathlib import Path


def _load_press():
    # The grader's -P flag leaves the script directory out of sys.path.
    source = Path(__file__).resolve().with_name("press.py")
    spec = spec_from_file_location("press", source)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load the drawing module at {source}")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_press = _load_press()
Canvas, Type, bezier = _press.Canvas, _press.Type, _press.bezier


PAPER = (245, 235, 211)
INK = (29, 36, 47)
RULE = (133, 121, 100)
NIGHT = (25, 35, 54)
NIGHT_LIGHT = (35, 49, 72)
GOLD = (252, 199, 104)
LITE_GOLD = (255, 224, 153)
RUST = (183, 85, 63)
CORAL = (242, 143, 111)
TEAL = (25, 99, 91)
FIELD = (48, 97, 119)


def stars(canvas, x, y, size, color):
    canvas.polygon([
        (x, y - size), (x + size * .2, y - size * .2), (x + size, y),
        (x + size * .2, y + size * .2), (x, y + size), (x - size * .2, y + size * .2),
        (x - size, y), (x - size * .2, y - size * .2),
    ], color)


def masthead(canvas, type_):
    canvas.rect(42, 28, 940, 2, INK)
    type_.draw("THURSDAY, 3 DECEMBER 2026", 42, 55, 19, "bold", INK, 2)
    type_.draw("EARLY EDITION  /  05:30 UTC", 982, 55, 19, "bold", INK, 2, "right")
    canvas.rect(42, 69, 940, 1, RULE)
    type_.draw("World Dispatch", 36, 166, 121, "display", INK, -1.1)

    x, y = 929, 126
    canvas.ellipse(x, y, 45, 45, INK)
    for rx in (12, 24, 33):
        canvas.ring(x, y, rx, 33, 1.3, PAPER)
    for ry in (15, 26):
        canvas.ring(x, y, 32, ry, 1.3, PAPER)
    canvas.line([(x - 32, y), (x + 32, y)], 1.3, PAPER)
    canvas.line([(x, y - 32), (x, y + 32)], 1.3, PAPER)
    canvas.ellipse(x + 25, y - 23, 15, 15, INK)
    stars(canvas, x + 25, y - 23, 14, GOLD)
    canvas.rect(42, 192, 940, 2, INK)


def court_art(canvas):
    """Build a courthouse silhouette, brass scales and an illustrated necklace."""
    canvas.rect(42, 203, 940, 454, NIGHT)
    canvas.polygon([(605, 557), (784, 230), (982, 558)], NIGHT_LIGHT)
    canvas.polygon([(575, 568), (784, 219), (982, 557), (982, 568)], (42, 56, 78))
    for x in (624, 711, 832, 938):
        canvas.rect(x, 491, 22, 125, (33, 45, 66))
        for column in (3, 10, 17):
            canvas.rect(x + column, 506, 1, 99, (54, 65, 84))
    canvas.rect(574, 625, 408, 32, (35, 47, 67))
    for y in (630, 637, 645):
        canvas.rect(580 - (y - 630) * 2, y, 402 + (y - 630) * 2, 1, (59, 69, 83))

    cx, cy, radius = 786, 421, 173
    canvas.ellipse(cx, cy, radius, radius, (159, 64, 53))
    canvas.ellipse(cx - 5, cy - 12, 160, 160, RUST)
    for dy in range(-149, 160, 6):
        span = sqrt(radius**2 - dy**2) - 2
        canvas.line([(cx - span, cy + dy), (cx + span, cy + dy)], 1,
                    (207, 111, 76) if dy < 20 else (137, 57, 52))
    canvas.ring(cx, cy, radius, radius, 1.5, (230, 126, 84))
    canvas.ring(cx, cy, radius + 11, radius + 11, 1, (122, 85, 77))

    # Brass stand. The offset dark ink gives the shapes a printed shadow.
    canvas.ellipse(788, 599, 133, 13, (20, 28, 43))
    canvas.polygon([(763, 336), (781, 336), (786, 550), (798, 575),
                    (754, 575), (765, 550)], (102, 61, 50))
    canvas.polygon([(772, 327), (784, 327), (787, 542), (805, 574),
                    (749, 574), (767, 543)], GOLD)
    canvas.polygon([(778, 347), (784, 347), (787, 544), (805, 574),
                    (782, 574)], (197, 119, 63))
    canvas.rect(742, 575, 72, 9, LITE_GOLD)
    canvas.polygon([(744, 583), (810, 583), (838, 596), (720, 596)], GOLD)
    canvas.rect(720, 596, 118, 7, (173, 98, 59))

    beam = bezier((652, 363), (689, 365), (735, 330), (778, 335))
    beam += bezier((778, 335), (819, 339), (863, 382), (912, 387))[1:]
    canvas.line([(x + 2, y + 7) for x, y in beam], 12, (97, 47, 44))
    canvas.line(beam, 10, GOLD)
    canvas.line([(x, y - 2) for x, y in beam], 2, LITE_GOLD)
    canvas.ellipse(778, 331, 18, 18, GOLD)
    canvas.ellipse(778, 331, 8, 8, (124, 68, 47))
    canvas.ellipse(778, 331, 4, 4, LITE_GOLD)
    canvas.ellipse(778, 305, 6, 10, LITE_GOLD)

    for x, top, bottom in ((652, 363, 478), (910, 388, 511)):
        canvas.ellipse(x, top, 7, 7, LITE_GOLD)
        canvas.line([(x - 49, bottom), (x, top + 7), (x + 49, bottom)], 2.1, LITE_GOLD)
        bowl = bezier((x - 56, bottom), (x - 40, bottom + 34),
                      (x + 40, bottom + 34), (x + 56, bottom))
        canvas.polygon(bowl, GOLD)
        canvas.line([(x - 56, bottom), (x + 56, bottom)], 4.2, LITE_GOLD)
        canvas.line(bowl[4:-4], 2.1, (217, 144, 74))

    necklace = bezier((880, 464), (855, 439), (966, 430), (934, 467), 17)
    necklace += bezier((934, 467), (928, 483), (919, 487), (909, 489), 6)[1:]
    necklace += bezier((909, 489), (896, 485), (889, 478), (880, 464), 6)[1:]
    for x, y in necklace:
        canvas.ellipse(x, y, 3, 3, GOLD)
        canvas.ellipse(x - .6, y - .6, 1, 1, LITE_GOLD)
    canvas.polygon([(894, 489), (909, 478), (924, 489), (909, 508)], LITE_GOLD)
    canvas.polygon([(897, 489), (909, 481), (921, 489), (909, 504)], (51, 91, 104))
    canvas.polygon([(897, 489), (909, 481), (909, 493)], (153, 207, 178))
    canvas.polygon([(909, 481), (921, 489), (909, 493)], (204, 225, 177))
    canvas.polygon([(909, 493), (921, 489), (909, 504)], (93, 164, 149))
    stars(canvas, 869, 437, 12, LITE_GOLD)
    stars(canvas, 942, 430, 7, LITE_GOLD)
    stars(canvas, 698, 297, 8, GOLD)


def lead(canvas, type_):
    court_art(canvas)
    canvas.rect(68, 246, 26, 4, CORAL)
    type_.draw("SOUTH KOREA", 108, 254, 20, "bold", LITE_GOLD, 2.7)
    type_.draw("Kim Keon Hee’s", 65, 354, 89, "display", PAPER, -.3)
    type_.draw("5-year term upheld", 66, 433, 78, "display", PAPER, -.4)
    canvas.rect(70, 477, 430, 1, (118, 120, 124))
    type_.draw("The Supreme Court affirmed", 69, 524, 28, "sans", PAPER)
    type_.draw("the former first lady’s prison", 69, 559, 28, "sans", PAPER)
    type_.draw("term in the luxury-gifts case.", 69, 594, 28, "sans", PAPER)


def fire_art(canvas, x, y, width, height):
    canvas.rect(x, y, width, height, (175, 74, 58))
    canvas.ellipse(x + 68, y + 44, 27, 27, (248, 158, 97))
    for line_y in range(y + 20, y + 65, 4):
        canvas.rect(x + 13, line_y, 114, 1, (204, 98, 66))
    canvas.polygon([(x, y + 77), (x + 53, y + 61), (x + 103, y + 74),
                    (x + 153, y + 54), (x + 223, y + 57), (x + width, y + 75),
                    (x + width, y + height), (x, y + height)], (124, 57, 52))
    river = bezier((x + 155, y + 70), (x + 214, y + 91),
                   (x + 67, y + 85), (x + 108, y + height))
    river_back = bezier((x + 132, y + height), (x + 79, y + 93),
                        (x + 216, y + 91), (x + 155, y + 70))
    canvas.polygon(river + river_back, (245, 164, 108))
    for dx, dy in ((18, 101), (37, 89), (64, 106), (158, 98), (261, 101), (284, 85)):
        canvas.line([(x + dx - 7, y + dy), (x + dx + 8, y + dy)], 1.5, (205, 103, 72))

    sign_x, sign_y = x + width - 80, y + 53
    canvas.rect(sign_x - 4, sign_y, 8, height - 53, (66, 47, 49))
    canvas.polygon([(sign_x, sign_y - 42), (sign_x + 52, sign_y + 33),
                    (sign_x - 52, sign_y + 33)], (75, 47, 47))
    canvas.polygon([(sign_x, sign_y - 35), (sign_x + 43, sign_y + 28),
                    (sign_x - 43, sign_y + 28)], GOLD)
    flame = bezier((sign_x - 3, sign_y + 22), (sign_x - 28, sign_y + 17),
                   (sign_x - 11, sign_y + 2), (sign_x - 11, sign_y - 6), 10)
    flame += bezier((sign_x - 11, sign_y - 6), (sign_x - 7, sign_y + 4),
                    (sign_x - 3, sign_y + 5), (sign_x + 3, sign_y - 13), 10)
    flame += bezier((sign_x + 3, sign_y - 13), (sign_x + 27, sign_y + 16),
                    (sign_x + 13, sign_y + 21), (sign_x - 3, sign_y + 22), 10)
    canvas.polygon(flame, (127, 45, 40))


def pitch_art(canvas, x, y, width, height):
    canvas.rect(x, y, width, height, FIELD)
    for offset in range(0, width, 30):
        canvas.rect(x + offset, y, 12, height, (45, 88, 110))
    white_line = (138, 188, 191)
    canvas.line([(x + 14, y + 15), (x + width - 14, y + 15),
                 (x + width - 14, y + height - 15), (x + 14, y + height - 15),
                 (x + 14, y + 15)], 1.5, white_line)
    center = x + width / 2
    canvas.line([(center, y + 15), (center, y + height - 15)], 1.5, white_line)
    canvas.ring(center, y + height / 2, 25, 25, 1.5, white_line)
    for left in (x + 14, x + width - 55):
        canvas.line([(left, y + 32), (left + 41, y + 32),
                     (left + 41, y + height - 32), (left, y + height - 32)], 1.5, white_line)
    bx, by, radius = x + width - 85, y + height / 2, 47
    canvas.ellipse(bx + 5, by + 4, radius, radius, (30, 63, 82))
    canvas.ellipse(bx, by, radius, radius, PAPER)
    canvas.ellipse(bx - 4, by - 4, radius - 5, radius - 5, (255, 246, 225))
    angles = [(i * 2 * pi / 5) - pi / 2 + .18 for i in range(5)]
    pentagon = [(bx + 17 * cos(a), by + 17 * sin(a)) for a in angles]
    canvas.polygon(pentagon, NIGHT)
    for angle, inner in zip(angles, pentagon):
        outer = (bx + (radius - 1) * cos(angle), by + (radius - 1) * sin(angle))
        canvas.line([inner, outer], 1.7, NIGHT)
        facet = [
            (bx + distance * cos(angle + turn), by + distance * sin(angle + turn))
            for distance, turn in ((36, 0), (46, -.26), (46.5, -.12), (46.5, .12), (46, .26))
        ]
        canvas.polygon(facet, NIGHT)


def market_art(canvas, type_, x, y, width):
    canvas.rect(x, y, width, 186, (214, 226, 202))
    zero = x + 110
    pixels_per_point = 80
    type_.draw("0%", zero, y + 100, 15, "bold", INK, align="center")

    readings = (
        ("Nikkei 225", 1.6, TEAL),
        ("Hang Seng", -1.0, (152, 55, 49)),
    )
    for (name, change, color), row in zip(readings, (y + 42, y + 132)):
        label = f"{change:+.1f}%".replace("-", "−")
        type_.draw(name, x + 13, row, 24, "bold", INK)
        type_.draw(label, x + width - 13, row + 1, 32, "bold", color, align="right")

        canvas.rect(x + 13, row + 21, width - 26, 1.5, (121, 145, 125))
        for tick in (-1, -.5, .5, 1, 1.5):
            canvas.rect(zero + tick * pixels_per_point, row + 16, 1, 10, (121, 145, 125))
        end = zero + change * pixels_per_point
        canvas.rect(min(zero, end), row + 14, abs(end - zero), 16, color)
        canvas.rect(zero - 1, row + 11, 2, 22, INK)


def briefs(canvas, type_):
    positions = (42, 366, 690)
    for x, label in zip(positions, ("SOUTH AUSTRALIA", "COPA ARGENTINA", "ASIAN MARKETS")):
        type_.draw(label, x, 695, 21, "bold", INK, 1.7)
    for x in (350, 674):
        canvas.rect(x, 678, 1, 270, RULE)

    fire_art(canvas, positions[0], 710, 292, 115)
    pitch_art(canvas, positions[1], 710, 292, 115)
    market_art(canvas, type_, positions[2], 710, 292)

    canvas.rect(380, 726, 126, 83, NIGHT)
    canvas.rect(380, 726, 126, 2, LITE_GOLD)
    type_.draw("3–0", 443, 789, 70, "display", LITE_GOLD, align="center")

    type_.draw("Total fire bans", 41, 865, 51, "display", INK)
    type_.draw("Murraylands", 42, 896, 26, "bold", INK)
    type_.draw("and Riverland", 42, 924, 26, "bold", INK)
    type_.draw("3 Dec local time", 42, 950, 19, "sans", INK)

    type_.draw("Boca Juniors", 365, 866, 43, "display", INK)
    type_.draw("beat Platense", 365, 911, 43, "display", INK)
    type_.draw("Santiago del Estero", 366, 950, 21, "sans", INK)

    type_.draw("05:25 UTC  /  INTRADAY", 690, 924, 18, "bold", INK, .6)
    type_.draw("Brief snapshot", 690, 950, 19, "sans", INK)


def render():
    canvas = Canvas(1024, PAPER)
    type_ = Type(canvas)
    masthead(canvas, type_)
    lead(canvas, type_)
    briefs(canvas, type_)
    canvas.rect(42, 970, 940, 2, INK)
    type_.draw("REPORTING  /  AP  ·  SA COUNTRY FIRE SERVICE  ·  COPA ARGENTINA",
               42, 996, 14, "bold", INK, 1.4)
    return canvas.png()


def main():
    root = Path(__file__).resolve().parent
    output = root / "output" if platform == "nt" else Path("/output")
    output.mkdir(parents=True, exist_ok=True)
    (output / "entry.png").write_bytes(render())


if __name__ == "__main__":
    main()
