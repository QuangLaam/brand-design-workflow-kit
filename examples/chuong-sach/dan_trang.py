#!/usr/bin/env python3
"""Chương mẫu, 12 trang, một mô hình trang cho cả PDF in (trang đơn, tràn lề 3 mm), PDF xem (trang đôi) và IDML.
Dùng: dan_trang.py [thư mục ra]. Đơn vị mm trên trang đôi; chữ đặt theo đường chân dòng đầu. Chữ thân nằm trong chu.py."""
import re, subprocess, sys, tempfile
from html import escape
from pathlib import Path
import fitz
from PIL import Image
import chu
HERE = Path(__file__).resolve().parent; G = HERE / "hinh"; PW, PH, N = 160, 240, 12
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
def glue(p, n=3): a = p.split(" "); return " ".join(a[:-n]) + " " + "\u00a0".join(a[-n:])
MM = 72 / 25.4; COL = {"Vàng": (214, 210, 51), "Đen": (20, 20, 20), "Trắng": (255, 255, 255)}
X, M, L = "X", "M", "L"                                              # Archivo ExtraCondensed ExtraBold, Archivo Medium, Literata 12pt
# tên: font, cỡ, dòng, màu, cách sau, canh, thụt đầu dòng (mm)
S = {"Tên chương": (X, 100, 113, "Đen", 0, "l", 0), "Tiêu đề": (X, 58, 64, "Đen", 0, "l", 0), "Tiêu đề nhỏ": (X, 27, 31, "Đen", 0, "l", 0), "Nhãn hình": (X, 19, 24, "Đen", 0, "l", 0), "Nhãn hình vàng": (X, 19, 24, "Vàng", 0, "l", 0), "Trên chương": (X, 14, 18, "Đen", 0, "r", 0),
 "Đoạn mở": (L, 14, 20.5, "Đen", 15.5, "l", 0), "Chữ thân": (L, 10.5, 15.5, "Đen", 0, "l", 0), "Chữ thân lùi": (L, 10.5, 15.5, "Đen", 0, "l", 5), "Chữ thân trắng": (L, 10.5, 15.5, "Trắng", 0, "l", 0), "Chữ thân trắng lùi": (L, 10.5, 15.5, "Trắng", 0, "l", 5),
 "Số khổng lồ": (X, 515, 515, "Vàng", 0, "l", 0), "Số": (X, 27, 30, "Đen", 0, "l", 0), "Chú thích": (M, 7.5, 9.5, "Đen", 0, "l", 0), "Chú thích trắng": (M, 7.5, 9.5, "Trắng", 0, "l", 0),
 "Số trang": (M, 7.5, 9, "Đen", 0, "l", 0), "Số trang phải": (M, 7.5, 9, "Đen", 0, "r", 0), "Số trang trắng": (M, 7.5, 9, "Trắng", 0, "l", 0), "Số trang phải trắng": (M, 7.5, 9, "Trắng", 0, "r", 0)}
FONT = {X: ("Archivo", 800, "https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62.5,800"), M: ("Archivo", 500, "https://fonts.googleapis.com/css2?family=Archivo:wght@500"), L: ("Literata", 400, "https://fonts.googleapis.com/css2?family=Literata:opsz,wght@12,400")}
UP = {X: .334, M: .334, L: .334}
rect = lambda x, y, w, h, c, n="Nền": ("rect", x, y, w, h, c, n)
hair = lambda x, y, w, t=.6: ("line", x, y, w, 0, t)
def pic(n, x, y, h): i = Image.open(G / f"{n}.png"); return ("pic", n, x, y, h * i.width / i.height, h)
def txt(x, base, w, *ps, h=None):
    lead = S[ps[0][0]][2] / MM; H = h or sum((1 + t.count("\n")) * S[s][2] + S[s][4] for s, t in ps) / MM + 3; return ("txt", x, base - lead, w, H, ps)
def body(ps, dark=False): k = " trắng" if dark else ""; return [("Chữ thân" + k + (" lùi" if i else ""), glue(p)) for i, p in enumerate(ps)]
def fo(n, dark=False): r = n % 2 == 0; return txt(242 if r else 18, 231, 60, ("Số trang" + (" phải" if r else "") + (" trắng" if dark else ""), str(n)))
# trang 3–4: tên lửa nghiêng, đường bo để chữ bám theo
RT = pic("thao-nghieng", 0, 0, 1); RH = 297.; RW = RT[4] * RH; RX, RY = 165.5 - RW / 2, 237.5 - RH; _a = Image.open(G / "thao-nghieng.png").getchannel("A").point(lambda v: 255 * (v > 60)); _k = _a.height / RH
def edge(y, d=7):
    b = _a.crop((0, max(0, int((y - d - RY) * _k)), _a.width, min(_a.height, int((y + d - RY) * _k) + 1))).getbbox(); return (RX + b[0] / _k, RX + b[2] / _k)
