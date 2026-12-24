#!/usr/bin/env python3
"""Từ hai hình tên lửa: bản cắt sát, bản nằm ngang, bản nghiêng 14 độ, bản chép nét đứt."""
import math
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; cut = lambda n: (i := Image.open(H / n).convert("RGBA")).crop(i.getchannel("A").getbbox())
n, t = cut("ten-lua-nguyen.png"), cut("ten-lua-thao.png")
n.save(H / "nguyen-dung.png"); n.rotate(-90, expand=True).save(H / "nguyen-nam.png")
r = t.rotate(-14, Image.BICUBIC, expand=True); r.crop(r.getchannel("A").getbbox()).save(H / "thao-nghieng.png")
SC, h = 3, 1200; a = n.getchannel("A").resize((round(n.width * h / n.height), h)).point(lambda v: 255 if v > 90 else 0); w = a.width; pad = 12
L, R = [], []
for y in range(0, h, 2):
    b = a.crop((0, y, w, y + 1)).getbbox()
    if b: L.append((b[0], y)); R.append((b[2], y))
path = L + R[::-1] + [L[0]]; o = Image.new("RGBA", ((w + 2 * pad) * SC, (h + 2 * pad) * SC), (20, 20, 20, 0)); d = ImageDraw.Draw(o); D, G, s = 17, 12, 0.
for (x0, y0), (x1, y1) in zip(path, path[1:]):                       # đi dọc đường viền, vẽ 17 bỏ 12
    ln = math.hypot(x1 - x0, y1 - y0); k = max(1, round(ln))
    for i in range(k):
        if (s + ln * i / k) % (D + G) < D: x, y = ((x0 + (x1 - x0) * i / k + pad) * SC, (y0 + (y1 - y0) * i / k + pad) * SC); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(20, 20, 20, 255))
    s += ln
o.resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS).save(H / "chep.png")
