"""Draw the final front page from original geometry, type and fixed map data."""

from functools import lru_cache
import json
from math import hypot, sin
from pathlib import Path
import random
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
SCALE = 2
PAGE_WIDTH = 1024
PROOF_WIDTH = 300
PAPER = "#f4eddd"
INK = "#222d2e"
SOFT = "#59615a"
CARMINE = "#8f332d"
RULE = "#b3a690"
TEAL = "#244e50"
SEA = "#c6d7cb"
GOLD = "#f0bc68"
LIGHT = "#fff2d7"
MASTHEAD_BLOCK_LEFT = 628
MASTHEAD_DATE_SIZE = 44
MASTHEAD_SECONDARY_TOP = 73
INDIA_CHART_TOP = 419
BRIEF_ROW_TOPS = (793, 892)
BRIEF_HEAD_OFFSET = 16
BRIEF_HEAD_SIZE = 20.5
BRIEF_HEAD_STEP = 22.5
BRIEF_SEPARATOR = 884
BOTTOM_RULE = 981


class Bounds(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float

    @classmethod
    def union(cls, boxes):
        return cls(min(box.left for box in boxes), min(box.top for box in boxes),
                   max(box.right for box in boxes), max(box.bottom for box in boxes))

    def inside(self, region, name):
        if (self.left < region.left or self.top < region.top
                or self.right > region.right or self.bottom > region.bottom):
            raise ValueError(f"{name} bounds {tuple(self)} exceed {tuple(region)}")


@lru_cache(maxsize=None)
def face(kind, size, weight):
    names = {
        "serif": "Newsreader.ttf",
        "bold": "Barlow-SemiCondensed-Bold.ttf",
        "sans": "Barlow-SemiCondensed-Medium.ttf",
    }
    font = ImageFont.truetype(str(ASSETS / "type" / names[kind]), round(size * SCALE))
    if kind == "serif":
        font.set_variation_by_axes([weight, max(6, min(size, 72))])
    return font


class Sheet:
    def __init__(self, width, height, color):
        self.image = Image.new("RGB", (width * SCALE, height * SCALE), color)
        self.draw = ImageDraw.Draw(self.image)
        self.gaps = {}

    def rect(self, x, y, w, h, color):
        self.draw.rectangle((round(x*SCALE), round(y*SCALE),
                             round((x+w)*SCALE)-1, round((y+h)*SCALE)-1), fill=color)

    def round_rect(self, x, y, w, h, radius, color):
        self.draw.rounded_rectangle(self.points(((x,y), (x+w,y+h))),
                                    radius=round(radius*SCALE), fill=color)

    def poly(self, points, color):
        self.draw.polygon(self.points(points), fill=color)

    def line(self, points, color, width=1):
        self.draw.line(self.points(points), fill=color, width=max(1, round(width*SCALE)),
                       joint="curve")

    def ellipse(self, x, y, rx, ry, color=None, outline=None, width=1):
        self.draw.ellipse(self.points(((x-rx,y-ry), (x+rx,y+ry))),
                          fill=color, outline=outline, width=max(1, round(width*SCALE)))

    def arc(self, x, y, rx, ry, start, end, color, width=1):
        self.draw.arc(self.points(((x-rx,y-ry), (x+rx,y+ry))), start, end,
                      fill=color, width=max(1, round(width*SCALE)))

    @staticmethod
    def points(points):
        return [(round(x*SCALE), round(y*SCALE)) for x, y in points]

    def place(self, panel, x, y):
        self.image.paste(panel.image, (x*SCALE, y*SCALE))

    def text(self, x, y, words, size, kind="sans", color=INK, *,
             anchor="lt", weight=650, limit=None):
        font = face(kind, size, weight)
        position = round(x*SCALE), round(y*SCALE)
        bounds = Bounds(*(v/SCALE for v in self.draw.textbbox(
            position, words, font=font, anchor=anchor
        )))
        if limit is not None and bounds.right - bounds.left > limit:
            raise ValueError(f"{words!r} exceeds its {limit}px column at size {size}")
        self.draw.text(position, words, fill=color, font=font, anchor=anchor)
        return bounds

    def lines(self, x, y, lines, size, step, kind="sans", color=INK, *, weight=650, limit=None):
        return [
            self.text(x, y+i*step, words, size, kind, color, weight=weight, limit=limit)
            for i, words in enumerate(lines)
        ]

    def gap(self, name, before, after, minimum):
        measured = after - before
        if measured < minimum:
            raise ValueError(f"{name} gap {measured:g}px, needs at least {minimum:g}px")
        self.gaps[name] = measured

    def check_leading(self, name, lines, minimum):
        for first, second in zip(lines, lines[1:]):
            self.gap(name, first.bottom, second.top, minimum)


def label(sheet, number, words, x, y):
    sheet.round_rect(x, y, 21, 20, 3, CARMINE if number == 1 else INK)
    sheet.text(x+10.5, y+10.5, str(number), 17, "bold", LIGHT, anchor="mm")
    return sheet.text(x+28, y+3, words, 16, "bold", CARMINE if number == 1 else INK)


def arrow(sheet, a, b, color, width=2, head=6):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = hypot(dx, dy)
    ux, uy = dx/length, dy/length
    back_x, back_y = b[0]-ux*head, b[1]-uy*head
    sheet.line([a, (back_x, back_y)], color, width)
    sheet.poly([b, (back_x+uy*head*.55, back_y-ux*head*.55),
                (back_x-uy*head*.55, back_y+ux*head*.55)], color)


def masthead(page):
    top_rule, bottom_rule, fine_rule = 20, 100, 104
    block = Bounds(MASTHEAD_BLOCK_LEFT, 26, 992, 94)
    accent_width = 2
    text_left = block.left + 19
    thumbnail_size = MASTHEAD_DATE_SIZE * PROOF_WIDTH / PAGE_WIDTH
    if thumbnail_size < 11:
        raise ValueError(f"Masthead date is {thumbnail_size:.2f}px at proof size, needs at least 11px")

    page.rect(32, top_rule, 960, 2, INK)
    page.rect(block.left, block.top, block.right-block.left, block.bottom-block.top, "#eee2d1")
    page.rect(block.left, block.top, accent_width, block.bottom-block.top, "#a06b55")
    title = page.text(32, 26, "World Dispatch", 72, "serif", INK, weight=720, limit=650)
    date = page.text(text_left, 33, "3 DECEMBER 2026", MASTHEAD_DATE_SIZE, "bold", INK)
    secondary = page.text(text_left, MASTHEAD_SECONDARY_TOP, "THURSDAY  •  FULL-DAY EDITION",
                          18, "bold", CARMINE)

    page.gap("Masthead title to date block", title.right, block.left, 24)
    page.gap("Masthead title below top rule", top_rule+2, title.top, 4)
    page.gap("Masthead title above lower rule", title.bottom, bottom_rule, 4)
    title.inside(Bounds(30, top_rule+2, block.left, bottom_rule), "Masthead title")
    page.gap("Masthead block below top rule", top_rule+2, block.top, 4)
    page.gap("Masthead block above lower rule", block.bottom, bottom_rule, 6)
    page.gap("Masthead lower rule to fine rule", bottom_rule+2, fine_rule, 2)
    page.gap("Masthead date to secondary row", date.bottom, secondary.top, 7)
    page.gap("Masthead date block top padding", block.top, date.top, 6)
    page.gap("Masthead date block right padding", date.right, block.right, 18)
    page.gap("Masthead secondary bottom padding", secondary.bottom, block.bottom, 7)
    page.gap("Masthead type to left accent", block.left+accent_width,
             min(date.left, secondary.left), 15)
    inner = Bounds(block.left+16, block.top+6, block.right-18, block.bottom-7)
    date.inside(inner, "Masthead date")
    secondary.inside(inner, "Masthead secondary row")

    page.rect(32, bottom_rule, 960, 2, INK)
    page.rect(32, fine_rule, 960, 1, RULE)


def kyiv_scene():
    art = Sheet(620, 179, "#d7dfcb")
    art.rect(0, 56, 620, 35, "#b4c9bd")
    for x,y,w in ((13,68,18),(36,59,24),(79,57,18),(119,69,20),
                  (316,67,22),(347,59,14),(366,65,26),(397,71,13)):
        art.rect(x,y,w,90-y,"#8aa9a0")
    for y in range(15, 55, 7):
        art.line([(5,y),(135,y)], "#cad6c3", .8)

    # Mall cutaway. Shapes indicate the above/below relationship, without a floor plan.
    art.poly([(36,49),(180,49),(194,29),(267,29),(283,49),(382,49),(410,62),
              (410,90),(36,90)], "#2e5555")
    art.poly([(36,49),(181,49),(194,37),(268,37),(284,49),(382,49),
              (408,61),(274,61),(262,52),(206,52),(189,61),(36,61)], "#547b71")
    art.poly([(38,65),(181,65),(189,61),(188,88),(38,88)], "#9fbbb0")
    art.poly([(275,62),(380,62),(410,66),(410,88),(275,88)], "#759e99")
    for x in range(45,183,15):
        art.rect(x, 66, 2, 22, "#4b7874")
        art.line([(x,79),(x+10,70)], "#c4d8c7", 1)
    for x in range(283,403,16):
        art.rect(x, 65, 2, 23, "#486e68")
    art.poly([(189,88),(192,56),(208,49),(259,49),(274,60),(274,88)], "#173d41")
    for x in (203, 223, 243, 263):
        art.rect(x, 59, 2, 29, "#a3bfb0")
    art.rect(202,70,64,2,"#a3bfb0")
    art.rect(36,87,374,4,"#173d41")

    # A printed accent identifies the reported roof strike.
    art.poly([(222,37),(233,37),(235,30),(241,38),(248,37),(250,44),
              (239,44),(236,49),(229,43),(220,45)], "#a8462f")
    for x,y,r in ((233,25,3.3),(240,17,2.7),(228,13,2),(245,8,1.5)):
        art.ellipse(x,y,r,r,"#9b614b")
    for x,y in ((219,23),(251,24),(219,12),(255,13)):
        art.line([(x-2,y+2),(x+2,y-2)], "#a8462f", 1.3)

    art.rect(0,90,620,4,"#e7c797")
    art.rect(0,94,620,85,"#233c40")
    for y in (104,117,132,149,167):
        for x in range(4+(y%3),615,13):
            art.line([(x,y+2),(x+4,y)], "#385457", .7)
    art.round_rect(35,104,374,62,25,"#142b31")
    art.line([(46,153),(396,153)], "#84a49a", 3)
    art.line([(42,161),(397,161)], "#648481", 1.5)
    for x in range(53,390,16):
        art.line([(x,154),(x-6,163)], "#567672", 1)
    art.round_rect(65,121,272,29,9,"#8db1a7")
    art.rect(72,139,263,5,"#d9a85e")
    for x in range(80,322,23):
        art.round_rect(x,126,16,9,2,"#294c51")
    for x in (135,203,272):
        art.line([(x,123),(x,148)], "#446d6e", 2)
    art.ellipse(325,141,3,2,"#fff0bf")

    art.ellipse(373,132,15,15,"#b5593d")
    art.line([(367,126),(379,138)], LIGHT, 2.5)
    art.line([(379,126),(367,138)], LIGHT, 2.5)
    art.line([(415,31),(274,31),(249,39)], "#a66553", 1.4)
    art.ellipse(247,39,2.5,2.5,"#a66553")
    art.text(426,21,"OASIS MALL",21,"bold",INK)
    art.text(426,47,"Roof struck",18,"sans",INK)
    art.line([(415,124),(398,124),(390,130)], "#d7ccaa", 1.3)
    art.text(426,103,"HEROIV DNIPRA METRO",18,"bold",LIGHT)
    art.text(426,128,"Closed, then reopened",17,"sans",LIGHT)
    art.text(608,162,"SCHEMATIC",12,"bold","#b6c7b4",anchor="rt")
    return art


def climate_panel():
    art = Sheet(307,71,"#204e55")
    for index, color in enumerate(("#2f656b","#407b78","#609286","#86aa91")):
        base = 49 + index*7
        wave = [(x,base+4*sin(x/21+index*.6)) for x in range(0,309,3)]
        art.poly(wave + [(307,71),(0,71)], color)
    probability = art.text(12,9,"NEAR 100%",29,"bold",LIGHT)
    caption = art.text(12,41,"Chance of persisting",15,"bold",LIGHT)
    art.gap("WMO probability to caption", probability.bottom, caption.top, 8)
    art.line([(170,37),(290,37)], GOLD, 4)
    for i, month in enumerate(("DEC","JAN","FEB","MAR")):
        x = 170 + i*40
        art.ellipse(x,37,4.6,4.6,GOLD)
        box = art.text(x,18,month,15,"bold",LIGHT,anchor="mt")
        box.inside(Bounds(probability.right + 8, 0, 304, 31), f"WMO month {month}")
    year = art.text(287,49,"MARCH 2027",14,"bold",LIGHT,anchor="rt")
    art.gap("WMO markers to year", 37 + 4.6, year.top, 5)
    return art


def india_panel():
    height = 64
    bar_left = 143
    art = Sheet(307,height,"#ecdfca")
    rows = []
    for y, value, caption, ink in ((8,543,"ELECTED NOW",TEAL),(36,850,"BILL CEILING",CARMINE)):
        count = art.text(10,y,str(value),26,"bold",ink)
        descriptor = art.text(58,y+7,caption,13,"bold",INK)
        art.gap(f"India {value} to caption", count.right, descriptor.left, 7)
        art.gap(f"India {value} caption to bar", descriptor.right, bar_left, 8)
        art.rect(bar_left,y+8,149,10,"#d6c8ae")
        art.rect(bar_left,y+8,149*value/850,10,ink)
        rows.append(Bounds.union((count, descriptor, Bounds(bar_left,y+8,292,y+18))))
    art.gap("India chart rows", rows[0].bottom, rows[1].top, 8)
    art.gap("India chart bottom", rows[1].bottom, height, 8)
    return art


def lead(page):
    label(page,1,"KYIV / UKRAINE",32,116)
    title = page.lines(32,147,("Russian drone hits","Kyiv shopping mall"),64,57,
                       "serif",weight=750,limit=620)
    deck = page.text(33,273,"Metro beneath it shut, then reopened",28,"bold",TEAL,limit=618)
    page.check_leading("Kyiv headline leading", title, 5)
    page.gap("Kyiv headline to deck", Bounds.union(title).bottom, deck.top, 5)
    scene_top = 308
    page.gap("Kyiv deck to cutaway", deck.bottom, scene_top, 8)
    page.place(kyiv_scene(),32,scene_top)

    page.rect(666,116,1,367,RULE)
    label(page,2,"PACIFIC / WMO FORECAST",685,116)
    forecast = page.text(685,147,"Record El Niño",43,"serif",weight=730,limit=307)
    forecast_deck = page.text(685,192,"WMO expects it through March 2027",18,"bold",limit=307)
    page.gap("WMO headline to deck", forecast.bottom, forecast_deck.top, 8)
    climate_top = 219
    page.gap("WMO deck to chart", forecast_deck.bottom, climate_top, 8)
    page.place(climate_panel(),685,climate_top)
    page.rect(685,301,307,1,RULE)

    label(page,3,"INDIA / UPPER HOUSE",685,312)
    india = page.lines(685,342,("India backs a","bigger lower house"),35,32,
                       "serif",weight=720)
    india_box = Bounds.union(india)
    india_box.inside(Bounds(684,338,990,496), "India headline")
    page.gap("India headline to chart", india_box.bottom, INDIA_CHART_TOP, 8)
    page.check_leading("India headline leading", india, 4)
    page.place(india_panel(),685,INDIA_CHART_TOP)


def gaza_panel():
    art = Sheet(182,104,"#d3dfce")
    for x in range(-10,194,10):
        for y in (9,21,33,45,57):
            art.line([(x+y/8,y),(x+y/8-3,y+6)], "#9fb7ad", .8)
    art.rect(0,61,182,43,"#8cadab")
    for x,y,w,h in ((6,65,50,35),(79,55,78,43),(147,67,33,26)):
        art.poly([(x,y),(x+w*.4,y-h),(x+w*.73,y-h),(x+w,y)], "#566e62")
        art.poly([(x,y),(x+w*.4,y-h),(x+w*.75,y)], "#d4b488")
        art.poly([(x+w*.23,y),(x+w*.38,y-h*.6),(x+w*.55,y)], "#635744")
        art.line([(x+w*.4,y-h),(x+w*.75,y)], "#9c8868", 1.2)
    for y in (66,72,80,89,97):
        for x in range(-12+y%15,182,31):
            art.line([(x,y),(x+20,y)], "#cbd9c7", 1.2)
    art.rect(0,77,182,27,"#34565b")
    art.text(9,82,"4,900+ FAMILIES",20,"bold",LIGHT)
    return art


def project_map(data, name, box, shape, fill):
    left, bottom, right, top = box
    width, height = shape.image.width/SCALE, shape.image.height/SCALE

    def project(lon, lat):
        return (lon-left)/(right-left)*width, (top-lat)/(top-bottom)*height

    for ring in data[name]:
        shape.poly([project(lon/10, lat/10) for lon,lat in ring],fill)
    return project


def copper_panel(data):
    art = Sheet(182,104,"#d5e1d6")
    inset = Sheet(182,79,"#bcd0c4")
    bounds = (-76,-34,-62, -23)
    project_map(data,"Argentina",bounds,inset,"#dbbf91")
    project = project_map(data,"Chile",bounds,inset,"#a88a62")
    x,y = project(-69.65,-28.4)
    inset.ellipse(x,y,6,6,LIGHT)
    inset.ellipse(x,y,4,4,CARMINE)
    inset.text(x+10,y-13,"VICUÑA",14,"bold",INK)
    chile = inset.text(9,55,"CHILE",13,"bold",INK)
    leader_start = 43
    inset.gap("Chile label to leader", chile.right, leader_start, 4)
    inset.line([(leader_start,61),(54,61)], "#826d54", 1)
    inset.text(172,55,"ARGENTINA",13,"bold",INK,anchor="rt")
    art.place(inset,0,0)
    art.rect(0,77,182,27,"#885a42")
    art.text(9,82,"US$8.7BN STAGE 1",20,"bold",LIGHT)
    return art


def claims_panel():
    art = Sheet(182,104,"#e8e2d0")
    grid_bottom = 81
    for x in (63,90,117,144,171):
        art.line([(x,8),(x,grid_bottom)], "#c7c1ac", .8)
    for y, claims, note, color in ((12,191,"REVISED", "#717d6b"),(55,181,"ADVANCE",TEAL)):
        count = art.text(9,y,f"{claims}k",25,"bold",INK)
        status = art.text(9,y+25,note,11,"bold",SOFT)
        art.gap(f"Claims {claims}k to status", count.bottom, status.top, 4)
        art.gap(f"Claims {claims}k labels to bars", max(count.right,status.right), 63, 6)
        art.rect(63,y+9,claims/200*108,15,color)
    axis_labels = (art.text(63,86,"0",12,"bold",SOFT,anchor="mt"),
                   art.text(171,86,"200k",12,"bold",SOFT,anchor="rt"))
    art.gap("Claims grid to axis labels", grid_bottom, Bounds.union(axis_labels).top, 4)
    return art


def ethiopia_panel():
    art = Sheet(182,104,"#e8d9ba")
    art.round_rect(8,8,76,30,3,"#f4ebd6")
    art.round_rect(91,8,83,30,3,"#f4ebd6")
    art.text(46,16,"PRIME MIN.",14,"bold",INK,anchor="mt")
    art.text(132,14,"CEREMONIAL",12,"bold",INK,anchor="mt")
    art.text(132,26,"PRESIDENT",11,"bold",INK,anchor="mt")
    art.line([(46,39),(46,50),(88,50),(132,50),(132,39)], "#8a5f46", 1.6)
    arrow(art,(89,50),(89,62),"#8a5f46",1.6,6)
    art.round_rect(8,64,166,32,3,"#77543e")
    art.text(91,73,"EXECUTIVE PRESIDENT",15,"bold",LIGHT,anchor="mt")
    return art


def quake_panel(data):
    sea = "#bed2c6"
    art = Sheet(182,104,sea)
    project = project_map(data,"Australia",(145.5,-23.3,152.6,-18.3),art,"#90aa91")
    x,y = project(149.35,-20.64)
    for radius in (10,19,28,37):
        art.ellipse(x,y,radius,radius*.78,outline="#588a85",width=1.2)
    art.ellipse(x,y,4,4,CARMINE)
    # Reserve open water for the annotation while leaving the epicenter visible.
    label_area = Bounds(106,5,178,62)
    art.gap("Queensland marker to label area", x+4, label_area.left, 3)
    art.rect(label_area.left,label_area.top,label_area.right-label_area.left,
             label_area.bottom-label_area.top,sea)
    magnitude = art.text(173,8,"5.3",38,"bold",TEAL,anchor="rt")
    caption = art.text(173,43,"MAGNITUDE",13,"bold",TEAL,anchor="rt")
    Bounds.union((magnitude, caption)).inside(Bounds(109,8,175,58), "Queensland annotation")
    art.gap("Queensland magnitude to caption", magnitude.bottom, caption.top, 6)
    art.text(12,83,"QUEENSLAND",13,"bold",INK)
    return art


def cards(page, data):
    page.rect(32,496,960,2,INK)
    stories = (
        ("GAZA", gaza_panel(), ("Floods swamp","tent camps"),
         ("Winter emergency panel’s","initial assessment.")),
        ("ANDES", copper_panel(data), ("Vicuña mine","gets go-ahead"),
         ("BHP and Lundin plan road","haulage to a Chilean port.")),
        ("UNITED STATES", claims_panel(), ("Jobless claims","fall by 10k"),
         ("Weekly initial claims,","seasonally adjusted.")),
        ("ETHIOPIA", ethiopia_panel(), ("MPs back","presidency"),
         ("The premiership and","presidency would merge.")),
        ("QUEENSLAND", quake_panel(data), ("Quake shakes","Mackay coast"),
         ("Geoscience Australia","records offshore tremor.")),
    )
    columns = [round(32+i*194.5) for i in range(len(stories))]
    art_top, art_bottom = 540, 644
    for i,(place, art, headline, deck) in enumerate(stories):
        x = columns[i]
        if i:
            page.rect(x-6,510,1,232,RULE)
        kicker = label(page,i+4,place,x,511)
        page.place(art,x,art_top)
        title_lines = page.lines(x,654,headline,27,28,"serif",weight=730,limit=182)
        deck_lines = page.lines(x,715,deck,17,18,"sans",limit=182)
        title_box, deck_box = Bounds.union(title_lines), Bounds.union(deck_lines)
        text_box = Bounds.union((kicker, title_box, deck_box))
        right_edge = columns[i+1]-6 if i+1 < len(columns) else 992
        page.gap(f"{place} label to art", kicker.bottom, art_top, 8)
        page.gap(f"{place} art to headline", art_bottom, title_box.top, 8)
        page.check_leading(f"{place} headline leading", title_lines, 2)
        page.gap(f"{place} headline to deck", title_box.bottom, deck_box.top, 6)
        page.check_leading(f"{place} deck leading", deck_lines, 2)
        page.gap(f"{place} deck to section rule", deck_box.bottom, 757, 7)
        if i:
            page.gap(f"{place} left intercard rule to type", x-5, text_box.left, 4)
        page.gap(f"{place} type to right edge", text_box.right, right_edge, 6)


def locator(data):
    art = Sheet(267,151,"#e9e4d4")
    bounds = (-180,-58,180,80)
    for y in (26,53,80,107,134):
        art.line([(0,y),(267,y)], "#dfd9c6", .7)
    for x in range(22,267,37):
        art.line([(x,0),(x,151)], "#dfd9c6", .7)
    project = project_map(data,"land",bounds,art,"#bfc8b7")
    points = (
        (1,30.52,50.45,-4,-15),
        (3,77.21,28.61,10,-5),
        (4,34.38,31.45,-13,3),
        (5,-69.65,-28.4,6,10),
        (6,-77.04,38.9,-11,-9),
        (7,38.74,9.03,2,13),
        (8,149.35,-20.64,10,0),
    )
    for number,lon,lat,dx,dy in points:
        x,y = project(lon,lat)
        bx,by = x+dx,y+dy
        art.line([(x,y),(bx,by)], "#747d6f", 1.2)
        art.ellipse(x,y,2,2,"#536459")
        art.ellipse(bx,by,9,9,CARMINE if number == 1 else "#52665c")
        art.text(bx,by+.5,str(number),15,"bold",LIGHT,anchor="mm")
    return art


def bottom(page, data):
    page.rect(32,757,960,2,INK)
    page.text(32,769,"STORY LOCATOR",19,"bold",INK)
    heading = page.text(320,769,"AROUND THE WORLD",19,"bold",CARMINE)
    page.place(locator(data),32,796)
    page.text(32,957,"Map numbers match story labels",14,"sans",SOFT)
    page.rect(308,770,1,201,RULE)

    briefs = (
        ("SOUTH KOREA / COURTS", ("Kim Keon Hee’s","5-year term","upheld")),
        ("CANADA / CLIMATE", ("Carney expects","to miss 2030","emissions goal")),
        ("EU / REGULATION", ("EU flags Meta’s","scam ad controls","in initial finding")),
        ("URUGUAY / TRADE", ("Mercosur opens","Montevideo","summit")),
        ("GAMBIA / ELECTION", ("Campaign ends","before Dec. 5","presidential vote")),
        ("FRANCE / SYRIA", ("Assad aide held","over 2013 gas","attack")),
        ("U.S. / SPACE", ("Amazon orders","120 Blue Origin","launches")),
        ("ARGENTINA / SPORT", ("Boca beats","Platense 3–0 in","Copa Argentina")),
    )
    grid = []
    for i,(category, deck) in enumerate(briefs):
        row, column = divmod(i,4)
        x,y = 320+column*170, BRIEF_ROW_TOPS[row]
        if column:
            end = BRIEF_SEPARATOR-5 if row == 0 else BOTTOM_RULE-9
            page.rect(x-7,y,1,end-y,RULE)
        kicker = page.text(x,y,category,13,"bold",CARMINE,limit=162)
        title = page.lines(x,y+BRIEF_HEAD_OFFSET,deck,BRIEF_HEAD_SIZE,BRIEF_HEAD_STEP,
                           "serif",weight=670,limit=162)
        grid.append((category, kicker, title, Bounds.union([kicker, *title])))

    first = Bounds.union([box for _, _, _, box in grid[:4]])
    second = Bounds.union([box for _, _, _, box in grid[4:]])
    page.gap("Brief heading to first row", heading.bottom, first.top, 8)
    page.gap("Brief first row to separator", first.bottom, BRIEF_SEPARATOR, 8)
    page.gap("Brief separator to second row label", BRIEF_SEPARATOR+1, second.top, 7)
    page.gap("Brief second row to bottom rule", second.bottom, BOTTOM_RULE, 8)
    for i,(category,kicker,title,box) in enumerate(grid):
        column = i % 4
        x = 320 + column*170
        page.gap(f"{category} left rule to type", 309 if not column else x-6, box.left, 4)
        page.gap(f"{category} type to right rule", box.right, x+163 if column < 3 else 992, 5)
        page.gap(f"{category} label to headline", kicker.bottom, title[0].top, 5)
        page.check_leading(f"{category} headline leading", title, 2)

    page.rect(320,BRIEF_SEPARATOR,672,1,RULE)
    page.rect(32,BOTTOM_RULE,960,2,INK)
    page.text(32,992,"THURSDAY 3 DECEMBER 2026",15,"bold",SOFT)


def make_page(gaps=None):
    data = json.loads((ASSETS / "map.json").read_text(encoding="ascii"))
    page = Sheet(PAGE_WIDTH,PAGE_WIDTH,PAPER)
    rng = random.Random(20261203)
    for _ in range(7600):
        x,y = rng.randrange(24,1000),rng.randrange(17,1008)
        page.rect(x,y,.5,.5,("#e6dbc8","#f9f2e2")[rng.randrange(2)])
    masthead(page)
    lead(page)
    cards(page,data)
    bottom(page,data)
    if gaps is not None:
        gaps.update(page.gaps)
    return page.image.resize((PAGE_WIDTH,PAGE_WIDTH),Image.Resampling.LANCZOS)


def main():
    gaps = {}
    page = make_page(gaps)
    page.save(ASSETS / "entry.png", format="PNG", optimize=True)
    proof = page.resize((PROOF_WIDTH,PROOF_WIDTH),Image.Resampling.LANCZOS)
    proof.save(ROOT / "proof" / "edition-300.png", format="PNG", optimize=True)
    print(f"Masthead date font: {MASTHEAD_DATE_SIZE}px at {PAGE_WIDTH}px, "
          f"{MASTHEAD_DATE_SIZE * PROOF_WIDTH / PAGE_WIDTH:.2f}px nominal at {PROOF_WIDTH}px")
    for name in (
        "Masthead title to date block", "Masthead title below top rule",
        "Masthead title above lower rule", "Masthead block above lower rule",
        "Masthead date to secondary row", "Masthead date block right padding",
        "Masthead secondary bottom padding",
        "Kyiv deck to cutaway", "WMO deck to chart", "India headline to chart",
        "Brief first row to separator", "Brief separator to second row label",
        "Brief second row to bottom rule",
    ):
        print(f"{name}: {gaps[name]:g}px")


if __name__ == "__main__":
    main()
