#!/usr/bin/env python3
"""SVG Production Audit, Stage 4 Concept-vs-Master Visual Diff, and Proof Sheet Renderer.

Subcommands:
    audit        Validate pure-<path> XML AST, semantic <g id="..."> groups, strokes, knockouts,
                 and context-aware geometric/optical rules (--style geometric|organic)
    gate4-diff   Render side-by-side Concept Board vs. Master SVG visual comparison PNG
                 (with optional --qa-strip internal Squint/Mirror/180-deg self-audit strip)
    render-proof Render all production SVGs into a composite proof sheet PNG

Usage:
    python3 .agents/skills/brand-design/scripts/verify_svg_suite.py audit ./projects/jang/deliverables/logo-svg
    python3 .agents/skills/brand-design/scripts/verify_svg_suite.py gate4-diff \
      --concept ./projects/jang/concepts/concept_c_modular_grid_system.png \
      --master-svg ./projects/jang/deliverables/logo-svg/_00_master_lockup.svg \
      --out ./projects/jang/concepts/_gate4_concept_vs_master.png
"""

from __future__ import annotations

import argparse
import colorsys
import copy
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ALLOWED_TAGS = {"svg", "g", "path", "defs", "clipPath", "title", "desc"}
SKIP_GEOM_TAGS = {"defs", "clipPath", "title", "desc"}
CLEAN_ANGLES = (0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180)
IDENTITY_MATRIX = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)

NAMED_COLORS = {
    "black": "#000000",
    "white": "#ffffff",
    "red": "#ff0000",
    "green": "#008000",
    "blue": "#0000ff",
    "yellow": "#ffff00",
    "orange": "#ffa500",
    "purple": "#800080",
    "gray": "#808080",
    "grey": "#808080",
    "silver": "#c0c0c0",
    "navy": "#000080",
    "teal": "#008080",
    "maroon": "#800000",
    "lime": "#00ff00",
    "aqua": "#00ffff",
    "cyan": "#00ffff",
    "fuchsia": "#ff00ff",
    "magenta": "#ff00ff",
    "olive": "#808000",
    "pink": "#ffc0cb",
    "brown": "#a52a2a",
    "gold": "#ffd700",
    "indigo": "#4b0082",
    "violet": "#ee82ee",
}
HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
RGB_RE = re.compile(r"^rgba?\(\s*([\d.]+%?)\s*,\s*([\d.]+%?)\s*,\s*([\d.]+%?)")
NUM_RE = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
ARGC = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_viewbox(vb_str: str | None) -> tuple[float, float, float, float] | None:
    if not vb_str:
        return None
    parts = re.split(r"[\s,]+", vb_str.strip())
    if len(parts) != 4:
        return None
    try:
        x, y, w, h = (float(p) for p in parts)
        if w <= 0 or h <= 0:
            return None
        return x, y, w, h
    except ValueError:
        return None


# ----------------------------------------------------------------------------- color & contrast


def normalize_color(value: str | None) -> str | None:
    """Normalize hex / named / rgb() color into '#rrggbb'; return None for none/transparent/inherit/url."""
    if not value:
        return None
    v = value.strip().lower()
    if v in ("none", "transparent", "inherit", "currentcolor") or v.startswith("url("):
        return None
    m = HEX_RE.fullmatch(v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return "#" + h
    if v in NAMED_COLORS:
        return NAMED_COLORS[v]
    m = RGB_RE.match(v)
    if m:
        vals: list[int] = []
        for comp in m.groups():
            vals.append(round(float(comp[:-1]) * 2.55) if comp.endswith("%") else round(float(comp)))
        return "#%02x%02x%02x" % tuple(max(0, min(255, c)) for c in vals)
    return None


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    return int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)


def lightness(hx: str) -> float:
    r, g, b = (c / 255.0 for c in hex_to_rgb(hx))
    return colorsys.rgb_to_hls(r, g, b)[1]


def saturation(hx: str) -> float:
    r, g, b = (c / 255.0 for c in hex_to_rgb(hx))
    return colorsys.rgb_to_hls(r, g, b)[2]


def relative_luminance(hx: str) -> float:
    def chan(c: int) -> float:
        cf = c / 255.0
        return cf / 12.92 if cf <= 0.03928 else ((cf + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hx)
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    la = relative_luminance(hex_a)
    lb = relative_luminance(hex_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def parse_style_props(elem: ET.Element) -> dict[str, str]:
    props: dict[str, str] = {}
    style = elem.attrib.get("style", "")
    if not style:
        return props
    for part in style.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            props[k.strip().lower()] = v.strip()
    return props


def resolve_paint(
    elem: ET.Element, parent_map: dict[ET.Element, ET.Element], prop: str = "fill"
) -> str | None:
    """Resolve effective fill or stroke across ancestors: '#rrggbb', 'url', or None."""
    node: ET.Element | None = elem
    while node is not None:
        props = parse_style_props(node)
        val = props.get(prop, node.attrib.get(prop))
        if val is not None and val.strip().lower() != "inherit":
            low = val.strip().lower()
            if low in ("none", "transparent"):
                return None
            if low.startswith("url("):
                return "url"
            return normalize_color(val)
        node = parent_map.get(node)
    return "#000000" if prop == "fill" else None


# ----------------------------------------------------------------------------- transforms & path geometry


def mat_mul(a: tuple[float, ...], b: tuple[float, ...]) -> tuple[float, ...]:
    return (
        a[0] * b[0] + a[2] * b[1],
        a[1] * b[0] + a[3] * b[1],
        a[0] * b[2] + a[2] * b[3],
        a[1] * b[2] + a[3] * b[3],
        a[0] * b[4] + a[2] * b[5] + a[4],
        a[1] * b[4] + a[3] * b[5] + a[5],
    )


def parse_transform(s: str | None) -> tuple[float, ...]:
    m = IDENTITY_MATRIX
    if not s:
        return m
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s):
        v = [float(x) for x in NUM_RE.findall(args)]
        if name == "matrix" and len(v) == 6:
            t: tuple[float, ...] = tuple(v)
        elif name == "translate" and len(v) >= 1:
            t = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == "scale" and len(v) >= 1:
            t = (v[0], 0.0, 0.0, v[1] if len(v) > 1 else v[0], 0.0, 0.0)
        elif name == "rotate" and len(v) >= 1:
            a = math.radians(v[0])
            r = (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0.0, 0.0)
            if len(v) == 3:
                t = mat_mul(mat_mul((1.0, 0.0, 0.0, 1.0, v[1], v[2]), r), (1.0, 0.0, 0.0, 1.0, -v[1], -v[2]))
            else:
                t = r
        elif name == "skewX" and len(v) >= 1:
            t = (1.0, 0.0, math.tan(math.radians(v[0])), 1.0, 0.0, 0.0)
        elif name == "skewY" and len(v) >= 1:
            t = (1.0, math.tan(math.radians(v[0])), 0.0, 1.0, 0.0, 0.0)
        else:
            continue
        m = mat_mul(m, t)
    return m


def apply_pt(m: tuple[float, ...], pt: tuple[float, float]) -> tuple[float, float]:
    x, y = pt
    return (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])


def tokenize_path(d: str) -> list[str]:
    """Split path 'd' into commands and numbers, handling compact arc flags (e.g. 'a10 10 0 0110 10')."""
    out: list[str] = []
    i, n = 0, len(d)
    cmd: str | None = None
    argi = 0
    while i < n:
        ch = d[i]
        if ch.isspace() or ch == ",":
            i += 1
            continue
        if ch.isalpha() and ch not in "eE":
            cmd, argi = ch.upper(), 0
            out.append(ch)
            i += 1
            continue
        if cmd == "A" and argi % 7 in (3, 4) and ch in "01":
            out.append(ch)
            argi += 1
            i += 1
            continue
        m = NUM_RE.match(d, i)
        if not m:
            i += 1
            continue
        out.append(m.group(0))
        argi += 1
        i = m.end()
    return out


def parse_path(d: str) -> list[list[tuple]]:
    """Parse SVG path data into subpaths of absolute segments: L, C, Q, A."""
    tokens = tokenize_path(d)
    subpaths: list[list[tuple]] = []
    seg_list: list[tuple] = []
    cur = start = (0.0, 0.0)
    last_ctrl: tuple[float, float] | None = None
    last_cmd: str | None = None
    cmd: str | None = None
    i = 0

    def next_num() -> float:
        nonlocal i
        v = float(tokens[i])
        i += 1
        return v

    while i < len(tokens):
        t = tokens[i]
        if len(t) == 1 and t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                if seg_list:
                    if cur != start:
                        seg_list.append(("L", cur, start))
                    subpaths.append(seg_list)
                    seg_list = []
                cur = start
                last_ctrl, last_cmd = None, "Z"
                continue
        if cmd is None:
            i += 1
            continue

        up = cmd.upper()
        rel = cmd.islower()
        need = ARGC.get(up, 0)
        if i + need > len(tokens) or any(len(tokens[j]) == 1 and tokens[j].isalpha() for j in range(i, i + need)):
            i += 1
            continue

        ox, oy = cur if rel else (0.0, 0.0)
        if up == "M":
            x, y = next_num() + ox, next_num() + oy
            if seg_list:
                subpaths.append(seg_list)
                seg_list = []
            cur = start = (x, y)
            cmd = "l" if rel else "L"
            last_ctrl = None
        elif up == "L":
            p = (next_num() + ox, next_num() + oy)
            seg_list.append(("L", cur, p))
            cur, last_ctrl = p, None
        elif up == "H":
            x = next_num() + (cur[0] if rel else 0.0)
            p = (x, cur[1])
            seg_list.append(("L", cur, p))
            cur, last_ctrl = p, None
        elif up == "V":
            y = next_num() + (cur[1] if rel else 0.0)
            p = (cur[0], y)
            seg_list.append(("L", cur, p))
            cur, last_ctrl = p, None
        elif up == "C":
            c1 = (next_num() + ox, next_num() + oy)
            c2 = (next_num() + ox, next_num() + oy)
            p = (next_num() + ox, next_num() + oy)
            seg_list.append(("C", cur, c1, c2, p))
            cur, last_ctrl = p, c2
        elif up == "S":
            if last_cmd in ("C", "S") and last_ctrl is not None:
                c1 = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1])
            else:
                c1 = cur
            c2 = (next_num() + ox, next_num() + oy)
            p = (next_num() + ox, next_num() + oy)
            seg_list.append(("C", cur, c1, c2, p))
            cur, last_ctrl = p, c2
        elif up == "Q":
            c = (next_num() + ox, next_num() + oy)
            p = (next_num() + ox, next_num() + oy)
            seg_list.append(("Q", cur, c, p))
            cur, last_ctrl = p, c
        elif up == "T":
            if last_cmd in ("Q", "T") and last_ctrl is not None:
                c = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1])
            else:
                c = cur
            p = (next_num() + ox, next_num() + oy)
            seg_list.append(("Q", cur, c, p))
            cur, last_ctrl = p, c
        elif up == "A":
            rx, ry, rot = abs(next_num()), abs(next_num()), next_num()
            fa, fs = next_num(), next_num()
            p = (next_num() + ox, next_num() + oy)
            seg_list.append(("A", cur, p, (rx, ry, rot, int(fa) != 0, int(fs) != 0)))
            cur, last_ctrl = p, None
        last_cmd = up if up != "M" else "L"

    if seg_list:
        subpaths.append(seg_list)
    return subpaths


