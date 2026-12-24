#!/usr/bin/env python3
"""The 8-page brochure from one layout model: print PDF (single pages, 3 mm bleed), reading PDF (spreads) and IDML for Affinity.
Usage: dan_trang.py [--day]   (--day fills the contact placeholders at realistic length, into the temp folder only)
All positions in mm on the spread; text is placed by its first baseline. Needs Chrome, Pillow, PyMuPDF, network for Google Fonts."""
import json, subprocess, sys, tempfile, zipfile
from html import escape
from pathlib import Path
import fitz
from PIL import Image
HERE = Path(__file__).resolve().parent; G = HERE / "gom"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# ---------- text (same words as NOI-DUNG.md)
P = ["Lò Mây có bốn người thợ và một cái lò. Chúng tôi chỉ làm đồ dùng cho quán: ly, tách, tô, đĩa, bình. Không làm đồ trưng bày.",
 "Tên lò đến từ lớp men tro. Khi lò lên tới nhiệt độ cao nhất, tro chảy ra, tụ lại rồi trôi đi như mây. Thợ chọn được đất, chọn được men, nhưng không chọn được đám mây nào sẽ hiện ra. Vì vậy hai chiếc ly cùng một mẻ vẫn khác nhau.",
 "Đồ cho quán phải chịu được nhiều hơn đồ trong nhà. Một chiếc ly ở quầy bar được rửa hàng chục lần mỗi ngày, bị xếp chồng, bị va vào nhau. Chúng tôi làm thành ly dày hơn ở miệng, chân ly rộng hơn, và để quai tách vừa đủ hai ngón tay.",
 "Trước khi làm cả bộ, chúng tôi gửi bạn ba chiếc mẫu. Bạn dùng thử ở quán trong hai tuần: rửa, xếp, làm rơi nếu cần. Mẫu nào chưa ổn thì sửa. Khi bạn gật đầu, lò mới đỏ lửa."]
W = {"ly": ("Ly Sương", "Không quai, ôm vừa lòng bàn tay. Cho cà phê sữa.", "180 ml"), "tach": ("Tách Hiên", "Quai hai ngón, chân rộng. Cho espresso.", "80 ml"),
 "to": ("Tô Trũng", "Lòng sâu, giữ nóng lâu. Cho phở, mì, súp.", "900 ml"), "dia": ("Đĩa Phiến", "Mặt phẳng, viền thấp. Cho bánh và món khai vị.", "22 cm"),
 "binh-may": ("Bình Mây", "Cổ cao, miệng nhỏ. Cho nước lọc hoặc một nhành hoa.", "750 ml"), "am": ("Ấm Trưa", "Vòi ngắn, rót không nhỏ giọt. Cho trà hai người.", "500 ml")}
GIA = [("Ly Sương","180 ml",95,82,70),("Tách Hiên","80 ml",85,74,63),("Tô Trũng","900 ml",165,145,125),("Đĩa Phiến","22 cm",140,122,105),("Bình Mây","750 ml",260,230,198),("Ấm Trưa","500 ml",340,298,260)]
DK = [("Khắc tên quán","Thêm 8 nghìn đồng mỗi món, từ 100 món."),("Đặt cọc","40% khi chốt bộ, phần còn lại khi nhận hàng."),
 ("Đổi hàng","Màu men lệch nhẹ giữa các mẻ là bình thường. Hàng nứt, mẻ khi giao được đổi trong 7 ngày."),("Mua bù","Lò giữ khuôn và công thức men trong 3 năm.")]
# ---------- layout model
def contour(top, h, cx):
    """Vase silhouette in mm: {y: (left, right)} for a vase of height h placed at (cx, top)."""
    a = Image.open(G / "binh.png").getchannel("A"); s = a.height / h; w = a.width / s; e = []
    for y in range(298):
        r = round((y - top) * s)
        if not 0 <= r < a.height: e.append(None); continue
        b = a.crop((0, r, a.width, r + 1)).point(lambda v: 255 * (v > 40)).getbbox()
        e.append([round(cx - w / 2 + b[0] / s, 2), round(cx - w / 2 + b[2] / s, 2)] if b else None)
    return e, w

