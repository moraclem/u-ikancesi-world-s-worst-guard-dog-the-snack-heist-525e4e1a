#!/usr/bin/env python3
"""A very proud guard dog helpfully tips the cookie jar for a raccoon.

Deterministic painterly illustration rendered with Pillow only.
Writes a 1024x1024 PNG to /output/entry.png. No text appears in the art.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
rng = random.Random(52504)

# Palette: warm golden dog against a muted teal kitchen.
TEAL_D = (38, 92, 96)
TEAL = (74, 138, 138)
TEAL_L = (150, 196, 188)
CREAM = (246, 231, 199)
CREAM_D = (226, 199, 154)
WOOD = (146, 92, 54)
WOOD_D = (104, 62, 36)
WOOD_L = (190, 132, 80)
GOLD = (238, 168, 62)
GOLD_L = (252, 205, 110)
GOLD_D = (196, 116, 36)
CREAM_FUR = (255, 238, 200)
BROWN = (92, 54, 30)
PINK = (244, 120, 140)
RED = (198, 52, 52)
GREY = (104, 110, 118)
GREY_D = (58, 62, 70)
GREY_L = (178, 184, 190)
BLACK = (30, 28, 30)
COOKIE = (205, 138, 70)
COOKIE_D = (150, 90, 42)
CHOC = (74, 42, 24)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ellipse(d, box, fill, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def thick_line(d, pts, fill, width):
    d.line(pts, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def rotated_ellipse(base, box, angle, fill, outline=None, width=1):
    """Draw an ellipse rotated about its own centre onto base."""
    w = int(box[2] - box[0]) + 8
    h = int(box[3] - box[1]) + 8
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([4, 4, w - 4, h - 4], fill=fill + (255,),
               outline=(outline + (255,)) if outline else None, width=width)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def cookie(d, cx, cy, r, angle=0):
    ellipse(d, [cx - r, cy - r * 0.92, cx + r, cy + r * 0.92], COOKIE, COOKIE_D, 3)
    ellipse(d, [cx - r * 0.82, cy - r * 0.74, cx + r * 0.82, cy + r * 0.74],
            (220, 158, 88))
    local = random.Random(int(cx * 7 + cy * 13 + r))
    for _ in range(7):
        a = local.uniform(0, math.tau)
        rr = local.uniform(0.1, 0.68) * r
        x, y = cx + rr * math.cos(a), cy + rr * 0.9 * math.sin(a)
        s = r * local.uniform(0.10, 0.17)
        ellipse(d, [x - s, y - s, x + s, y + s], CHOC)


def background(img, d):
    # Vertical wall gradient, teal up top warming toward the floor.
    for y in range(H):
        t = y / H
        col = lerp(TEAL, TEAL_L, t * 1.4) if t < 0.62 else lerp(TEAL_L, CREAM_D, (t - 0.62) / 0.38)
        d.line([(0, y), (W, y)], fill=col)
    # Soft window light, upper left.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260, -300, 620, 520], fill=(255, 240, 190, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    # Simple wall cabinets, upper right, kept quiet behind the thief.
    for x0 in (618, 806):
        d.rounded_rectangle([x0, 66, x0 + 168, 300], 14, fill=(58, 116, 116),
                            outline=(34, 80, 82), width=6)
        d.rounded_rectangle([x0 + 20, 88, x0 + 148, 278], 10, outline=(96, 158, 152), width=5)
        ellipse(d, [x0 + 138, 176, x0 + 156, 194], (232, 196, 120))
    # Hanging utensil silhouettes, tiny and out of the gag's way.
    thick_line(d, [(668, 330), (668, 392)], (52, 96, 98), 7)
    ellipse(d, [646, 388, 690, 436], (52, 96, 98))
    thick_line(d, [(726, 330), (726, 400)], (52, 96, 98), 7)
    d.polygon([(706, 400), (746, 400), (736, 448), (716, 448)], fill=(52, 96, 98))
    # Floor boards along the bottom.
    d.rectangle([0, 884, W, H], fill=(168, 116, 72))
    for i in range(9):
        y = 884 + i * 18
        d.line([(0, y), (W, y)], fill=(140, 92, 54), width=3)
    for x in range(40, W, 150):
        d.line([(x, 884), (x - 30, H)], fill=(140, 92, 54), width=3)
    return d


def counter(img, d):
    # Kitchen counter on the right; its top is the raccoon's stage.
    d.rectangle([556, 652, W, H], fill=(96, 128, 124))
    for x0 in (584, 772):
        d.rounded_rectangle([x0, 706, x0 + 164, 952], 12, outline=(62, 98, 94), width=7)
        thick_line(d, [(x0 + 52, 736), (x0 + 112, 736)], (226, 196, 130), 9)
    # Wooden worktop with a lit front edge.
    d.polygon([(540, 622), (W, 622), (W, 664), (556, 664)], fill=WOOD_L)
    d.rectangle([556, 652, W, 676], fill=WOOD)
    d.line([(540, 622), (W, 622)], fill=(226, 170, 104), width=6)
    # Wood grain.
    for i in range(46):
        y = rng.uniform(626, 656)
        x = rng.uniform(560, 940)
        ln = rng.uniform(40, 130)
        d.line([(x, y), (x + ln, y + rng.uniform(-2, 2))],
               fill=rng.choice([WOOD, WOOD_D, (214, 156, 96)]), width=2)
    # A small bowl of fruit far right, one quiet prop only.
    ellipse(d, [938, 596, 1014, 634], (178, 70, 58))
    ellipse(d, [950, 566, 986, 602], (240, 150, 52))
    ellipse(d, [976, 560, 1010, 596], (214, 64, 52))
    return d


def dog(img, d):
    # Wagging tail sweeping out behind, with motion arcs.
    for off, col, wd in ((0, GOLD_D, 54), (-26, GOLD, 40)):
        pts = [(150 + off, 838), (66 + off, 760), (52 + off, 648), (96 + off, 556)]
        thick_line(d, pts, col, wd)
    ellipse(d, [66, 520, 130, 592], GOLD_L)
    for r in (86, 128, 170):
        d.arc([96 - r, 556 - r, 96 + r, 556 + r], 96, 196, fill=(255, 246, 214), width=9)

    # Sitting body: one huge haunch and a proud upright chest.
    ellipse(d, [52, 540, 520, 990], GOLD)
    ellipse(d, [196, 428, 636, 946], GOLD)
    ellipse(d, [268, 500, 586, 920], GOLD_L)          # lit chest
    ellipse(d, [330, 560, 540, 900], CREAM_FUR)       # cream bib
    # Hind paw planted at the base.
    rotated_ellipse(img, [70, 896, 330, 992], -6, GOLD_L, GOLD_D, 5)
    d = ImageDraw.Draw(img)
    for x in (150, 205, 260):
        d.arc([x - 26, 918, x + 26, 972], 200, 340, fill=GOLD_D, width=6)

    # Far front leg straight down like a good boy sitting at attention.
    thick_line(d, [(452, 700), (470, 902)], GOLD, 96)
    rotated_ellipse(img, [396, 884, 574, 972], -4, GOLD_L, GOLD_D, 5)
    d = ImageDraw.Draw(img)
    for x in (462, 512):
        d.arc([x - 24, 902, x + 24, 952], 200, 340, fill=GOLD_D, width=6)

    # Raised near arm reaching up-right to tip the jar for the thief.
    thick_line(d, [(540, 636), (612, 580), (652, 542)], GOLD, 92)
    thick_line(d, [(540, 636), (612, 580), (652, 542)], GOLD_L, 58)

    # Head, enormous and tilted toward the raccoon with pride.
    ellipse(d, [128, 118, 592, 548], GOLD)
    # Floppy ears framing the face.
    rotated_ellipse(img, [96, 168, 268, 520], 14, GOLD_D)
    rotated_ellipse(img, [452, 150, 612, 486], -18, GOLD_D)
    rotated_ellipse(img, [128, 220, 232, 470], 14, (214, 140, 52))
    rotated_ellipse(img, [486, 204, 580, 440], -18, (214, 140, 52))
    d = ImageDraw.Draw(img)
    ellipse(d, [176, 140, 548, 500], GOLD_L)          # lit skull
    # Forehead tuft.
    for dx, dy in ((-40, 0), (0, -18), (42, 2)):
        d.polygon([(340 + dx, 168 + dy), (372 + dx, 96 + dy), (404 + dx, 168 + dy)], fill=GOLD)
    # Cream muzzle, wide with the grin.
    ellipse(d, [238, 330, 566, 556], CREAM_FUR)
    ellipse(d, [286, 356, 520, 520], (255, 246, 222))
    # Nose, big and shiny.
    ellipse(d, [352, 356, 466, 440], (52, 36, 34))
    ellipse(d, [378, 368, 424, 396], (150, 128, 120))
    # Open beaming mouth with the tongue lolling out.
    d.pieslice([300, 420, 516, 580], 8, 172, fill=(122, 52, 48))
    rotated_ellipse(img, [366, 482, 456, 592], 8, PINK, (214, 92, 112), 4)
    d = ImageDraw.Draw(img)
    thick_line(d, [(412, 506), (416, 566)], (214, 92, 112), 6)
    # Eyes squeezed shut in delight; brows up, blush on.
    d.arc([206, 252, 322, 356], 196, 344, fill=BROWN, width=17)
    d.arc([428, 240, 544, 344], 196, 344, fill=BROWN, width=17)
    d.arc([222, 214, 306, 282], 205, 335, fill=GOLD_D, width=11)
    d.arc([444, 202, 528, 270], 205, 335, fill=GOLD_D, width=11)
    ellipse(d, [196, 372, 282, 426], (248, 164, 120))
    ellipse(d, [492, 356, 566, 406], (248, 164, 120))

    # Red collar with a plain round tag (no lettering anywhere).
    d.arc([238, 452, 560, 650], 18, 162, fill=RED, width=34)
    ellipse(d, [466, 574, 522, 630], (246, 202, 84), (196, 148, 40), 5)
    ellipse(d, [483, 591, 505, 613], (255, 230, 150))
    return d


def jar_and_cookies(img, d):
    # The cookie jar, tipped hard toward the raccoon by the dog's paw.
    layer = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    # Glass body, kept compact so the thief stays fully visible beside it.
    ld.rounded_rectangle([70, 74, 194, 232], 28, fill=(214, 238, 240, 110),
                         outline=(110, 162, 170, 255), width=7)
    # Cookies stacked inside, sliding toward the mouth.
    for cx, cy, r in ((112, 196, 34), (158, 184, 32), (126, 150, 34),
                      (162, 124, 30), (120, 104, 28)):
        cookie(ld, cx, cy, r)
    # Rim and a plain red band, deliberately letter-free.
    ld.rounded_rectangle([60, 48, 204, 86], 14, fill=(198, 52, 52, 255))
    ld.rounded_rectangle([60, 48, 204, 66], 9, fill=(226, 96, 88, 255))
    ld.line([(90, 100), (90, 212)], fill=(255, 255, 255, 170), width=10)
    layer = layer.rotate(-38, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (512, 288))
    d = ImageDraw.Draw(img)

    # The dog's paw cupped under the jar, doing the tipping.
    rotated_ellipse(img, [584, 500, 706, 588], -24, GOLD_L, GOLD_D, 6)
    d = ImageDraw.Draw(img)
    for x, y in ((628, 528), (658, 518), (684, 510)):
        d.arc([x - 20, y - 16, x + 20, y + 24], 190, 350, fill=GOLD_D, width=6)
    # Lid popped off, spinning away with motion ticks.
    rotated_ellipse(img, [742, 330, 830, 376], -28, RED, (150, 34, 34), 5)
    d = ImageDraw.Draw(img)
    for x0, y0, x1, y1 in ((730, 324, 704, 300), (764, 312, 752, 280), (802, 314, 806, 280)):
        thick_line(d, [(x0, y0), (x1, y1)], (255, 246, 214), 8)

    # Just three cookies spilling from the jar mouth toward the thief,
    # so the pour reads without burying the raccoon's face.
    for cx, cy, r in ((764, 420, 26), (742, 484, 25), (706, 546, 26)):
        cookie(d, cx, cy, r)
    # Landed cookies and a crumb trail across the worktop.
    for cx, cy, r in ((664, 618, 28), (606, 624, 24), (726, 622, 22)):
        cookie(d, cx, cy, r)
    for _ in range(45):
        x = rng.gauss(730, 95)
        y = rng.gauss(618, 12)
        s = rng.uniform(2, 6)
        ellipse(d, [x - s, y - s, x + s, y + s], rng.choice([COOKIE, COOKIE_D, CHOC]))
    return d


def raccoon(img, d):
    # Striped tail curling down the counter front, tip flicking.
    pts = [(952, 620), (992, 700), (984, 796), (936, 858)]
    thick_line(d, pts, GREY, 58)
    for t in (0.18, 0.42, 0.66, 0.88):
        i = t * (len(pts) - 1)
        j = int(i)
        fx, fy = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * (i - j), \
            pts[j][1] + (pts[j + 1][1] - pts[j][1]) * (i - j)
        ellipse(d, [fx - 30, fy - 22, fx + 30, fy + 22], GREY_D)
    ellipse(d, [900, 828, 972, 892], GREY_L)

    # Round body planted on the worktop, feet splayed.
    ellipse(d, [782, 496, 986, 668], GREY)
    ellipse(d, [824, 540, 946, 660], GREY_L)
    rotated_ellipse(img, [768, 618, 866, 668], -8, GREY_D)
    rotated_ellipse(img, [900, 618, 996, 668], 8, GREY_D)
    d = ImageDraw.Draw(img)

    # Ears with pale rims.
    d.polygon([(806, 452), (822, 372), (880, 424)], fill=GREY_D)
    d.polygon([(930, 424), (982, 366), (994, 452)], fill=GREY_D)
    d.polygon([(824, 436), (834, 396), (862, 428)], fill=GREY_L)
    d.polygon([(944, 424), (972, 392), (978, 438)], fill=GREY_L)

    # Head: cheeks stuffed absurdly wide with loot.
    ellipse(d, [778, 388, 992, 592], GREY)
    ellipse(d, [754, 458, 886, 590], (206, 212, 218), GREY_D, 5)   # left stuffed cheek
    ellipse(d, [884, 458, 1016, 590], (206, 212, 218), GREY_D, 5)  # right stuffed cheek
    ellipse(d, [830, 430, 942, 580], (226, 230, 234))
    # Bandit mask, unmistakable at thumbnail size.
    d.rounded_rectangle([790, 442, 982, 512], 34, fill=BLACK)
    d.polygon([(790, 458), (752, 486), (792, 506)], fill=BLACK)
    d.polygon([(982, 458), (1018, 486), (980, 506)], fill=BLACK)
    # Sly pleased eyes glancing back at the dog.
    ellipse(d, [826, 458, 872, 502], (255, 255, 255))
    ellipse(d, [906, 458, 952, 502], (255, 255, 255))
    ellipse(d, [834, 468, 860, 496], BLACK)
    ellipse(d, [914, 468, 940, 496], BLACK)
    ellipse(d, [840, 472, 850, 482], (255, 255, 255))
    ellipse(d, [920, 472, 930, 482], (255, 255, 255))
    d.arc([822, 446, 876, 492], 200, 330, fill=GREY_D, width=8)
    d.arc([902, 446, 956, 492], 210, 340, fill=GREY_D, width=8)
    # Snout, nose, and a smug crumb-dusted mouth.
    ellipse(d, [848, 506, 926, 576], (240, 242, 244))
    ellipse(d, [870, 512, 906, 544], BLACK)
    d.arc([852, 528, 922, 584], 24, 128, fill=GREY_D, width=7)
    for _ in range(10):
        x = rng.gauss(888, 34)
        y = rng.gauss(570, 9)
        s = rng.uniform(2, 5)
        ellipse(d, [x - s, y - s, x + s, y + s], COOKIE_D)

    # Both paws clutching one more cookie to its chest.
    cookie(d, 884, 612, 44)
    rotated_ellipse(img, [800, 576, 872, 632], 24, GREY_D)
    rotated_ellipse(img, [898, 576, 970, 632], -24, GREY_D)
    d = ImageDraw.Draw(img)
    for x in (828, 848, 922, 942):
        thick_line(d, [(x, 600), (x + (6 if x < 884 else -6), 620)], BLACK, 5)
    return d


def fur_texture(img):
    """Thousands of short deterministic strokes: painterly, never flat."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    zones = [  # (cx, cy, rx, ry, palette, count)
        (360, 330, 205, 195, [GOLD, GOLD_L, GOLD_D, (246, 186, 88)], 2600),
        (380, 700, 230, 250, [GOLD, GOLD_L, GOLD_D, (246, 186, 88)], 3200),
        (180, 760, 190, 200, [GOLD, GOLD_D, GOLD_L], 1600),
        (884, 540, 105, 120, [GREY, GREY_L, GREY_D], 900),
        (884, 486, 100, 92, [GREY, GREY_L], 700),
    ]
    for cx, cy, rx, ry, palette, count in zones:
        for _ in range(count):
            a = rng.uniform(0, math.tau)
            rr = math.sqrt(rng.random())
            x, y = cx + rr * rx * math.cos(a), cy + rr * ry * math.sin(a)
            if ((x - 402) / 168) ** 2 + ((y - 443) / 118) ** 2 < 1:
                continue  # keep the cream muzzle clean
            if ((x - 888) / 120) ** 2 + ((y - 500) / 105) ** 2 < 1:
                continue  # keep the bandit mask and cheeks clean
            ln = rng.uniform(9, 26)
            ang = math.radians(rng.uniform(55, 125))
            col = rng.choice(palette)
            d.line([(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))],
                   fill=col + (rng.randint(36, 92),), width=rng.randint(2, 4))
    # Wall and cabinet brushwork so no large area stays a flat fill.
    for _ in range(1100):
        x, y = rng.uniform(0, W), rng.uniform(0, 620)
        ln = rng.uniform(10, 30)
        col = rng.choice([TEAL, TEAL_L, (96, 162, 156), (52, 110, 112)])
        d.line([(x, y), (x + ln, y + rng.uniform(-3, 3))],
               fill=col + (rng.randint(12, 34),), width=rng.randint(2, 4))
    for _ in range(900):
        x, y = rng.uniform(556, W), rng.uniform(676, H)
        ln = rng.uniform(12, 36)
        col = rng.choice([(84, 116, 112), (110, 146, 140), (70, 102, 98)])
        d.line([(x, y), (x + ln, y)], fill=col + (rng.randint(24, 58),),
               width=rng.randint(2, 4))
    img.alpha_composite(layer)


def grain(img):
    """Fine film grain: kills the flat-vector look, keeps the joke readable."""
    raw = bytes(rng.getrandbits(8) for _ in range(W * H))
    noise = Image.frombytes("L", (W, H), raw).convert("RGB")
    return Image.blend(img.convert("RGB"), noise, 0.008)


def main():
    img = Image.new("RGBA", (W, H), TEAL + (255,))
    d = background(img, ImageDraw.Draw(img))
    d = counter(img, d)
    d = dog(img, d)
    d = raccoon(img, d)
    d = jar_and_cookies(img, d)   # jar and pouring cookies sit in front
    fur_texture(img)
    # Re-ink the faces over the texture so expressions stay crisp.
    d = ImageDraw.Draw(img)
    d.arc([206, 252, 322, 356], 196, 344, fill=BROWN, width=15)
    d.arc([428, 240, 544, 344], 196, 344, fill=BROWN, width=15)
    ellipse(d, [352, 356, 466, 440], (52, 36, 34))
    ellipse(d, [378, 368, 424, 396], (150, 128, 120))
    out = grain(img)
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.png"
    out.save(path, "PNG", optimize=True)
    os.chmod(path, 0o644)
    print(f"wrote {path} {out.width}x{out.height} {os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