def _arc_points(
    p0: tuple[float, float], p1: tuple[float, float], params: tuple[float, float, float, bool, bool], steps: int = 24
) -> list[tuple[float, float]]:
    rx, ry, phi_deg, fa, fs = params
    if rx == 0.0 or ry == 0.0 or (rx ** 2) == 0.0 or (ry ** 2) == 0.0 or p0 == p1:
        return [p0, p1]
    phi = math.radians(phi_deg)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (p0[0] - p1[0]) / 2.0, (p0[1] - p1[1]) / 2.0
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = (x1p ** 2) / (rx ** 2) + (y1p ** 2) / (ry ** 2)
    if lam > 1.0:
        s = math.sqrt(lam)
        rx *= s
        ry *= s
    num_ = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    coef = math.sqrt(max(0.0, num_ / den)) if den else 0.0
    if fa == fs:
        coef = -coef
    cxp = coef * rx * y1p / ry
    cyp = -coef * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (p0[0] + p1[0]) / 2.0
    cy = sp * cxp + cp * cyp + (p0[1] + p1[1]) / 2.0

    def ang(u: tuple[float, float], v: tuple[float, float]) -> float:
        return math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])

    ux, uy = (x1p - cxp) / rx, (y1p - cyp) / ry
    vx, vy = (-x1p - cxp) / rx, (-y1p - cyp) / ry
    t1 = ang((1.0, 0.0), (ux, uy))
    dt = ang((ux, uy), (vx, vy))
    if not fs and dt > 0:
        dt -= 2.0 * math.pi
    elif fs and dt < 0:
        dt += 2.0 * math.pi

    pts: list[tuple[float, float]] = []
    for k in range(steps + 1):
        t = t1 + dt * k / steps
        x = cx + rx * math.cos(t) * cp - ry * math.sin(t) * sp
        y = cy + rx * math.cos(t) * sp + ry * math.sin(t) * cp
        pts.append((x, y))
    return pts


def segment_points(seg: tuple, steps: int = 16) -> list[tuple[float, float]]:
    kind = seg[0]
    if kind == "L":
        return [seg[1], seg[2]]
    if kind == "C":
        p0, c1, c2, p1 = seg[1:]
        pts: list[tuple[float, float]] = []
        for k in range(steps + 1):
            t = k / steps
            mt = 1.0 - t
            pts.append(
                (
                    mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p1[0],
                    mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p1[1],
                )
            )
        return pts
    if kind == "Q":
        p0, c, p1 = seg[1:]
        pts = []
        for k in range(steps + 1):
            t = k / steps
            mt = 1.0 - t
            pts.append(
                (
                    mt * mt * p0[0] + 2 * mt * t * c[0] + t * t * p1[0],
                    mt * mt * p0[1] + 2 * mt * t * c[1] + t * t * p1[1],
                )
            )
        return pts
    if kind == "A":
        return _arc_points(seg[1], seg[2], seg[3], steps=24)
    return []


def bbox_of(points: list[tuple[float, float]]) -> tuple[float, float, float, float] | None:
    if not points:
        return None
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def union_bbox(
    a: tuple[float, float, float, float] | None, b: tuple[float, float, float, float] | None
) -> tuple[float, float, float, float] | None:
    if a is None:
        return b
    if b is None:
        return a
    return min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])


def collect_visible_paths(
    root: ET.Element,
) -> list[dict]:
    """Walk SVG tree in paint order, returning path records with composed transforms & ancestor IDs."""
    records: list[dict] = []

    def walk(elem: ET.Element, matrix: tuple[float, ...], anc_ids: list[str], hidden: bool) -> None:
        tag = strip_ns(elem.tag)
        if tag in SKIP_GEOM_TAGS:
            hidden = True
        mm = mat_mul(matrix, parse_transform(elem.attrib.get("transform")))
        gid = elem.attrib.get("id", "").strip()
        cur_anc = anc_ids + ([gid] if gid else [])

        if tag == "path" and not hidden:
            d_str = elem.attrib.get("d", "").strip()
            subpaths = parse_path(d_str) if d_str else []
            sub_boxes: list[tuple[float, float, float, float]] = []
            lines: list[tuple[float, float, tuple[float, float], tuple[float, float]]] = []
            cubics: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]] = []
            all_pts: list[tuple[float, float]] = []
            for sp in subpaths:
                sp_pts: list[tuple[float, float]] = []
                for seg in sp:
                    pts = [apply_pt(mm, p) for p in segment_points(seg)]
                    sp_pts.extend(pts)
                    all_pts.extend(pts)
                    if seg[0] == "L":
                        a, b = apply_pt(mm, seg[1]), apply_pt(mm, seg[2])
                        length = math.hypot(b[0] - a[0], b[1] - a[1])
                        if length > 0.0:
                            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180.0
                            lines.append((ang, length, a, b))
                    elif seg[0] == "C":
                        cubics.append((
                            apply_pt(mm, seg[1]),
                            apply_pt(mm, seg[2]),
                            apply_pt(mm, seg[3]),
                            apply_pt(mm, seg[4]),
                        ))
                sbb = bbox_of(sp_pts)
                if sbb is not None:
                    sub_boxes.append(sbb)

            records.append(
                {
                    "elem": elem,
                    "d": d_str,
                    "ancestor_ids": cur_anc,
                    "subpaths": subpaths,
                    "sub_boxes": sub_boxes,
                    "bbox": bbox_of(all_pts),
                    "lines": lines,
                    "cubics": cubics,
                }
            )

        for child in elem:
            walk(child, mm, cur_anc, hidden)

    walk(root, IDENTITY_MATRIX, [], False)
    return records


# ----------------------------------------------------------------------------- 2-tier context-aware audit


def _is_carrier_context(ancestor_ids: list[str]) -> bool:
    for gid in ancestor_ids:
        low = gid.lower()
        if low == "carrier" or any(tok in low for tok in ("carrier", "tile", "badge_bg")):
            return True
    return False


def _is_muted_id(gid: str) -> bool:
    low = gid.lower()
    return any(tok in low for tok in ("inactive", "muted", "grid_bg"))


def _is_hidden_elem(elem: ET.Element, parent_map: dict[ET.Element, ET.Element]) -> bool:
    """Return True if element or any ancestor hides rendering via display/visibility/opacity."""
    cur: ET.Element | None = elem
    while cur is not None:
        props = parse_style_props(cur)
        disp = (props.get("display") or cur.attrib.get("display") or "").strip().lower()
        vis = (props.get("visibility") or cur.attrib.get("visibility") or "").strip().lower()
        if disp == "none" or vis in {"hidden", "collapse"}:
            return True
        for op_attr in ("opacity", "fill-opacity"):
            raw_op = props.get(op_attr, cur.attrib.get(op_attr))
            if raw_op is not None:
                try:
                    if float(raw_op.strip()) <= 0.0:
                        return True
                except ValueError:
                    pass
        cur = parent_map.get(cur)
    return False


def _is_symbol_like_id(gid: str) -> bool:
    low = gid.lower()
    return any(tok in low for tok in ("symbol", "submark", "monogram"))


def srgb_to_cmyk(hx: str) -> tuple[int, int, int, int]:
    """Convert hex color to rounded CMYK percentages (0-100)."""
    r, g, b = (c / 255.0 for c in hex_to_rgb(hx))
    k = 1.0 - max(r, g, b)
    if k >= 0.999:
        return 0, 0, 0, 100
    c = (1.0 - r - k) / (1.0 - k)
    m = (1.0 - g - k) / (1.0 - k)
    y = (1.0 - b - k) / (1.0 - k)
    return round(c * 100), round(m * 100), round(y * 100), round(k * 100)


def is_out_of_cmyk_gamut(hx: str) -> bool:
    """Flag saturated screen-only sRGB hues (neon greens, electric cyans/blues, vivid magentas) that dull in CMYK."""
    r, g, b = (c / 255.0 for c in hex_to_rgb(hx))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    hue_deg = h * 360.0
    if s < 0.78 or v < 0.72:
        return False
    if 85.0 <= hue_deg <= 255.0 and s >= 0.80 and v >= 0.78:
        return True
    if 285.0 <= hue_deg <= 335.0 and s >= 0.85 and v >= 0.82:
        return True
    return False


# Machado et al. (2009) severity 1.0 linear-sRGB simulation matrices for CVD checks
_CVD_MATRICES: dict[str, tuple[tuple[float, float, float], ...]] = {
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
}


def simulate_cvd_image(rgb_img: Image.Image, kind: str) -> Image.Image:
    """Simulate deuteranopia or protanopia on an RGB Pillow image using Machado (2009) matrices."""
    mat = _CVD_MATRICES[kind]
    srgb_to_lin = [
        (i / 255.0) / 12.92 if (i / 255.0) <= 0.04045 else ((i / 255.0 + 0.055) / 1.055) ** 2.4
        for i in range(256)
    ]

    def _lin_to_u8(val: float) -> int:
        clamped = max(0.0, min(1.0, val))
        s = clamped * 12.92 if clamped <= 0.0031308 else 1.055 * (clamped ** (1.0 / 2.4)) - 0.055
        return max(0, min(255, round(s * 255.0)))

    src = rgb_img.convert("RGB")
    pix = list(getattr(src, "get_flattened_data", src.getdata)())
    m0, m1, m2 = mat
    out_pix = []
    for r, g, b in pix:
        lr, lg, lb = srgb_to_lin[r], srgb_to_lin[g], srgb_to_lin[b]
        nr = m0[0] * lr + m0[1] * lg + m0[2] * lb
        ng = m1[0] * lr + m1[1] * lg + m1[2] * lb
        nb = m2[0] * lr + m2[1] * lg + m2[2] * lb
        out_pix.append((_lin_to_u8(nr), _lin_to_u8(ng), _lin_to_u8(nb)))
    out = Image.new("RGB", src.size)
    out.putdata(out_pix)
    return out