MM = 72 / 25.4; COL = {"Reu": (31, 74, 61), "May": (207, 218, 220), "Dem": (28, 27, 31), "Quyt": (235, 94, 40), "Giay": (255, 255, 255)}
B, SS = "Be Vietnam Pro", "Source Serif 4"
# name: font, style, size, leading, colour, tracking, space after, align
S = {"Tên bìa": (B, "Light", 118, 141.6, "Giay", -20, 0, "l"), "Tên bìa phải": (B, "Light", 118, 141.6, "Giay", -20, 0, "r"), "Dòng bìa": (B, "Regular", 15, 25.5, "Giay", 0, 0, "l"),
 "Tiêu đề": (B, "Light", 44, 52.8, "Dem", -10, 0, "l"), "Tiêu đề chuyện": (B, "Light", 50, 68, "Dem", -10, 0, "l"), "Tiêu đề nhỏ": (B, "Light", 22, 29, "Dem", -10, 0, "l"), "Tiêu đề bìa sau": (B, "Light", 37, 50, "Giay", -10, 0, "l"),
 "Câu nổi": (B, "Light", 15, 20.7, "Reu", 0, 0, "l"), "Chữ thân": (SS, "Regular", 11.5, 16.5, "Dem", 0, 9.9, "l"), "Chữ thân gọn": (SS, "Regular", 11, 15, "Dem", 0, 0, "l"),
 "Tên món": (B, "Regular", 13, 17, "Dem", 0, 2.8, "l"), "Mô tả": (B, "Regular", 8, 11, "Dem", 0, 0, "l"), "Cỡ": (B, "Medium", 8, 13.8, "Dem", 0, 0, "l"), "Nhãn": (B, "Medium", 9, 15, "Dem", 0, 0, "l"), "Tên men": (B, "Regular", 10, 14, "Dem", 0, 0, "l"),
 "Đầu bảng": (B, "Medium", 8, 11, "Dem", 0, 0, "l"), "Đầu bảng phải": (B, "Medium", 8, 11, "Dem", 0, 0, "r"), "Giá tên": (B, "Light", 16, 45, "Dem", 0, 0, "l"), "Giá số": (B, "Light", 16, 45, "Dem", 0, 0, "r"), "Giá cỡ": (B, "Regular", 9, 45, "Dem", 0, 0, "l"),
 "Số bước": (B, "Light", 30, 36, "Reu", 0, 0, "l"), "Tên bước": (B, "Regular", 13, 17, "Dem", 0, 0, "l"), "Liên hệ": (B, "Regular", 13, 20, "Dem", 0, 0, "l"), "Ghi chú": (B, "Regular", 8, 11, "Dem", 0, 0, "l"), "Số trang": (B, "Regular", 7.5, 10, "Dem", 0, 0, "l"), "Số trang phải": (B, "Regular", 7.5, 10, "Dem", 0, 0, "r")}
rect = lambda x, y, w, h, c, n="Nền": ("rect", x, y, w, h, c, n)
hair = lambda x, y, w, h, t=.25: ("line", x, y, w, h, t)
def pic(n, x, y, w): i = Image.open(G / f"{n}.png"); return ("pic", n, x, y, w, w * i.height / i.width)
def txt(x, base, w, *ps, h=None):                                  # ps: (style, text) paragraphs
    lead = S[ps[0][0]][3] / MM; n = sum(1 + t.count("\n") for _, t in ps); H = h or sum((1 + t.count("\n")) * S[s][3] + S[s][6] for s, t in ps) / MM + 3
    return ("txt", x, base - lead, w, H, ps)
CX, CW, CT = 196, None, -16                                       # 196: the text beside the neck starts about 11 mm from the fold
EDGE, CW = contour(CT, 332, CX)
def glue(p, n=4): a = p.split(" "); return " ".join(a[:-n]) + " " + "\u00a0".join(a[-n:])   # the last words stay together, so neither file ends a paragraph on one word
def ware(n, x, y, w, cx=None, cw=60, dy=5):
    t, d, c = W[n]; p = pic(n, x, y, w); return [p, txt(x if cx is None else cx, y + p[5] + dy + 5, cw, ("Tên món", t), ("Mô tả", d.replace(". ", ".\n")), ("Cỡ", c))]
