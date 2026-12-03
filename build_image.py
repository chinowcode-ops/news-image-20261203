#!/usr/bin/env python3
"""Draw the news image for 3 December 2026 (1024x1024 PNG).

Five verified stories of Thursday 3 December 2026, researched from wire
reports (Reuters world summary, plus corroborating outlets), plus two
smaller items in a bottom strip. The image is drawn with PIL only and
written to news.png next to this script; main.py copies it to the
grader's output directory.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)      # newsprint cream
INK = (24, 24, 24)
NAVY = (18, 40, 75)
GOLD = (217, 164, 65)
GRAY = (74, 74, 74)
LINE = (200, 192, 175)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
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


def star_points(cx, cy, r_out, r_in, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_icon(draw, kind, box, color):
    """Draw a simple white glyph inside a colored chip. box=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = min(x1 - x0, y1 - y0)
    if kind == "dollar":
        f = font(SANS_B, int(w * 0.62))
        t = "$"
        tw = draw.textlength(t, font=f)
        th = f.getbbox(t)[3]
        draw.text((cx - tw / 2, cy - th / 2 - 4), t, font=f, fill=(255, 255, 255))
    elif kind == "star":
        draw.polygon(star_points(cx, cy, w * 0.38, w * 0.16), fill=(255, 255, 255))
    elif kind == "satellite":
        # body + two solar panels + antenna
        bw, bh = w * 0.20, w * 0.20
        draw.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                       fill=(255, 255, 255))
        draw.rectangle([cx - w * 0.44, cy - bh * 0.62, cx - bw / 2 - 4, cy + bh * 0.62],
                       outline=(255, 255, 255), width=4)
        draw.rectangle([cx + bw / 2 + 4, cy - bh * 0.62, cx + w * 0.44, cy + bh * 0.62],
                       outline=(255, 255, 255), width=4)
        draw.line([cx + bw / 2, cy - bh / 2, cx + w * 0.30, cy - w * 0.34],
                  fill=(255, 255, 255), width=4)
        draw.ellipse([cx + w * 0.26, cy - w * 0.38, cx + w * 0.34, cy - w * 0.30],
                     fill=(255, 255, 255))
    elif kind == "burst":
        draw.polygon(star_points(cx, cy, w * 0.40, w * 0.14, n=8, rot=-90),
                     fill=(255, 255, 255))
    elif kind == "drop":
        # teardrop: circle + triangle top
        r = w * 0.26
        draw.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 1.15], fill=(255, 255, 255))
        draw.polygon([(cx - r * 0.92, cy - r * 0.15), (cx + r * 0.92, cy - r * 0.15),
                      (cx, cy - w * 0.42)], fill=(255, 255, 255))


STORIES = [
    dict(icon="dollar", chip=(176, 134, 11),
         head="Warren Buffett dies at 96",
         sub="Berkshire Hathaway chief, the \u201cOracle of Omaha\u201d, mourned by world leaders"),
    dict(icon="star", chip=(176, 42, 48),
         head="Kim Jong Un makes first state visit to Beijing",
         sub="North Korea\u2019s leader meets Xi Jinping; the two pledge closer ties"),
    dict(icon="satellite", chip=(51, 71, 94),
         head="China tested a new space weapon, Pentagon says",
         sub="October low-Earth-orbit test reported by Reuters, citing US officials"),
    dict(icon="burst", chip=(198, 90, 30),
         head="Deadly Russian strikes hit Kyiv; 25 killed",
         sub="German embassy damaged; Rubio warns the war could spill over"),
    dict(icon="drop", chip=(15, 107, 92),
         head="Oil tops $96 as Hormuz tankers hit a sea mine",
         sub="Tanker struck in the strait; shipping fears push crude higher"),
]

STRIP = [
    ("Michael Caine dies at 93", "Two-time Oscar winner; tributes pour in"),
    ("Israel razes six settler outposts", "Rare West Bank crackdown"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 148], fill=NAVY)
    f_title = font(SERIF_B, 62)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 18), title, font=f_title, fill=(255, 255, 255))
    f_date = font(SANS_B, 27)
    date = "T H U R S D A Y   \u2014   3  D E C E M B E R  2 0 2 6"
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 96), date, font=f_date, fill=GOLD)
    d.rectangle([0, 148, W, 154], fill=GOLD)

    # ---- five main stories ----
    f_head = font(SERIF_B, 37)
    f_sub = font(SANS, 23)
    top, row_h = 166, 142
    for i, s in enumerate(STORIES):
        y = top + i * row_h
        # chip
        d.rounded_rectangle([24, y, 142, y + 118], radius=14, fill=s["chip"])
        draw_icon(d, s["icon"], (24, y, 142, y + 118), s["chip"])
        # headline (max 2 lines) + sub (max 2 lines)
        tx = 164
        max_w = W - tx - 24
        lines = wrap(d, s["head"], f_head, max_w)[:2]
        ly = y + 6
        for ln in lines:
            d.text((tx, ly), ln, font=f_head, fill=INK)
            ly += 44
        sub_lines = wrap(d, s["sub"], f_sub, max_w)[:2]
        for ln in sub_lines:
            d.text((tx, ly + 2), ln, font=f_sub, fill=GRAY)
            ly += 29
        if i < len(STORIES) - 1:
            d.line([24, y + row_h - 8, W - 24, y + row_h - 8], fill=LINE, width=2)

    # ---- bottom strip: two smaller items ----
    strip_y = top + 5 * row_h + 4  # 880
    d.rectangle([0, strip_y, W, strip_y + 84], fill=(233, 227, 212))
    d.line([0, strip_y, W, strip_y], fill=LINE, width=2)
    d.line([W // 2, strip_y + 10, W // 2, strip_y + 74], fill=LINE, width=2)
    f_shead = font(SANS_B, 25)
    f_ssub = font(SANS, 20)
    for j, (h, s) in enumerate(STRIP):
        x = 24 + j * (W // 2)
        d.ellipse([x, strip_y + 16, x + 14, strip_y + 30], fill=NAVY)
        d.text((x + 24, strip_y + 10), h, font=f_shead, fill=INK)
        d.text((x + 24, strip_y + 42), s, font=f_ssub, fill=GRAY)

    # ---- footer ----
    f_foot = font(SANS, 18)
    foot = "Compiled from wire reports  \u2022  Thursday 3 December 2026"
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 982), foot, font=f_foot, fill=GRAY)

    img.save("news.png", optimize=True)
    print("saved news.png")


if __name__ == "__main__":
    main()
