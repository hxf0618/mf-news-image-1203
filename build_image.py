#!/usr/bin/env python3
"""Compose the 3 December 2026 world-news front page (1024x1024).

Layout, following the previous days' front pages: a navy masthead with the
date, then six captioned panels in a 2x3 grid. Four panels are photographic
images generated in this session; two (India, Sudan) are flat illustrations
drawn here with PIL so the page stays consistent without AI faces of real
people anywhere. Text is set with PIL (DejaVu Sans) so no glyph is garbled.

Run:  python3 build_image.py   -> writes entry.png (JPEG bytes) next to it.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PANELS = os.path.join(HERE, "panels")

W, H = 1024, 1024
HEADER_H = 100
ROW_H = (H - HEADER_H) // 3          # 308
PHOTO_H = 184
CAPTION_H = ROW_H - PHOTO_H          # 124
COL_W = W // 2                       # 512

NAVY = (22, 35, 63)
GOLD = (245, 179, 1)
IVORY = (247, 243, 234)
INK = (18, 18, 18)
RED = (192, 57, 43)
SUB = (74, 74, 74)
DIVIDER = (30, 30, 30)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_one_line(draw, text, fnt_path, size, width, minimum=19):
    """Largest font size (>= minimum) at which `text` fits on one line."""
    while size > minimum:
        fnt = font(fnt_path, size)
        if draw.textlength(text, font=fnt) <= width:
            return fnt
        size -= 1
    return font(fnt_path, minimum)


def cover_crop(img, tw, th):
    """Centre-crop `img` to the target aspect, then resize to tw x th."""
    sw, sh = img.size
    target = tw / th
    if sw / sh > target:
        nw = int(sh * target)
        x0 = (sw - nw) // 2
        img = img.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / target)
        y0 = (sh - nh) // 2
        img = img.crop((0, y0, sw, y0 + nh))
    return img.resize((tw, th), Image.LANCZOS)


def photo_panel(name):
    path = os.path.join(PANELS, name)
    img = Image.open(path).convert("RGB")
    return cover_crop(img, COL_W, PHOTO_H)


def gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px_col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(w):
            px[x, y] = px_col
    return img


def india_panel():
    """Flat illustration: New Parliament House, New Delhi, under a pale sky."""
    img = gradient(COL_W, PHOTO_H, (253, 238, 205), (233, 196, 138))
    d = ImageDraw.Draw(img)
    # sun
    d.ellipse([COL_W - 92, 16, COL_W - 36, 72], fill=(255, 214, 120))
    # flagpole + small Indian flag, left
    d.rectangle([58, 30, 62, PHOTO_H], fill=(60, 60, 60))
    d.rectangle([62, 30, 108, 42], fill=(255, 153, 51))
    d.rectangle([62, 42, 108, 54], fill=(255, 255, 255))
    d.rectangle([62, 54, 108, 66], fill=(19, 136, 8))
    d.ellipse([80, 44, 90, 52], outline=(0, 0, 128), width=2)
    # parliament facade: flat-topped triangle (trapezoid), sandstone
    top_y, base_y = 62, 158
    left_top, right_top = 176, COL_W - 176
    left_base, right_base = 92, COL_W - 92

    def edge(y):
        t = (y - top_y) / (base_y - top_y)
        return (left_top + (left_base - left_top) * t,
                right_top + (right_base - right_top) * t)

    d.polygon([(left_top, top_y), (right_top, top_y),
               (right_base, base_y), (left_base, base_y)],
              fill=(201, 160, 106))
    d.polygon([(left_top, top_y), (right_top, top_y),
               (right_base, base_y), (left_base, base_y)],
              outline=(120, 84, 48), width=3)
    # colonnade: vertical columns, kept inside the slanted edges
    for x in range(140, COL_W - 140, 32):
        lx, rx = edge(104)
        if lx + 6 <= x <= rx - 18:
            d.rectangle([x, 104, x + 12, base_y], fill=(232, 205, 158))
    # rows of windows, kept inside the slanted edges
    for yy in (74, 90):
        lx, rx = edge(yy)
        for x in range(int(lx) + 10, int(rx) - 22, 28):
            d.rectangle([x, yy, x + 14, yy + 9], fill=(90, 60, 30))
    # plinth + ground
    d.rectangle([72, base_y, COL_W - 72, base_y + 10], fill=(146, 104, 60))
    d.rectangle([0, base_y + 10, COL_W, PHOTO_H], fill=(104, 82, 52))
    return img


def sudan_panel():
    """Flat illustration: Khartoum on the Nile at sunset."""
    img = gradient(COL_W, PHOTO_H, (64, 48, 96), (214, 110, 60))
    d = ImageDraw.Draw(img)
    # low sun, fully visible in the upper-left sky
    d.ellipse([96, 22, 156, 82], fill=(255, 190, 90))
    # birds, high in the sky
    for x, y in [(300, 34), (336, 24), (392, 40)]:
        d.arc([x, y, x + 16, y + 9], 200, 340, fill=(30, 20, 40), width=2)
        d.arc([x + 14, y, x + 30, y + 9], 200, 340, fill=(30, 20, 40), width=2)
    # distant skyline
    for x, w, h in [(0, 60, 42), (55, 44, 58), (95, 70, 36), (160, 52, 62),
                    (208, 60, 44), (264, 46, 56), (306, 72, 38), (374, 50, 60),
                    (420, 58, 40), (474, 38, 52)]:
        d.rectangle([x, 132 - h, x + w, 132], fill=(58, 38, 66))
    # two minarets
    for x in (150, 330):
        d.rectangle([x, 66, x + 10, 132], fill=(58, 38, 66))
        d.polygon([(x - 2, 66), (x + 12, 66), (x + 5, 48)], fill=(58, 38, 66))
    # river band with light
    d.rectangle([0, 132, COL_W, PHOTO_H], fill=(38, 64, 110))
    d.rectangle([0, 132, COL_W, 136], fill=(255, 190, 90))
    for x in range(20, COL_W, 64):
        d.line([x, 152, x + 34, 152], fill=(120, 150, 200), width=2)
        d.line([x + 12, 168, x + 46, 168], fill=(120, 150, 200), width=2)
    return img


STORIES = [
    # (kicker, headline, subtext, photo file or "draw:india"/"draw:sudan")
    ("CHINA",
     "Kim meets Xi in Beijing",
     "First state visit in 15 years; leaders agree to tighten ties.",
     "media-generation-panel-china-0-5900a808-b465-485b-80a2-bd6f71ae6fea.webp"),
    ("UNITED STATES",
     "Senate passes Epstein files bill",
     "States and victims could sue for the files; bill now goes to Trump.",
     "media-generation-panel-usa-0-895b8369-f002-4b7c-8413-5618448d9b98.webp"),
    ("SYRIA",
     "Trump clears US military aid to Syria",
     "Latest step toward normalising ties with Damascus.",
     "media-generation-panel-syria-0-458ff769-b48a-4a90-afc2-708bc262e370.webp"),
    ("INDIA",
     "Parliament votes to grow to 850 seats",
     "Delimitation and women's quota bills pass; a third of seats reserved for women.",
     "draw:india"),
    ("CALIFORNIA",
     "Storms flood Southern California",
     "Extreme rain brings floods and mudslides; Los Angeles on alert.",
     "media-generation-panel-california-0-24c840dd-5348-4b36-92a5-3f16642ad197.webp"),
    ("SUDAN",
     "UAE quits Sudan peace group",
     "Efforts to end the war falter as a key mediator walks out.",
     "draw:sudan"),
]


def draw_panel(page, col, row, story):
    kicker, headline, subtext, src = story
    x0 = col * COL_W
    y0 = HEADER_H + row * ROW_H
    if src.startswith("draw:"):
        art = india_panel() if src == "draw:india" else sudan_panel()
    else:
        art = photo_panel(src)
    page.paste(art, (x0, y0))

    cap_y = y0 + PHOTO_H
    d = ImageDraw.Draw(page)
    d.rectangle([x0, cap_y, x0 + COL_W, cap_y + CAPTION_H], fill=IVORY)
    tx = x0 + 16
    tw = COL_W - 32
    cy = cap_y + 9
    d.text((tx, cy), kicker, font=font(FONT_B, 16), fill=RED)
    cy += 22
    hfnt = fit_one_line(d, headline, FONT_B, 26, tw)
    d.text((tx, cy), headline, font=hfnt, fill=INK)
    cy += 32
    for line in wrap(d, subtext, font(FONT, 17), tw)[:2]:
        d.text((tx, cy), line, font=font(FONT, 17), fill=SUB)
        cy += 21


def main():
    page = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(page)
    # masthead
    d.rectangle([0, 0, W, HEADER_H], fill=NAVY)
    d.text((24, 10), "3 DECEMBER 2026", font=font(FONT_B, 56), fill=(255, 255, 255))
    d.text((26, 70), "WORLD NEWS IN ONE IMAGE  ·  THURSDAY",
           font=font(FONT_B, 21), fill=GOLD)
    d.rectangle([0, HEADER_H - 4, W, HEADER_H], fill=GOLD)

    for i, story in enumerate(STORIES):
        draw_panel(page, i % 2, i // 2, story)

    # dividers between rows and columns
    for r in (1, 2):
        y = HEADER_H + r * ROW_H
        d.line([0, y, W, y], fill=DIVIDER, width=2)
    d.line([COL_W, HEADER_H, COL_W, H], fill=DIVIDER, width=2)

    out = os.path.join(HERE, "entry.png")
    page.save(out, "JPEG", quality=88, optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out}: {size} bytes, {W}x{H}")
    assert size <= 1048576, "entry.png exceeds 1 MiB"


if __name__ == "__main__":
    main()