def audit_single_svg(
    svg_path: Path, style: str = "geometric", bg: str | None = None, check_cmyk: bool = False
) -> tuple[list[str], list[str]]:
    """Return (hard_errors, warnings) for one SVG file."""
    hard_errors: list[str] = []
    warnings: list[str] = []

    try:
        raw_xml = svg_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"{svg_path.name}: Unable to read file: {exc}"], []

    if re.search(r"<!(?:DOCTYPE|ENTITY)\b", raw_xml, re.IGNORECASE):
        return [
            f"{svg_path.name}: Forbidden XML DOCTYPE/ENTITY declaration; production SVGs must be standalone pure markup."
        ], []

    try:
        root = ET.fromstring(raw_xml)
    except ET.ParseError as exc:
        return [f"{svg_path.name}: XML parse error: {exc}"], []
    if strip_ns(root.tag) != "svg":
        hard_errors.append(f"{svg_path.name}: Root element must be <svg>, got <{strip_ns(root.tag)}>")

    vb = parse_viewbox(root.attrib.get("viewBox"))
    if vb is None:
        hard_errors.append(f"{svg_path.name}: Missing or invalid viewBox attribute")

    parent_map = {child: parent for parent in root.iter() for child in parent}
    group_ids: list[str] = []
    path_count = 0
    colors: set[str] = set()
    non_muted_colors: set[str] = set()
    is_mono = "mono" in svg_path.stem.lower()
    unexpanded_strokes = 0

    for elem in root.iter():
        tag = strip_ns(elem.tag)
        if tag not in ALLOWED_TAGS:
            hard_errors.append(
                f"{svg_path.name}: Forbidden SVG element <{tag}> (must be pure <path> inside <g id='...'>)"
            )
        for attr_k, attr_v in elem.attrib.items():
            attr_local = strip_ns(attr_k).lower()
            if attr_local.startswith("on"):
                hard_errors.append(
                    f"{svg_path.name}: Forbidden SVG event-handler attribute '{attr_local}' on <{tag}>"
                )
            elif attr_local == "href":
                v_low = str(attr_v).strip().lower()
                if v_low.startswith(("javascript:", "data:", "http:", "https:")):
                    hard_errors.append(
                        f"{svg_path.name}: Forbidden external/script URI in '{attr_local}' attribute on <{tag}>"
                    )
        if tag == "g":
            gid = elem.attrib.get("id", "").strip()
            if gid:
                group_ids.append(gid)
        elif tag == "path":
            path_count += 1
            if not elem.attrib.get("d", "").strip():
                hard_errors.append(f"{svg_path.name}: Empty <path> without 'd' attribute")

        # Check strokes on visible elements (not inside defs/clipPath)
        in_hidden = any(
            strip_ns(anc.tag) in SKIP_GEOM_TAGS
            for anc in _iter_ancestors(elem, parent_map)
        )
        if not in_hidden and tag in ("svg", "g", "path"):
            props = parse_style_props(elem)
            raw_stroke = props.get("stroke", elem.attrib.get("stroke"))
            raw_stroke_low = raw_stroke.strip().lower() if raw_stroke else ""
            if (
                normalize_color(raw_stroke) is not None
                or raw_stroke_low.startswith("url(")
                or raw_stroke_low == "currentcolor"
            ):
                unexpanded_strokes += 1

    if unexpanded_strokes:
        hard_errors.append(
            f"{svg_path.name}: Found {unexpanded_strokes} element(s) with unexpanded 'stroke'; "
            "convert all strokes to outlined filled <path> geometry."
        )
    if not group_ids:
        hard_errors.append(f"{svg_path.name}: Missing semantic <g id='...'> group")
    if path_count == 0:
        hard_errors.append(f"{svg_path.name}: Contains zero <path> elements")

    records = collect_visible_paths(root)
    overall_bbox: tuple[float, float, float, float] | None = None
    symbol_bbox: tuple[float, float, float, float] | None = None
    painted_boxes: list[tuple[tuple[float, float, float, float], str | None, list[str]]] = []

    visible_painted_paths = 0
    for rec in records:
        elem = rec["elem"]
        anc_ids: list[str] = rec["ancestor_ids"]
        bb = rec["bbox"]
        fill_col = resolve_paint(elem, parent_map, "fill")
        if not _is_hidden_elem(elem, parent_map) and fill_col is not None:
            visible_painted_paths += 1
        if fill_col and fill_col != "url":
            colors.add(fill_col)
            if not any(_is_muted_id(gid) for gid in anc_ids):
                non_muted_colors.add(fill_col)

        if bb is not None:
            overall_bbox = union_bbox(overall_bbox, bb)
            if any(_is_symbol_like_id(gid) for gid in anc_ids):
                symbol_bbox = union_bbox(symbol_bbox, bb)
            painted_boxes.append((bb, fill_col, anc_ids))

        # Mono single-subpath full-canvas background rectangle check
        if is_mono and vb is not None and len(rec["subpaths"]) == 1 and bb is not None:
            pw = bb[2] - bb[0]
            ph = bb[3] - bb[1]
            if pw >= 0.95 * vb[2] and ph >= 0.95 * vb[3]:
                hard_errors.append(
                    f"{svg_path.name}: Mono file contains a single-subpath full-canvas background rectangle; "
                    "knockouts must have zero background rectangles."
                )

    if path_count > 0 and visible_painted_paths == 0:
        hard_errors.append(
            f"{svg_path.name}: Contains zero visibly painted <path> elements "
            "(check fill='none', opacity='0', fill-opacity='0', display='none', or visibility='hidden')."
        )

    if is_mono and len(colors) > 1:
        hard_errors.append(
            f"{svg_path.name}: Mono file must use at most 1 color, found {len(colors)}: {sorted(colors)}"
        )

    # Fake white/light knockout detection in paint order
    canvas_area = (vb[2] * vb[3]) if vb is not None else None
    fake_knockouts = 0
    for idx, (bb_w, fill_w, _anc_w) in enumerate(painted_boxes):
        if not fill_w or fill_w == "url" or lightness(fill_w) <= 0.95:
            continue
        for bb_c, fill_c, anc_c in painted_boxes[:idx]:
            if not fill_c or (fill_c != "url" and lightness(fill_c) > 0.95):
                continue
            if (
                bb_w[0] >= bb_c[0] - 0.5
                and bb_w[1] >= bb_c[1] - 0.5
                and bb_w[2] <= bb_c[2] + 0.5
                and bb_w[3] <= bb_c[3] + 0.5
            ):
                area_c = (bb_c[2] - bb_c[0]) * (bb_c[3] - bb_c[1])
                if _is_carrier_context(anc_c) or (canvas_area and area_c >= 0.80 * canvas_area):
                    break
                fake_knockouts += 1
                break
    if fake_knockouts:
        hard_errors.append(
            f"{svg_path.name}: Detected {fake_knockouts} fake white/light knockout shape(s) painted on top of "
            "a darker shape. Punch real holes using fill-rule='evenodd' compound paths instead."
        )

    # Canvas overflow (> 2% of max viewBox dimension)
    if vb is not None and overall_bbox is not None:
        vx, vy, vw, vh = vb
        tol = 0.02 * max(vw, vh)
        if (
            overall_bbox[0] < vx - tol
            or overall_bbox[1] < vy - tol
            or overall_bbox[2] > vx + vw + tol
            or overall_bbox[3] > vy + vh + tol
        ):
            hard_errors.append(
                f"{svg_path.name}: Artwork overflows viewBox by >2% (bbox={tuple(round(x, 1) for x in overall_bbox)}, "
                f"viewBox={vb})."
            )

    # --- Tier 2: Context-Aware Warnings ---
    has_wordmark_group = any("wordmark" in gid.lower() for gid in group_ids)
    max_vb = max(vb[2], vb[3]) if vb is not None else 0.0
    sym_ref = (
        max(symbol_bbox[2] - symbol_bbox[0], symbol_bbox[3] - symbol_bbox[1])
        if symbol_bbox is not None
        else max_vb
    )

    near_miss_hits: list[str] = []
    tiny_hits: list[str] = []
    bowed_cubic_hits: list[str] = []
    shallow_cubic_hits: list[str] = []
    long_l_count = 0
    precision_hits = 0

    for rec in records:
        anc_ids = rec["ancestor_ids"]
        in_wordmark = any("wordmark" in gid.lower() for gid in anc_ids)
        in_symbol = any(_is_symbol_like_id(gid) for gid in anc_ids)
        in_carrier = _is_carrier_context(anc_ids)

        if style == "geometric" and not in_wordmark and not in_carrier and max_vb > 0:
            for ang, length, p0, _p1 in rec["lines"]:
                if sym_ref > 0 and length >= 0.05 * sym_ref:
                    long_l_count += 1
                if length < 0.04 * max_vb:
                    continue
                closest = min(CLEAN_ANGLES, key=lambda c: abs(c - ang))
                dev = abs(closest - ang)
                if 0.3 < dev <= 3.0:
                    near_miss_hits.append(f"{ang:.1f}° (→{closest % 180}°) at ({p0[0]:.0f},{p0[1]:.0f})")

            if sym_ref > 0:
                for p0, c1, c2, p1 in rec.get("cubics", []):
                    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                    chord = math.hypot(dx, dy)
                    if chord < 0.09 * sym_ref:
                        continue
                    max_perp = 0.0
                    for t in (0.2, 0.35, 0.5, 0.65, 0.8):
                        mt = 1.0 - t
                        px = mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p1[0]
                        py = mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p1[1]
                        perp = abs(dy * px - dx * py + p1[0] * p0[1] - p1[1] * p0[0]) / chord
                        if perp > max_perp:
                            max_perp = perp
                    bow_ratio = max_perp / chord
                    if bow_ratio <= 0.060:
                        msg = f"chord={chord:.0f}px bow={bow_ratio * 100:.1f}% at ({p0[0]:.0f},{p0[1]:.0f})"
                        bowed_cubic_hits.append(msg)
                        if bow_ratio <= 0.030:
                            shallow_cubic_hits.append(msg)

        if (in_symbol or not has_wordmark_group) and sym_ref > 0:
            threshold = sym_ref / 48.0
            for sbb in rec["sub_boxes"]:
                sw = sbb[2] - sbb[0]
                sh = sbb[3] - sbb[1]
                if max(sw, sh) < threshold and (sw * sh) > 0.0:
                    tiny_hits.append(f"{sw:.1f}×{sh:.1f} at ({sbb[0]:.0f},{sbb[1]:.0f})")

        if not in_wordmark and re.search(r"\d+\.\d{4,}", rec["d"]):
            precision_hits += 1

    if near_miss_hits:
        sample = "; ".join(near_miss_hits[:5]) + (" …" if len(near_miss_hits) > 5 else "")
        warnings.append(
            f"{svg_path.name} [near-miss-angle]: {len(near_miss_hits)} edge(s) 0.3–3° off clean angle: {sample}"
        )
    if (long_l_count == 0 and len(bowed_cubic_hits) >= 2) or len(shallow_cubic_hits) >= 3:
        flagged = bowed_cubic_hits if long_l_count == 0 else shallow_cubic_hits
        sample = "; ".join(flagged[:4]) + (" …" if len(flagged) > 4 else "")
        warnings.append(
            f"{svg_path.name} [bowed-bezier]: {len(flagged)} near-straight geometric edge(s) "
            f"encoded as bowed Cubic 'C' curves instead of straight 'L' segments: {sample}"
        )
    if tiny_hits:
        sample = "; ".join(tiny_hits[:4]) + (" …" if len(tiny_hits) > 4 else "")
        warnings.append(
            f"{svg_path.name} [tiny-detail]: {len(tiny_hits)} sub-shape(s) smaller than 1/48 symbol scale: {sample}"
        )
    if precision_hits:
        warnings.append(
            f"{svg_path.name} [precision]: {precision_hits} non-wordmark path(s) have 4+ decimal places; round to 0–2 decimals."
        )

    if bg:
        bg_norm = normalize_color(bg)
        if bg_norm:
            all_white_asset = bool(non_muted_colors) and all(lightness(c) > 0.9 for c in non_muted_colors)
            if not (all_white_asset and lightness(bg_norm) > 0.6):
                low_c = [
                    f"{c} ({contrast_ratio(c, bg_norm):.1f}:1)"
                    for c in sorted(non_muted_colors)
                    if contrast_ratio(c, bg_norm) < 3.0
                ]
                if low_c:
                    warnings.append(
                        f"{svg_path.name} [low-contrast]: Contrast < 3:1 against {bg_norm}: {', '.join(low_c)}"
                    )

    if vb is not None and overall_bbox is not None:
        vx, vy, vw, vh = vb
        aspect = vw / vh if vh else 1.0
        if 0.8 <= aspect <= 1.25:
            left = overall_bbox[0] - vx
            right = (vx + vw) - overall_bbox[2]
            top = overall_bbox[1] - vy
            bottom = (vy + vh) - overall_bbox[3]
            if abs(left - right) > 0.04 * vw or abs(top - bottom) > 0.04 * vh:
                warnings.append(
                    f"{svg_path.name} [off-centre]: Square canvas margins uneven "
                    f"(L{left:.1f} R{right:.1f} T{top:.1f} B{bottom:.1f})."
                )

    # Empirical symbol complexity guard (calibrated against 1,432-logo commercial distributions)
    sym_anchors = 0
    sym_shapes = 0
    for rec in records:
        anc_ids = rec["ancestor_ids"]
        if any("wordmark" in gid.lower() for gid in anc_ids) or _is_carrier_context(anc_ids):
            continue
        sym_shapes += len(rec["subpaths"])
        sym_anchors += sum(len(sp) for sp in rec["subpaths"])

    anchor_cap = 274 if style == "geometric" else 650
    shape_cap = 24 if style == "geometric" else 40
    if sym_anchors > anchor_cap or sym_shapes > shape_cap or len(non_muted_colors) > 6:
        warnings.append(
            f"{svg_path.name} [complexity]: symbol={sym_anchors} anchors/{sym_shapes} shapes, "
            f"{len(non_muted_colors)} active color(s) (target <={anchor_cap} anchors, <={shape_cap} shapes, <=6 colors)."
        )

    if check_cmyk:
        gamut_hits = [c for c in sorted(non_muted_colors) if is_out_of_cmyk_gamut(c)]
        if gamut_hits:
            warnings.append(
                f"{svg_path.name} [cmyk-gamut]: Vivid sRGB ink(s) may dull noticeably in CMYK print "
                f"(verify Pantone/press proof): {', '.join(gamut_hits)}"
            )
        stem_l = svg_path.stem.lower()
        is_reversed_asset = any(
            tok in stem_l for tok in ("mono_white", "mono_light", "on_dark", "dark_bg", "reversed")
        )
        has_carrier = any(_is_carrier_context(anc_ids) for _bb, _fc, anc_ids in painted_boxes)
        if not is_reversed_asset and not has_carrier:
            faint_hits = []
            for c in sorted(non_muted_colors):
                max_plate = max(srgb_to_cmyk(c))
                if 0 < max_plate < 7:
                    faint_hits.append(f"{c} (max plate {max_plate}%)")
            if faint_hits:
                warnings.append(
                    f"{svg_path.name} [cmyk-tint-floor]: Faint <7% CMYK screen tint(s) risk dropping out on press "
                    f"(use >=7-10% screen or 100% light spot ink): {', '.join(faint_hits)}"
                )

    return hard_errors, warnings


