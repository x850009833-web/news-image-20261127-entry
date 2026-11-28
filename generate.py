#!/usr/bin/env python3
"""Render the news-image-20261127 entry: a one-page newspaper front page
summing up Friday 27 November 2026, drawn with PIL from verified facts only.

Layout (1024 x 1024, newsprint style), flowed top to bottom so nothing
overlaps: masthead -> black date strip -> lead story (EU) -> 2x2 story grid
-> two mini stories (China markets, UN hunger) -> black "also on Friday" ticker.
All text is set in DejaVu fonts present on the system; no external assets,
no network. Output is deterministic: same bytes every run.
"""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)   # newsprint off-white
INK = (17, 17, 17)
RED = (166, 28, 28)
BLUE = (31, 58, 147)
GOLD = (212, 175, 55)
GREEN = (27, 120, 63)
GREY = (120, 115, 100)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines fitting max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.25)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- icons
def icon_eu_stars(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLUE,
                 outline=(20, 40, 110), width=3)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        sx, sy = cx + int(0.68 * r * math.cos(a)), cy + int(0.68 * r * math.sin(a))
        draw.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=GOLD)


def icon_oil_drop(draw, cx, cy, s):
    pts = [(cx, cy - s),
           (cx + int(0.62 * s), cy - int(0.05 * s)),
           (cx + int(0.55 * s), cy + int(0.45 * s)),
           (cx - int(0.55 * s), cy + int(0.45 * s)),
           (cx - int(0.62 * s), cy - int(0.05 * s))]
    draw.polygon(pts, fill=(20, 20, 20))
    draw.ellipse([cx - int(0.55 * s), cy + int(0.1 * s),
                  cx + int(0.55 * s), cy + int(0.62 * s)], fill=(20, 20, 20))
    draw.polygon([(cx, cy - s), (cx + int(0.28 * s), cy - int(0.35 * s)),
                  (cx, cy - int(0.05 * s)), (cx - int(0.28 * s), cy - int(0.35 * s))],
                 fill=(230, 120, 20))


def icon_drone(draw, cx, cy, s):
    arm = (90, 90, 90)
    for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        ex, ey = cx + dx * int(0.8 * s), cy + dy * int(0.45 * s)
        draw.line([(cx, cy), (ex, ey)], fill=arm, width=7)
        draw.ellipse([ex - int(0.34 * s), ey - 6, ex + int(0.34 * s), ey + 6],
                     fill=(60, 60, 60))
    draw.rounded_rectangle([cx - int(0.42 * s), cy - int(0.26 * s),
                            cx + int(0.42 * s), cy + int(0.26 * s)],
                           radius=10, fill=(30, 30, 30))
    draw.ellipse([cx - int(0.15 * s), cy - int(0.1 * s),
                  cx + int(0.15 * s), cy + int(0.1 * s)], fill=(180, 40, 40))


def icon_storm(draw, cx, cy, s):
    draw.ellipse([cx - s, cy - int(0.35 * s), cx - int(0.1 * s), cy + int(0.35 * s)],
                 fill=(70, 76, 90))
    draw.ellipse([cx - int(0.55 * s), cy - int(0.6 * s), cx + int(0.45 * s),
                  cy + int(0.25 * s)], fill=(70, 76, 90))
    draw.ellipse([cx, cy - int(0.3 * s), cx + s, cy + int(0.4 * s)], fill=(70, 76, 90))
    draw.polygon([(cx + int(0.1 * s), cy + int(0.15 * s)),
                  (cx - int(0.25 * s), cy + int(0.85 * s)),
                  (cx + int(0.05 * s), cy + int(0.85 * s)),
                  (cx - int(0.1 * s), cy + int(1.45 * s)),
                  (cx + int(0.35 * s), cy + int(0.55 * s)),
                  (cx + int(0.05 * s), cy + int(0.55 * s))], fill=(240, 200, 40))