def strip(x, mins, bg, ink, w=34):                                   # mỗi vạch 1 phút, bước 3.5 mm
    return [rect(x, -3, x + w > 319 and w + 3 or w, mins * 3.5 + 3, bg, f"{mins} phút")] + [rect(x + 3, 1.2 + k * 3.5, w - 6, 1.1, ink, "Vạch 1 phút") for k in range(mins)]
def pages():
    p1 = [rect(-3, -3, 326, 246, "Vàng"), txt(18, 47, 290, ("Tên chương", "THÁO RA,\nRỒI HÃY\nDỰNG LẠI")), txt(202, 22, 100, ("Trên chương", "SỔ TAY TƯ DUY\nBÀI 1\nNGUYÊN LÝ GỐC")), pic("nguyen-nam", 12, 139, 296 / 3584 * 1166)]
    p2 = [pic("thao-nghieng", RX, RY, RH)]
    for y, n in ((20.5, "SỢI CARBON"), (63, "NHÔM"), (104, "TITAN"), (209.5, "ĐỒNG")): p2 += [hair(18, y, edge(y, .5)[0] - 20.5), txt(18, y - 2.6, 90, ("Nhãn hình", n))]
    p2 += [("wrap", 150, 90, 152, 140, [("Đoạn mở", glue(chu.MO[0])), ("Chữ thân", glue(chu.MO[1]))], [(max(172, edge(y)[1] + 7), y) for y in range(80, 233, 3)]), fo(3), fo(4)]
    p3 = [rect(-3, -3, 326, 246, "Đen"), rect(-3, 235.2, 326, 7.8, "Vàng", "2% chiều cao trang"), rect(18, 18, 284, 13, "Trắng", "6 triệu"), rect(18, 33, 284 * 1.2 / 6, 13, "Vàng", "1,2 triệu"), txt(20, 27.9, 30, ("Số", "6 triệu")), txt(46, 25.6, 90, ("Chú thích", "đồng, giá báo một chiếc kệ sách (ví dụ)")),
          txt(20, 42.9, 34, ("Số", "1,2 triệu")), txt(78, 40.6, 90, ("Chú thích trắng", "đồng, riêng gỗ và ốc vít (ví dụ)")), txt(8, 204, 230, ("Số khổng lồ", "2%")), txt(18, 221, 150, ("Nhãn hình vàng", "GIÁ VẬT LIỆU SO VỚI GIÁ MỘT TÊN LỬA")), txt(216, 77, 86, *body(chu.HAI_SO, True), h=140), fo(5, True), fo(6, True)]
    p4 = [txt(18, 35, 130, ("Tiêu đề", "HAI CÁCH NGHĨ")), txt(18, 52, 122, *body(chu.HAI_CACH), h=176)]
    for i, n in enumerate(("NHÔM", "TITAN", "SỢI CARBON", "ĐỒNG")): y = 186 + i * 13; p4 += [rect(160, y, 163, 12.6 if i < 3 else 18, "Đen", n), txt(178, y + 8.7, 80, ("Nhãn hình vàng", n))]
    p4 += [pic("chep", c - 11.7, 98, 71.4) for c in (182, 207, 232)] + [pic("nguyen-dung", 274 - 27, 186 - 166, 166), fo(7), fo(8, True)]
    p5 = [txt(18, 35, 130, ("Tiêu đề", "THÓI QUEN\nGIỐNG NHƯ LUẬT")), txt(18, 78, 122, *body(chu.QUEN_TRAI), h=148), txt(178, 78, 98, *body(chu.QUEN_PHAI), h=148), *strip(246, 15, "Vàng", "Đen"), *strip(286, 60, "Đen", "Trắng"),
          txt(248, 63.5, 34, ("Số", "15 phút")), txt(288, 221, 34, ("Số", "60 phút")), txt(288, 226.5, 30, ("Chú thích", "Mỗi vạch là 1 phút")), fo(9), txt(178, 231, 60, ("Số trang", "10"))]
    p6 = [rect(-3, 160, 326, 83, "Vàng"), txt(18, 35, 130, ("Tiêu đề", "KHI NÀO DÙNG")), txt(18, 52, 122, *body(chu.KHI_NAO), h=116), txt(178, 35, 100, ("Tiêu đề", "LẤY GIẤY\nBÚT RA")), txt(178, 74, 82, *body(chu.THU), h=70), *[hair(178, y, 82) for y in (137, 145, 153)], pic("nguyen-dung", 285 - 19.9, 160 - 122, 122),
          txt(18, 174, 120, ("Tiêu đề nhỏ", "GHI NHỚ")), txt(178, 217, 124, ("Chữ thân", glue(chu.TIEP[0])), h=18)]
    for i, x in enumerate((18, 83, 178, 243)): p6 += [txt(x, 188, 10, ("Số", str(i + 1))), txt(x + 9, 188, 50, ("Chữ thân", glue(chu.NHO[i], 2)), h=30)]
    return [p1, p2, p3, p4, p5, p6 + [fo(11), fo(12)]]