def _iter_ancestors(elem: ET.Element, parent_map: dict[ET.Element, ET.Element]) -> list[ET.Element]:
    out: list[ET.Element] = []
    cur = parent_map.get(elem)
    while cur is not None:
        out.append(cur)
        cur = parent_map.get(cur)
    return out


# ----------------------------------------------------------------------------- rasterization & ground adaptation


def _find_chrome() -> str | None:
    candidates = [
        "google-chrome",
        "chromium",
        "chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for cand in candidates:
        resolved = shutil.which(cand) if not cand.startswith("/") else (cand if Path(cand).exists() else None)
        if resolved:
            return resolved
    return None


def _rasterize_with_chrome(svg_path: Path, png_path: Path, width: int | None, height: int | None) -> None:
    chrome = _find_chrome()
    if not chrome:
        raise RuntimeError("No Chromium browser found")
    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = parse_viewbox(root.attrib.get("viewBox")) or (0.0, 0.0, 256.0, 256.0)
    aspect = vb[2] / vb[3]
    if width and not height:
        w, h = width, max(1, round(width / aspect))
    elif height and not width:
        h, w = height, max(1, round(height * aspect))
    elif width and height:
        w, h = width, height
    else:
        w, h = max(1, round(vb[2])), max(1, round(vb[3]))

    svg_text = svg_path.read_text(encoding="utf-8")
    html = (
        "<!doctype html><html><body style='margin:0;padding:0;background:transparent;overflow:hidden;'>"
        f"<div style='width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center;'>"
        f"{svg_text}</div></body></html>"
    )
    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "render.html"
        shot_path = Path(tmp) / "shot.png"
        html_path.write_text(html, encoding="utf-8")
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--no-default-browser-check",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost",
            "--default-background-color=00000000",
            f"--window-size={w},{h}",
            f"--screenshot={shot_path}",
            f"--user-data-dir={Path(tmp) / 'profile'}",
            html_path.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
        shutil.move(shot_path, png_path)


def _rasterize_with_qlmanage(svg_path: Path, png_path: Path, width: int | None, height: int | None) -> None:
    ql = shutil.which("qlmanage")
    if not ql:
        raise RuntimeError("qlmanage not available")
    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = parse_viewbox(root.attrib.get("viewBox")) or (0.0, 0.0, 256.0, 256.0)
    aspect = vb[2] / vb[3]
    if width and not height:
        w, h = width, max(1, round(width / aspect))
    elif height and not width:
        h, w = height, max(1, round(height * aspect))
    elif width and height:
        w, h = width, height
    else:
        w, h = max(1, round(vb[2])), max(1, round(vb[3]))

    side = max(w, h)
    ox, oy = (side - w) / 2.0, (side - h) / 2.0
    raw = svg_path.read_text(encoding="utf-8")
    square_white = re.sub(
        r"<svg\b[^>]*>",
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{side}" height="{side}" viewBox="{-ox:g} {-oy:g} {side} {side}">',
        raw,
        count=1,
    )
    square_black = re.sub(
        r"(<svg\b[^>]*>)",
        r'\1<rect x="-100000" y="-100000" width="200000" height="200000" fill="#000"/>',
        square_white,
        count=1,
    )

    with tempfile.TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        for tag, content in (("w", square_white), ("b", square_black)):
            s_file = tmp_p / f"{tag}.svg"
            s_file.write_text(content, encoding="utf-8")
            subprocess.run(
                [ql, "-t", "-s", str(side), "-o", str(tmp_p), str(s_file)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=45,
            )
        w_img = Image.open(tmp_p / "w.svg.png").convert("RGB")
        b_img = Image.open(tmp_p / "b.svg.png").convert("RGB")
        out_img = Image.new("RGBA", (side, side))
        wp, bp, op = w_img.load(), b_img.load(), out_img.load()
        for yy in range(side):
            for xx in range(side):
                wr, wg, wb = wp[xx, yy]
                br, bg_, bb = bp[xx, yy]
                a = max(0, min(255, 255 - max(wr - br, wg - bg_, wb - bb)))
                if a == 0:
                    op[xx, yy] = (0, 0, 0, 0)
                else:
                    r = max(0, min(255, round(br * 255 / a)))
                    g = max(0, min(255, round(bg_ * 255 / a)))
                    b = max(0, min(255, round(bb * 255 / a)))
                    op[xx, yy] = (r, g, b, a)
        cx, cy = (side - w) // 2, (side - h) // 2
        out_img.crop((cx, cy, cx + w, cy + h)).save(png_path)


def rasterize_svg(svg_path: Path, png_path: Path, width: int | None = None, height: int | None = None) -> None:
    """Rasterize SVG to PNG via rsvg-convert -> magick -> Chrome -> qlmanage fallback chain."""
    abs_svg = svg_path.resolve()
    abs_png = png_path.resolve()

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        cmd = [rsvg]
        if width is not None:
            cmd.extend(["-w", str(width)])
        if height is not None:
            cmd.extend(["-h", str(height)])
        cmd.extend(["-o", str(abs_png), "--", str(abs_svg)])
        subprocess.run(cmd, check=True, timeout=45)
        return

    magick = shutil.which("magick") or shutil.which("convert")
    if magick:
        cmd = [magick, "-background", "none", str(abs_svg)]
        if width is not None or height is not None:
            w_s = str(width) if width else ""
            h_s = str(height) if height else ""
            cmd.extend(["-resize", f"{w_s}x{h_s}"])
        cmd.append(str(abs_png))
        subprocess.run(cmd, check=True, timeout=45)
        return

    if _find_chrome():
        _rasterize_with_chrome(abs_svg, abs_png, width, height)
        return

    if shutil.which("qlmanage"):
        _rasterize_with_qlmanage(abs_svg, abs_png, width, height)
        return

    raise RuntimeError("No SVG rasterizer found (tried rsvg-convert, magick, Chrome, qlmanage).")


def _set_paint_attr(elem: ET.Element, attr: str, new_val: str) -> None:
    props = parse_style_props(elem)
    if attr in props:
        props[attr] = new_val
        elem.attrib["style"] = ";".join(f"{k}:{v}" for k, v in props.items())
    else:
        elem.attrib[attr] = new_val


def make_recolored_svg(src_svg: Path, dest_svg: Path, hex_color: str) -> None:
    """Create a temporary 1-color silhouette SVG for Gate 4 1-bit survival testing."""
    tree = ET.parse(src_svg)
    root = tree.getroot()
    parent_map = {child: parent for parent in root.iter() for child in parent}

    def walk(elem: ET.Element, in_inactive: bool) -> None:
        tag = strip_ns(elem.tag)
        gid = elem.attrib.get("id", "").strip()
        is_inactive = in_inactive or _is_muted_id(gid)
        if tag in ("g", "path"):
            if is_inactive:
                if "fill" in elem.attrib or "fill" in parse_style_props(elem) or _is_muted_id(gid):
                    _set_paint_attr(elem, "fill", "none")
                if "stroke" in elem.attrib or "stroke" in parse_style_props(elem):
                    _set_paint_attr(elem, "stroke", "none")
            else:
                props = parse_style_props(elem)
                raw_fill = props.get("fill", elem.attrib.get("fill"))
                if raw_fill is not None and raw_fill.strip().lower() not in ("none", "transparent", "inherit"):
                    _set_paint_attr(elem, "fill", hex_color)
                elif tag == "path" and resolve_paint(elem, parent_map, "fill") == "#000000":
                    if raw_fill is None:
                        _set_paint_attr(elem, "fill", hex_color)
                raw_stroke = props.get("stroke", elem.attrib.get("stroke"))
                if raw_stroke is not None and raw_stroke.strip().lower() not in ("none", "transparent", "inherit"):
                    _set_paint_attr(elem, "stroke", hex_color)
        for child in elem:
            walk(child, is_inactive)

    walk(root, False)
    tree.write(dest_svg, encoding="utf-8", xml_declaration=True)


def make_ground_adapted_svg(
    src_svg: Path,
    dest_svg: Path,
    target_ground: str,
    ground_hex_override: str | None = None,
    swap_hex_override: str | None = None,
) -> None:
    """Adapt ink colors dynamically via WCAG contrast against dark or light grounds."""
    default_ground = "#0B0D10" if target_ground == "dark" else "#F5F3EE"
    default_swap = "#F5F3EE" if target_ground == "dark" else "#0B0D10"
    ground_hex = normalize_color(ground_hex_override) or default_ground
    swap_hex = normalize_color(swap_hex_override) or default_swap
    muted_hex = "#2E2F34" if target_ground == "dark" else "#DEDAD0"

    tree = ET.parse(src_svg)
    root = tree.getroot()

    def walk(elem: ET.Element, in_inactive: bool, inherited_fill: str | None) -> None:
        tag = strip_ns(elem.tag)
        gid = elem.attrib.get("id", "").strip()
        is_inactive = in_inactive or _is_muted_id(gid)
        props = parse_style_props(elem)

        raw_fill = props.get("fill", elem.attrib.get("fill"))
        next_inherited = inherited_fill
        if raw_fill is not None and raw_fill.strip().lower() != "inherit":
            next_inherited = raw_fill

        if tag in ("g", "path"):
            for attr in ("fill", "stroke"):
                raw_val = props.get(attr, elem.attrib.get(attr))
                if raw_val is None or raw_val.strip().lower() in ("none", "transparent", "inherit"):
                    continue
                col = normalize_color(raw_val)
                if not col:
                    continue
                if is_inactive:
                    _set_paint_attr(elem, attr, muted_hex)
                    continue
                # Preserve chromatic accents with adequate contrast against the target ground
                is_chromatic = saturation(col) >= 0.35
                cr = contrast_ratio(col, ground_hex)
                if is_chromatic and cr >= 2.8:
                    continue
                if target_ground == "dark" and cr < 3.0:
                    _set_paint_attr(elem, attr, swap_hex)
                elif target_ground == "light" and cr < 3.0:
                    _set_paint_attr(elem, attr, swap_hex)

            # Handle <path> with implicit SVG default black fill when no ancestor set fill
            if tag == "path" and not is_inactive and raw_fill is None and inherited_fill is None:
                if contrast_ratio("#000000", ground_hex) < 3.0:
                    _set_paint_attr(elem, "fill", swap_hex)

        for child in elem:
            walk(child, is_inactive, next_inherited)

    walk(root, False, None)
    tree.write(dest_svg, encoding="utf-8", xml_declaration=True)


def extract_symbol_square_svg(src_svg: Path, dest_svg: Path) -> bool:
    """Isolate <g id='symbol'|'submark'|'monogram'> into a centered 1:1 square SVG for micro-surface testing."""
    tree = ET.parse(src_svg)
    root = tree.getroot()
    parent_map = {child: parent for parent in root.iter() for child in parent}

    target_sym: ET.Element | None = None
    exact_targets = ("symbol", "submark", "monogram")
    for want in exact_targets:
        for elem in root.iter():
            if strip_ns(elem.tag) == "g" and elem.attrib.get("id", "").strip().lower() == want:
                target_sym = elem
                break
        if target_sym is not None:
            break
    if target_sym is None:
        for want in exact_targets:
            for elem in root.iter():
                if strip_ns(elem.tag) == "g" and want in elem.attrib.get("id", "").strip().lower():
                    target_sym = elem
                    break
            if target_sym is not None:
                break
    if target_sym is None:
        return False

    # Compose ancestor transforms above target_sym
    ancestors = list(reversed(_iter_ancestors(target_sym, parent_map)))
    anc_matrix = IDENTITY_MATRIX
    for anc in ancestors:
        anc_matrix = mat_mul(anc_matrix, parse_transform(anc.attrib.get("transform")))

    # Walk target_sym with anc_matrix as starting transform to get exact root coordinates
    sym_pts: list[tuple[float, float]] = []

    def walk_pts(el: ET.Element, m: tuple[float, ...], hidden: bool) -> None:
        t = strip_ns(el.tag)
        if t in SKIP_GEOM_TAGS:
            hidden = True
        mm = mat_mul(m, parse_transform(el.attrib.get("transform")))
        if t == "path" and not hidden:
            d_s = el.attrib.get("d", "").strip()
            if d_s:
                for sp in parse_path(d_s):
                    for seg in sp:
                        for pt in segment_points(seg):
                            sym_pts.append(apply_pt(mm, pt))
        for ch in el:
            walk_pts(ch, mm, hidden)

    walk_pts(target_sym, anc_matrix, False)
    sym_bbox = bbox_of(sym_pts)
    if sym_bbox is None:
        return False

    sw = sym_bbox[2] - sym_bbox[0]
    sh = sym_bbox[3] - sym_bbox[1]
    if sw <= 0 or sh <= 0:
        return False

    side = max(sw, sh) * 1.20
    cx = (sym_bbox[0] + sym_bbox[2]) / 2.0
    cy = (sym_bbox[1] + sym_bbox[3]) / 2.0
    vx = cx - side / 2.0
    vy = cy - side / 2.0

    new_root = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": "256",
            "height": "256",
            "viewBox": f"{vx:g} {vy:g} {side:g} {side:g}",
        },
    )
    for child in root:
        if strip_ns(child.tag) == "defs":
            new_root.append(copy.deepcopy(child))

    sym_copy = copy.deepcopy(target_sym)
    # Preserve inherited fill if target_sym doesn't define one
    if "fill" not in sym_copy.attrib and "fill" not in parse_style_props(sym_copy):
        inh_fill = resolve_paint(target_sym, parent_map, "fill")
        if inh_fill and inh_fill != "url":
            sym_copy.attrib["fill"] = inh_fill

    if anc_matrix != IDENTITY_MATRIX:
        a, b, c, d, e, f = anc_matrix
        wrapper = ET.Element("g", {"transform": f"matrix({a:g} {b:g} {c:g} {d:g} {e:g} {f:g})"})
        wrapper.append(sym_copy)
        new_root.append(wrapper)
    else:
        new_root.append(sym_copy)

    ET.ElementTree(new_root).write(dest_svg, encoding="utf-8", xml_declaration=True)
    return True


