#!/usr/bin/env python3
"""The World in One Day - Thursday 26 November 2026.

Draws one 1024x1024 broadsheet front page that sums up the world's news of
Thursday 26 November 2026 and writes it to /output/entry.png (or to
$MAKEFUN_OUTPUT_DIR/entry.png when that is set, for local runs).

Python standard library only. No network. Fully deterministic: the same
bytes come out of every run.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 229)
PAPER_DARK = (238, 230, 211)
INK = (26, 26, 24)
INK_SOFT = (74, 70, 62)
RED = (179, 53, 44)
WHITE = (255, 255, 255)
LAND = (214, 205, 178)
LAND_EDGE = (150, 140, 110)
SEA = (203, 219, 224)
GRID_LINE = (188, 203, 209)

REGIONS = {
    "EUROPE": (47, 93, 138),
    "ASIA": (176, 84, 30),
    "MIDEAST": (122, 74, 140),
    "AFRICA": (166, 124, 0),
    "NAMERICA": (46, 125, 91),
    "LATAM": (0, 131, 143),
    "OCEANIA": (91, 127, 166),
    "MARKETS": (85, 95, 110),
    "TECH": (68, 85, 164),
    "SPORT": (173, 20, 87),
}

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn in code. Rows run top to bottom, '#' is a pixel.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".#...", "#...."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".#...", "#...."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "/": ("....#", "....#", "...#.", "..#..", "..#..", ".#...", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "<": ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
    ">": ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
}

# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=1):
        for i in range(t):
            self.rect(x + i, y + i, w - 2 * i, 1, c)
            self.rect(x + i, y + h - 1 - i, w - 2 * i, 1, c)
            self.rect(x + i, y + i, 1, h - 2 * i, c)
            self.rect(x + w - 1 - i, y + i, 1, h - 2 * i, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill and d2 <= r * r:
                    self.set(xx, yy, c)
                if not fill and r * r - 2 * r <= d2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for xx in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                    self.set(xx, yy, c)

    def outline(self, pts, c, t=1):
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, c, t)


# ---------------------------------------------------------------- text


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def text(cv, x, y, s, scale, c):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = glyph[r]
            for col in range(5):
                if row[col] == "#":
                    cv.rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx - scale


def text_c(cv, cx, y, s, scale, c):
    return text(cv, cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, per_line):
    words = s.split()
    lines = []
    cur = ""
    for wd in words:
        if not cur:
            cur = wd
        elif len(cur) + 1 + len(wd) <= per_line:
            cur += " " + wd
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def para(cv, x, y, s, scale, c, per_line, line_h, max_lines=None):
    lines = wrap(s, per_line)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        text(cv, x, y + i * line_h, ln, scale, c)
    return y + len(lines) * line_h


# ---------------------------------------------------------------- png out


def write_png(cv, path):
    raw = bytearray()
    row_bytes = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * row_bytes:(yy + 1) * row_bytes]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------------------------------------------------------------- data
# Every story below happened, or was first reported, on Thursday
# 26 November 2026, and was verified against that day's reporting
# (Reuters, AP, BBC, DW and the day's news briefs) before it was drawn.

HEROES = [
    {
        "n": 1, "region": "NAMERICA", "place": "WASHINGTON",
        "head": "US UNVEILS TARIFFS ON 14 ECONOMIES",
        "dek": "Trump proposes duties of up to 20% on 14 trading partners, "
               "China, the EU and India among them, over factory "
               "overcapacity. Beijing and Brasilia push back.",
        "art": "tariffs", "lon": -77.0, "lat": 38.9,
    },
    {
        "n": 2, "region": "AFRICA", "place": "CAIRO, EGYPT",
        "head": "TANKER FIRE KILLS 31 IN CAIRO",
        "dek": "A fuel tanker overturned and exploded on Cairo's Ring "
               "Road in Giza: at least 31 people dead, about 21 injured "
               "and 27 vehicles burned out.",
        "art": "tanker", "lon": 31.2, "lat": 30.0,
    },
    {
        "n": 3, "region": "EUROPE", "place": "KYIV, UKRAINE",
        "head": "MISSILES HIT KYIV AS DRONES SWARM",
        "dek": "Russian ballistic missiles struck a Kyiv shopping centre, "
               "wounding seven; 113 drones came in overnight and grain "
               "ships near Odesa were hit.",
        "art": "kyiv", "lon": 30.5, "lat": 50.4,
    },
]

CARDS = [
    {
        "n": 4, "region": "MIDEAST", "place": "GAZA",
        "head": "GAZA STRIKES KILL NINE",
        "dek": "Israeli strikes kill nine Palestinians in Deir al-Balah, "
               "among them the Hamas-appointed deputy education minister.",
        "art": "gaza", "lon": 34.3, "lat": 31.4,
    },
    {
        "n": 5, "region": "MIDEAST", "place": "STRAIT OF HORMUZ",
        "head": "MINES IN THE STRAIT OF HORMUZ",
        "dek": "Iran says two ships struck mines; its Guards claim a "
               "supertanker was hit near Khasab. Britain reports a blast "
               "near a tanker off Dubai.",
        "art": "hormuz", "lon": 56.5, "lat": 26.5,
    },
    {
        "n": 6, "region": "MIDEAST", "place": "SAUDI ARABIA",
        "head": "HOUTHIS CLAIM REFINERY STRIKE",
        "dek": "Houthi forces say they hit Saudi Arabia's Ras Tanura oil "
               "refinery and attacked Saudi ports; a refinery is damaged.",
        "art": "refinery", "lon": 50.2, "lat": 26.6,
    },
    {
        "n": 7, "region": "MIDEAST", "place": "KUWAIT",
        "head": "DRONE KILLS TWO ITALIANS",
        "dek": "An Iranian drone strike kills two Italian technicians at "
               "an air-defence site in Kuwait, Italy's foreign ministry "
               "says.",
        "art": "drone", "lon": 47.5, "lat": 29.3,
    },
    {
        "n": 8, "region": "EUROPE", "place": "BRUSSELS",
        "head": "EU LEADERS OPEN BUDGET SUMMIT",
        "dek": "EU leaders gather for two days on the bloc's 2028-34 "
               "budget, worth up to 2 trillion euros, and more aid for "
               "Ukraine.",
        "art": "eu", "lon": 4.4, "lat": 50.8,
    },
    {
        "n": 9, "region": "AFRICA", "place": "DR CONGO",
        "head": "CONGO EBOLA PASSES 12,000 CASES",
        "dek": "Confirmed Ebola cases in eastern DR Congo reach 12,021 in "
               "the country's worst outbreak; nearly half the sick have "
               "died.",
        "art": "ebola", "lon": 29.5, "lat": 1.6,
    },
    {
        "n": 10, "region": "NAMERICA", "place": "WASHINGTON",
        "head": "FCC OKAYS A MILLION SATELLITES",
        "dek": "US regulators approve SpaceX's plan for up to one million "
               "satellites, a constellation meant to host data centres in "
               "orbit.",
        "art": "satellite", "lon": -77.0, "lat": 38.9,
    },
    {
        "n": 11, "region": "ASIA", "place": "BOGOR, INDONESIA",
        "head": "MINE FLOOD KILLS 13 IN BOGOR",
        "dek": "An illegal gold mine floods after heavy rain: 13 miners "
               "dead and 13 missing about 100 metres underground.",
        "art": "mine", "lon": 106.8, "lat": -6.6,
    },
    {
        "n": 12, "region": "ASIA", "place": "DHAKA, BANGLADESH",
        "head": "DHAKA CLASHES OVER WAGE DEAL",
        "dek": "Garment workers clash with police as a 36% rise in the "
               "minimum wage, to 17,000 taka, falls far short of demands.",
        "art": "dhaka", "lon": 90.4, "lat": 23.8,
    },
    {
        "n": 13, "region": "NAMERICA", "place": "NEW YORK",
        "head": "STORM HALTS MACY'S PARADE",
        "dek": "A nor'easter forces the first postponement in the "
               "100-year history of New York's Thanksgiving parade; it "
               "moves to Saturday.",
        "art": "parade", "lon": -74.0, "lat": 40.7,
    },
]

BRIEFS = [
    (14, "EUROPE", "Ukraine says its drones hit two oil refineries in Russia's Samara region"),
    (15, "EUROPE", "Kremlin rejects Boris Johnson's call to send Western troops to Ukraine"),
    (16, "EUROPE", "Germany arrests two Iraqi suspects over a plot to attack synagogues"),
    (17, "EUROPE", "UK net migration falls to 77,000, the lowest since 1997 outside Covid"),
    (18, "EUROPE", "Spain votes on Sunday with the right favoured to win power"),
    (19, "EUROPE", "Serbia sets its presidential election for 27 December"),
    (20, "EUROPE", "Italy protests to Ukraine over strikes off the Libyan coast"),
    (21, "EUROPE", "EU Commission confirms a data theft in its Academy breach"),
    (22, "ASIA", "North Korea signals a further expansion of its nuclear arsenal"),
    (23, "ASIA", "China investigates Shanghai party chief Chen Jining for graft"),
    (24, "ASIA", "Hong Kong marks one year since the Tai Po fire that killed 168"),
    (25, "ASIA", "Nepal begins declaring its missing flood victims dead"),
    (26, "ASIA", "Fire at a Bangkok oil refinery injures seven people"),
    (27, "ASIA", "Modi reviews infrastructure projects worth 78,000 crore rupees"),
    (28, "ASIA", "India marks Constitution Day and National Milk Day"),
    (29, "MIDEAST", "Israeli judges suggest dropping the gravest Netanyahu charge"),
    (30, "MIDEAST", "Israel rejects a French troop proposal for southern Lebanon"),
    (31, "AFRICA", "South Africa court voids report behind Ramaphosa impeachment push"),
    (32, "EUROPE", "Britain sends convicted refugees to Eswatini under a new deal"),
    (33, "NAMERICA", "King tides and storms flood roads and homes on California's coast"),
    (34, "NAMERICA", "US Army destroys a stockpile of unstable lead azide in Iowa"),
    (35, "TECH", "Memory-chip shortage triples some RAM prices before Black Friday"),
    (36, "TECH", "New York bans AI chatbots from posing as human to children"),
    (37, "TECH", "40-plus state attorneys general fight Character.AI chat-data auction"),
    (38, "TECH", "Microsoft says Salt Typhoon and North Korean hackers use AI tools"),
    (39, "TECH", "Huawei found guilty in New York of stealing US trade secrets"),
    (40, "TECH", "BBC: Trump portfolios traded Nvidia shares 44 times this year"),
    (41, "MARKETS", "Gold slumps to a 15-month low as PCE data fuels Fed hike bets"),
    (42, "MARKETS", "Stocks rebound in Europe and Asia as tariff fears calm"),
    (43, "MARKETS", "US-backed group strikes a deal for Lukoil's overseas assets"),
    (44, "SPORT", "Chess: Game 3 in Geneva, Gukesh and Sindarov level at 1-1"),
    (45, "SPORT", "Five NFL games headline the Thanksgiving Day slate in the US"),
    (46, "OCEANIA", "Australia and Solomon Islands sign a landmark security pact"),
    (47, "LATAM", "El Salvador lines up $860m of debt financing for year-end bills"),
    (48, "LATAM", "Barbados sets a February deadline for a Caribbean AI framework"),
]

STATS = [
    ("31", "DEAD IN CAIRO FIRE"),
    ("12,021", "EBOLA CASES IN DR CONGO"),
    ("14", "ECONOMIES ON TARIFF LIST"),
    ("113", "DRONES OVER UKRAINE"),
    ("1M", "SATELLITES IN SPACEX PLAN"),
    ("100", "YEARS OF MACY'S PARADE"),
]

# Simplified continent outlines, (lon, lat) pairs, drawn from geographic
# knowledge and simplified by hand for this poster.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-82, 55), (-79, 51), (-76, 49), (-70, 45),
     (-66, 45), (-60, 47), (-65, 50), (-70, 44), (-74, 40), (-76, 35),
     (-75, 32), (-79, 27), (-81, 25), (-80, 27), (-82, 28), (-84, 30),
     (-87, 30), (-90, 29), (-94, 29), (-97, 26), (-97, 22), (-94, 19),
     (-90, 15), (-86, 13), (-83, 9), (-79, 9), (-83, 15), (-88, 16),
     (-90, 20), (-92, 19), (-97, 16), (-102, 18), (-105, 20), (-108, 23),
     (-110, 24), (-113, 29), (-117, 33), (-122, 37), (-124, 42),
     (-124, 47), (-128, 52), (-133, 57), (-140, 60), (-152, 60),
     (-162, 62), (-168, 66)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-20, 76), (-30, 82), (-50, 80),
     (-58, 76), (-55, 70), (-52, 64), (-45, 60)],
    # South America
    [(-79, 9), (-75, 11), (-72, 12), (-64, 10), (-60, 8), (-52, 5),
     (-50, 0), (-44, -3), (-35, -8), (-39, -13), (-40, -21), (-48, -26),
     (-52, -33), (-57, -38), (-62, -41), (-65, -45), (-67, -50),
     (-68, -54), (-71, -54), (-73, -50), (-73, -44), (-73, -37),
     (-71, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 1), (-79, 9)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (33, 28),
     (35, 24), (38, 21), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5),
     (42, -2), (40, -10), (38, -18), (36, -22), (33, -26), (28, -33),
     (20, -35), (17, -32), (15, -27), (12, -18), (13, -12), (12, -6),
     (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 12),
     (-17, 15), (-16, 20), (-15, 25), (-13, 28), (-10, 31), (-6, 35)],
    # Europe
    [(-9, 43), (-9, 37), (-6, 36), (-2, 37), (0, 39), (3, 42), (7, 44),
     (8, 44), (10, 44), (12, 42), (14, 42), (12, 45), (14, 46), (19, 46),
     (19, 42), (21, 40), (23, 37), (22, 37), (26, 38), (28, 41), (23, 40),
     (19, 42), (18, 46), (16, 46), (22, 55), (21, 56), (24, 58), (28, 59),
     (30, 60), (28, 66), (31, 70), (40, 68), (50, 69), (60, 69), (45, 68),
     (35, 65), (32, 70), (18, 69), (14, 67), (12, 64), (5, 60), (5, 58),
     (8, 57), (10, 59), (18, 56), (21, 55), (18, 54), (14, 54), (8, 54),
     (3, 53), (0, 51), (-2, 50), (-5, 48), (-2, 47), (-2, 44), (-9, 43)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-5, 58), (-7, 57), (-5, 54),
     (-3, 51), (-5, 50)],
    # Asia (Eurasia east of the Urals, incl. Arabia and India)
    [(28, 41), (36, 36), (36, 33), (39, 30), (43, 29), (48, 30), (50, 26),
     (52, 25), (55, 24), (57, 25), (59, 22), (55, 17), (52, 15), (45, 12),
     (43, 12), (40, 15), (38, 21), (35, 28), (34, 28), (36, 36), (40, 41),
     (44, 39), (48, 38), (50, 40), (52, 42), (50, 44), (48, 46), (52, 50),
     (58, 52), (68, 52), (75, 50), (85, 50), (95, 50), (105, 50),
     (115, 52), (125, 53), (135, 55), (142, 55), (150, 59), (158, 62),
     (168, 66), (178, 66), (178, 65), (170, 60), (162, 58), (156, 52),
     (150, 45), (142, 42), (140, 40), (138, 35), (135, 34), (130, 33),
     (127, 35), (122, 31), (120, 27), (115, 23), (108, 18), (106, 9),
     (104, 8), (103, 2), (100, 6), (98, 10), (97, 15), (94, 17), (92, 16),
     (92, 21), (89, 22), (86, 20), (80, 15), (77, 8), (73, 16), (72, 20),
     (68, 23), (66, 25), (61, 25), (57, 26), (52, 25), (48, 29),
     (48, 30)],
    # Indonesia / New Guinea (simplified islands)
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9),
     (125, -9), (130, -4), (136, -2), (142, -3), (147, -6), (150, -9),
     (146, -9), (140, -8), (132, -4), (125, -2), (118, -2), (110, -3),
     (102, -4), (95, 5)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (144, 44), (142, 42), (140, 38), (137, 35), (133, 33), (130, 31)],
    # Australia
    [(114, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (151, -24),
     (149, -20), (146, -19), (143, -15), (142, -11), (142, -14),
     (141, -17), (139, -18), (136, -15), (135, -12), (132, -11),
     (129, -15), (126, -14), (122, -17), (118, -20), (114, -22)],
]


# ---------------------------------------------------------------- art
# Every illustration is drawn in code from the primitives above.

ORANGE = (224, 122, 32)
YELLOW = (240, 192, 64)
SKY = (168, 198, 214)
GRAY = (120, 116, 108)
DARK = (40, 40, 44)
GOLD = (216, 164, 32)
GREEN = (70, 140, 70)


def art_tariffs(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 14, w, 14, GRAY)
    # factory
    cv.rect(x + 18, y + h - 44, 92, 30, DARK)
    cv.rect(x + 26, y + h - 66, 10, 22, DARK)
    cv.rect(x + 44, y + h - 60, 10, 16, DARK)
    cv.circle(x + 31, y + h - 72, 5, WHITE)
    cv.circle(x + 40, y + h - 76, 6, WHITE)
    cv.circle(x + 51, y + h - 72, 5, WHITE)
    # containers
    for i, c in enumerate((RED, GOLD, GREEN)):
        cv.rect(x + 140 + i * 34, y + h - 32, 30, 18, c)
    # big percent
    text(cv, x + w - 84, y + 10, "%", 5, RED)


def art_tanker(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 214, 170))
    cv.rect(x, y + h - 12, w, 12, DARK)
    # tanker truck: cab + tank
    cv.rect(x + 30, y + h - 38, 26, 20, RED)
    cv.rect(x + 58, y + h - 40, 108, 22, (196, 120, 60))
    cv.rect(x + 58, y + h - 40, 108, 6, (160, 96, 44))
    cv.circle(x + 44, y + h - 14, 7, DARK)
    cv.circle(x + 130, y + h - 14, 7, DARK)
    cv.circle(x + 148, y + h - 14, 7, DARK)
    # flames
    for fx, fh in ((70, 34), (95, 46), (122, 38), (146, 28)):
        cv.poly([(x + fx, y + h - 40), (x + fx + 9, y + h - 40 - fh),
                 (x + fx + 18, y + h - 40)], ORANGE)
        cv.poly([(x + fx + 4, y + h - 40), (x + fx + 9, y + h - 40 - fh // 2),
                 (x + fx + 14, y + h - 40)], YELLOW)


def art_kyiv(cv, x, y, w, h):
    cv.rect(x, y, w, h, (54, 62, 84))
    # skyline
    for bx, bw, bh in ((8, 26, 34), (40, 20, 48), (66, 30, 28), (150, 24, 40),
                       (180, 18, 30), (232, 26, 44), (264, 20, 32)):
        cv.rect(x + bx, y + h - 12 - bh, bw, bh, (24, 28, 40))
    cv.rect(x, y + h - 12, w, 12, (24, 28, 40))
    # missile: thick diagonal + burst
    cv.line(x + 30, y + 10, x + 96, y + 44, WHITE, 4)
    cv.line(x + 30, y + 14, x + 92, y + 46, ORANGE, 2)
    for a in range(8):
        import math
        ang = a * 3.14159 / 4
        cv.line(x + 104, y + 50, x + 104 + int(16 * math.cos(ang)),
                y + 50 + int(16 * math.sin(ang)), YELLOW, 2)
    cv.circle(x + 104, y + 50, 6, RED)
    # smoke
    cv.circle(x + 200, y + 30, 10, GRAY)
    cv.circle(x + 216, y + 24, 13, GRAY)
    cv.circle(x + 234, y + 28, 9, GRAY)


def art_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 208, 178))
    cv.rect(x + 8, y + h - 34, 30, 34, GRAY)
    cv.rect(x + 44, y + h - 26, 34, 26, (150, 144, 132))
    for wx in (14, 24):
        cv.rect(x + wx, y + h - 28, 5, 6, DARK)
    # rubble
    cv.poly([(x + 80, y + h), (x + 96, y + h - 12), (x + 112, y + h)], GRAY)
    # smoke plume
    cv.circle(x + 30, y + 12, 6, (90, 88, 84))
    cv.circle(x + 40, y + 8, 8, (90, 88, 84))
    cv.circle(x + 54, y + 10, 7, (110, 106, 100))


def art_hormuz(cv, x, y, w, h):
    cv.rect(x, y, w // 2, h, (214, 196, 150))
    cv.rect(x + w // 2, y, w - w // 2, h, (120, 168, 190))
    # tanker
    cv.poly([(x + 36, y + h - 14), (x + 152, y + h - 14), (x + 140, y + h - 4),
             (x + 46, y + h - 4)], DARK)
    cv.rect(x + 124, y + h - 26, 14, 12, WHITE)
    cv.rect(x + 48, y + h - 21, 58, 7, RED)
    # mines
    for mx, my in ((22, 12), (166, 10)):
        cv.circle(x + mx, y + my, 7, DARK)
        for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9), (-6, -6), (6, 6)):
            cv.line(x + mx, y + my, x + mx + dx, y + my + dy, DARK, 2)


def art_refinery(cv, x, y, w, h):
    cv.rect(x, y, w, h, (196, 206, 214))
    for tx in (16, 44, 96):
        cv.rect(x + tx, y + 14, 12, h - 26, GRAY)
        cv.line(x + tx, y + 24, x + tx + 12, y + 24, DARK, 1)
        cv.line(x + tx, y + 36, x + tx + 12, y + 36, DARK, 1)
    cv.rect(x + 66, y + h - 30, 30, 18, GRAY)
    cv.line(x + 28, y + h - 30, x + 100, y + h - 30, DARK, 2)
    # flame
    cv.poly([(x + 19, y + 14), (x + 22, y + 2), (x + 25, y + 14)], ORANGE)
    cv.poly([(x + 100, y + 14), (x + 102, y + 4), (x + 105, y + 14)], RED)


def art_drone(cv, x, y, w, h):
    cv.rect(x, y, w, h, (58, 66, 80))
    cx, cy = x + w // 2, y + h // 2 - 4
    cv.rect(cx - 10, cy - 5, 20, 10, WHITE)
    for dx, dy in ((-26, -14), (26, -14), (-26, 14), (26, 14)):
        cv.line(cx, cy, cx + dx, cy + dy, WHITE, 2)
        cv.circle(cx + dx, cy + dy, 7, WHITE, fill=False)
    # radar rings
    for r in (10, 18, 26):
        cv.circle(cx, y + h - 4, r, GREEN, fill=False)


def art_eu(cv, x, y, w, h):
    cv.rect(x, y, w, h, (36, 62, 140))
    import math
    cx, cy = x + w // 2, y + h // 2
    for i in range(12):
        ang = i * 2 * math.pi / 12
        sx = cx + int(30 * math.cos(ang))
        sy = cy + int(30 * math.sin(ang))
        cv.poly([(sx, sy - 4), (sx + 3, sy + 3), (sx - 3, sy + 3)], GOLD)


def art_ebola(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 230, 214))
    import math
    cx, cy = x + w // 2 - 14, y + h // 2
    for i in range(10):
        ang = i * 2 * math.pi / 10
        ex = cx + int(26 * math.cos(ang))
        ey = cy + int(26 * math.sin(ang))
        cv.line(cx, cy, ex, ey, RED, 2)
        cv.circle(ex, ey, 4, RED)
    cv.circle(cx, cy, 16, RED)
    cv.circle(cx - 5, cy - 4, 4, (255, 200, 190))
    # cross badge
    bx, by = x + w - 34, y + h - 30
    cv.rect(bx, by, 22, 22, WHITE)
    cv.rect(bx + 8, by + 3, 6, 16, RED)
    cv.rect(bx + 3, by + 8, 16, 6, RED)


def art_satellite(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 36, 58))
    # earth arc
    cv.circle(x + w // 2, y + h + 66, 84, (70, 120, 180))
    # orbit
    import math
    pts = []
    for i in range(41):
        ang = i * 2 * math.pi / 40
        pts.append((x + w // 2 + int(74 * math.cos(ang)),
                    y + h // 2 + int(20 * math.sin(ang))))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], GRAY, 1)
    # satellite
    cx, cy = x + w // 2, y + h // 2
    cv.rect(cx - 8, cy - 7, 16, 14, GOLD)
    cv.rect(cx - 34, cy - 5, 22, 10, (80, 110, 190))
    cv.rect(cx + 12, cy - 5, 22, 10, (80, 110, 190))
    for gx in range(3):
        cv.line(cx - 34 + gx * 8, cy - 5, cx - 34 + gx * 8, cy + 5, (50, 70, 130), 1)
        cv.line(cx + 12 + gx * 8, cy - 5, cx + 12 + gx * 8, cy + 5, (50, 70, 130), 1)
    # stars
    for sx, sy in ((14, 8), (60, 4), (150, 10), (96, 14), (170, 20)):
        cv.set(x + sx, y + sy, WHITE)
        cv.set(x + sx + 1, y + sy, WHITE)


def art_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (206, 196, 168))
    cv.poly([(x + 6, y + h - 8), (x + 52, y + 6), (x + 98, y + h - 8)], GRAY)
    cv.poly([(x + 44, y + 14), (x + 52, y + 6), (x + 60, y + 14)], WHITE)
    # tunnel mouth
    cv.rect(x + 42, y + h - 24, 20, 16, DARK)
    # flood water pooling right of the tunnel mouth
    for i in range(3):
        cv.line(x + 104 + i * 3, y + h - 6 - i * 5, x + 140 + i * 3,
                y + h - 6 - i * 5, (70, 120, 180), 2)


def art_dhaka(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 228, 214))
    # shirt outline
    pts = [(x + 66, y + 8), (x + 80, y + 4), (x + 94, y + 8), (x + 110, y + 18),
           (x + 100, y + 24), (x + 100, y + h - 6), (x + 60, y + h - 6),
           (x + 60, y + 24), (x + 50, y + 18)]
    cv.outline(pts, DARK, 2)
    # needle and thread
    cv.line(x + 16, y + h - 12, x + 44, y + 10, GRAY, 2)
    cv.line(x + 20, y + h - 16, x + 34, y + h - 8, RED, 1)
    cv.line(x + 34, y + h - 8, x + 46, y + h - 14, RED, 1)
    # price tag
    cv.rect(x + 128, y + 10, 40, 24, GOLD)
    text(cv, x + 134, y + 18, "%", 2, DARK)


def art_parade(cv, x, y, w, h):
    cv.rect(x, y, w, h, (120, 140, 168))
    # skyline
    for bx, bw, bh in ((4, 16, 18), (24, 12, 24), (150, 14, 20), (168, 16, 26)):
        cv.rect(x + bx, y + h - bh, bw, bh, (70, 82, 104))
    # balloon
    cv.circle(x + 88, y + 22, 17, RED)
    cv.circle(x + 80, y + 16, 5, WHITE)
    cv.line(x + 80, y + 38, x + 84, y + 48, DARK, 1)
    cv.line(x + 96, y + 38, x + 92, y + 48, DARK, 1)
    cv.rect(x + 82, y + 48, 12, 6, GOLD)
    # storm streaks
    for sx, sy in ((10, 6), (30, 16), (130, 8), (160, 26), (52, 4)):
        cv.line(x + sx, y + sy, x + sx - 6, y + sy + 10, WHITE, 1)


ART = {
    "tariffs": art_tariffs, "tanker": art_tanker, "kyiv": art_kyiv,
    "gaza": art_gaza, "hormuz": art_hormuz, "refinery": art_refinery,
    "drone": art_drone, "eu": art_eu, "ebola": art_ebola,
    "satellite": art_satellite, "mine": art_mine, "dhaka": art_dhaka,
    "parade": art_parade,
}

# ---------------------------------------------------------------- layout


def region_counts():
    counts = {}
    for s in HEROES + CARDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for _, r, _ in BRIEFS:
        counts[r] = counts.get(r, 0) + 1
    return counts


def draw():
    cv = Canvas(W, H, PAPER)
    counts = region_counts()
    total = sum(counts.values())

    # page frame
    cv.frame(4, 4, W - 8, H - 8, INK, 2)
    cv.frame(9, 9, W - 18, H - 18, INK, 1)

    # masthead
    text(cv, 24, 18, "MAKE.FUN DAILY NEWS IMAGE", 1, INK_SOFT)
    rtxt = "ONE IMAGE - ONE DAY"
    text(cv, W - 24 - text_w(rtxt, 1), 18, rtxt, 1, INK_SOFT)
    text(cv, 22, 30, "THE WORLD IN ONE DAY", 5, INK)
    cv.frame(672, 26, 328, 56, INK, 2)
    big = "%d STORIES" % total
    text_c(cv, 836, 34, big, 3, RED)
    text_c(cv, 836, 62, "6 CONTINENTS - 10 REGIONS", 1, INK)
    cv.rect(16, 90, W - 32, 28, RED)
    text_c(cv, W // 2, 97, "THURSDAY 26 NOVEMBER 2026", 2, WHITE)

    # region strip
    order = ["EUROPE", "ASIA", "MIDEAST", "NAMERICA", "AFRICA", "TECH",
             "MARKETS", "LATAM", "SPORT", "OCEANIA"]
    chips = [(r, counts.get(r, 0)) for r in order if counts.get(r, 0)]
    widths = [16 + text_w("%s %d" % (r, n), 1) + 8 for r, n in chips]
    x = (W - sum(widths)) // 2
    for (r, n), cw in zip(chips, widths):
        cv.circle(x + 7, 133, 4, REGIONS[r])
        text(cv, x + 16, 130, "%s %d" % (r, n), 1, INK)
        x += cw

    # heroes
    hy, hh, hw = 152, 206, 328
    for i, s in enumerate(HEROES):
        x = 12 + i * (hw + 8)
        col = REGIONS[s["region"]]
        cv.frame(x, hy, hw, hh, INK, 1)
        cv.rect(x, hy, hw, 18, col)
        text(cv, x + 6, hy + 5, "%d - %s" % (s["n"], s["place"]), 1, WHITE)
        rn = s["region"]
        text(cv, x + hw - 6 - text_w(rn, 1), hy + 5, rn, 1, WHITE)
        ART[s["art"]](cv, x + 2, hy + 20, hw - 4, 92)
        para(cv, x + 8, hy + 120, s["head"], 2, INK, 26, 17, 2)
        para(cv, x + 8, hy + 158, s["dek"], 1, INK_SOFT, 52, 10, 4)

    # small cards, 2 rows of 5
    cy0, chh, cw2 = 366, 112, 192
    for idx, s in enumerate(CARDS):
        row, col_i = divmod(idx, 5)
        x = 12 + col_i * (cw2 + 10)
        y = cy0 + row * (chh + 6)
        col = REGIONS[s["region"]]
        cv.frame(x, y, cw2, chh, INK, 1)
        cv.rect(x, y, cw2, 14, col)
        text(cv, x + 5, y + 3, "%d - %s" % (s["n"], s["place"]), 1, WHITE)
        ART[s["art"]](cv, x + 2, y + 16, cw2 - 4, 40)
        hl = wrap(s["head"], 31)
        for li, ln in enumerate(hl[:2]):
            text(cv, x + 5, y + 60 + li * 9, ln, 1, INK)
            text(cv, x + 6, y + 60 + li * 9, ln, 1, INK)
        para(cv, x + 5, y + 80, s["dek"], 1, INK_SOFT, 31, 9, 3)

    # map + day in numbers
    my, mh = 602, 168
    mx, mw = 12, 640
    cv.frame(mx, my, mw, mh, INK, 1)
    cv.rect(mx + 1, my + 1, mw - 2, mh - 2, SEA)
    for gx in range(-150, 181, 30):
        px = mx + int((gx + 180) / 360 * mw)
        cv.line(px, my + 1, px, my + mh - 2, GRID_LINE, 1)
    for gy in range(-60, 61, 30):
        py = my + int((80 - gy) / 140 * mh)
        cv.line(mx + 1, py, mx + mw - 2, py, GRID_LINE, 1)

    def proj(lon, lat):
        return (mx + int((lon + 180) / 360 * mw),
                my + int((80 - lat) / 140 * mh))

    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        cv.poly(pts, LAND)
        cv.outline(pts, LAND_EDGE, 1)
    cv.rect(mx + 8, my + 8, 132, 14, PAPER)
    text(cv, mx + 12, my + 11, "WHERE IT HAPPENED", 1, INK)

    offsets = {1: (-14, -16), 10: (16, 18), 13: (22, -14), 4: (-26, -22),
               5: (34, 22), 6: (-6, 28), 7: (-34, 16), 8: (-16, -18),
               2: (14, -20)}
    for s in HEROES + CARDS:
        tx, ty = proj(s["lon"], s["lat"])
        ox, oy = offsets.get(s["n"], (0, 0))
        px, py = tx + ox, ty + oy
        if ox or oy:
            cv.circle(tx, ty, 2, INK)
            cv.line(tx, ty, px, py, INK, 1)
        col = REGIONS[s["region"]]
        cv.circle(px, py, 10, col)
        cv.circle(px, py, 10, WHITE, fill=False)
        num = str(s["n"])
        text(cv, px - text_w(num, 1) // 2, py - 3, num, 1, WHITE)

    # day in numbers
    sx, sw = 664, 348
    cv.rect(sx, my, sw, 22, INK)
    text_c(cv, sx + sw // 2, my + 4, "THE DAY IN NUMBERS", 2, WHITE)
    bw, bh = (sw - 8) // 2, 44
    for i, (num, lab) in enumerate(STATS):
        bx = sx + (i % 2) * (bw + 8)
        by = my + 30 + (i // 2) * (bh + 4)
        cv.frame(bx, by, bw, bh, INK, 1)
        text(cv, bx + 8, by + 6, num, 3, RED)
        para(cv, bx + 8, by + 30, lab, 1, INK, 27, 9, 2)

    # briefs
    by0 = 778
    cv.rect(16, by0 - 8, W - 32, 2, RED)
    text(cv, 16, by0, "IN BRIEF - THE REST OF THURSDAY", 2, RED)
    cols = [BRIEFS[:18], BRIEFS[18:]]
    for ci, col_items in enumerate(cols):
        x = 16 + ci * 504
        for ri, (n, r, txt) in enumerate(col_items):
            y = by0 + 22 + ri * 10
            cv.rect(x, y, 20, 8, REGIONS[r])
            num = str(n)
            text(cv, x + 10 - text_w(num, 1) // 2, y, num, 1, WHITE)
            text(cv, x + 24, y, txt, 1, INK)

    # footer
    cv.rect(16, 982, W - 32, 1, INK)
    text_c(cv, W // 2, 988,
           "EVERY STORY ABOVE HAPPENED OR WAS FIRST REPORTED ON THURSDAY 26 NOVEMBER 2026",
           1, INK)
    text_c(cv, W // 2, 1002,
           "SOURCES: REUTERS - AP - BBC - DW - THE DAY'S NEWS BRIEFS - DRAWN IN CODE",
           1, INK_SOFT)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw()
    size = write_png(cv, os.path.join(out_dir, "entry.png"))
    print("entry.png written: %d bytes" % size)


if __name__ == "__main__":
    main()
