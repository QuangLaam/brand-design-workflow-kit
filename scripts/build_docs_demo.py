#!/usr/bin/env python3
"""Deterministic builder for Brand Design Workflow Kit static GitHub Pages demo.

Generates:
  - docs/.nojekyll
  - docs/favicon-16x16.png, docs/favicon-32x32.png, docs/apple-touch-icon.png
  - docs/assets/cases/{design-os-games,kestrel-demo}/... (web-sized proofs + verbatim SVGs + tokens)
  - docs/assets/cases.json
  - docs/images/cover.png (1600x900 2x-supersampled studio cyclorama hero)
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "docs"
CASES_DIR = DOCS_DIR / "assets" / "cases"
IMAGES_DIR = DOCS_DIR / "images"
EXAMPLES_DIR = REPO_ROOT / "examples"


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        p = Path(path)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


SANS_BOLD = [
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
SANS_REG = [
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]
MONO_FONT = [
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Monaco.ttf",
    "/System/Library/Fonts/Courier.ttc",
]


def _font(kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if kind == "mono":
        return _load_font(MONO_FONT, size)
    if kind == "bold":
        f = _load_font(SANS_BOLD, size)
        return f
    return _load_font(SANS_REG, size)


def _rasterize_svg(svg_path: Path, width: int, height: int) -> Image.Image:
    with tempfile.TemporaryDirectory() as tmp:
        out_png = Path(tmp) / "render.png"
        rsvg = shutil.which("rsvg-convert")
        if rsvg:
            subprocess.run(
                [rsvg, "-w", str(width), "-h", str(height), "-o", str(out_png), str(svg_path)],
                check=True,
            )
            return Image.open(out_png).convert("RGBA")
        magick = shutil.which("magick")
        if magick:
            subprocess.run(
                [magick, "-background", "none", str(svg_path), "-resize", f"{width}x{height}", str(out_png)],
                check=True,
            )
            return Image.open(out_png).convert("RGBA")
    raise RuntimeError("Need rsvg-convert or ImageMagick to rasterize SVG assets for cover.png")


def _parse_svg_anchors_and_handles(svg_path: Path) -> tuple[list[tuple[float, float]], list[tuple[tuple[float, float], tuple[float, float]]]]:
    """Extract anchor points and Cubic/Quadratic control handles from <g id='symbol'>."""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    anchors: list[tuple[float, float]] = []
    handles: list[tuple[tuple[float, float], tuple[float, float]]] = []

    token_re = re.compile(r"[MLCQZmlcqz]|[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
    for g in root.iter():
        if g.tag.endswith("g") and g.attrib.get("id") == "symbol":
            for p in g.iter():
                if not p.tag.endswith("path"):
                    continue
                d = p.attrib.get("d", "")
                tokens = token_re.findall(d)
                idx = 0
                cur = (0.0, 0.0)
                cmd = ""
                while idx < len(tokens):
                    t = tokens[idx]
                    if t.isalpha():
                        cmd = t
                        idx += 1
                        if cmd in ("Z", "z"):
                            continue
                    if cmd == "M":
                        cur = (float(tokens[idx]), float(tokens[idx + 1]))
                        anchors.append(cur)
                        idx += 2
                        cmd = "L"
                    elif cmd == "L":
                        cur = (float(tokens[idx]), float(tokens[idx + 1]))
                        anchors.append(cur)
                        idx += 2
                    elif cmd == "C":
                        c1 = (float(tokens[idx]), float(tokens[idx + 1]))
                        c2 = (float(tokens[idx + 2]), float(tokens[idx + 3]))
                        end = (float(tokens[idx + 4]), float(tokens[idx + 5]))
                        handles.append((cur, c1))
                        handles.append((end, c2))
                        anchors.append(end)
                        cur = end
                        idx += 6
                    elif cmd == "Q":
                        c1 = (float(tokens[idx]), float(tokens[idx + 1]))
                        end = (float(tokens[idx + 2]), float(tokens[idx + 3]))
                        handles.append((cur, c1))
                        handles.append((end, c1))
                        anchors.append(end)
                        cur = end
                        idx += 4
                    else:
                        idx += 1
    return anchors, handles


def _resize_for_web(src: Path, dst: Path, max_w: int = 1280) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = im.convert("RGB")
        if im.width > max_w:
            nh = round(im.height * max_w / im.width)
            im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
        if dst.suffix.lower() in (".jpg", ".jpeg"):
            im.save(dst, format="JPEG", quality=88, optimize=True)
        else:
            im.save(dst, format="PNG", optimize=True)


def _copy_case_assets() -> dict[str, Any]:
    if CASES_DIR.exists():
        shutil.rmtree(CASES_DIR)
    CASES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. DESIGN:OS Games
    dg_src = EXAMPLES_DIR / "design-os-games"
    dg_dst = CASES_DIR / "design-os-games"
    (dg_dst / "svg").mkdir(parents=True, exist_ok=True)
    (dg_dst / "stages").mkdir(parents=True, exist_ok=True)

    stage_files = [
        ("assets/01_stage1_moodboard.jpg", "stages/01_stage1_moodboard.jpg", "Stage 1", "Moodboard & 3-Lane DNA", "14 internal refs partitioned into 3 non-averaged lanes with Signature Hook: Modular Grid + Colon (:)."),
        ("assets/02_stage3a_peer_sheet_symbol.png", "stages/02_stage3a_peer_sheet_symbol.png", "Stage 3A (Track S)", "Symbol Peer Taste Sheet (5.00/5 PASS)", "S2 Tile Colon holds clean >= 2px channels in 1-bit positive/reversed and 16x16px survival."),
        ("assets/03_stage3a_peer_sheet_wordmark.png", "stages/03_stage3a_peer_sheet_wordmark.png", "Stage 3A (Track W)", "Wordmark Peer Taste Sheet (4.90/5 PASS)", "W2 Tactile Bold pairs unified geometric weight with balanced circular colon geometry."),
        ("assets/04_stage3b_board1_emerald.jpg", "stages/04_stage3b_board1_emerald.jpg", "Stage 3B (Option 1)", "Board 1 — Fill Emerald (#147D58)", "Contrasted against parent Burnt-Amber; rejected at Gate 3B to avoid single-game Wayfill bias."),
        ("assets/05_stage3b_board2_amber.jpg", "stages/05_stage3b_board2_amber.jpg", "Stage 3B (Approved)", "Board 2 — Burnt-Amber (#E36323)", "APPROVED at Gate 3B with deterministic left specimen panel + Inter / Plus Jakarta Sans / JetBrains Mono."),
        ("assets/06_stage4_gate4_diff.png", "stages/06_stage4_gate4_diff.png", "Stage 4", "Gate 4 Visual Diff (94.0% Overlay IoU)", "Pure-<path> master (_00_master_lockup.svg) verified against Board 2 with 0 AST warnings."),
        ("assets/07_stage5_all_variants_cvd_proof.png", "stages/07_stage5_all_variants_cvd_proof.png", "Stage 5", "All 9 SVGs + Machado CVD Strip", "9/9 PASS under strict-warn audit, CMYK gamut bounds, and Deuteranopia/Protanopia checks."),
    ]
    dg_stages = []
    for rel_src, rel_dst, stage_lbl, title, note in stage_files:
        _resize_for_web(dg_src / rel_src, dg_dst / rel_dst, max_w=1280)
        dg_stages.append({
            "stage": stage_lbl,
            "title": title,
            "note": note,
            "image": f"assets/cases/design-os-games/{rel_dst}",
        })

    svg_meta_dg = [
        ("01_symbol_mono_dark.svg", "Symbol Mono Dark", "Light stone/paper surfaces & 16px favicon", "light"),
        ("02_symbol_mono_light.svg", "Symbol Mono Light", "Dark obsidian surfaces & splash screens", "dark"),
        ("03_symbol_avatar_40.svg", "Symbol Avatar 40px", "40x40 circular merchant/GitHub avatar", "light"),
        ("04_wordmark_mono_dark.svg", "Wordmark Mono Dark", "Light web headers & 44px mobile bar", "light"),
        ("05_wordmark_mono_light.svg", "Wordmark Mono Light", "Dark headers & film end cards", "dark"),
        ("06_lockup_horizontal.svg", "Horizontal Lockup", "Hub navigation & documentation headers", "light"),
        ("07_lockup_share_1080.svg", "1080 Share Card Lockup", "1080x1080 result share-card watermark", "stone"),
        ("08_stamp_sticker_mono.svg", "Die-Cut Stamp & Sticker", ">= 1.2mm gap physical craft stamp", "light"),
        ("09_app_icon_square_tile.svg", "App Icon Squircle Tile", "1024x1024 Cubic Bezier iOS/macOS tile", "dark"),
    ]
    shutil.copy2(dg_src / "concepts" / "_00_master_lockup.svg", dg_dst / "svg" / "_00_master_lockup.svg")
    dg_svgs = [{
        "id": "00_master",
        "filename": "_00_master_lockup.svg",
        "label": "Master Lockup (22 Symbol Anchors)",
        "purpose": "Gate 4 mathematical source master (93.96% IoU)",
        "ground": "stone",
        "path": "assets/cases/design-os-games/svg/_00_master_lockup.svg",
        "svg_inline": (dg_src / "concepts" / "_00_master_lockup.svg").read_text(encoding="utf-8"),
    }]
    for fname, lbl, purpose, ground in svg_meta_dg:
        p = dg_src / "deliverables" / "logo-svg" / fname
        shutil.copy2(p, dg_dst / "svg" / fname)
        dg_svgs.append({
            "id": fname.removesuffix(".svg"),
            "filename": fname,
            "label": lbl,
            "purpose": purpose,
            "ground": ground,
            "path": f"assets/cases/design-os-games/svg/{fname}",
            "svg_inline": p.read_text(encoding="utf-8"),
        })

    dg_tokens = json.loads((dg_src / "deliverables" / "tokens" / "brand-tokens.json").read_text(encoding="utf-8"))
    dg_receipt = json.loads((dg_src / "concepts" / "_gate4_receipt.json").read_text(encoding="utf-8"))

    # 2. Kestrel Demo
    ks_src = EXAMPLES_DIR / "kestrel-demo"
    ks_dst = CASES_DIR / "kestrel-demo"
    (ks_dst / "svg").mkdir(parents=True, exist_ok=True)
    (ks_dst / "stages").mkdir(parents=True, exist_ok=True)

    ks_stage_files = [
        ("concepts/_locked_3a/locked_symbol.png", "stages/01_locked_symbol.png", "Stage 3A", "Locked Geometric Beacon (0% Text)", "Orthogonal frame + orange signal core tuned for 16x16px terminal & IDE favicons."),
        ("concepts/board_1_surface_proof.png", "stages/02_board_1_surface_proof.png", "Stage 3B", "Approved Surface Proof Board", "Signal Precision First across dark #0F172A IDE headers and light browser tabs."),
        ("concepts/_gate4_concept_vs_master.png", "stages/03_gate4_concept_vs_master.png", "Stage 4", "Gate 4 Visual Diff (99.42% Overlay IoU)", "Pure-<path> master verified against board_1_surface_proof.png."),
    ]
    ks_stages = []
    for rel_src, rel_dst, stage_lbl, title, note in ks_stage_files:
        _resize_for_web(ks_src / rel_src, ks_dst / rel_dst, max_w=1280)
        ks_stages.append({
            "stage": stage_lbl,
            "title": title,
            "note": note,
            "image": f"assets/cases/kestrel-demo/{rel_dst}",
        })

    ks_svg_meta = [
        ("_00_master_lockup.svg", "Master Symbol Lockup", "90-degree orthogonal frame + #EA580C signal core", "light"),
        ("01_symbol_mono_dark.svg", "Symbol Mono Dark", "Light IDE tabs & 16x16px browser favicon", "light"),
        ("02_symbol_mono_white.svg", "Symbol Mono White", "Dark #0D1117 terminal & IDE surfaces", "dark"),
    ]
    ks_svgs = []
    for fname, lbl, purpose, ground in ks_svg_meta:
        p = ks_src / "deliverables" / "logo-svg" / fname
        shutil.copy2(p, ks_dst / "svg" / fname)
        ks_svgs.append({
            "id": fname.removesuffix(".svg"),
            "filename": fname,
            "label": lbl,
            "purpose": purpose,
            "ground": ground,
            "path": f"assets/cases/kestrel-demo/svg/{fname}",
            "svg_inline": p.read_text(encoding="utf-8"),
        })

    ks_receipt = json.loads((ks_src / "concepts" / "_gate4_receipt.json").read_text(encoding="utf-8"))

    payload = {
        "schema_version": "1.0",
        "cases": [
            {
                "slug": "design-os-games",
                "title": "DESIGN:OS Games",
                "subtitle": "Indie Tactile Logic-Puzzle Studio (8+ WebGL2 Worlds + Fill Hub)",
                "architecture": "combination",
                "style": "geometric",
                "first_principle": "Quiet Tactile Precision Across Every Board",
                "iou_pct": dg_receipt["iou_pct"],
                "min_iou": dg_receipt["min_iou"],
                "master_sha256": dg_receipt["master_svg_sha256"],
                "symbol_anchors": 22,
                "audit_summary": "9/9 PASS, 0 warnings",
                "micro_mode": dg_receipt["micro_mode"],
                "palette": [
                    {"name": "Burnt-Amber", "hex": "#E36323", "role": "Symbol & Brand Accent"},
                    {"name": "Primary Ink", "hex": "#111111", "role": "Wordmark & High-Contrast Copy"},
                    {"name": "Stone Paper", "hex": "#EDEEEE", "role": "Daylight Neutral Canvas"},
                    {"name": "Obsidian", "hex": "#121215", "role": "Dark Studio & End-Card Ground"},
                ],
                "fonts": [
                    {"family": "Plus Jakarta Sans", "weights": "600, 700, 800", "subsets": "latin, latin-ext, vietnamese"},
                    {"family": "Inter", "weights": "400, 500, 600, 700", "subsets": "latin, latin-ext, vietnamese"},
                    {"family": "JetBrains Mono", "weights": "400, 500, 700", "subsets": "latin, latin-ext, vietnamese"},
                ],
                "cli_commands": [
                    "python3 scripts/gate_check.py examples/design-os-games --stage 5",
                    "python3 .agents/skills/brand-design/scripts/verify_svg_suite.py audit examples/design-os-games/deliverables/logo-svg --style geometric --strict-warn",
                    "python3 .agents/skills/brand-design/scripts/verify_svg_suite.py gate4-diff --concept examples/design-os-games/assets/05_stage3b_board2_amber.jpg --master-svg examples/design-os-games/concepts/_00_master_lockup.svg --min-iou 85 --out /tmp/diff.png",
                ],
                "stages": dg_stages,
                "svgs": dg_svgs,
                "tokens": dg_tokens,
            },
            {
                "slug": "kestrel-demo",
                "title": "Kestrel CLI",
                "subtitle": "Developer CLI & Cloud Observability Fixture",
                "architecture": "combination",
                "style": "geometric",
                "first_principle": "Signal Precision First — instant 16x16px IDE & terminal legibility",
                "iou_pct": ks_receipt["iou_pct"],
                "min_iou": ks_receipt["min_iou"],
                "master_sha256": ks_receipt["master_svg_sha256"],
                "symbol_anchors": 12,
                "audit_summary": "3/3 PASS, 0 warnings",
                "micro_mode": ks_receipt["micro_mode"],
                "palette": [
                    {"name": "Signal Orange", "hex": "#EA580C", "role": "Beacon Core Accent"},
                    {"name": "Slate Frame", "hex": "#0F172A", "role": "Orthogonal Outer Frame"},
                    {"name": "Pure Light", "hex": "#FFFFFF", "role": "Light IDE Ground"},
                    {"name": "Terminal Dark", "hex": "#0D1117", "role": "Dark IDE Ground"},
                ],
                "fonts": [
                    {"family": "Inter", "weights": "400, 600, 700", "subsets": "latin"},
                    {"family": "JetBrains Mono", "weights": "400, 700", "subsets": "latin"},
                ],
                "cli_commands": [
                    "python3 scripts/gate_check.py examples/kestrel-demo --stage 5",
                    "python3 .agents/skills/brand-design/scripts/verify_svg_suite.py audit examples/kestrel-demo/deliverables/logo-svg --style geometric --strict-warn",
                ],
                "stages": ks_stages,
                "svgs": ks_svgs,
                "tokens": {
                    "$schema": "https://tr.designtokens.org/format/",
                    "$description": "Fixture tokens for Kestrel CLI",
                    "primitive": {
                        "color": {
                            "frame": {"$value": "#0F172A", "$type": "color"},
                            "signal": {"$value": "#EA580C", "$type": "color"},
                            "surface-light": {"$value": "#FFFFFF", "$type": "color"},
                            "surface-dark": {"$value": "#0D1117", "$type": "color"},
                        }
                    },
                },
            },
        ],
    }

    (DOCS_DIR / "assets" / "cases.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (DOCS_DIR / "assets" / "cases-data.js").write_text(
        "window.__BRAND_CASES__ = " + json.dumps(payload) + ";\n",
        encoding="utf-8",
    )
    return payload


def _build_favicons() -> None:
    src_svg = EXAMPLES_DIR / "design-os-games" / "deliverables" / "logo-svg" / "09_app_icon_square_tile.svg"
    base = _rasterize_svg(src_svg, 512, 512)
    for size, out_name in [(16, "favicon-16x16.png"), (32, "favicon-32x32.png"), (180, "apple-touch-icon.png")]:
        resized = base.resize((size, size), Image.Resampling.LANCZOS)
        resized.save(DOCS_DIR / out_name, format="PNG", optimize=True)


def _draw_shadowed_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int, int] = (255, 255, 255, 255),
    border: tuple[int, int, int, int] = (212, 212, 216, 255),
    shadow_alpha: int = 34,
) -> None:
    x0, y0, x1, y1 = box
    # Ambient + directional soft studio shadow
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0 + 6, y0 + 26, x1 + 6, y1 + 36], radius=radius, fill=(24, 24, 27, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    canvas.alpha_composite(sh)

    sh2 = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd2 = ImageDraw.Draw(sh2)
    sd2.rounded_rectangle([x0, y0 + 4, x1, y1 + 8], radius=radius, fill=(24, 24, 27, 22))
    sh2 = sh2.filter(ImageFilter.GaussianBlur(8))
    canvas.alpha_composite(sh2)

    card = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=border, width=2)
    canvas.alpha_composite(card)


def _paste_rounded_cover(canvas: Image.Image, img_path: Path, box: tuple[int, int, int, int], radius: int) -> None:
    x0, y0, x1, y1 = box
    tw, th = x1 - x0, y1 - y0
    with Image.open(img_path) as raw:
        im = raw.convert("RGBA")
        scale = max(tw / im.width, th / im.height)
        nw, nh = round(im.width * scale), round(im.height * scale)
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - tw) // 2
        top = (nh - th) // 2
        im = im.crop((left, top, left + tw, top + th))

    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw, th], radius=radius, fill=255)
    canvas.paste(im, (x0, y0), mask)
    ImageDraw.Draw(canvas).rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=(224, 224, 228, 255), width=2)


def _paste_rounded_contain(canvas: Image.Image, img_path: Path, box: tuple[int, int, int, int], radius: int, bg=(248, 248, 247, 255)) -> None:
    x0, y0, x1, y1 = box
    tw, th = x1 - x0, y1 - y0
    panel = Image.new("RGBA", (tw, th), bg)
    with Image.open(img_path) as raw:
        im = raw.convert("RGBA")
        scale = min((tw - 16) / im.width, (th - 16) / im.height)
        nw, nh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        panel.alpha_composite(im, ((tw - nw) // 2, (th - nh) // 2))
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw, th], radius=radius, fill=255)
    canvas.paste(panel, (x0, y0), mask)
    ImageDraw.Draw(canvas).rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=(224, 224, 228, 255), width=2)


def _build_cover() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    # 2x supersampled studio canvas (3200x1800 -> 1600x900)
    W, H = 3200, 1800
    canvas = Image.new("RGBA", (W, H), (240, 239, 236, 255))

    # Subtle radial studio cyclorama lighting
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([320, -120, W - 320, H - 180], fill=(252, 252, 250, 235))
    glow = glow.filter(ImageFilter.GaussianBlur(190))
    canvas.alpha_composite(glow)

    draw = ImageDraw.Draw(canvas)
    # Subtle architectural drafting ticks at outer corners
    tick_col = (186, 186, 192, 255)
    for tx, ty, dx, dy in [(72, 72, 28, 28), (W - 72, 72, -28, 28), (72, H - 72, 28, -28), (W - 72, H - 72, -28, -28)]:
        draw.line([(tx, ty), (tx + dx, ty)], fill=tick_col, width=2)
        draw.line([(tx, ty), (tx, ty + dy)], fill=tick_col, width=2)

    f_kicker = _font("mono", 26)
    f_title = _font("bold", 54)
    f_card_lbl = _font("mono", 24)
    f_card_title = _font("bold", 34)
    f_small = _font("mono", 22)

    # Top header strip
    draw.text((120, 86), "BRAND DESIGN WORKFLOW KIT  ·  SURFACE-FIRST & TASTE-ALIGNED PIPELINE", font=f_kicker, fill=(92, 92, 100, 255))
    draw.text((120, 128), "Moodboard to Pure-<path> SVG Suite across 5 Hard Gates", font=f_title, fill=(18, 18, 21, 255))

    # Right pill badge in header
    pill_box = [W - 620, 108, W - 120, 174]
    draw.rounded_rectangle(pill_box, radius=33, fill=(18, 18, 21, 255))
    draw.text((W - 588, 126), "OVERLAY IOU 94.0% · 0 WARNINGS", font=f_small, fill=(244, 244, 245, 255))

    dg_dir = EXAMPLES_DIR / "design-os-games"

    # Left Card: Stage 1 -> 3A Taste & Peer Gate (x: 120..980, y: 248..1590)
    left_box = (120, 248, 980, 1590)
    _draw_shadowed_card(canvas, left_box, radius=28)
    draw = ImageDraw.Draw(canvas)
    draw.text((168, 294), "STAGE 1 → 3A  ·  TASTE & PEER GATE", font=f_card_lbl, fill=(227, 99, 35, 255))
    draw.text((168, 334), "Ref DNA & 1-Bit Survival", font=f_card_title, fill=(18, 18, 21, 255))
    _paste_rounded_cover(canvas, dg_dir / "assets" / "01_stage1_moodboard.jpg", (168, 404, 932, 924), radius=18)
    _paste_rounded_contain(canvas, dg_dir / "assets" / "02_stage3a_peer_sheet_symbol.png", (168, 956, 932, 1492), radius=18)
    draw = ImageDraw.Draw(canvas)
    draw.text((168, 1524), "S2 TILE COLON · 5.00/5 BLIND CRITIC PASS", font=f_small, fill=(82, 82, 91, 255))

    # Center Hero Card: Stage 4 Mathematical Master SVG Construction (x: 1030..2170, y: 248..1590)
    center_box = (1030, 248, 2170, 1590)
    _draw_shadowed_card(canvas, center_box, radius=28, border=(24, 24, 27, 45))
    draw = ImageDraw.Draw(canvas)
    draw.text((1084, 294), "STAGE 4  ·  MATHEMATICAL MASTER VECTOR", font=f_card_lbl, fill=(227, 99, 35, 255))
    draw.text((1084, 334), "Pure-<path> Construction & Anchor Grid", font=f_card_title, fill=(18, 18, 21, 255))

    # Inner CAD drafting stage
    stage_box = (1084, 404, 2116, 1388)
    draw.rounded_rectangle(stage_box, radius=20, fill=(248, 248, 246, 255), outline=(222, 222, 226, 255), width=2)
    # Architectural grid inside CAD stage
    sx0, sy0, sx1, sy1 = stage_box
    grid_step = 64
    for gx in range(sx0 + grid_step, sx1, grid_step):
        draw.line([(gx, sy0 + 4), (gx, sy1 - 4)], fill=(235, 235, 233, 255), width=2)
    for gy in range(sy0 + grid_step, sy1, grid_step):
        draw.line([(sx0 + 4, gy), (sx1 - 4, gy)], fill=(235, 235, 233, 255), width=2)

    # Rasterize _00_master_lockup.svg (1000x800 viewBox) onto the CAD stage
    master_svg = dg_dir / "concepts" / "_00_master_lockup.svg"
    svg_w = sx1 - sx0 - 60
    svg_h = round(svg_w * 800 / 1000)
    ox = sx0 + (sx1 - sx0 - svg_w) // 2
    oy = sy0 + (sy1 - sy0 - svg_h) // 2 + 12
    master_img = _rasterize_svg(master_svg, svg_w, svg_h)
    canvas.alpha_composite(master_img, (ox, oy))

    # Overlay REAL Bezier tangent handles & anchor points parsed from _00_master_lockup.svg
    draw = ImageDraw.Draw(canvas)
    anchors, handles = _parse_svg_anchors_and_handles(master_svg)
    scale_x = svg_w / 1000.0
    scale_y = svg_h / 800.0

    # Bounding guide lines around symbol
    sym_xs = [ox + ax * scale_x for ax, _ in anchors]
    sym_ys = [oy + ay * scale_y for _, ay in anchors]
    if sym_xs and sym_ys:
        bx0, bx1 = min(sym_xs), max(sym_xs)
        by0, by1 = min(sym_ys), max(sym_ys)
        guide_col = (24, 24, 27, 70)
        for gx in (bx0, (bx0 + bx1) / 2, bx1):
            draw.line([(gx, sy0 + 28), (gx, sy1 - 28)], fill=guide_col, width=2)
        for gy in (by0, (by0 + by1) / 2, by1):
            draw.line([(sx0 + 48, gy), (sx1 - 48, gy)], fill=guide_col, width=2)

    # Control handle lines + circular control points
    for p_anchor, p_ctrl in handles:
        ax = ox + p_anchor[0] * scale_x
        ay = oy + p_anchor[1] * scale_y
        cx = ox + p_ctrl[0] * scale_x
        cy = oy + p_ctrl[1] * scale_y
        draw.line([(ax, ay), (cx, cy)], fill=(37, 99, 235, 175), width=2)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 255, 255, 255), outline=(37, 99, 235, 255), width=2)

    # Anchor vertex squares
    for ax_raw, ay_raw in anchors:
        ax = ox + ax_raw * scale_x
        ay = oy + ay_raw * scale_y
        draw.rectangle([ax - 6, ay - 6, ax + 6, ay + 6], fill=(255, 255, 255, 255), outline=(18, 18, 21, 255), width=3)

    # Metric strip inside center card bottom
    metrics = [
        ("OVERLAY IOU", "94.0% (>=85%)"),
        ("SYMBOL ANCHORS", "22 CUBIC PATHS"),
        ("AUDIT GATE", "0 ERRORS / 0 WARN"),
    ]
    mx = 1084
    mw = 326
    for idx, (mk, mv) in enumerate(metrics):
        bx = mx + idx * (mw + 24)
        draw.rounded_rectangle([bx, 1418, bx + mw, 1546], radius=16, fill=(244, 244, 242, 255), outline=(224, 224, 228, 255), width=2)
        draw.text((bx + 24, 1442), mk, font=f_small, fill=(100, 100, 110, 255))
        draw.text((bx + 24, 1484), mv, font=_font("bold", 28), fill=(18, 18, 21, 255))

    # Right Card: Stage 3B Surface Boards & Stage 5 Suite + DTCG Tokens (x: 2220..3080, y: 248..1590)
    right_box = (2220, 248, 3080, 1590)
    _draw_shadowed_card(canvas, right_box, radius=28)
    draw = ImageDraw.Draw(canvas)
    draw.text((2268, 294), "STAGE 3B & 5  ·  SURFACE & CVD SUITE", font=f_card_lbl, fill=(227, 99, 35, 255))
    draw.text((2268, 334), "Surface Proofs, Tokens & CVD", font=f_card_title, fill=(18, 18, 21, 255))
    _paste_rounded_cover(canvas, dg_dir / "assets" / "05_stage3b_board2_amber.jpg", (2268, 404, 3032, 868), radius=18)
    _paste_rounded_contain(canvas, dg_dir / "assets" / "07_stage5_all_variants_cvd_proof.png", (2268, 900, 3032, 1388), radius=18)

    # 4 Token Swatches at bottom of right card
    draw = ImageDraw.Draw(canvas)
    swatches = [
        ("#E36323", (227, 99, 35, 255), (255, 255, 255, 255)),
        ("#111111", (17, 17, 17, 255), (255, 255, 255, 255)),
        ("#EDEEEE", (237, 238, 238, 255), (18, 18, 21, 255)),
        ("#121215", (18, 18, 21, 255), (255, 255, 255, 255)),
    ]
    sw_x = 2268
    sw_w = 179
    for idx, (hex_txt, bgc, fgc) in enumerate(swatches):
        sx = sw_x + idx * (sw_w + 16)
        draw.rounded_rectangle([sx, 1418, sx + sw_w, 1546], radius=16, fill=bgc, outline=(212, 212, 216, 255), width=2)
        draw.text((sx + 20, 1492), hex_txt, font=f_small, fill=fgc)

    # Bottom technical specification bar
    draw.line([(120, 1656), (W - 120, 1656)], fill=(214, 214, 218, 255), width=2)
    draw.text((120, 1686), "PYTHON 3.10+ STDLIB + PILLOW  ·  ZERO RANDOM MOCKUPS  ·  W3C DTCG TOKENS  ·  MACHADO CVD  ·  SIL OFL SUBSET LOCK", font=f_small, fill=(82, 82, 91, 255))
    draw.text((W - 436, 1686), "examples/design-os-games", font=f_small, fill=(18, 18, 21, 255))

    final = canvas.convert("RGB").resize((1600, 900), Image.Resampling.LANCZOS)
    final.save(IMAGES_DIR / "cover.png", format="PNG", optimize=True)


def main() -> int:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    payload = _copy_case_assets()
    _build_favicons()
    _build_cover()
    print(f"[✓] Built docs demo assets for {len(payload['cases'])} case studies -> {DOCS_DIR}")
    print(f"[✓] Built 1600x900 studio cover -> {IMAGES_DIR / 'cover.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
