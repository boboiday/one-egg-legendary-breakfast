#!/usr/bin/env python3
"""Render the one-egg legendary breakfast illustration (build-time only).

Deterministic: fixed seed, no clock, no network. Output: entry.png,
1024x1024, PNG, comfortably under one megabyte.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

SEED = 20261206
SIZE = 1024
SS = 2  # supersample factor for smooth edges
W = SIZE * SS

rng = random.Random(SEED)


def soft_disc(layer, cx, cy, r, colour, alpha):
    """Paint a soft-edged disc by stacking shrinking ellipses."""
    d = ImageDraw.Draw(layer)
    steps = 24
    for i in range(steps, 0, -1):
        rr = r * i / steps
        a = int(alpha * (1.0 - i / steps) ** 1.6) + 6
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=colour + (a,))
    return layer


def blob_points(cx, cy, rx, ry, wobble, n=26):
    pts = []
    for i in range(n):
        ang = 2 * math.pi * i / n
        w = 1.0 + rng.uniform(-wobble, wobble)
        pts.append((cx + rx * w * math.cos(ang), cy + ry * w * math.sin(ang)))
    return pts


def main():
    img = Image.new("RGB", (W, W), (122, 74, 38))
    d = ImageDraw.Draw(img)

    # --- rustic wooden table: planks with grain ---
    plank_h = W // 5
    tones = [(146, 90, 48), (132, 80, 42), (154, 96, 52), (126, 76, 40), (140, 86, 46)]
    for p in range(5):
        y0 = p * plank_h
        d.rectangle([0, y0, W, y0 + plank_h], fill=tones[p])
        d.line([0, y0, W, y0], fill=(70, 42, 20), width=5)
        for _ in range(26):
            gy = y0 + rng.randint(8, plank_h - 8)
            gx = rng.randint(0, W - 300)
            gl = rng.randint(180, 620)
            d.line([gx, gy, gx + gl, gy + rng.randint(-6, 6)],
                   fill=(96, 58, 30), width=3)
        for _ in range(8):
            kx = rng.randint(60, W - 60)
            ky = y0 + rng.randint(20, plank_h - 20)
            d.ellipse([kx, ky, kx + 26, ky + 14], outline=(88, 52, 26), width=3)

    # warm morning light wash from the left
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    soft_disc(glow, W * 0.08, W * 0.30, W * 0.62, (255, 214, 140), 46)
    soft_disc(glow, W * 0.95, W * 0.90, W * 0.55, (60, 30, 12), 40)
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    d = ImageDraw.Draw(img)

    # --- linen napkin, bottom left, under the fork ---
    d.polygon([(70, 1560), (560, 1500), (620, 1980), (120, 2048)],
              fill=(232, 222, 200))
    d.polygon([(70, 1560), (560, 1500), (600, 1660), (110, 1720)],
              fill=(244, 236, 216))
    d.line([110, 1720, 600, 1660], fill=(205, 192, 168), width=4)

    # --- coffee mug, top right behind the plate ---
    d.ellipse([1420, 300, 1860, 700], fill=(58, 38, 52))          # shadow
    d.rounded_rectangle([1440, 330, 1840, 660], radius=110, fill=(46, 78, 96))
    d.ellipse([1468, 356, 1812, 560], fill=(30, 18, 12))          # coffee
    d.ellipse([1500, 380, 1780, 530], fill=(52, 30, 16))
    d.arc([1800, 410, 1930, 590], 300, 60, fill=(46, 78, 96), width=34)
    d.arc([1800, 410, 1930, 590], 300, 60, fill=(34, 58, 72), width=10)

    # --- cream ceramic plate ---
    d.ellipse([300, 640, 1748, 1748], fill=(96, 62, 32))          # table shadow
    d.ellipse([316, 656, 1732, 1732], fill=(238, 228, 208))       # plate body
    d.ellipse([392, 732, 1656, 1656], fill=(248, 240, 224))       # inner well
    d.ellipse([392, 732, 1656, 1656], outline=(214, 200, 176), width=6)
    d.ellipse([316, 656, 1732, 1732], outline=(200, 184, 158), width=8)

    # --- hash-brown nest: crisp golden shredded ring under the egg ---
    cx, cy = 1024, 1150
    nest = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    nd = ImageDraw.Draw(nest)
    nd.ellipse([cx - 420, cy - 300, cx + 420, cy + 300],
               fill=(176, 110, 34, 255))
    nd.ellipse([cx - 380, cy - 262, cx + 380, cy + 262],
               fill=(196, 128, 44, 255))
    for _ in range(420):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 1) ** 0.5
        x = cx + 400 * r * math.cos(a)
        y = cy + 280 * r * math.sin(a)
        ln = rng.randint(14, 46)
        ang = rng.uniform(0, math.pi)
        col = rng.choice([(146, 88, 26), (214, 146, 52), (232, 168, 72),
                          (160, 100, 30), (120, 70, 20)])
        nd.line([x, y, x + ln * math.cos(ang), y + ln * math.sin(ang)],
                fill=col + (255,), width=7)
    img = Image.alpha_composite(img, nest)
    d = ImageDraw.Draw(img)

    # --- pan-fried potato cubes around the nest ---
    for (px, py, s, rot) in [(560, 900, 120, 12), (700, 820, 104, -8),
                             (1450, 880, 116, 20), (1520, 1050, 100, -14),
                             (620, 1330, 108, 6), (1470, 1380, 112, 24),
                             (860, 760, 96, -20), (1230, 760, 100, 10)]:
        d.rounded_rectangle([px, py, px + s, py + s], radius=22,
                            fill=(216, 150, 58))
        d.rounded_rectangle([px, py, px + s, py + int(s * 0.42)], radius=22,
                            fill=(238, 178, 84))
        d.rounded_rectangle([px, py, px + s, py + s], radius=22,
                            outline=(150, 92, 28), width=5)
        for _ in range(6):
            sx = px + rng.randint(12, s - 12)
            sy = py + rng.randint(12, s - 12)
            d.ellipse([sx, sy, sx + 12, sy + 8], fill=(178, 110, 36))

    # --- grilled tomato halves, left and right of the nest ---
    for (tx, ty, flip) in [(520, 1080, 1), (1520, 1200, -1)]:
        d.ellipse([tx, ty, tx + 210, ty + 190], fill=(196, 52, 34))
        d.ellipse([tx + 14, ty + 12, tx + 196, ty + 176], fill=(226, 82, 48))
        d.ellipse([tx + 52, ty + 52, tx + 158, ty + 138], fill=(240, 120, 80))
        for k in range(5):
            ang = -0.9 + k * 0.45
            sx = tx + 105 + 52 * math.cos(ang)
            sy = ty + 95 + 42 * math.sin(ang)
            d.ellipse([sx - 8, sy - 14, sx + 8, sy + 14], fill=(250, 200, 130))
        d.arc([tx + 10, ty + 8, tx + 200, ty + 182], 200, 340,
              fill=(120, 30, 18), width=8)

    # --- sauteed mushrooms ---
    for (mx, my, s) in [(760, 1450, 130), (1290, 1480, 120), (1000, 1560, 110)]:
        d.ellipse([mx, my, mx + s, my + int(s * 0.62)], fill=(150, 96, 52))
        d.ellipse([mx + 10, my + 6, mx + s - 10, my + int(s * 0.5)],
                  fill=(178, 122, 70))
        d.rectangle([mx + int(s * 0.42), my + int(s * 0.4),
                     mx + int(s * 0.58), my + int(s * 0.85)],
                    fill=(232, 210, 176))
        for _ in range(5):
            gx = mx + rng.randint(14, s - 14)
            d.line([gx, my + 10, gx + 8, my + int(s * 0.42)],
                   fill=(120, 74, 38), width=3)

    # --- baked beans pool, top of the plate ---
    d.ellipse([880, 690, 1180, 880], fill=(206, 96, 34))
    d.ellipse([900, 706, 1160, 864], fill=(224, 116, 44))
    for _ in range(16):
        bx = rng.randint(910, 1130)
        by = rng.randint(720, 830)
        d.ellipse([bx, by, bx + 42, by + 26], fill=(238, 138, 58))
        d.ellipse([bx + 8, by + 4, bx + 30, by + 16], fill=(250, 164, 84))

    # --- toast soldiers standing at the right rim ---
    for (tx, ty, tilt) in [(1560, 900, -8), (1640, 980, 6)]:
        d.rounded_rectangle([tx, ty, tx + 130, ty + 420], radius=26,
                            fill=(196, 128, 52))
        d.rounded_rectangle([tx + 14, ty + 14, tx + 116, ty + 406], radius=18,
                            fill=(240, 196, 120))
        d.rounded_rectangle([tx + 14, ty + 14, tx + 116, ty + 406], radius=18,
                            outline=(150, 96, 36), width=5)
        for _ in range(10):
            hx = tx + rng.randint(26, 100)
            hy = ty + rng.randint(30, 380)
            d.ellipse([hx, hy, hx + 10, hy + 7], fill=(214, 158, 78))

    # --- the ONE egg: sunny-side-up, hero of the plate ---
    # The white is painted on its own sheet and eased with a soft blur so
    # its edge stays organic instead of turning into sharp corners.
    ex, ey = cx, cy
    white_layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    wd = ImageDraw.Draw(white_layer)
    wd.polygon(blob_points(ex, ey, 330, 250, 0.07, n=48),
               fill=(250, 246, 236, 255))
    wd.polygon(blob_points(ex - 20, ey + 10, 280, 205, 0.05, n=48),
               fill=(255, 252, 244, 255))
    white_layer = white_layer.filter(ImageFilter.GaussianBlur(5))
    img = Image.alpha_composite(img, white_layer)
    d = ImageDraw.Draw(img)
    # yolk: tall glossy dome, intact, just set
    d.ellipse([ex - 168, ey - 168, ex + 168, ey + 168], fill=(232, 128, 16))
    d.ellipse([ex - 150, ey - 150, ex + 150, ey + 150], fill=(246, 158, 26))
    d.ellipse([ex - 118, ey - 118, ex + 118, ey + 118], fill=(255, 186, 46))
    d.ellipse([ex - 82, ey - 82, ex + 82, ey + 82], fill=(255, 204, 72))
    # glossy highlight, light from the left
    d.ellipse([ex - 108, ey - 128, ex - 8, ey - 40], fill=(255, 232, 150))
    d.ellipse([ex - 88, ey - 110, ex - 28, ey - 62], fill=(255, 246, 196))
    d.ellipse([ex + 46, ey + 66, ex + 96, ey + 108], fill=(255, 220, 120))

    # --- chives, flaky salt, cracked pepper over the egg and nest ---
    for _ in range(26):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.35, 1.0) ** 0.5
        x = cx + 380 * r * math.cos(a)
        y = cy + 270 * r * math.sin(a)
        ln = rng.randint(16, 34)
        ang = rng.uniform(0, math.pi)
        d.line([x, y, x + ln * math.cos(ang), y + ln * math.sin(ang)],
               fill=(46, 128, 52), width=7)
    for _ in range(34):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 1) ** 0.5
        x = cx + 330 * r * math.cos(a)
        y = cy + 235 * r * math.sin(a)
        d.ellipse([x, y, x + 9, y + 9], fill=(255, 255, 255))
    for _ in range(30):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 1) ** 0.5
        x = cx + 340 * r * math.cos(a)
        y = cy + 245 * r * math.sin(a)
        d.ellipse([x, y, x + 8, y + 8], fill=(40, 26, 18))

    # --- fork at the plate's left edge ---
    d.rounded_rectangle([180, 1150, 250, 1680], radius=30, fill=(196, 198, 204))
    d.rounded_rectangle([196, 1166, 234, 1664], radius=14, fill=(216, 218, 224))
    for k in range(4):
        tx0 = 176 + k * 20
        d.rectangle([tx0, 1020, tx0 + 12, 1160], fill=(196, 198, 204))
    d.rectangle([168, 1010, 268, 1030], fill=(196, 198, 204))

    # --- thin steam curls above the egg and the mug ---
    steam = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(steam)
    for (sx, sy, h, amp) in [(ex, ey - 260, 260, 46), (ex + 130, ey - 240, 210, 38),
                             (1640, 300, 240, 40)]:
        pts = []
        for t in range(0, 61):
            yy = sy - h * t / 60
            xx = sx + amp * math.sin(t / 60 * math.pi * 2.2)
            pts.append((xx, yy))
        sd.line(pts, fill=(255, 255, 255, 150), width=14)
        sd.line(pts, fill=(255, 255, 255, 90), width=26)
    steam = steam.filter(ImageFilter.GaussianBlur(7))
    img = Image.alpha_composite(img, steam)

    img = img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    img.save("entry.png", format="PNG", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