def pages(full=False):
    fo = lambda n, right: txt(343 if right and n > 1 else 17, 286, 60, ("Số trang phải" if right else "Số trang", str(n)))
    cx, w = 85, 180
    p1 = [rect(-3, -3, 216, 303, "Reu"), pic("binh-bia", cx - w / 2, 22, w), txt(0, 90.2, cx - 24, ("Tên bìa phải", "LÒ")), txt(cx + 24, 90.2, 104, ("Tên bìa", "MÂY")), txt(cx + 27, 118, 92, ("Dòng bìa", "Gốm làm cho quán của bạn"), ("Dòng bìa", "Bộ sưu tập và bảng giá"))]
    p23 = [pic("binh", CX - CW / 2, CT, CW), txt(17, 37.5, 105, ("Tiêu đề chuyện", "MỖI\nMẺ LÒ\nMỘT\nĐÁM MÂY")), txt(17, 234, 80, ("Câu nổi", "Thợ chọn được đất, chọn\nđược men, nhưng không\nchọn được đám mây.")), ("wrap", [glue(p) for p in P]), fo(2, 0), fo(3, 1)]
    p45 = [txt(17, 34, 176, ("Tiêu đề", "SÁU MÓN\nCHO QUÁN")), *ware("ly", 19, 73, 45, 17), hair(82, 73, 0, 84), *ware("tach", 97, 88.5, 60), hair(17, 170, 176, 0), *ware("to", 17, 181, 118, 142, 51, -36),
           *ware("binh-may", 227, 28, 91, 227), hair(328, 28, 0, 224), *ware("dia", 338, 52, 65), hair(338, 140, 65, 0), *ware("am", 336, 185, 67, 338), fo(4, 0), fo(5, 1)]
    p67 = [txt(17, 34, 176, ("Tiêu đề", "BỐN MÀU MEN"))]
    for i, (n, t, d) in enumerate((("ly", "Men Mây", "Xám xanh nhạt"), ("ly-reu", "Men Rêu", "Xanh đậm"), ("ly-dem", "Men Đêm", "Đen ánh nâu"), ("ly-quyt", "Men Quýt", "Cam"))):
        x = 17 + i * 46.4; p67 += [pic(n, x, 56, 36.8), txt(x, 115, 44, ("Tên men", t), ("Mô tả", d))]
    p67 += [txt(17, 153, 176, ("Tiêu đề nhỏ", "ĐẶT HÀNG QUA BỐN BƯỚC"))]
    for i, (t, d) in enumerate((("Kể về quán", "Bạn bán gì, bao nhiêu chỗ ngồi,\nrửa bằng máy hay bằng tay."), ("Nhận ba mẫu", "Dùng thử tại quán trong 14 ngày."), ("Chốt bộ", "Chọn men, số lượng, có khắc tên quán\nhay không."), ("Nhận hàng", "45 ngày sau khi chốt, giao tận quán."))):
        y = 163 + i * 26; p67 += [hair(17, y, 176, 0), txt(17, y + 13.2, 20, ("Số bước", str(i + 1))), txt(47, y + 9.5, 50, ("Tên bước", t)), txt(107.5, y + 9.5, 85.5, ("Chữ thân gọn", d))]
    p67 += [hair(17, 267, 176, 0)]
    X = 227; p67 += [txt(X, 34, 176, ("Tiêu đề", "BẢNG GIÁ")), txt(X, 51, 176, ("Mô tả", "Giá một món, nghìn đồng, chưa gồm thuế và phí giao."))]
    cols = [(X, 50, 0), (X + 52.8, 30, 0), (X + 84, 32.2, 1), (X + 116, 32, 1), (X + 147, 29, 1)]
    for (x, w_, r), t in zip(cols, ("Món", "Cỡ", "Từ 30 món", "Từ 100 món", "Từ 300 món")): p67.append(txt(x, 65, w_, ("Đầu bảng phải" if r else "Đầu bảng", t)))
    Y, R = 68, 45 / MM; p67.append(hair(X, Y, 176, 0, .9))
    for k, ((x, w_, r), st) in enumerate(zip(cols, ("Giá tên", "Giá cỡ", "Giá số", "Giá số", "Giá số"))): p67.append(txt(x, Y + 9.9, w_, *[(st, str(g[k])) for g in GIA]))
    p67 += [hair(X, Y + R * i, 176, 0, .9 if i == 6 else .25) for i in range(1, 7)]
    ys = [193, 204.6, 216.2, 233.2, 244.8]
    for (a, b), y in zip(DK, ys): p67 += [txt(X, y + 7.2, 56, ("Nhãn", a)), txt(X + 60.3, y + 7.2, 115.7, ("Chữ thân gọn", b.replace("Hàng nứt, mẻ khi", "Hàng nứt, mẻ\nkhi")))]
    p67 += [hair(X, y, 176, 0) for y in ys] + [fo(6, 0), fo(7, 1)]
    phone, addr = ("0900 000 000 · 028 0000 0000", "Số 123 Đường Tên Rất Dài Của Xưởng, Phường Tên Phường, Thành phố") if full else ("[Số điện thoại]", "[Địa chỉ xưởng]")
    p8 = [rect(-3, -3, 216, 303, "Quyt"), pic("ly-bia", 66, 142, 160), txt(17, 36, 190, ("Tiêu đề bìa sau", "KỂ CHO CHÚNG TÔI\nNGHE VỀ QUÁN\nCỦA BẠN")), txt(17, 92, 176, ("Liên hệ", "xinchao@lomay.example"), ("Liên hệ", phone), ("Liên hệ", addr)), txt(17, 283, 46, ("Ghi chú", "Xưởng, sản phẩm và giá\ntrong brochure này là hư cấu."))]
    return [(1, p1), (2, p23), (2, p45), (2, p67), (1, p8)]
