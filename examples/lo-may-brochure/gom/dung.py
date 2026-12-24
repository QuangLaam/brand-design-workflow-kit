#!/usr/bin/env python3
"""Render the six wares of gom.html to cut-out PNGs (needs Google Chrome). Usage: dung.py [--draft] [name ...]"""
import subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WARES = {"binh": ("reu", 2100, 3400, 3), "ly": ("may", 1000, 1300, 8), "tach": ("quyt", 1200, 1000, 5), "to": ("reu", 1500, 1000, 12), "dia": ("dem", 1500, 800, 4), "binh-may": ("may", 1100, 1900, 6), "am": ("dem", 1700, 1100, 9),
         "binh-bia": ("may", 2300, 4000, 6), "ly-reu": ("reu", 800, 1040, 11), "ly-dem": ("dem", 800, 1040, 2), "ly-quyt": ("quyt", 800, 1040, 7), "ly-bia": ("may", 1900, 2470, 8)}
def render(name, k=1.0):
    c, w, h, seed, *el = WARES[name]; w, h = round(w * k), round(h * k); out = HERE / f"{name}.png"
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([CHROME, "--headless=new", f"--user-data-dir={d}", "--use-angle=metal", "--hide-scrollbars", "--default-background-color=00000000", f"--window-size={w},{h}", "--force-device-scale-factor=1", "--virtual-time-budget=4000",
                        f"--screenshot={out}", f"{(HERE / 'gom.html').as_uri()}?w={name.split('-')[0]}&c={c}&W={w}&H={h}&seed={seed}&el={el[0] if el else 0}"], capture_output=True, timeout=90, check=True)
    im = Image.open(out).convert("RGBA"); im = im.crop(im.getchannel("A").getbbox()); im.save(out); return name, im.size
if __name__ == "__main__":
    a = sys.argv[1:]; k = .4 if "--draft" in a else 1; names = [x for x in a if x in WARES] or list(WARES)
    with ThreadPoolExecutor(3) as ex: print(list(ex.map(lambda n: render(n, k), names)))