def icon_ballot(draw, cx, cy, s):
    draw.polygon([(cx - int(0.35 * s), cy - int(0.95 * s)),
                  (cx + int(0.15 * s), cy - int(0.95 * s)),
                  (cx + int(0.45 * s), cy - int(0.45 * s)),
                  (cx - int(0.05 * s), cy - int(0.45 * s))], fill=(250, 250, 250),
                 outline=INK, width=3)
    draw.line([(cx - int(0.55 * s), cy - int(0.45 * s)),
               (cx + int(0.55 * s), cy - int(0.45 * s))], fill=INK, width=6)
    draw.rounded_rectangle([cx - int(0.62 * s), cy - int(0.45 * s),
                            cx + int(0.62 * s), cy + int(0.6 * s)],
                           radius=8, fill=BLUE, outline=(20, 40, 110), width=3)
    draw.line([(cx - int(0.35 * s), cy + int(0.05 * s)),
               (cx - int(0.1 * s), cy + int(0.3 * s)),
               (cx + int(0.4 * s), cy - int(0.25 * s))],
              fill=(255, 255, 255), width=7)


def icon_chart(draw, cx, cy, s):
    bars = [0.35, 0.55, 0.45, 0.75, 1.0]
    bw = int(0.28 * s)
    for i, h in enumerate(bars):
        x0 = cx - s + i * int(0.42 * s)
        y0 = cy + int(0.6 * s) - int(h * s)
        draw.rectangle([x0, y0, x0 + bw, cy + int(0.6 * s)], fill=GREEN)
    draw.line([(cx - s, cy + int(0.75 * s)), (cx + s, cy - int(0.75 * s))],
              fill=RED, width=6)
    draw.polygon([(cx + s, cy - int(0.75 * s)),
                  (cx + int(0.62 * s), cy - int(0.72 * s)),
                  (cx + int(0.95 * s), cy - int(0.38 * s))], fill=RED)


def icon_wheat(draw, cx, cy, s):
    draw.line([(cx, cy + int(0.7 * s)), (cx, cy - int(0.7 * s))],
              fill=(150, 110, 40), width=6)
    for i in range(4):
        gy = cy - int(0.55 * s) + i * int(0.32 * s)
        draw.ellipse([cx - int(0.34 * s), gy, cx - int(0.06 * s), gy + int(0.22 * s)],
                     fill=GOLD, outline=(150, 110, 40))
        draw.ellipse([cx + int(0.06 * s), gy, cx + int(0.34 * s), gy + int(0.22 * s)],
                     fill=GOLD, outline=(150, 110, 40))
    draw.ellipse([cx - int(0.14 * s), cy - int(0.78 * s),
                  cx + int(0.14 * s), cy - int(0.5 * s)],
                 fill=GOLD, outline=(150, 110, 40))