# ---------- HTML -> PDF
SERIF = "https://fonts.gstatic.com/s/sourceserif4/v15/vEFy2_tTDB4M7-auWDN0ahZJW3IX2ih5nk3AucvUHf6OAVIJmeUDygwjihdqrhw.ttf"                                       # static TTF: the variable build lands in the PDF as Type 3, which printers reject
JS = """const mm=96/25.4,cv=document.createElement('canvas').getContext('2d');window.go=async()=>{await Promise.all(['300 20px "Be Vietnam Pro"','400 20px "Be Vietnam Pro"','500 20px "Be Vietnam Pro"','400 20px "Source Serif 4"'].map(f=>document.fonts.load(f,'Mỗi mẻ ữ')));
for(const d of document.querySelectorAll('.wrap')){const e=JSON.parse(d.dataset.e);for(const b of JSON.parse(d.dataset.b)){const L=b.l*.352778,px=b.s*96/72;cv.font=`400 ${px}px "Source Serif 4"`;const tw=t=>cv.measureText(t).width/mm*1.012;let y=b.y;
 const span=y=>{let l=1e9,r=-1e9;for(let k=Math.floor(y-1);k<=Math.ceil(y+L+1);k++)if(e[k]){l=Math.min(l,e[k][0]);r=Math.max(r,e[k][1])}return b.side=='L'?[Math.max(17,l-6-b.w),l-6]:[r+6,Math.min(403,r+6+b.w)]};
 for(const t of b.t){let best;for(let f=1;f>=.8;f-=.02){let ws=t.split(' '),o=[],yy=y;while(ws.length){const [a,z]=span(yy),w=(z-a)*f;let s=ws.shift();while(ws.length&&tw(s+' '+ws[0])<=w)s+=' '+ws.shift();o.push([s,yy,a,z]);yy+=L}const last=o.at(-1);best=best||[o,yy];if(tw(last[0])>=(last[3]-last[2])*.38&&last[0].split(' ').length>2){best=[o,yy];break}}
  for(const[s,yy,a,z]of best[0]){const n=document.createElement('p');n.className='ln';n.textContent=s;n.style.cssText=`top:${yy}mm;font-size:${b.s}pt;line-height:${b.l}pt;`+(b.side=='L'?`right:${420-z}mm`:`left:${a}mm`);d.append(n)}y=best[1]+L*.6}d.dataset.end=y}}};go();"""