rgb = lambda c: "rgb(%d,%d,%d)" % COL[c]
def para(st, t):
    f, sz, ld, c, af, al, ind = S[st]; return f'<p style="font:{FONT[f][1]} {sz}pt/{ld}pt {f};color:{rgb(c)};margin-bottom:{af}pt;text-align:{"right" if al == "r" else "left"};text-indent:{ind}mm">{escape(t, False)}</p>'
up = lambda st: S[st][2] / 2 - S[st][1] * UP[S[st][0]]
def html_item(i):
    k = i[0]
    if k == "rect": return f'<div style="left:{i[1]}mm;top:{i[2]:.3f}mm;width:{i[3]}mm;height:{i[4]:.3f}mm;background:{rgb(i[5])}"></div>'
    if k == "line": return f'<div style="left:{i[1]}mm;top:calc({i[2]}mm - {i[5] / 2}pt);width:{i[3]}mm;height:{i[5]}pt;background:{rgb("Đen")}"></div>'
    if k == "pic": return f'<img src="{(G / (i[1] + ".png")).as_uri()}" style="left:{i[2]:.3f}mm;top:{i[3]:.3f}mm;width:{i[4]:.3f}mm">'
    if k == "txt": _, x, y, w, h, ps = i; return f'<div class="t" style="left:{x}mm;top:calc({y:.3f}mm + {up(ps[0][0])}pt);width:{w}mm">{"".join(para(*p) for p in ps)}</div>'
    _, x, base, w, h, ps, pt = i; top = base - S[ps[0][0]][2] / MM + up(ps[0][0]) / MM; pt = [(a, b) for a, b in pt if b >= top - 3]; W = max(a for a, _ in pt) - x
    poly = ",".join(f"{a - x:.2f}mm {max(0, b - top):.2f}mm" for a, b in pt)
    return f'<div style="left:{x}mm;top:{top:.3f}mm;width:{w}mm"><div style="float:left;width:{W:.2f}mm;height:{pt[-1][1] - top:.2f}mm;shape-outside:polygon(0 0,{poly},0 {pt[-1][1] - top:.2f}mm)"></div>{"".join(para(*p) for p in ps)}</div>'
def faces():
    o = ""
    for k, (_, w, u) in FONT.items(): css = subprocess.run(["curl", "-sg", u], capture_output=True, text=True, check=True).stdout; o += f'@font-face{{font-family:{k};font-weight:{w};src:url("{re.search(r"https://[^)]+[.]ttf", css)[0]}")}}'
    return o                                                         # bản tĩnh: font biến thiên vào PDF thành Type 3
def pdf(out, single, FACE):
    secs = ""
    for items in pages():
        b = "".join(map(html_item, items))
        for j in ((0, 1) if single else (0,)): w, h, dx, dy = (166, 246, 3 - 160 * j, 3) if single else (320, 240, 0, 0); secs += f'<section style="width:{w}mm;height:{h}mm"><div class="in" style="left:{dx}mm;top:{dy}mm">{b}</div></section>'
    css = FACE + "*{box-sizing:border-box;margin:0;padding:0}section{position:relative;overflow:clip;contain:strict;break-after:page;background:#fff}section:last-of-type{break-after:auto}.in{position:absolute;width:320mm;height:240mm}.in>*{position:absolute}.t p{white-space:pre-line}@page{margin:0;size:%s}" % ("166mm 246mm" if single else "320mm 240mm")
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "p.html"; f.write_text(f'<!doctype html><html lang="vi"><meta charset="utf-8"><title>Chương mẫu</title><style>{css}</style>{secs}</html>')
        subprocess.run([CHROME, "--headless=new", f"--user-data-dir={d}/c", "--no-pdf-header-footer", "--virtual-time-budget=15000", f"--print-to-pdf={d}/o.pdf", f.as_uri()], capture_output=True, timeout=120, check=True)
        doc = fitz.open(f"{d}/o.pdf"); assert len(doc) == (12 if single else 6), len(doc)
        big = max(s["size"] for b in doc[0].get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]); assert abs(big - S["Tên chương"][1]) < .5, f"Chrome thu nhỏ trang: {big}"
        if single:
            for p in doc: p.set_trimbox(fitz.Rect(3 * MM, 3 * MM, 163 * MM, 243 * MM)); p.set_bleedbox(p.mediabox)
        else: doc.rewrite_images(dpi_threshold=200, dpi_target=150, quality=90)
        doc.save(out, garbage=3, deflate=True)
    return out
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    D = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE; F = faces()
    with ThreadPoolExecutor(2) as ex: print(list(ex.map(lambda a: pdf(D / a[0], a[1], F), (("chuong-in.pdf", True), ("chuong-xem.pdf", False)))))
    import idml; print(idml.build(D / "chuong-sua.idml"))
