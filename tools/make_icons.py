#!/usr/bin/env python3
"""產生 PWA 與網站圖示（assets/icons/）。用法：python3 tools/make_icons.py"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "icons")
os.makedirs(OUT, exist_ok=True)
BG, ACC, GOLD, WHITE = (13, 16, 32), (255, 90, 95), (255, 179, 71), (245, 243, 255)


def draw(size, maskable=False):
    S = 1024
    im = Image.new("RGBA", (S, S), BG + (255,))
    # 背景柔和光暈
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([S * 0.15, S * 0.1, S * 0.85, S * 0.8], fill=(139, 124, 255, 110))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(im)
    pad = 250 if maskable else 170  # maskable 需留安全區
    x0, y0, x1, y1 = pad, pad + 40, S - pad, S - pad + 20
    # 日曆本體
    d.rounded_rectangle([x0, y0, x1, y1], radius=70, fill=WHITE)
    d.rounded_rectangle([x0, y0, x1, y0 + (y1 - y0) * 0.30], radius=70, fill=ACC)
    d.rectangle([x0, y0 + (y1 - y0) * 0.18, x1, y0 + (y1 - y0) * 0.30], fill=ACC)
    # 日曆扣環
    w = (x1 - x0)
    for cx in (x0 + w * 0.3, x0 + w * 0.7):
        d.rounded_rectangle([cx - 26, y0 - 60, cx + 26, y0 + 70], radius=26, fill=GOLD)
    # 票券（左右缺口）
    ty0, ty1 = y0 + (y1 - y0) * 0.45, y0 + (y1 - y0) * 0.82
    tx0, tx1 = x0 + w * 0.14, x1 - w * 0.14
    d.rounded_rectangle([tx0, ty0, tx1, ty1], radius=28, fill=GOLD)
    nr = (ty1 - ty0) * 0.22
    cy = (ty0 + ty1) / 2
    d.ellipse([tx0 - nr, cy - nr, tx0 + nr, cy + nr], fill=WHITE)
    d.ellipse([tx1 - nr, cy - nr, tx1 + nr, cy + nr], fill=WHITE)
    # 票券虛線
    lx = tx0 + (tx1 - tx0) * 0.68
    yy = ty0 + 18
    while yy < ty1 - 18:
        d.rectangle([lx - 6, yy, lx + 6, yy + 22], fill=BG)
        yy += 40
    im = im.convert("RGB")
    if not maskable:
        # 一般圖示裁成圓角
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, S, S], radius=220, fill=255)
        im = Image.composite(im, Image.new("RGB", (S, S), BG), m).convert("RGBA")
        im.putalpha(m)
    return im.resize((size, size), Image.LANCZOS)


for size in (192, 512):
    draw(size).save(os.path.join(OUT, f"icon-{size}.png"))
    draw(size, maskable=True).save(os.path.join(OUT, f"maskable-{size}.png"))
draw(180, maskable=True).save(os.path.join(OUT, "apple-touch-icon.png"))  # iOS 不支援透明，需滿版
draw(32).save(os.path.join(OUT, "favicon-32.png"))
print("icons written to", OUT)
