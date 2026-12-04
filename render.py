"""Draw the final front page from original geometry, type and fixed map data."""

from functools import lru_cache
import json
from math import hypot, sin
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
SCALE = 2
PAPER = "#f4eddd"
INK = "#222d2e"
SOFT = "#59615a"
CARMINE = "#8f332d"
RULE = "#b3a690"
TEAL = "#244e50"
SEA = "#c6d7cb"
GOLD = "#f0bc68"
LIGHT = "#fff2d7"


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
        if limit is not None and font.getlength(words)/SCALE > limit:
            raise ValueError(f"{words!r} exceeds its {limit}px column at size {size}")
        self.draw.text((round(x*SCALE), round(y*SCALE)), words, fill=color, font=font, anchor=anchor)

    def lines(self, x, y, lines, size, step, kind="sans", color=INK, *, weight=650, limit=None):
        for i, words in enumerate(lines):
            self.text(x, y+i*step, words, size, kind, color, weight=weight, limit=limit)


def label(sheet, number, words, x, y):
    sheet.round_rect(x, y, 21, 20, 3, CARMINE if number == 1 else INK)
    sheet.text(x+10.5, y+10.5, str(number), 17, "bold", LIGHT, anchor="mm")
    sheet.text(x+28, y+3, words, 16, "bold", CARMINE if number == 1 else INK)


def arrow(sheet, a, b, color, width=2, head=6):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = hypot(dx, dy)
    ux, uy = dx/length, dy/length
    back_x, back_y = b[0]-ux*head, b[1]-uy*head
    sheet.line([a, (back_x, back_y)], color, width)
    sheet.poly([b, (back_x+uy*head*.55, back_y-ux*head*.55),
                (back_x-uy*head*.55, back_y+ux*head*.55)], color)


def masthead(page):
    page.rect(32, 20, 960, 2, INK)
    page.text(32, 26, "World Dispatch", 72, "serif", INK, weight=720, limit=650)
    page.text(991, 37, "THURSDAY  •  3 DECEMBER 2026", 24, "bold", INK, anchor="rt")
    page.text(991, 66, "FINAL EDITION  /  23:59 UTC", 19, "bold", CARMINE, anchor="rt")
    page.rect(32, 100, 960, 2, INK)
    page.rect(32, 104, 960, 1, RULE)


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
    art = Sheet(307,75,"#204e55")
    for index, color in enumerate(("#2f656b","#407b78","#609286","#86aa91")):
        base = 49 + index*7
        wave = [(x,base+4*sin(x/21+index*.6)) for x in range(0,309,3)]
        art.poly(wave + [(307,75),(0,75)], color)
    art.text(12,9,"NEAR 100%",29,"bold",LIGHT)
    art.text(12,41,"Chance of persisting",15,"bold",LIGHT)
    art.line([(170,37),(290,37)], GOLD, 4)
    for i, month in enumerate(("DEC","JAN","FEB","MAR")):
        x = 170 + i*40
        art.ellipse(x,37,4.6,4.6,GOLD)
        art.text(x,18,month,15,"bold",LIGHT,anchor="mt")
    art.text(287,49,"MARCH 2027",14,"bold",LIGHT,anchor="rt")
    return art


def india_panel():
    art = Sheet(307,76,"#ecdfca")
    for y, value, caption, ink in ((9,543,"ELECTED NOW",TEAL),(40,850,"BILL CEILING",CARMINE)):
        art.text(10,y,str(value),26,"bold",ink)
        art.text(58,y+7,caption,13,"bold",INK)
        art.rect(143,y+8,149,10,"#d6c8ae")
        art.rect(143,y+8,149*value/850,10,ink)
    return art