# ---------------------------------------------------------------- page
def story_cell(draw, x, y, w, kick, head, deck, icon, f_kick, f_h, f_b):
    """Draw one grid story; return its height."""
    d = draw
    d.text((x, y), kick, font=f_kick, fill=RED)
    tw = w - 132
    hl = wrap(d, head, f_h, tw)
    y2 = text_block(d, x, y + 30, hl, f_h, leading=32)
    bl = wrap(d, deck, f_b, tw)
    y3 = text_block(d, x, y2 + 6, bl, f_b, leading=23)
    icon(d, x + w - 64, y + 78, 46)
    return max(y3, y + 30 + len(hl) * 32 + 6 + len(bl) * 23, y + 150) - y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead
    f_mast = font(SERIF_B, 96)
    title = "THE WORLD"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 6), title, font=f_mast, fill=INK)
    f_tag = font(SANS_B, 24)
    tag = "O N E   D A Y   ·   O N E   P A G E"
    tw = d.textlength(tag, font=f_tag)
    d.text(((W - tw) / 2, 112), tag, font=f_tag, fill=RED)
    rule(d, 24, 148, W - 24, 3)

    # --- date strip
    d.rectangle([0, 156, W, 204], fill=INK)
    f_date = font(SANS_B, 30)
    d.text((24, 164), "FRIDAY, 27 NOVEMBER 2026", font=f_date, fill=(255, 255, 255))
    f_right = font(SANS_B, 22)
    rt = "THE DAY IN FULL"
    d.text((W - 24 - d.textlength(rt, font=f_right), 170), rt,
           font=f_right, fill=GOLD)

    y = 222
    f_kick = font(SANS_B, 21)

    # --- lead story: EU
    d.text((24, y), "EUROPE  ·  BRUSSELS", font=f_kick, fill=RED)
    f_lead = font(SERIF_B, 40)
    lead_head = "EU summit ends with no deal on budget or Ukraine loan"
    hl = wrap(d, lead_head, f_lead, 720)
    y = text_block(d, 24, y + 30, hl, f_lead, leading=48)
    f_deck = font(SANS, 20)
    lead_deck = ("After 12+ hours of talks, 24 of 27 states backed a €45bn loan for "
                 "Kyiv — but no deal on how to pay for it. Next try: 17–18 December.")
    y = text_block(d, 24, y + 8, wrap(d, lead_deck, f_deck, 740), f_deck, leading=26)
    icon_eu_stars(d, 898, 296, 76)
    y += 14
    rule(d, 24, y, W - 24, 3)
    y += 16

    # --- 2x2 story grid
    f_h = font(SERIF_B, 27)
    f_b = font(SANS, 18)
    stories = [
        ("THE GULF  ·  KUWAIT", "Kuwait summons Iran envoy over drone strike",
         "Two Italian technicians were killed at a Kuwaiti air-defence site. "
         "Tankers burned in Hormuz; oil neared $98.",
         icon_oil_drop),
        ("UKRAINE  ·  KYIV", "Russia fires 155 drones at Ukraine overnight",
         "Air defences downed 110, but 27 sites were hit and one man died. "
         "Zelensky warned a new mass strike is coming.",
         icon_drone),
        ("UNITED STATES  ·  NEW YORK", "Thanksgiving storm grounds the US holiday",
         "Macy's parade postponed, a first in 100 years; 400 flights "
         "cancelled, 400,000+ homes without power.",
         icon_storm),
        ("NEW ZEALAND  ·  WELLINGTON", "Deadlocked vote makes a newcomer kingmaker",
         "Luxon's coalition won 65 of 130 seats, one short. The seven-seat "
         "Opportunity Party now decides the government.",
         icon_ballot),
    ]
    cw = 488
    for row in range(2):
        hs = []
        for col in range(2):
            i = row * 2 + col
            kick, head, deck, icon = stories[i]
            x = 24 + col * cw
            hs.append(story_cell(d, x, y, cw, kick, head, deck, icon,
                                 f_kick, f_h, f_b))
        d.line([(24 + cw - 12, y + 4), (24 + cw - 12, y + max(hs) - 8)],
               fill=GREY, width=1)
        y += max(hs) + 10
        if row == 0:
            rule(d, 24, y, W - 24, 1, GREY)
            y += 12

    # --- mini stories: China markets + UN hunger
    rule(d, 24, y, W - 24, 3)
    y += 12
    f_mh = font(SERIF_B, 23)
    f_mb = font(SANS, 17)
    minis = [
        ("CHINA  ·  SHANGHAI", "Stocks jump most in two years",
         "Shanghai +3.7%, CSI 300 +4.2% after Beijing promised state "
         "investors a bigger role.", icon_chart),
        ("THE WORLD  ·  UNITED NATIONS", "Hunger to worsen in 16 hotspots",
         "Famine risk in Sudan and South Sudan as conflict and El Niño "
         "drive the crisis.", icon_wheat),
    ]
    mh = 0
    for i, (kick, head, deck, icon) in enumerate(minis):
        x = 24 + i * 500
        d.text((x, y), kick, font=f_kick, fill=RED)
        d.text((x, y + 30), head, font=f_mh, fill=INK)
        y2 = text_block(d, x, y + 62,
                        wrap(d, deck, f_mb, 400), f_mb, leading=21)
        icon(d, x + 448, y + 52, 40)
        mh = max(mh, y2 - y)
        if i == 0:
            d.line([(x + 488, y + 4), (x + 488, y + 108)], fill=GREY, width=1)
    y += mh + 12

    # --- ticker (black band to the bottom edge)
    print("y before ticker:", y, "page height:", H)
    d.rectangle([0, y, W, H], fill=INK)
    f_tick = font(SANS_B, 20)
    d.text((24, y + 10), "ALSO ON FRIDAY:", font=f_tick, fill=GOLD)
    f_t = font(SANS, 18)
    tick = ("Spain ends campaigning before Sunday's snap election  ·  "
            "Karachi collapse toll 7, 14 missing  ·  "
            "Ebola passes 12,000 cases in DR Congo  ·  "
            "Duterte trial opens at the ICC on Monday")
    text_block(d, 24, y + 38, wrap(d, tick, f_t, W - 48), f_t,
               fill=(255, 255, 255), leading=23)
    print("final content bottom:", y, "page height:", H)
    return img


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    im = main()
    im.save(out, "PNG", optimize=True)
    print(out, im.size)
