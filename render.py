#!/usr/bin/env python3
"""Render the 4 December 2026 world-news front page to entry.png.

Draws a newspaper-style summary image (1024x1024, PNG) entirely in code
with Pillow: masthead, one lead story and six more stories in a grid, plus
an "also today" footer strip. All story text is embedded below, researched
from news reported on 4 December 2026 (KCNA, Reuters, AP, WSJ, BBC).
No network access is needed; run:  python3 render.py [output_path]
"""
import os
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")

PAPER = (250, 246, 236)      # warm newsprint
INK = (22, 24, 32)           # near-black
NAVY = (18, 38, 74)          # masthead band
GOLD = (198, 148, 42)        # rule / accents
RED = (178, 34, 34)          # kicker red
GREY = (92, 92, 100)
CARD = (255, 255, 255)
LINE = (200, 192, 176)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word-wrap returning list of lines fitting `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, xy, text, fnt, width, fill, spacing=4, max_lines=None):
    x, y = xy
    lines = wrap(draw, text, fnt, width)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


# ---------------------------------------------------------------- icons
# Small flat pictograms, one per story, drawn with plain shapes.

def icon_train(d, x, y, s, c):
    # locomotive front + carriages on a track
    d.rectangle([x, y + s * 0.30, x + s, y + s * 0.72], fill=c)
    d.rectangle([x + s * 0.08, y + s * 0.08, x + s * 0.92, y + s * 0.34], fill=c)
    d.rectangle([x + s * 0.16, y + s * 0.16, x + s * 0.42, y + s * 0.30], fill=PAPER)
    d.rectangle([x + s * 0.58, y + s * 0.16, x + s * 0.84, y + s * 0.30], fill=PAPER)
    d.ellipse([x + s * 0.16, y + s * 0.72, x + s * 0.34, y + s * 0.90], fill=c)
    d.ellipse([x + s * 0.66, y + s * 0.72, x + s * 0.84, y + s * 0.90], fill=c)
    d.rectangle([x, y + s * 0.94, x + s, y + s], fill=c)


def icon_chip(d, x, y, s, c):
    d.rectangle([x + s * 0.22, y + s * 0.22, x + s * 0.78, y + s * 0.78],
                fill=c)
    d.rectangle([x + s * 0.38, y + s * 0.38, x + s * 0.62, y + s * 0.62],
                fill=PAPER)
    for i in range(3):
        t = s * (0.30 + i * 0.20)
        d.rectangle([x + t, y, x + t + s * 0.06, y + s * 0.22], fill=c)
        d.rectangle([x + t, y + s * 0.78, x + t + s * 0.06, y + s], fill=c)
        d.rectangle([x, y + t, x + s * 0.22, y + t + s * 0.06], fill=c)
        d.rectangle([x + s * 0.78, y + t, x + s, y + t + s * 0.06], fill=c)


def icon_shield(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y), (x + s, y + s * 0.22), (x + s * 0.92, y + s * 0.68),
               (x + s * 0.5, y + s), (x + s * 0.08, y + s * 0.68),
               (x, y + s * 0.22)], fill=c)
    d.polygon([(x + s * 0.5, y + s * 0.18), (x + s * 0.82, y + s * 0.32),
               (x + s * 0.76, y + s * 0.62), (x + s * 0.5, y + s * 0.82),
               (x + s * 0.24, y + s * 0.62), (x + s * 0.18, y + s * 0.32)],
              fill=PAPER)


def icon_tent(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y + s * 0.08), (x + s, y + s * 0.85),
               (x, y + s * 0.85)], fill=c)
    d.polygon([(x + s * 0.5, y + s * 0.48), (x + s * 0.72, y + s * 0.85),
               (x + s * 0.28, y + s * 0.85)], fill=PAPER)
    d.rectangle([x, y + s * 0.90, x + s, y + s], fill=c)


def icon_chat(d, x, y, s, c):
    # speech bubble for diplomacy / talks
    d.rounded_rectangle([x, y + s * 0.05, x + s, y + s * 0.72], radius=int(s * 0.12), fill=c)
    d.polygon([(x + s * 0.20, y + s * 0.68), (x + s * 0.12, y + s * 0.95),
               (x + s * 0.42, y + s * 0.68)], fill=c)
    for i in range(3):
        yy = y + s * (0.22 + i * 0.17)
        d.rectangle([x + s * 0.18, yy, x + s * 0.82, yy + s * 0.07], fill=PAPER)


def icon_flame(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y), (x + s * 0.85, y + s * 0.45),
               (x + s * 0.95, y + s * 0.75), (x + s * 0.5, y + s),
               (x + s * 0.05, y + s * 0.75), (x + s * 0.15, y + s * 0.45)],
              fill=c)
    d.ellipse([x + s * 0.36, y + s * 0.48, x + s * 0.64, y + s * 0.82],
              fill=(232, 196, 106))


def icon_sun(d, x, y, s, c):
    d.ellipse([x + s * 0.25, y + s * 0.25, x + s * 0.75, y + s * 0.75], fill=c)
    for i in range(8):
        a = i * 3.14159 / 4
        x1 = x + s * 0.5 + 0.42 * s * __import__("math").cos(a)
        y1 = y + s * 0.5 + 0.42 * s * __import__("math").sin(a)
        x2 = x + s * 0.5 + 0.52 * s * __import__("math").cos(a)
        y2 = y + s * 0.5 + 0.52 * s * __import__("math").sin(a)
        d.line([(x1, y1), (x2, y2)], fill=c, width=5)


def icon_coin(d, x, y, s, c):
    d.ellipse([x, y, x + s, y + s], fill=c)
    d.ellipse([x + s * 0.12, y + s * 0.12, x + s * 0.88, y + s * 0.88],
              outline=PAPER, width=4)
    f = font(SANS_B, int(s * 0.52))
    d.text((x + s * 0.5, y + s * 0.5), "B", font=f, fill=PAPER, anchor="mm")


ICONS = {"train": icon_train, "chip": icon_chip, "shield": icon_shield,
         "tent": icon_tent, "chat": icon_chat, "flame": icon_flame,
         "sun": icon_sun, "coin": icon_coin}

# ---------------------------------------------------------------- stories

LEAD = {
    "kicker": "ASIA  •  LEAD STORY",
    "headline": "KIM HEADS HOME AFTER CHINA STATE VISIT",
    "body": ("North Korea's Kim Jong Un returns to Pyongyang by special train "
             "after three days with Xi Jinping in Beijing and Tianjin — his "
             "first state visit to China in 15 years, a rare show of closeness."),
    "icon": "train",
}

STORIES = [
    {"kicker": "TECH", "icon": "chip", "color": NAVY,
     "headline": "NVIDIA CHIPS 'SMUGGLED INTO CHINA', CEO TELLS SENATE",
     "body": "Jensen Huang tells US senators computers with Nvidia chips "
             "are being smuggled into China."},
    {"kicker": "EUROPE", "icon": "shield", "color": (26, 84, 44),
     "headline": "GERMANY SENDS MORE MISSILES TO UKRAINE",
     "body": "Berlin pledges extra IRIS-T air-defence missiles after strikes "
             "damaged its Kyiv embassy."},
    {"kicker": "MIDDLE EAST", "icon": "tent", "color": (122, 74, 12),
     "headline": "500 TROOPS FOR GAZA IN 60 DAYS",
     "body": "The US-led force will send its first 500 troops to Gaza to "
             "support demilitarisation, its commander says."},
    {"kicker": "DIPLOMACY", "icon": "chat", "color": (90, 40, 110),
     "headline": "RUBIO: RUSSIA 'NOT SERIOUS' ON PEACE",
     "body": "US Secretary of State tells NATO allies Moscow is not really "
             "negotiating an end to the war."},
    {"kicker": "UKRAINE", "icon": "flame", "color": RED,
     "headline": "KYIV MALL STRIKE KILLS FOUR",
     "body": "A Russian strike on a Kyiv shopping centre kills four, after "
             "days of deadly attacks on the capital."},
    {"kicker": "CLIMATE", "icon": "sun", "color": (176, 96, 0),
     "headline": "RECORD EL NIÑO TO LAST INTO 2027",
     "body": "Strongest El Niño since 1950 will persist into 2027, the UN "
             "weather agency warns."},
    {"kicker": "MARKETS", "icon": "coin", "color": (150, 96, 0),
     "headline": "BITCOIN SLIDES TOWARD $50,000",
     "body": "Bitcoin falls about 14% as US security agencies and tech firms "
             "urge quantum-safe encryption."},
]

ALSO = ("ALSO TODAY:  Norway ousts its Nobel chair  •  "
        "5.5 quake in Turkey  •  "
        "UN seeks $2.8bn for Horn of Africa")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.rectangle([0, 148, W, 154], fill=GOLD)
    f_title = font(SERIF_B, 58)
    d.text((W // 2, 62), "THE WORLD IN ONE DAY", font=f_title,
           fill=(255, 255, 255), anchor="mm")
    f_date = font(SANS_B, 26)
    d.text((W // 2, 118), "FRIDAY, 4 DECEMBER 2026", font=f_date,
           fill=(232, 196, 106), anchor="mm")

    # ---- lead story ----
    y = 172
    f_kick = font(SANS_B, 20)
    f_lead_head = font(SANS_B, 44)
    f_lead_body = font(SANS, 24)
    d.text((36, y), LEAD["kicker"], font=f_kick, fill=RED)
    y += 30
    y = draw_wrapped(d, (36, y), LEAD["headline"], f_lead_head, 640, INK, 2)
    y += 8
    y = draw_wrapped(d, (36, y), LEAD["body"], f_lead_body, 640, (52, 52, 60), 5)
    # lead pictogram panel, right side
    d.rectangle([712, 172, 988, 400], fill=CARD, outline=LINE, width=2)
    icon_train(d, 772, 196, 160, NAVY)
    f_cap = font(SANS, 19)
    d.text((850, 380), "Kim's special train", font=f_cap, fill=GREY, anchor="mm")
    lead_bottom = max(y, 400) + 14
    d.line([(36, lead_bottom), (988, lead_bottom)], fill=LINE, width=2)

    # ---- grid of seven stories: 2 columns x 4 rows (last row has 1 card
    # ---- spanning full width? No: 7 cards -> 4 rows: 2+2+2+1, last card wide)
    grid_y = lead_bottom + 16
    cols, rows = 2, 4
    gw, gh = 466, 106
    gx0, gy0 = 36, grid_y
    gap_x, gap_y = 24, 12
    for i, st in enumerate(STORIES):
        r, c = divmod(i, cols)
        x = gx0 + c * (gw + gap_x)
        yy = gy0 + r * (gh + gap_y)
        wide = (i == len(STORIES) - 1)  # last card spans both columns
        w = gw * 2 + gap_x if wide else gw
        d.rectangle([x, yy, x + w, yy + gh], fill=CARD, outline=LINE, width=2)
        d.rectangle([x, yy, x + 6, yy + gh], fill=st["color"])
        ICONS[st["icon"]](d, x + 18, yy + 16, 52, st["color"])
        tx = x + 84
        d.text((tx, yy + 10), st["kicker"], font=font(SANS_B, 16),
               fill=st["color"])
        y2 = draw_wrapped(d, (tx, yy + 29), st["headline"],
                          font(SANS_B, 19), w - 100, INK, 1, max_lines=2)
        draw_wrapped(d, (tx, y2 + 1), st["body"], font(SANS, 14),
                     w - 100, (64, 64, 72), 2, max_lines=2)

    grid_bottom = gy0 + rows * gh + (rows - 1) * gap_y

    # ---- footer strip (single line) + source credit below it ----
    fy = grid_bottom + 14
    d.rectangle([0, fy, W, fy + 48], fill=NAVY)
    # shrink the footer line until it fits the canvas width
    f_size = 16
    f_also = font(SANS_B, f_size)
    while d.textlength(ALSO, font=f_also) > W - 48 and f_size > 10:
        f_size -= 1
        f_also = font(SANS_B, f_size)
    d.text((W // 2, fy + 24), ALSO, font=f_also, fill=(255, 255, 255),
           anchor="mm")
    d.text((W // 2, fy + 48 + 14),
           "Drawn from reports of 4 December 2026  •  KCNA / Reuters / AP / WSJ / BBC",
           font=font(SANS, 15), fill=GREY, anchor="mm")

    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out}: {W}x{H} PNG, {size} bytes")
    assert size <= 1048576, "over the 1 MiB gate limit"


if __name__ == "__main__":
    main()
