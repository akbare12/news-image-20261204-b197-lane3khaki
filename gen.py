#!/usr/bin/env python3
"""Render the Friday 4 December 2026 one-page world news sheet (1024x1024)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

CREAM = (243, 234, 211)
PAPER = (255, 252, 244)
INK = (30, 27, 18)
KHAKI_D = (84, 76, 38)
KHAKI = (138, 125, 67)
KHAKI_L = (196, 184, 128)
OLIVE = (94, 107, 52)
RED = (179, 35, 27)
NAVY = (31, 58, 95)
TEAL = (0, 105, 110)
AMBER = (176, 106, 0)
PLUM = (105, 48, 96)
BROWN = (122, 72, 32)
SLATE = (62, 74, 84)
GREEN = (38, 110, 66)
RUST = (160, 64, 32)

FD = "/usr/share/fonts/truetype"
def font(size, bold=False, serif=False, condensed=False):
    if serif:
        p = f"{FD}/dejavu/DejaVuSerif-Bold.ttf"
    elif condensed:
        p = f"{FD}/noto/NotoSans-CondensedBold.ttf"
    elif bold:
        p = f"{FD}/liberation/LiberationSans-Bold.ttf"
    else:
        p = f"{FD}/liberation/LiberationSans-Regular.ttf"
    return ImageFont.truetype(p, int(size))

def wrap(d, text, fnt, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def draw_lines(d, x, y, lines, fnt, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y

def fit_lines(d, text, maxw, max_lines, size, bold=False, condensed=False):
    s = size
    while s >= 8.5:
        fnt = font(s, bold=bold, condensed=condensed)
        lines = wrap(d, text, fnt, maxw)
        if len(lines) <= max_lines:
            return fnt, lines
        s -= 0.5
    return fnt, lines[:max_lines]

def rrect(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

# ---------------------------------------------------------------- masthead
def masthead(d):
    d.rectangle([0, 0, W, 60], fill=KHAKI_D)
    for i in range(14):  # khaki diagonal stripes, right side
        x = 640 + i * 30
        d.polygon([(x, 60), (x + 16, 0), (x + 30, 0), (x + 14, 60)],
                  fill=KHAKI if i % 2 else (104, 95, 50))
    d.rectangle([0, 60, W, 64], fill=RED)
    d.text((14, 8), "THE WORLD IN ONE PAGE", font=font(34, serif=True), fill=CREAM)
    d.text((16, 44), "13 lead stories  •  28 also  •  every line sourced",
           font=font(12.5, bold=True), fill=KHAKI_L)
    d.text((1010, 9), "FRIDAY", font=font(26, condensed=True), fill=(255, 255, 255),
           anchor="ra")
    d.text((1010, 38), "4 DECEMBER 2026", font=font(16, condensed=True),
           fill=CREAM, anchor="ra")

# ---------------------------------------------------------------- map
LAND = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-70, 44), (-74, 39), (-76, 35),
     (-81, 31), (-81, 25), (-84, 30), (-89, 30), (-94, 29), (-97, 26),
     (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16), (-83, 9),
     (-79, 9), (-83, 15), (-92, 15), (-97, 16), (-102, 20), (-105, 23),
     (-110, 24), (-114, 30), (-117, 33), (-122, 37), (-124, 46), (-130, 55),
     (-145, 60), (-158, 58), (-165, 60)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8),
     (-39, -15), (-40, -22), (-48, -26), (-52, -33), (-58, -39), (-62, -41),
     (-65, -45), (-67, -50), (-68, -55), (-71, -54), (-74, -50), (-73, -44),
     (-72, -37), (-71, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 1), (-77, 4)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (30, 31), (34, 28), (38, 22), (43, 12),
     (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (38, -18), (35, -24),
     (31, -29), (26, -34), (19, -35), (16, -29), (14, -22), (13, -12),
     (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 15), (-16, 21), (-15, 27),
     (-10, 31)],
    # Europe
    [(-9, 43), (-2, 44), (0, 46), (-5, 48), (0, 49), (5, 50), (8, 54),
     (8, 57), (12, 56), (18, 56), (21, 60), (25, 60), (30, 60), (28, 66),
     (32, 70), (45, 68), (55, 68), (60, 69), (60, 60), (50, 52), (40, 50),
     (32, 46), (28, 41), (23, 40), (22, 37), (19, 40), (15, 38), (16, 40),
     (12, 44), (7, 44), (3, 43), (3, 42), (0, 39), (-2, 37), (-6, 36),
     (-9, 37), (-9, 43)],
    # Asia
    [(60, 69), (75, 72), (90, 75), (105, 77), (120, 73), (135, 72),
     (150, 70), (165, 69), (178, 66), (178, 64), (162, 60), (156, 51),
     (142, 50), (141, 42), (135, 35), (129, 33), (122, 31), (120, 25),
     (110, 20), (108, 12), (104, 8), (100, 6), (98, 10), (94, 17),
     (91, 22), (88, 22), (80, 13), (77, 8), (72, 20), (66, 25), (61, 25),
     (57, 27), (52, 26), (50, 29), (48, 30), (44, 29), (42, 37), (36, 36),
     (30, 36), (27, 37), (30, 41), (36, 41), (40, 43), (48, 42), (50, 45),
     (55, 51), (60, 60)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -30), (153, -25),
     (150, -22), (146, -19), (143, -15), (142, -11), (141, -13), (136, -15),
     (135, -12), (132, -11), (126, -14), (122, -17), (118, -20), (113, -22)],
]
PINS = [  # story, lon, lat, label dx, dy
    (1, 138, -4, 4, -7), (2, 43, 55, 10, -14), (3, 43, 56, -16, 8),
    (4, 34, 31, -14, 6), (5, 56, 26, 8, 8), (6, 20, 50, -4, -18),
    (7, -98, 39, 0, 0), (8, 78, 21, 0, 0), (9, -74, 40, 10, -10),
    (10, -122, 37, -6, -16), (11, 127, 37, 12, 6), (12, 127, 40, 12, -12),
    (13, 47, 24, -16, 10),
]

def draw_map(d, box):
    x0, y0, x1, y1 = box
    rrect(d, box, 8, fill=(220, 233, 228), outline=KHAKI_D, width=2)
    d.rectangle([x0, y0, x1, y0 + 24], fill=NAVY)
    d.text((x0 + 10, y0 + 4), "WORLD MAP — 13 LEADS PINNED",
           font=font(14, condensed=True), fill=(255, 255, 255))
    mx0, my0, mx1, my1 = x0 + 6, y0 + 28, x1 - 6, y1 - 6
    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * (mx1 - mx0),
                my0 + (78 - lat) / 145 * (my1 - my0))
    for lon in range(-150, 181, 30):
        a, b = proj(lon, 78), proj(lon, -67)
        d.line([a, b], fill=(188, 208, 200), width=1)
    for lat in range(-60, 76, 30):
        a, b = proj(-180, lat), proj(180, lat)
        d.line([a, b], fill=(188, 208, 200), width=1)
    for poly in LAND:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(168, 160, 104), outline=KHAKI_D)
    for lon, lat, r in [(100, 0, 5), (110, -2, 6), (120, -2, 5),
                        (131, -3, 6), (141, -4, 7), (147, -6, 5)]:
        cx, cy = proj(lon, lat)
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6],
                  fill=(168, 160, 104), outline=KHAKI_D)
    for num, lon, lat, dx, dy in PINS:
        cx, cy = proj(lon, lat)
        px, py = cx + dx, cy + dy
        if dx or dy:
            d.line([(cx, cy), (px, py)], fill=RED, width=1)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py - 1), str(num), font=font(9.5, bold=True),
               fill=(255, 255, 255), anchor="mm")

# ---------------------------------------------------------------- hero
def draw_hero(d, box):
    x0, y0, x1, y1 = box
    rrect(d, box, 8, fill=(250, 226, 178), outline=KHAKI_D, width=2)
    for i in range(6):  # dawn sky bands
        d.rectangle([x0 + 2, y0 + 2 + i * 20, x1 - 2, y0 + 22 + i * 20],
                    fill=(252 - i * 8, 228 - i * 14, 178 - i * 16))
    d.ellipse([x1 - 150, y0 + 14, x1 - 86, y0 + 78], fill=(240, 160, 40),
              outline=(200, 110, 20), width=2)
    # Papua highlands
    d.polygon([(x0, y0 + 128), (x0 + 120, y0 + 58), (x0 + 240, y0 + 118),
               (x0 + 350, y0 + 48), (x0 + 470, y0 + 112), (x1, y0 + 66),
               (x1, y0 + 132), (x0, y0 + 132)], fill=(96, 110, 62))
    d.polygon([(x0, y0 + 132), (x0 + 170, y0 + 92), (x0 + 330, y0 + 128),
               (x0 + 500, y0 + 90), (x1, y0 + 122), (x1, y0 + 134),
               (x0, y0 + 134)], fill=(70, 86, 46))
    for i, hx in enumerate(range(x0 + 36, x1 - 60, 74)):  # village huts
        hy = y0 + 102 + (i % 2) * 6
        d.rectangle([hx, hy, hx + 34, hy + 16], fill=(150, 104, 58),
                    outline=INK)
        d.polygon([(hx - 4, hy), (hx + 17, hy - 14), (hx + 38, hy)],
                  fill=(96, 62, 30), outline=INK)
    for sx in (x0 + 150, x0 + 420):  # smoke columns
        for k in range(5):
            r = 7 + k * 3
            d.ellipse([sx - r + k * 4, y0 + 74 - k * 13,
                       sx + r + k * 4, y0 + 74 - k * 13 + r],
                      fill=(120, 116, 108))
    d.rectangle([x0, y1 - 54, x1, y1], fill=INK)
    d.ellipse([x0 + 10, y0 + 10, x0 + 86, y0 + 86], fill=RED,
              outline=(255, 255, 255), width=3)
    d.text((x0 + 48, y0 + 40), "64", font=font(40, condensed=True),
           fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 48, y0 + 68), "DEAD", font=font(15, condensed=True),
           fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 100, y0 + 12), "LEAD STORY — INDONESIA",
           font=font(15, condensed=True), fill=RED)
    d.text((x0 + 12, y1 - 50), "PAPUA UNREST TOLL RISES TO 64",
           font=font(30, condensed=True), fill=(255, 255, 255))
    d.text((x0 + 12, y1 - 18),
           "62 dead in Papua + 2 Kendari  •  69 injured  •  11,111 displaced  •  Wamena 39 dead",
           font=font(14.5, bold=True), fill=(255, 214, 120))

def date_check(d, box):
    x0, y0, x1, y1 = box
    rrect(d, box, 6, fill=INK)
    d.rectangle([x0, y0, x0 + 118, y1], fill=(240, 180, 30))
    d.text((x0 + 59, (y0 + y1) / 2 - 1), "DATE CHECK",
           font=font(16, condensed=True), fill=INK, anchor="mm")
    txt = ("Friday developments only — Papua unrest 1–2 Dec • Sarov Thu night • "
           "Gaza tents Thu, child Wed • Hormuz 3-tanker CLAIM Fri (not 1/3 Dec claims) • "
           "Saudi debris injuries Thu")
    fnt, lines = fit_lines(d, txt, x1 - x0 - 132, 2, 12.5, bold=True)
    draw_lines(d, x0 + 128, y0 + 3, lines, fnt, (255, 255, 255), 14)

# ---------------------------------------------------------------- cards
CARDS = [
    (1, "INDONESIA · PAPUA", "64 DEAD", "PAPUA TOLL: 64 DEAD",
     "Police Fri: 62 dead in Papua +2 Kendari; 69 injured, 11,111 displaced. Wamena 39 dead. Unrest mainly 1–2 Dec.",
     "Reuters · AP — OFFICIAL", RED, "mountain"),
    (2, "RUSSIA · NUCLEAR", "5 DEAD", "5 DEAD AT SAROV ARMS CENTRE",
     "Thu-night blast disclosed Fri: gunpowder charge self-detonated at conventional ammo site. Fire out; radiation normal.",
     "Reuters · AP — OFFICIAL", SLATE, "atom"),
    (3, "UKRAINE · WAR", "2 SITES", "EXPLOSIVES PLANT STRUCK",
     "Kyiv: Sverdlov explosives plant in Dzerzhinsk hit overnight into Fri; 53rd GRAU Arsenal also targeted. 2 sites damaged.",
     "Reuters · Ukraine GS — REPORTED", NAVY, "blast"),
    (4, "GAZA · AID", "22,500", "GAZA CAMPS: DISASTER ZONES",
     "Fri: camps called disaster zones; move higher. 22,500 tents hit Thu; 5-year-old drowned Wed in Khan Younis.",
     "Anadolu · ANTARA — REPORTED", TEAL, "tent"),
    (5, "IRAN · HORMUZ", "CLAIM", "HORMUZ: 3 TANKERS BURN?",
     "CLAIM only, unverified: IRGC Fri said 3 tankers hit mines overnight, burned; 2 N of Khasab, 1 near Musandam. No names/toll.",
     "AP · Arab News — CLAIM", RED, "ship"),
    (6, "RUSSIA · UK/FR", "16 OCT", "TRANSCRIPT ROW ESCALATES",
     "UK envoy Casey told Moscow Fri Burnham–Macron transcript is fake; France summoned senior Russian official.",
     "Reuters · AP — CONFIRMED", PLUM, "phone"),
    (7, "US · JOBS", "-6,000", "PAYROLLS FALL BY 6,000",
     "Nov payrolls -6,000 vs +90,000 forecast. Jobless 4.1% to 4.0% as workforce shrank. Oct revised to +144,000.",
     "Reuters · BLS — OFFICIAL", NAVY, "chart"),
    (8, "INDIA · RATES", "6.00%", "RBI HIKES TO 6.00%",
     "Repo rate +50bp to 6.00%, MPC 5–1. Oct inflation 6.09%, above 6% cap. Stance: calibrated tightening.",
     "RBI · Reuters — OFFICIAL", AMBER, "percent"),
    (9, "CRYPTO", "$51.1K", "BITCOIN TESTS $50,000",
     "Fri snapshot ~$51,100 after testing $50,000, lowest since Aug 2024. US spot ETFs lost $715.6m Thu. Not a close.",
     "CoinDesk · Reuters — TODAY", BROWN, "coin"),
    (10, "TECH · OPENAI", "$50BN", "OPENAI REVENUE FLAT",
     "WSJ: annualised revenue to end-Nov ~$50bn, flat ~2 months, ~20% under Q4 target. Nvidia fell ~4% early.",
     "WSJ · Investopedia — REPORTED", SLATE, "chip"),
    (11, "S KOREA · COURTS", "23 YRS", "YOON TERM CUT TO 23 YEARS",
     "Seoul appeals court Fri: 30 to 23 years in drone/martial-law pretext case. Kim Yong-hyun 23 yrs; Yeo In-hyung 10.",
     "Reuters · Yonhap — CONFIRMED", GREEN, "scales"),
    (12, "N KOREA · SUB", "8,700T", "NUCLEAR SUB NEARLY BUILT",
     "S Korean intel Fri: first nuclear-powered sub exterior, said 8,700 tons, in final build stage. Reactor unclear.",
     "Reuters · Yonhap — REPORTED", NAVY, "sub"),
    (13, "SAUDI · HOUTHI", "2ND NIGHT", "MISSILE INTERCEPTED",
     "Cruise missile toward Riyadh region intercepted Fri, 2nd straight night. Debris injuring 4 was Thu, not Fri.",
     "Al Jazeera · SPA — REPORTED", RUST, "shield"),
]

def scene(d, box, kind, accent, icon=True):
    x0, y0, x1, y1 = box
    tint = tuple(min(255, c + 150) for c in accent)
    d.rectangle(box, fill=tint)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if not icon:  # narrow cards: plain tint band, no centre pictogram clash
        d.rectangle([x0, y1 - 3, x1, y1], fill=accent)
        return
    if kind == "mountain":
        d.polygon([(cx - 26, y1 - 4), (cx - 6, y0 + 6), (cx + 8, y1 - 4)], fill=accent)
        d.polygon([(cx - 2, y1 - 4), (cx + 16, y0 + 12), (cx + 30, y1 - 4)], fill=INK)
    elif kind == "atom":
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=accent)
        for a in (0, 60, 120):
            pts = []
            for t in range(0, 361, 20):
                r = math.radians(t)
                ex, ey = 24 * math.cos(r), 9 * math.sin(r)
                ra = math.radians(a)
                pts.append((cx + ex * math.cos(ra) - ey * math.sin(ra),
                            cy + ex * math.sin(ra) + ey * math.cos(ra)))
            d.line(pts, fill=INK, width=2)
    elif kind == "blast":
        pts = []
        for i in range(16):
            r = 24 if i % 2 == 0 else 10
            a = math.radians(i * 22.5)
            pts.append((cx + r * math.cos(a), cy + r * 0.62 * math.sin(a)))
        d.polygon(pts, fill=accent, outline=INK)
    elif kind == "tent":
        d.polygon([(cx - 26, y1 - 4), (cx, y0 + 6), (cx + 26, y1 - 4)], fill=accent, outline=INK)
        d.polygon([(cx - 7, y1 - 4), (cx, cy + 2), (cx + 7, y1 - 4)], fill=INK)
    elif kind == "ship":
        d.polygon([(cx - 28, cy + 6), (cx + 28, cy + 6), (cx + 20, y1 - 4), (cx - 20, y1 - 4)], fill=INK)
        d.rectangle([cx - 18, cy - 4, cx + 12, cy + 6], fill=accent)
        d.polygon([(cx + 8, cy - 16), (cx + 20, cy - 4), (cx + 2, cy - 4)], fill=RED)
    elif kind == "phone":
        d.rounded_rectangle([cx - 10, y0 + 4, cx + 10, y1 - 4], radius=4, outline=INK, width=3)
        d.line([(cx - 5, y1 - 9), (cx + 5, y1 - 9)], fill=accent, width=3)
    elif kind == "chart":
        for i, h in enumerate((16, 22, 12, 6)):
            bx = cx - 26 + i * 14
            d.rectangle([bx, y1 - 4 - h, bx + 9, y1 - 4], fill=accent if i < 3 else RED)
        d.line([(cx - 28, y0 + 8), (cx + 26, y1 - 10)], fill=INK, width=3)
    elif kind == "percent":
        d.text((cx, cy - 1), "%", font=font(30, bold=True), fill=accent, anchor="mm")
    elif kind == "coin":
        d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(240, 180, 30), outline=INK, width=2)
        d.text((cx, cy - 1), "B", font=font(20, bold=True), fill=INK, anchor="mm")
    elif kind == "chip":
        d.rectangle([cx - 13, cy - 13, cx + 13, cy + 13], fill=INK)
        d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=accent)
        for i in range(-1, 2):
            d.line([(cx + i * 9, cy - 13), (cx + i * 9, cy - 19)], fill=INK, width=2)
            d.line([(cx + i * 9, cy + 13), (cx + i * 9, cy + 19)], fill=INK, width=2)
            d.line([(cx - 13, cy + i * 9), (cx - 19, cy + i * 9)], fill=INK, width=2)
            d.line([(cx + 13, cy + i * 9), (cx + 19, cy + i * 9)], fill=INK, width=2)
    elif kind == "scales":
        d.line([(cx, y0 + 6), (cx, y1 - 6)], fill=INK, width=3)
        d.line([(cx - 24, y0 + 10), (cx + 24, y0 + 10)], fill=INK, width=3)
        for sx in (cx - 24, cx + 24):
            d.line([(sx, y0 + 10), (sx - 8, cy + 6)], fill=INK, width=2)
            d.line([(sx, y0 + 10), (sx + 8, cy + 6)], fill=INK, width=2)
            d.arc([sx - 10, cy - 2, sx + 10, cy + 14], 0, 180, fill=accent, width=3)
    elif kind == "sub":
        d.rounded_rectangle([cx - 28, cy - 6, cx + 28, cy + 10], radius=8, fill=INK)
        d.rectangle([cx - 6, cy - 15, cx + 8, cy - 6], fill=accent)
        d.ellipse([cx + 12, cy - 2, cx + 18, cy + 4], fill=(255, 255, 255))
    elif kind == "shield":
        d.polygon([(cx, y0 + 4), (cx + 18, y0 + 10), (cx + 18, cy + 4),
                   (cx, y1 - 4), (cx - 18, cy + 4), (cx - 18, y0 + 10)],
                  fill=accent, outline=INK)
        d.line([(cx - 8, cy), (cx - 2, cy + 7), (cx + 10, cy - 8)],
               fill=(255, 255, 255), width=3)

def card(d, box, item):
    num, cat, stat, head, body, src, accent, kind = item
    x0, y0, x1, y1 = box
    rrect(d, box, 7, fill=PAPER, outline=accent, width=2)
    scene(d, (x0 + 2, y0 + 2, x1 - 2, y0 + 34), kind, accent,
          icon=(x1 - x0 > 260))
    d.ellipse([x0 + 6, y0 + 6, x0 + 30, y0 + 30], fill=accent,
              outline=(255, 255, 255), width=2)
    d.text((x0 + 18, y0 + 17), str(num), font=font(13, bold=True),
           fill=(255, 255, 255), anchor="mm")
    stat_f = font(19, condensed=True)
    avail = (x1 - 14 - d.textlength(stat, font=stat_f)) - (x0 + 36)
    cs = 12.5
    while cs > 9 and d.textlength(cat, font=font(cs, condensed=True)) > avail:
        cs -= 0.5
    d.text((x0 + 36, y0 + 9), cat, font=font(cs, condensed=True), fill=INK)
    d.text((x1 - 8, y0 + 5), stat, font=stat_f, fill=accent, anchor="ra")
    fnt, lines = fit_lines(d, head, x1 - x0 - 16, 2, 17, condensed=True)
    y = draw_lines(d, x0 + 8, y0 + 37, lines, fnt, INK, 17)
    fnt, lines = fit_lines(d, body, x1 - x0 - 16, 4, 11.5)
    draw_lines(d, x0 + 8, max(y + 1, y0 + 72), lines, fnt, (45, 42, 34), 13)
    d.text((x0 + 8, y1 - 15), src, font=font(9.5, bold=True), fill=accent)

def cards(d):
    rows = [(296, CARDS[0:3]), (440, CARDS[3:8]), (584, CARDS[8:13])]
    for y, items in rows:
        n = len(items)
        wdt = (1004 - (n - 1) * 6) / n
        for i, item in enumerate(items):
            x = 10 + i * (wdt + 6)
            card(d, (x, y, x + wdt, y + 138), item)

# ---------------------------------------------------------------- also
ALSO = [
    "OECD lifts global growth to 3.2% in 2026, 3.3% in 2027–28 (Fri). OECD·Reuters",
    "EU Fri: China tyre duties 23.89–24.01%, thermal paper 28.8–70.5%, 5 yrs. Reuters·MLex",
    "Mercosur leaders meet Montevideo Fri amid Milei–Lula tension. Reuters·CNA",
    "Abby Choi ex-husband + 2 ex-in-laws guilty Fri, Hong Kong life terms. AP·BBC",
    "Ethiopia Fri: amended constitution effective 8 Dec; passed Thu. Abay/Fana·EBC",
    "France+UK lead Paris Fri talks, ~40 nations, Russia shadow fleet. Reuters·Le Monde",
    "Estonia FM Fri: would close Baltic to Russia if EU/NATO attacked. Spiegel·DW",
    "Kyiv mayor: Fri mourning; city sometimes 700MW vs 1,600MW needed. Reuters·SRN",
    "4 Syrian officers' bodies reach Damascus Fri; died Thu in Saudi, cause disputed. SANA·MEE",
    "Trump Fri: Putin not expected at Florida G20 14–15 Dec; Russia sends senior official. AP·NY Post",
    "Bolton sentencing Fri 09:30 EST; prosecutors seek 5 yrs + $2.25m; outcome unconfirmed. Reuters·AP",
    "Japan weighs ¥70tn ($439bn) 5-yr defence budget vs ¥43tn plan; undecided. Reuters·Traders Union",
    "France Fri backs EU Tesla assisted-driving authorisation; vote 15 Dec. Reuters·CryptoBriefing",
    "6 EU public banks plan ≥€500m defence infrastructure funds, maybe 2027. Reuters·Euronext",
    "Tesla sends assisted-driving upgrade to some China models Fri; ready in 2–6 wks. Reuters·CarNewsChina",
    "Kioxia files draft US listing Fri; buyback up to 25% shares, ¥2.2tn. Reuters·Morningstar",
    "AirAsia Fri: carbon surcharge RM2–RM15 intl passengers from 15 Jan. Reuters·AFP",
    "Sensex Fri +429.57 (0.52%) to 83,796.94; Nifty +50.40 to 25,698.90. Hindu BL·TradeBrains",
    "Europe opens lower Fri: STOXX 600 -0.25% to 654.91, 08:00 GMT. Reuters·Sharecast",
    "Brent ~$93, gold ~$3,735/oz Fri snapshot; US–Iran tension, safe haven. Moneycontrol·Hindu BL",
    "Verstappen fastest Abu Dhabi FP1 Fri 1:26.381; Leclerc +0.254, Hamilton +0.292. BBC·F1i",
    "Real Madrid Fri extend captain Fede Valverde to 30 June 2031. Real Madrid·Reuters",
    "Andhra 204/5 beat Punjab 203/8 by 5 wkts Fri; first Syed Mushtaq Ali final. IANS·UniqueScores",
    "BCCI Fri: KL Rahul replaces Shreyas Iyer as India ODI vice-captain, Sri Lanka 13–27 Dec. Reuters·ESPNcricinfo",
    "Captain Amarinder Singh quits BJP Fri, returns to Congress after 5 yrs. Hindu BL·Devdiscourse",
    "Esther Wanja Muthoni back in Kenya Fri with baby; Saudi lash sentence overturned 28 Nov. People Daily·Sing'Oei",
    "M5.3 quake 12:47 UTC Fri, 113km NW of Lata, Solomon Is, depth 10km. USGS·Earth Alerts",
    "Baroda beat Vidarbha by 7 wkts Fri, 167/3 chasing 162; Andhra final Sun. Hollywoodbets·TechWordNews",
]

def also(d):
    d.rectangle([10, 728, 1014, 752], fill=KHAKI_D)
    d.text((18, 731), "ALSO ON FRIDAY — 28 MORE STORIES",
           font=font(19, condensed=True), fill=(255, 255, 255))
    d.text((1006, 734), "sources on every line", font=font(12, bold=True),
           fill=KHAKI_L, anchor="ra")
    colw = (1004 - 16) / 3
    for idx, text in enumerate(ALSO):
        if idx >= 20:
            col, row = 2, idx - 20
        elif idx >= 10:
            col, row = 1, idx - 10
        else:
            col, row = 0, idx
        x = 10 + col * (colw + 8)
        y = 756 + row * 26
        if row % 2 == 0:
            d.rectangle([x, y, x + colw, y + 25], fill=(238, 228, 199))
        d.ellipse([x + 3, y + 3, x + 23, y + 23], fill=KHAKI_D)
        d.text((x + 13, y + 12), str(idx + 14), font=font(10, bold=True),
               fill=(255, 255, 255), anchor="mm")
        fnt, lines = fit_lines(d, text, colw - 32, 2, 10.5)
        draw_lines(d, x + 28, y + 1, lines, fnt, INK, 11.5)
    fx = 10 + 2 * (colw + 8)  # fill the short third column
    rrect(d, (fx, 964, fx + colw, 1014), 6, fill=KHAKI_D)
    d.text((fx + 12, 969), "HOW TO READ THIS PAGE",
           font=font(15, condensed=True), fill=(255, 214, 120))
    d.text((fx + 12, 989), "CLAIM is not confirmation. Earlier dates",
           font=font(11, bold=True), fill=(255, 255, 255))
    d.text((fx + 12, 1002), "are labelled. 41 stories, two sources each.",
           font=font(11, bold=True), fill=(255, 255, 255))

def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    masthead(d)
    draw_map(d, (10, 70, 342, 252))
    draw_hero(d, (350, 70, 1014, 252))
    date_check(d, (10, 258, 1014, 290))
    cards(d)
    also(d)
    img.save(OUT, optimize=True)
    print(OUT, img.size, os.path.getsize(OUT))

if __name__ == "__main__":
    main()