# ----------------------------------------------------------------------------- PIL layout & subcommands


def fit_into_box(img: Image.Image, box_w: int, box_h: int) -> Image.Image:
    copy_img = img.copy()
    copy_img.thumbnail((max(1, box_w), max(1, box_h)), Image.Resampling.LANCZOS)
    return copy_img


def paste_centered(canvas: Image.Image, img: Image.Image, x0: int, y0: int, w: int, h: int) -> None:
    px = x0 + (w - img.width) // 2
    py = y0 + (h - img.height) // 2
    if img.mode == "RGBA":
        canvas.paste(img, (px, py), img)
    else:
        canvas.paste(img, (px, py))


def load_label_font(size: int = 16) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = (
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    )
    for candidate in candidates:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                continue
    return ImageFont.load_default()


def cmd_audit(args: argparse.Namespace) -> int:
    target = Path(args.target)
    if target.is_file():
        files = [target]
    elif target.is_dir():
        files = sorted(p for p in target.glob("*.svg") if not p.name.startswith("_00_"))
        if not files:
            files = sorted(target.glob("*.svg"))
    else:
        print(f"[✗] Target not found: {target}", file=sys.stderr)
        return 1

    if not files:
        print(f"[✗] No .svg files found in {target}", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    all_warnings: list[str] = []
    for f in files:
        errs, warns = audit_single_svg(f, style=args.style, bg=args.bg, check_cmyk=getattr(args, "check_cmyk", False))
        all_errors.extend(errs)
        all_warnings.extend(warns)

    if all_warnings:
        print(f"[!] SVG Audit Warnings ({len(all_warnings)}):", file=sys.stderr)
        for w in all_warnings:
            print(f"    - {w}", file=sys.stderr)

    if all_errors or (args.strict_warn and all_warnings):
        total = len(all_errors) + (len(all_warnings) if args.strict_warn else 0)
        print(f"[✗] SVG Audit FAILED ({total} blocking issue(s)):", file=sys.stderr)
        for err in all_errors:
            print(f"    - {err}", file=sys.stderr)
        return 1

    print(
        f"[✓] SVG Audit PASSED ({len(files)} file(s) verified as pure-<path> semantic SVGs; "
        f"style={args.style}, warnings={len(all_warnings)})"
    )
    return 0


def _render_qa_strip(
    dark_img: Image.Image, light_img: Image.Image, out_path: Path, font_title, font_sub
) -> None:
    """Render internal agent-only Squint / Mirror / 180-deg self-audit strip."""
    w, h = 1440, 420
    strip = Image.new("RGB", (w, h), "#16191F")
    draw = ImageDraw.Draw(strip)
    draw.text((28, 18), "INTERNAL STAGE 4 QA STRIP — SQUINT BLUR / MIRROR / 180° MASS BALANCE", fill="#F5F3EE", font=font_title)
    draw.text((28, 46), "Agent self-audit only (fix asymmetry or clogged counters before presenting Gate 4 diff)", fill="#9BA3B0", font=font_sub)

    pad = 28
    top_y = 82
    card_w = (w - pad * 4) // 3
    card_h = h - top_y - 24

    # Card 1: Squint blur test (96px blur + 48px blur on dark)
    x1 = pad
    draw.rounded_rectangle([x1, top_y, x1 + card_w, top_y + card_h], radius=10, fill="#0B0D10", outline="#2D333E")
    draw.text((x1 + 14, top_y + 12), "1. SQUINT TEST (BLUR 96px + 48px)", fill="#D0D6E0", font=font_sub)
    s96 = fit_into_box(dark_img, card_w - 60, 120).filter(ImageFilter.GaussianBlur(radius=3.0))
    s48 = fit_into_box(dark_img, (card_w - 60) // 2, 70).filter(ImageFilter.GaussianBlur(radius=1.5))
    paste_centered(strip, s96, x1 + 16, top_y + 44, card_w - 32, 130)
    paste_centered(strip, s48, x1 + 16, top_y + 185, card_w - 32, 95)

    # Card 2: Horizontal mirror balance
    x2 = pad * 2 + card_w
    draw.rounded_rectangle([x2, top_y, x2 + card_w, top_y + card_h], radius=10, fill="#F5F3EE", outline="#D6D2C9")
    draw.text((x2 + 14, top_y + 12), "2. MIRROR TEST (WEIGHT DISTRIBUTION)", fill="#141414", font=font_sub)
    mirrored = ImageOps.mirror(fit_into_box(light_img, card_w - 48, card_h - 70))
    paste_centered(strip, mirrored, x2 + 16, top_y + 44, card_w - 32, card_h - 60)

    # Card 3: 180-deg inverted silhouette
    x3 = pad * 3 + card_w * 2
    draw.rounded_rectangle([x3, top_y, x3 + card_w, top_y + card_h], radius=10, fill="#0B0D10", outline="#2D333E")
    draw.text((x3 + 14, top_y + 12), "3. 180° INVERTED TEST (STABILITY)", fill="#D0D6E0", font=font_sub)
    rot180 = fit_into_box(dark_img, card_w - 48, card_h - 70).rotate(180)
    paste_centered(strip, rot180, x3 + 16, top_y + 44, card_w - 32, card_h - 60)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out_path)
    print(f"[✓] Generated internal Gate 4 QA strip -> {out_path}")


def _otsu_mask_from_rgb(rgb_img: Image.Image) -> Image.Image:
    """Extract foreground ink binary mask (L mode, 0 or 255) from a 2D studio-ground crop."""
    w, h = rgb_img.size
    px = rgb_img.load()
    rs, gs, bs = [], [], []
    sx, sy = max(1, w // 32), max(1, h // 32)
    for x in range(0, w, sx):
        rs.extend([px[x, 0][0], px[x, h - 1][0]])
        gs.extend([px[x, 0][1], px[x, h - 1][1]])
        bs.extend([px[x, 0][2], px[x, h - 1][2]])
    for y in range(0, h, sy):
        rs.extend([px[0, y][0], px[w - 1, y][0]])
        gs.extend([px[0, y][1], px[w - 1, y][1]])
        bs.extend([px[0, y][2], px[w - 1, y][2]])
    rs.sort()
    gs.sort()
    bs.sort()
    mid = len(rs) // 2
    br, bg, bb = rs[mid], gs[mid], bs[mid]

    dists: list[int] = []
    hist = [0] * 443
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            d = min(442, round(math.sqrt((r - br) ** 2 + (g - bg) ** 2 + (b - bb) ** 2)))
            dists.append(d)
            hist[d] += 1

    total = len(dists)
    sum_all = sum(i * hist[i] for i in range(443))
    sum_b = 0.0
    w_b = 0
    best_var = -1.0
    best_t = 28
    for t in range(443):
        w_b += hist[t]
        if w_b == 0:
            continue
        w_f = total - w_b
        if w_f == 0:
            break
        sum_b += t * hist[t]
        m_b = sum_b / w_b
        m_f = (sum_all - sum_b) / w_f
        vb = w_b * w_f * (m_b - m_f) ** 2
        if vb > best_var:
            best_var = vb
            best_t = t
    thresh = max(18, best_t)
    mask = Image.new("L", (w, h), 0)
    mask.putdata([255 if d > thresh else 0 for d in dists])
    bbox = mask.getbbox()
    return mask.crop(bbox) if bbox else mask


def _compute_overlay_diff(
    concept_crop: Image.Image, master_rgba: Image.Image, box_w: int, box_h: int
) -> tuple[Image.Image, float]:
    """Compute semi-transparent RGB overlay diff & IoU% between Concept 2D crop and Master SVG."""
    c_mask = _otsu_mask_from_rgb(concept_crop.convert("RGB"))
    m_alpha = master_rgba.getchannel("A").point(lambda a: 255 if a > 127 else 0)
    m_bbox = m_alpha.getbbox()
    if m_bbox:
        m_alpha = m_alpha.crop(m_bbox)

    def fit_mask(m_img: Image.Image) -> Image.Image:
        mw, mh = m_img.size
        scale = min((box_w - 16) / max(1, mw), (box_h - 16) / max(1, mh))
        nw, nh = max(1, round(mw * scale)), max(1, round(mh * scale))
        resized = m_img.resize((nw, nh), Image.Resampling.BILINEAR).point(lambda p: 255 if p >= 128 else 0)
        canvas = Image.new("L", (box_w, box_h), 0)
        canvas.paste(resized, ((box_w - nw) // 2, (box_h - nh) // 2))
        return canvas

    cm_fit = fit_mask(c_mask)
    mm_fit = fit_mask(m_alpha)
    cp = list(getattr(cm_fit, "get_flattened_data", cm_fit.getdata)())
    mp = list(getattr(mm_fit, "get_flattened_data", mm_fit.getdata)())

    inter = 0
    union = 0
    out_rgb = Image.new("RGB", (box_w, box_h), "#0F1115")
    out_pixels: list[tuple[int, int, int]] = []
    for c_on, m_on in zip(cp, mp):
        c_b = c_on > 0
        m_b = m_on > 0
        if c_b and m_b:
            inter += 1
            union += 1
            out_pixels.append((34, 197, 94))  # Green: aligned match
        elif c_b and not m_b:
            union += 1
            out_pixels.append((239, 68, 68))  # Red: in concept, missing from SVG
        elif not c_b and m_b:
            union += 1
            out_pixels.append((56, 189, 248))  # Cyan/Blue: extra SVG overflow
        else:
            out_pixels.append((15, 17, 21))
    out_rgb.putdata(out_pixels)
    iou = (inter / union * 100.0) if union > 0 else 0.0
    return out_rgb, iou


def _circle_crop_avatar(img_rgba: Image.Image, size_px: int, bg_hex: str) -> Image.Image:
    """Render a circular-cropped micro-surface avatar simulation (GrabFood/IG/ShopeeFood)."""
    bg_rgb = hex_to_rgb(normalize_color(bg_hex) or "#B85D3B")
    tile = Image.new("RGBA", (size_px, size_px), (*bg_rgb, 255))
    fit = fit_into_box(img_rgba, round(size_px * 0.78), round(size_px * 0.78))
    paste_centered(tile, fit, 0, 0, size_px, size_px)
    circle_mask = Image.new("L", (size_px * 2, size_px * 2), 0)
    ImageDraw.Draw(circle_mask).ellipse([0, 0, size_px * 2 - 1, size_px * 2 - 1], fill=255)
    circle_mask = circle_mask.resize((size_px, size_px), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (size_px, size_px), (0, 0, 0, 0))
    out.paste(tile, (0, 0), circle_mask)
    return out


def cmd_gate4_diff(args: argparse.Namespace) -> int:
    concept_path = Path(args.concept)
    master_svg = Path(args.master_svg)
    out_png = Path(args.out)

    if not concept_path.exists():
        print(f"[✗] Concept image not found: {concept_path}", file=sys.stderr)
        return 1
    if not master_svg.exists():
        print(f"[✗] Master SVG not found: {master_svg}", file=sys.stderr)
        return 1

    audit_errs, audit_warns = audit_single_svg(master_svg, style=args.style)
    if audit_warns:
        print(f"[!] Master SVG warnings ({len(audit_warns)}):", file=sys.stderr)
        for w in audit_warns:
            print(f"    - {w}", file=sys.stderr)
    if audit_errs:
        print("[✗] Master SVG failed AST audit before Gate 4 diff:", file=sys.stderr)
        for err in audit_errs:
            print(f"    - {err}", file=sys.stderr)
        return 1

    light_bg = normalize_color(getattr(args, "light_bg", None)) or "#F5F3EE"
    dark_bg = normalize_color(getattr(args, "dark_bg", None)) or "#0B0D10"
    micro_mode = getattr(args, "micro_mode", "auto")
    if micro_mode == "auto":
        micro_mode = "avatar40" if args.style == "organic" else "favicon16"

    font_title = load_label_font(20)
    font_sub = load_label_font(14)

    canvas_w, canvas_h = 1800, 1140
    canvas = Image.new("RGB", (canvas_w, canvas_h), "#16191F")
    draw = ImageDraw.Draw(canvas)

    draw.text(
        (36, 22),
        "GATE 4 VISUAL FIDELITY DIFF — APPROVED CONCEPT (LEFT) VS. MASTER SVG (RIGHT)",
        fill="#F5F3EE",
        font=font_title,
    )
    draw.text(
        (36, 52),
        f"Concept: {concept_path.name}   |   Master SVG: {master_svg.name}   |   Style: {args.style} ({micro_mode})",
        fill="#9BA3B0",
        font=font_sub,
    )

    pad = 36
    top_y = 88
    col_w = (canvas_w - pad * 3) // 2
    left_x = pad
    right_x = pad * 2 + col_w

    # Left Column: Full Concept Board + Zoomed 2D Lockup Crop + Silhouette Overlay Diff
    concept_img = Image.open(concept_path).convert("RGB")
    draw.rounded_rectangle(
        [left_x, top_y, left_x + col_w, canvas_h - 32],
        radius=12,
        fill="#0F1115",
        outline="#2D333E",
        width=2,
    )
    draw.text((left_x + 18, top_y + 14), "1. APPROVED CONCEPT BOARD (FULL)", fill="#D0D6E0", font=font_sub)
    full_thumb = fit_into_box(concept_img, col_w - 36, 250)
    paste_centered(canvas, full_thumb, left_x + 18, top_y + 42, col_w - 36, 250)

    if getattr(args, "ref_crop", None):
        parts = [v.strip() for v in args.ref_crop.split(",")]
        if len(parts) != 4:
            print(f"[✗] Invalid --ref-crop (expected 4 comma-separated floats x0,y0,x1,y1): {args.ref_crop!r}", file=sys.stderr)
            return 1
        try:
            rx0, ry0, rx1, ry1 = (float(v) for v in parts)
        except ValueError:
            print(f"[✗] Invalid --ref-crop numeric values: {args.ref_crop!r}", file=sys.stderr)
            return 1
        if not (0.0 <= rx0 < rx1 <= 1.0 and 0.0 <= ry0 < ry1 <= 1.0):
            print(f"[✗] Invalid --ref-crop bounds (require 0<=x0<x1<=1 and 0<=y0<y1<=1): {args.ref_crop!r}", file=sys.stderr)
            return 1
    elif concept_img.width / max(1, concept_img.height) >= 1.45:
        # 16:9 split board: isolate top-left 2D primary lockup above specimen row & palette swatches
        rx0, ry0, rx1, ry1 = 0.02, 0.03, 0.48, 0.54
    else:
        rx0, ry0, rx1, ry1 = 0.0, 0.0, 1.0, 1.0

    crop_box = (
        max(0, int(round(concept_img.width * rx0))),
        max(0, int(round(concept_img.height * ry0))),
        min(concept_img.width, int(round(concept_img.width * rx1))),
        min(concept_img.height, int(round(concept_img.height * ry1))),
    )
    ref_crop_img = concept_img.crop(crop_box)

    draw.text((left_x + 18, top_y + 306), "2. ZOOMED 2D LOCKUP REGION (ANATOMY REFERENCE)", fill="#D0D6E0", font=font_sub)
    vector_crop = fit_into_box(ref_crop_img, col_w - 36, 320)
    paste_centered(canvas, vector_crop, left_x + 18, top_y + 334, col_w - 36, 320)

    # Right Column container
    draw.rounded_rectangle(
        [right_x, top_y, right_x + col_w, canvas_h - 32],
        radius=12,
        fill="#0F1115",
        outline="#2D333E",
        width=2,
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        dark_svg = tmp / "master_dark.svg"
        light_svg = tmp / "master_light.svg"
        dark_png = tmp / "master_dark.png"
        light_png = tmp / "master_light.png"
        mono_svg = tmp / "master_mono.svg"
        mono_png = tmp / "master_mono.png"
        orig_png = tmp / "master_orig.png"
        sym_svg = tmp / "symbol_1x1.svg"
        sym_dark_svg = tmp / "symbol_1x1_dark.svg"
        m_small_png = tmp / "symbol_small.png"
        m_mid_png = tmp / "symbol_mid.png"

        rasterize_svg(master_svg, orig_png, width=760)
        make_ground_adapted_svg(master_svg, dark_svg, "dark", ground_hex_override=dark_bg, swap_hex_override=light_bg)
        make_ground_adapted_svg(master_svg, light_svg, "light", ground_hex_override=light_bg, swap_hex_override=dark_bg)
        rasterize_svg(dark_svg, dark_png, width=760)
        rasterize_svg(light_svg, light_png, width=760)
        make_recolored_svg(master_svg, mono_svg, "#141414")
        rasterize_svg(mono_svg, mono_png, width=420)

        isolated_symbol = extract_symbol_square_svg(master_svg, sym_svg)
        submark_arg = getattr(args, "submark_svg", None)
        sibling_submark = master_svg.with_name("_00_master_submark.svg")
        if not isolated_symbol:
            if submark_arg and Path(submark_arg).exists():
                isolated_symbol = extract_symbol_square_svg(Path(submark_arg), sym_svg)
            elif sibling_submark.exists():
                isolated_symbol = extract_symbol_square_svg(sibling_submark, sym_svg)
        icon_src = sym_svg if isolated_symbol else master_svg
        if micro_mode == "avatar40":
            make_ground_adapted_svg(icon_src, sym_dark_svg, "dark", ground_hex_override="#B85D3B", swap_hex_override="#FAF4EC")
            if isolated_symbol:
                rasterize_svg(sym_dark_svg, m_small_png, width=40, height=40)
                rasterize_svg(sym_dark_svg, m_mid_png, width=120, height=120)
            else:
                rasterize_svg(sym_dark_svg, m_small_png, height=40)
                rasterize_svg(sym_dark_svg, m_mid_png, height=120)
        else:
            make_ground_adapted_svg(icon_src, sym_dark_svg, "dark", ground_hex_override=dark_bg, swap_hex_override=light_bg)
            if isolated_symbol:
                rasterize_svg(sym_dark_svg, m_small_png, width=16, height=16)
                rasterize_svg(sym_dark_svg, m_mid_png, width=32, height=32)
            else:
                rasterize_svg(sym_dark_svg, m_small_png, height=16)
                rasterize_svg(sym_dark_svg, m_mid_png, height=32)

        orig_img = Image.open(orig_png).convert("RGBA")
        dark_img = Image.open(dark_png).convert("RGBA")
        light_img = Image.open(light_png).convert("RGBA")
        m_small_img = Image.open(m_small_png).convert("RGBA")
        m_mid_img = Image.open(m_mid_png).convert("RGBA")
        mono_img = Image.open(mono_png).convert("RGBA")

        # Left Column Card 3: Silhouette Overlay IoU Diff
        ov_y0 = top_y + 670
        ov_h = (canvas_h - 48) - ov_y0
        overlay_img, iou_pct = _compute_overlay_diff(ref_crop_img, orig_img, col_w - 64, ov_h - 56)
        draw.text(
            (left_x + 18, ov_y0),
            f"3. SILHOUETTE OVERLAY DIFF (IoU: {iou_pct:.1f}%  |  Green=Match, Red=Missing, Blue=Extra)",
            fill="#D0D6E0",
            font=font_sub,
        )
        draw.rounded_rectangle(
            [left_x + 18, ov_y0 + 28, left_x + col_w - 18, ov_y0 + ov_h],
            radius=10,
            fill="#0B0D10",
            outline="#2B303A",
        )
        paste_centered(canvas, overlay_img, left_x + 32, ov_y0 + 38, col_w - 64, ov_h - 56)

        # Card 4: Dark ground
        c1_y0, c1_h = top_y + 16, 285
        draw.text((right_x + 18, c1_y0), f"4. MASTER SVG ON DARK GROUND ({dark_bg.upper()})", fill="#D0D6E0", font=font_sub)
        draw.rounded_rectangle(
            [right_x + 18, c1_y0 + 28, right_x + col_w - 18, c1_y0 + c1_h],
            radius=10,
            fill=dark_bg,
            outline="#2B303A",
        )
        paste_centered(canvas, fit_into_box(dark_img, col_w - 72, c1_h - 56), right_x + 18, c1_y0 + 28, col_w - 36, c1_h - 28)

        # Card 5: Light ground
        c2_y0, c2_h = c1_y0 + c1_h + 16, 285
        draw.text((right_x + 18, c2_y0), f"5. MASTER SVG ON LIGHT GROUND ({light_bg.upper()})", fill="#D0D6E0", font=font_sub)
        draw.rounded_rectangle(
            [right_x + 18, c2_y0 + 28, right_x + col_w - 18, c2_y0 + c2_h],
            radius=10,
            fill=light_bg,
            outline="#D6D2C9",
        )
        paste_centered(canvas, fit_into_box(light_img, col_w - 72, c2_h - 56), right_x + 18, c2_y0 + 28, col_w - 36, c2_h - 28)

        # Card 6: 1-Bit Silhouette & Micro-Surface Survival
        c3_y0 = c2_y0 + c2_h + 16
        c3_h = (canvas_h - 48) - c3_y0
        icon_tag = "1:1 SYMBOL" if isolated_symbol else "LOCKUP"
        micro_lbl = (
            f"6. 1-BIT INK-SPREAD & {icon_tag} AVATAR (40px CIRCLE-CROP @ 3×)"
            if micro_mode == "avatar40"
            else f"6. 1-BIT KNOCKOUT & {icon_tag} SURVIVAL (16×16px @ 5× + 32×32px)"
        )
        draw.text((right_x + 18, c3_y0), micro_lbl, fill="#D0D6E0", font=font_sub)
        half_inner = (col_w - 52) // 2

        draw.rounded_rectangle([right_x + 18, c3_y0 + 28, right_x + 18 + half_inner, c3_y0 + c3_h], radius=10, fill="#FFFFFF")
        if micro_mode == "avatar40":
            # Simulate slight silkscreen/rubber-stamp ink spread on white paper
            mono_fit = fit_into_box(mono_img, half_inner - 36, c3_h - 76)
            alpha_spread = mono_fit.getchannel("A").filter(ImageFilter.MaxFilter(3))
            spread_img = Image.new("RGBA", mono_fit.size, (20, 20, 20, 255))
            spread_img.putalpha(alpha_spread)
            paste_centered(canvas, spread_img, right_x + 18, c3_y0 + 32, half_inner, c3_h - 60)
            draw.text((right_x + 30, c3_y0 + c3_h - 26), "1-Bit Ink-Spread Gain Check", fill="#555555", font=font_sub)
        else:
            paste_centered(canvas, fit_into_box(mono_img, half_inner - 30, c3_h - 50), right_x + 18, c3_y0 + 28, half_inner, c3_h - 28)

        mx0 = right_x + 34 + half_inner
        draw.rounded_rectangle(
            [mx0, c3_y0 + 28, right_x + col_w - 18, c3_y0 + c3_h],
            radius=10,
            fill="#1D2028",
            outline="#2B303A",
        )
        if micro_mode == "avatar40":
            av40 = _circle_crop_avatar(m_small_img, 40, "#B85D3B")
            av_zoom = av40.resize((120, 120), Image.Resampling.NEAREST)
            av120 = _circle_crop_avatar(m_mid_img, 120, "#B85D3B")
            paste_centered(canvas, av_zoom, mx0 + 20, c3_y0 + 44, (half_inner - 40) // 2, c3_h - 90)
            paste_centered(canvas, av120, mx0 + half_inner // 2, c3_y0 + 44, (half_inner - 40) // 2, c3_h - 90)
            draw.text((mx0 + 24, c3_y0 + c3_h - 34), "40px @ 3× Pixel   |   120px @3x App", fill="#9BA3B0", font=font_sub)
        else:
            m16_zoom = m_small_img.resize((m_small_img.width * 5, m_small_img.height * 5), Image.Resampling.NEAREST)
            paste_centered(canvas, fit_into_box(m16_zoom, half_inner - 24, (c3_h - 86) // 2), mx0, c3_y0 + 36, half_inner, (c3_h - 60) // 2)
            draw.text((mx0 + 16, c3_y0 + c3_h - 70), "16px @ 5× Zoom   |   32px Actual:", fill="#9BA3B0", font=font_sub)
            paste_centered(canvas, m_mid_img, mx0, c3_y0 + c3_h - 46, half_inner, 40)

        if args.qa_strip:
            _render_qa_strip(dark_img, light_img, Path(args.qa_strip), font_title, font_sub)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png)

    min_iou = getattr(args, "min_iou", None)
    passed = True if min_iou is None else (iou_pct >= min_iou)
    receipt_arg = getattr(args, "receipt", None)
    if receipt_arg:
        receipt_path = Path(receipt_arg)
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_payload = {
            "concept": concept_path.name,
            "concept_sha256": hashlib.sha256(concept_path.read_bytes()).hexdigest(),
            "master_svg": master_svg.name,
            "master_svg_sha256": hashlib.sha256(master_svg.read_bytes()).hexdigest(),
            "style": args.style,
            "micro_mode": micro_mode,
            "iou_pct": round(iou_pct, 2),
            "min_iou": min_iou,
            "audit_errors": len(audit_errs),
            "audit_warnings": len(audit_warns),
            "passed": passed,
        }
        receipt_path.write_text(json.dumps(receipt_payload, indent=2) + "\n", encoding="utf-8")

    if not passed:
        print(
            f"[✗] Gate 4 visual diff FAILED IoU threshold ({iou_pct:.1f}% < {min_iou:.1f}%) -> {out_png}",
            file=sys.stderr,
        )
        return 1
    if min_iou is None and iou_pct < 85.0:
        print(
            f"[!] Generated Gate 4 visual diff with low Overlay IoU ({iou_pct:.1f}% < 85.0% target) -> {out_png}",
            file=sys.stderr,
        )
        return 0

    print(f"[✓] Generated Gate 4 visual diff (Overlay IoU: {iou_pct:.1f}%) -> {out_png}")
    return 0


def choose_proof_card_theme(
    svg_path: Path, light_bg: str, dark_bg: str
) -> tuple[str, str, str]:
    """Choose proof card (bg, border, label_color) by inspecting actual SVG fill luminance."""
    name_l = svg_path.name.lower()
    light_norm = normalize_color(light_bg) or "#F5F3EE"
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
        parent_map = {child: parent for parent in root.iter() for child in parent}
        records = collect_visible_paths(root)
    except Exception:
        records = []
        parent_map = {}

    has_carrier = any(_is_carrier_context(rec["ancestor_ids"]) for rec in records)
    if has_carrier:
        return "#262B34", "#3C4452", "#D0D6E0"

    fills: list[str] = []
    for rec in records:
        if _is_carrier_context(rec["ancestor_ids"]):
            continue
        col = resolve_paint(rec["elem"], parent_map, "fill")
        if col and col != "url":
            fills.append(col)

    if fills:
        if all(lightness(c) <= 0.35 for c in fills):
            return light_bg, "#D6D2C9", "#141414"
        if all(lightness(c) >= 0.68 for c in fills) or any(
            contrast_ratio(c, light_norm) < 2.0 for c in fills
        ):
            return dark_bg, "#2D333E", "#D0D6E0"
        return light_bg, "#D6D2C9", "#141414"

    if "mono_white" in name_l:
        return dark_bg, "#2D333E", "#D0D6E0"
    if "sticker" in name_l or "favicon" in name_l or "avatar" in name_l:
        return "#262B34", "#3C4452", "#D0D6E0"
    return light_bg, "#D6D2C9", "#141414"


def cmd_render_proof(args: argparse.Namespace) -> int:
    svg_dir = Path(args.svg_dir)
    out_png = Path(args.out)
    svgs = sorted(p for p in svg_dir.glob("*.svg") if not p.name.startswith("_00_"))
    if not svgs:
        print(f"[✗] No production .svg files found in {svg_dir}", file=sys.stderr)
        return 1

    font_title = load_label_font(20)
    font_sub = load_label_font(14)

    cols = 2
    rows = (len(svgs) + 1) // 2
    card_w, card_h = 840, 260
    pad = 32
    header_h = 92
    canvas_w = cols * card_w + (cols + 1) * pad
    canvas_h = header_h + rows * (card_h + pad) + pad

    canvas = Image.new("RGB", (canvas_w, canvas_h), "#16191F")
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 24), f"SVG PRODUCTION PROOF SHEET — {len(svgs)} PURE-<PATH> VARIANTS", fill="#F5F3EE", font=font_title)
    draw.text((pad, 54), f"Directory: {svg_dir}", fill="#9BA3B0", font=font_sub)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for idx, svg_path in enumerate(svgs):
            r = idx // cols
            c = idx % cols
            x0 = pad + c * (card_w + pad)
            y0 = header_h + r * (card_h + pad)

            name_l = svg_path.name.lower()
            bg, border, txt_col = choose_proof_card_theme(svg_path, args.light_bg, args.dark_bg)

            draw.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=12, fill=bg, outline=border, width=2)
            draw.text((x0 + 18, y0 + 12), svg_path.name, fill=txt_col, font=font_sub)

            rendered_png = tmp / f"{idx}.png"
            rasterize_svg(svg_path, rendered_png, width=560)
            img = Image.open(rendered_png).convert("RGBA")

            if "16px" in name_l or "favicon" in name_l:
                p16 = tmp / f"{idx}_16.png"
                rasterize_svg(svg_path, p16, width=16, height=16)
                img16 = Image.open(p16).convert("RGBA")
                img16_z = img16.resize((img16.width * 8, img16.height * 8), Image.Resampling.NEAREST)
                paste_centered(canvas, img16, x0 + 60, y0 + 44, 160, card_h - 60)
                paste_centered(canvas, img16_z, x0 + 260, y0 + 44, 480, card_h - 60)
            else:
                paste_centered(canvas, fit_into_box(img, card_w - 64, card_h - 64), x0 + 32, y0 + 42, card_w - 64, card_h - 54)

    if getattr(args, "cvd_strip", False):
        strip_h = 270
        body_snap = canvas.crop((0, header_h, canvas_w, canvas_h))
        thumb_w = (canvas_w - pad * 4) // 3
        thumb_h = strip_h - 70
        norm_thumb = fit_into_box(body_snap, thumb_w - 16, thumb_h)
        deut_thumb = simulate_cvd_image(norm_thumb, "deuteranopia")
        prot_thumb = simulate_cvd_image(norm_thumb, "protanopia")

        extended = Image.new("RGB", (canvas_w, canvas_h + strip_h), "#16191F")
        extended.paste(canvas, (0, 0))
        edraw = ImageDraw.Draw(extended)
        sy0 = canvas_h + 4
        edraw.text((pad, sy0), "COLOR-VISION DEFICIENCY CHECK (MACHADO 2009 SIMULATION)", fill="#F5F3EE", font=font_sub)
        for idx_c, (lbl, im_c) in enumerate(
            [("Normal Vision", norm_thumb), ("Deuteranopia (Red-Green)", deut_thumb), ("Protanopia (Red-Weak)", prot_thumb)]
        ):
            cx = pad + idx_c * (thumb_w + pad)
            edraw.rounded_rectangle([cx, sy0 + 26, cx + thumb_w, sy0 + strip_h - 18], radius=10, fill="#0F1115", outline="#2D333E", width=2)
            edraw.text((cx + 12, sy0 + 34), lbl, fill="#9BA3B0", font=font_sub)
            paste_centered(extended, im_c, cx + 8, sy0 + 54, thumb_w - 16, thumb_h - 14)
        canvas = extended

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png)
    print(f"[✓] Rendered composite proof sheet -> {out_png}")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    """Preflight check for Python version, Pillow, and available SVG rasterization backends."""
    backends = {
        "rsvg-convert": shutil.which("rsvg-convert"),
        "magick": shutil.which("magick") or shutil.which("convert"),
        "chrome": _find_chrome(),
        "qlmanage": shutil.which("qlmanage"),
    }
    available = [name for name, path in backends.items() if path]
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    pil_ver = getattr(Image, "__version__", "installed")
    ok = bool(available)
    report = {
        "ok": ok,
        "python": py_ver,
        "pillow": pil_ver,
        "rasterizers": backends,
        "selected_rasterizer": available[0] if available else None,
        "install_hint": (
            None
            if ok
            else "Install one SVG rasterizer for Stage 4-5 diffs: `brew install librsvg` (macOS), "
            "`sudo apt-get install librsvg2-bin` (Linux), or ImageMagick/Chrome."
        ),
    }
    if getattr(args, "json", False):
        print(json.dumps(report, indent=2))
    else:
        print(f"Python: {py_ver} | Pillow: {pil_ver}")
        for name, path in backends.items():
            mark = "✓" if path else "·"
            print(f"  [{mark}] {name:14s}: {path or 'not found'}")
        if ok:
            print(f"[✓] Preflight OK — Stage 4-5 rasterizer ready ({available[0]})")
        else:
            print(f"[✗] Preflight FAILED — {report['install_hint']}", file=sys.stderr)
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify pure-<path> SVG deliverables & Gate 4 visual diff.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_audit = sub.add_parser("audit", help="AST & context-aware geometry check for production SVGs")
    p_audit.add_argument("target", help="Path to logo-svg directory or single .svg file")
    p_audit.add_argument("--style", choices=["geometric", "organic"], default="geometric", help="Symbol style mode")
    p_audit.add_argument("--bg", default=None, help="Optional background HEX to verify >=3:1 WCAG contrast")
    p_audit.add_argument("--check-cmyk", action="store_true", help="Warn on vivid screen-only sRGB inks outside typical CMYK print gamut")
    p_audit.add_argument("--strict-warn", action="store_true", help="Treat warnings as non-zero exit failures")

    p_diff = sub.add_parser("gate4-diff", help="Create side-by-side Concept vs Master SVG diff PNG")
    p_diff.add_argument("--concept", required=True, help="Approved Concept Board PNG path")
    p_diff.add_argument("--master-svg", required=True, help="Stage 4 _00_master_lockup.svg path")
    p_diff.add_argument("--out", required=True, help="Output PNG path")
    p_diff.add_argument("--style", choices=["geometric", "organic"], default="geometric", help="Symbol style mode")
    p_diff.add_argument("--qa-strip", default=None, help="Optional internal Squint/Mirror/180-deg QA strip PNG path")
    p_diff.add_argument("--ref-crop", default=None, help="Normalized crop x0,y0,x1,y1 of 2D lockup on --concept")
    p_diff.add_argument("--light-bg", default="#F5F3EE", help="Brand light background HEX (default #F5F3EE)")
    p_diff.add_argument("--dark-bg", default="#0B0D10", help="Brand dark background HEX (default #0B0D10)")
    p_diff.add_argument(
        "--micro-mode",
        choices=["auto", "favicon16", "avatar40"],
        default="auto",
        help="Micro-surface test mode: favicon16 (SaaS) or avatar40 (F&B/Craft circle-crop + ink-spread)",
    )
    p_diff.add_argument(
        "--submark-svg",
        default=None,
        help="Optional 1:1 submark/monogram SVG for wordmark_led micro-surface check (auto-detects sibling _00_master_submark.svg)",
    )
    p_diff.add_argument(
        "--min-iou",
        type=float,
        default=None,
        help="Optional minimum Overlay IoU %% threshold (e.g. 85); returns exit code 1 if below threshold",
    )
    p_diff.add_argument(
        "--receipt",
        default=None,
        help="Optional JSON path to record machine-verifiable Gate 4 IoU and master SVG SHA-256 receipt",
    )

    p_proof = sub.add_parser("render-proof", help="Render composite _preview_all_variants.png")
    p_proof.add_argument("svg_dir", help="Path to deliverables/logo-svg directory")
    p_proof.add_argument("--out", required=True, help="Output PNG path")
    p_proof.add_argument("--dark-bg", default="#0B0D10")
    p_proof.add_argument("--light-bg", default="#F5F3EE")
    p_proof.add_argument(
        "--cvd-strip",
        action="store_true",
        help="Append a Deuteranopia/Protanopia (Machado 2009) simulation strip at the bottom of the proof sheet",
    )

    p_doc = sub.add_parser("doctor", help="Preflight check for Python, Pillow, and Stage 4-5 SVG rasterizer backends")
    p_doc.add_argument("--json", action="store_true", help="Emit machine-readable JSON preflight summary")

    args = parser.parse_args()
    if args.cmd == "audit":
        return cmd_audit(args)
    if args.cmd == "gate4-diff":
        return cmd_gate4_diff(args)
    if args.cmd == "render-proof":
        return cmd_render_proof(args)
    if args.cmd == "doctor":
        return cmd_doctor(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