CSS = ("""@import url("https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@300;400;500&display=block");\n@font-face{font-family:"Source Serif 4";src:url("%s")}*{box-sizing:border-box;margin:0;padding:0}
section{position:relative;overflow:clip;contain:strict;break-after:page;background:#fff}section:last-of-type{break-after:auto}.in{position:absolute;width:420mm;height:297mm}.in>*,.wrap p{position:absolute}.t p{white-space:pre}.ln{font-family:"Source Serif 4";white-space:nowrap;color:rgb(28,27,31)}""" % SERIF)
WT = {"Light": 300, "Regular": 400, "Medium": 500}; rgb = lambda c: "rgb(%d,%d,%d)" % COL[c]
def html_item(i):
    k = i[0]
    if k == "rect": return f'<div style="left:{i[1]}mm;top:{i[2]}mm;width:{i[3]}mm;height:{i[4]}mm;background:{rgb(i[5])}"></div>'
    if k == "line": _, x, y, w, h, t = i; return f'<div style="left:{x}mm;top:calc({y}mm - {0 if h else t / 2}pt);width:{f"{w}mm" if w else f"{t}pt"};height:{f"{h}mm" if h else f"{t}pt"};background:{rgb("Dem")}"></div>'
    if k == "pic": return f'<img src="{(G / (i[1] + ".png")).as_uri()}" style="left:{i[2]}mm;top:{i[3]}mm;width:{i[4]}mm">'
    if k == "wrap": return f"<div class='wrap' data-e='{json.dumps(EDGE)}' data-b='{json.dumps([dict(t=i[1], side='R', y=66, w=88, s=11.5, l=16.5)], ensure_ascii=False)}'></div>"
    _, x, y, w, h, ps = i; o = ""
    for st, t in ps:
        f, fs, sz, ld, c, tr, af, al = S[st]; up = ld / 2 - sz * (.3675 if f == B else .35)      # CSS centres the line; IDML puts the baseline one leading below the frame top
        o += f'<p style="font:{WT[fs]} {sz}pt/{ld}pt \'{f}\';letter-spacing:{tr / 1000}em;color:{rgb(c)};margin-bottom:{af}pt;text-align:{"right" if al == "r" else "left"};position:relative;top:{up}pt">{escape(t)}</p>'
    return f'<div class="t" style="left:{x}mm;top:{y}mm;width:{w}mm">{o}</div>'
def pdf(out, pg, single):
    secs = ""
    for n, items in pg:
        body = "".join(map(html_item, items))
        for j in (range(n) if single else [0]):
            w, h, dx, dy = (216, 303, 3 - 210 * j, 3) if single else (210 * n, 297, 0, 0)
            secs += f'<section style="width:{w}mm;height:{h}mm;{"" if single else f"page:n{n}"}"><div class="in" style="left:{dx}mm;top:{dy}mm">{body}</div></section>'
    size = "@page{size:216mm 303mm;margin:0}" if single else "@page n1{size:210mm 297mm;margin:0}@page n2{size:420mm 297mm;margin:0}"
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "p.html"; f.write_text(f'<!doctype html><html lang="vi"><meta charset="utf-8"><title>Lò Mây · brochure</title><style>{CSS}{size}</style>{secs}<script>{JS}</script></html>')
        subprocess.run([CHROME, "--headless=new", f"--user-data-dir={d}/c", "--no-pdf-header-footer", "--virtual-time-budget=15000", f"--print-to-pdf={d}/o.pdf", f.as_uri()], capture_output=True, timeout=120, check=True)
        doc = fitz.open(f"{d}/o.pdf")
        big = max(s["size"] for b in doc[0].get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"])
        assert abs(big - 118) < .5, f"Chrome scaled the page: cover title is {big:.1f} pt, not 118"      # it shrinks pages whose content is wider than the paper
        if single:
            for p in doc: p.set_trimbox(fitz.Rect(3 * MM, 3 * MM, 213 * MM, 300 * MM)); p.set_bleedbox(p.mediabox)
        else: doc.rewrite_images(dpi_threshold=200, dpi_target=150, quality=88)      # reading copy: small enough to track
        doc.save(out, garbage=3, deflate=True)
    return out
if __name__ == "__main__":
    full = "--day" in sys.argv; D = Path(tempfile.gettempdir()) if full else HERE
    for name, single in (("lo-may-in.pdf", True), ("lo-may-xem.pdf", False)): print(pdf(D / name, pages(full), single))
    if not full:
        import idml; print(idml.build(HERE / "lo-may-sua.idml", pages()))