def lead(page):
    label(page,1,"KYIV / UKRAINE",32,116)
    page.lines(32,147,("Russian drone hits","Kyiv shopping mall"),64,57,
               "serif",weight=750,limit=620)
    page.text(33,274,"Metro beneath it shut, then reopened",28,"bold",TEAL,limit=618)
    page.place(kyiv_scene(),32,304)

    page.rect(666,116,1,367,RULE)
    label(page,2,"PACIFIC / WMO FORECAST",685,116)
    page.text(685,147,"Record El Niño",43,"serif",weight=730,limit=307)
    page.text(685,192,"WMO expects it through March 2027",18,"bold",limit=307)
    page.place(climate_panel(),685,215)
    page.rect(685,301,307,1,RULE)

    label(page,3,"INDIA / UPPER HOUSE",685,312)
    page.lines(685,342,("India backs a","bigger lower house"),35,32,
               "serif",weight=720,limit=307)
    page.place(india_panel(),685,407)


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
    inset.text(9,55,"CHILE",13,"bold",INK)
    inset.line([(37,61),(54,61)], "#826d54", 1)
    inset.text(172,55,"ARGENTINA",13,"bold",INK,anchor="rt")
    art.place(inset,0,0)
    art.rect(0,77,182,27,"#885a42")
    art.text(9,82,"US$8.7BN STAGE 1",20,"bold",LIGHT)
    return art


def claims_panel():
    art = Sheet(182,104,"#e8e2d0")
    for x in (63,90,117,144,171):
        art.line([(x,8),(x,95)], "#c7c1ac", .8)
    for y, claims, note, color in ((12,191,"REVISED", "#717d6b"),(55,181,"ADVANCE",TEAL)):
        art.text(9,y,f"{claims}k",25,"bold",INK)
        art.text(9,y+25,note,11,"bold",SOFT)
        art.rect(63,y+9,claims/200*108,15,color)
    art.text(63,86,"0",12,"bold",SOFT,anchor="mt")
    art.text(171,86,"200k",12,"bold",SOFT,anchor="rt")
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
    art = Sheet(182,104,"#c6dbd0")
    inset = Sheet(182,104,"#bed2c6")
    project = project_map(data,"Australia",(145.5,-23.3,152.6,-18.3),inset,"#90aa91")
    x,y = project(149.35,-20.64)
    for radius in (10,19,28,37):
        inset.ellipse(x,y,radius,radius*.78,outline="#588a85",width=1.2)
    inset.ellipse(x,y,4,4,CARMINE)
    inset.text(104,10,"5.3",38,"bold",TEAL)
    inset.text(105,48,"MAGNITUDE",14,"bold",TEAL)
    inset.text(12,83,"QUEENSLAND",13,"bold",INK)
    art.place(inset,0,0)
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
    for i,(place, art, headline, deck) in enumerate(stories):
        x = 32+i*194.5
        x = round(x)
        if i:
            page.rect(x-6,510,1,232,RULE)
        label(page,i+4,place,x,511)
        page.place(art,x,540)
        page.lines(x,654,headline,27,27,"serif",weight=730,limit=182)
        page.lines(x,711,deck,17,18,"sans",limit=182)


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
    page.text(320,769,"AROUND THE WORLD",19,"bold",CARMINE)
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
    for i,(category, deck) in enumerate(briefs):
        row, column = divmod(i,4)
        x,y = 320+column*170, 799+row*85
        if column:
            page.rect(x-7,y,1,72,RULE)
        page.text(x,y,category,13,"bold",CARMINE,limit=162)
        page.lines(x,y+18,deck,22,20,"serif",weight=670,limit=162)
    page.rect(320,877,672,1,RULE)
    page.rect(32,981,960,2,INK)
    page.text(32,992,"THURSDAY 3 DECEMBER 2026",15,"bold",SOFT)
    page.text(992,992,"REPORTING THROUGH 23:59 UTC",15,"bold",SOFT,anchor="rt")


def make_page():
    data = json.loads((ASSETS / "map.json").read_text(encoding="ascii"))
    page = Sheet(1024,1024,PAPER)
    rng = random.Random(20261203)
    for _ in range(7600):
        x,y = rng.randrange(24,1000),rng.randrange(17,1008)
        page.rect(x,y,.5,.5,("#e6dbc8","#f9f2e2")[rng.randrange(2)])
    masthead(page)
    lead(page)
    cards(page,data)
    bottom(page,data)
    return page.image.resize((1024,1024),Image.Resampling.LANCZOS)


def main():
    page = make_page()
    page.save(ASSETS / "entry.png", format="PNG", optimize=True)
    proof = page.resize((300,300),Image.Resampling.LANCZOS)
    proof.save(ROOT / "proof" / "edition-300.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
