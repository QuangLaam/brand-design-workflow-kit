#!/usr/bin/env python3
"""Zero-dependency Raster-to-Cubic-Bezier SVG Tracer & Lockup Composer (Python stdlib + PIL).

Converts clean 2D Stage 3A drafts (custom hand-lettered wordmarks or organic
wabi-sabi symbols) into pure-<path> SVG geometry with smooth Cubic Bezier ('C')
curves and true 'evenodd' compound cutouts—preserving intentional craft
irregularity instead of turning shapes into stiff geometric primitives.

Modes:
  1. Single-component trace:
     trace_organic_svg.py --input locked_symbol.png --out sym.svg \
       --fill "#3E3524" --group-id symbol

  2. Lockup composer (bakes transformed coordinates directly into pure <path>s):
     trace_organic_svg.py --compose-lockup \
       --symbol-svg sym.svg --wordmark-svg wm.svg \
       --layout stacked --canvas 1000x1000 --out _00_master_lockup.svg
"""

from __future__ import annotations

import argparse
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageFilter

NUM_RE = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
ARGC = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


# --------------------------------------------------------------------------- math & geometry helpers


def dist2(a: tuple[float, float], b: tuple[float, float]) -> float:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def add(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (a[0] + b[0], a[1] + b[1])


def sub(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (a[0] - b[0], a[1] - b[1])


def mul(a: tuple[float, float], s: float) -> tuple[float, float]:
    return (a[0] * s, a[1] * s)


def dot(a: tuple[float, float], b: tuple[float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1]


def normalize(v: tuple[float, float]) -> tuple[float, float]:
    n = math.hypot(v[0], v[1])
    if n < 1e-12:
        return (0.0, 0.0)
    return (v[0] / n, v[1] / n)


def polygon_area(pts: list[tuple[float, float]]) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5


def fmt_num(v: float) -> str:
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" or s == "" else s


# --------------------------------------------------------------------------- foreground segmentation & marching squares


def estimate_border_rgb(rgb_img: Image.Image) -> tuple[float, float, float]:
    w, h = rgb_img.size
    px = rgb_img.load()
    rs, gs, bs = [], [], []
    sx = max(1, w // 48)
    sy = max(1, h // 48)
    for x in range(0, w, sx):
        for y in (0, 1, h - 2, h - 1):
            if 0 <= y < h:
                r, g, b = px[x, y]
                rs.append(r)
                gs.append(g)
                bs.append(b)
    for y in range(0, h, sy):
        for x in (0, 1, w - 2, w - 1):
            if 0 <= x < w:
                r, g, b = px[x, y]
                rs.append(r)
                gs.append(g)
                bs.append(b)
    rs.sort()
    gs.sort()
    bs.sort()
    m = len(rs) // 2
    return float(rs[m]), float(gs[m]), float(bs[m])


def otsu_threshold(values: list[float], max_bin: int = 442) -> float:
    hist = [0] * (max_bin + 1)
    for v in values:
        b = max(0, min(max_bin, int(round(v))))
        hist[b] += 1
    total = len(values)
    if total == 0:
        return 30.0
    sum_all = sum(i * hist[i] for i in range(max_bin + 1))
    sum_b = 0.0
    w_b = 0
    best_var = -1.0
    best_t = 30.0
    for t in range(max_bin + 1):
        w_b += hist[t]
        if w_b == 0:
            continue
        w_f = total - w_b
        if w_f == 0:
            break
        sum_b += t * hist[t]
        m_b = sum_b / w_b
        m_f = (sum_all - sum_b) / w_f
        var_between = w_b * w_f * (m_b - m_f) ** 2
        if var_between > best_var:
            best_var = var_between
            best_t = float(t)
    return max(16.0, best_t)


def build_scalar_fields(
    im: Image.Image,
    mode: str,
    num_colors: int,
    threshold_override: float | None,
    fill_override: str | None,
) -> list[tuple[str, list[list[float]], int, int]]:
    """Return list of (hex_color, padded_scalar_grid, width, height) where grid > 0 is inside."""
    w, h = im.size
    has_alpha = im.mode in ("RGBA", "LA")
    if has_alpha:
        rgba = im.convert("RGBA")
        alpha_ch = rgba.getchannel("A")
        min_a, max_a = alpha_ch.getextrema()
        if min_a < 200 and max_a > 220 and mode == "mono":
            # Use alpha directly
            blurred = alpha_ch.filter(ImageFilter.GaussianBlur(radius=0.8))
            apx = blurred.load()
            grid = [[-128.0] * (w + 2) for _ in range(h + 2)]
            for y in range(h):
                row = grid[y + 1]
                for x in range(w):
                    row[x + 1] = float(apx[x, y]) - 127.5
            return [(fill_override or "#141414", grid, w, h)]

    rgb = im.convert("RGB").filter(ImageFilter.GaussianBlur(radius=0.75))
    px = rgb.load()
    br, bg, bb = estimate_border_rgb(rgb)

    dists: list[float] = []
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            dists.append(math.sqrt((r - br) ** 2 + (g - bg) ** 2 + (b - bb) ** 2))

    thresh = threshold_override if threshold_override is not None else otsu_threshold(dists)

    if mode == "mono" or num_colors <= 1:
        # Compute dominant foreground color if fill_override not provided
        fg_r, fg_g, fg_b, fg_n = 0.0, 0.0, 0.0, 0
        grid = [[-thresh] * (w + 2) for _ in range(h + 2)]
        idx = 0
        for y in range(h):
            row = grid[y + 1]
            for x in range(w):
                d = dists[idx]
                idx += 1
                row[x + 1] = d - thresh
                if d > thresh * 1.15:
                    r, g, b = px[x, y]
                    fg_r += r
                    fg_g += g
                    fg_b += b
                    fg_n += 1
        if fill_override:
            col = fill_override
        elif fg_n > 0:
            col = f"#{round(fg_r/fg_n):02X}{round(fg_g/fg_n):02X}{round(fg_b/fg_n):02X}"
        else:
            col = "#141414"
        return [(col, grid, w, h)]

    # Palette mode: k-means over foreground RGB pixels
    fg_samples: list[tuple[int, int, int]] = []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if dists[y * w + x] > thresh:
                fg_samples.append(px[x, y])
    if not fg_samples:
        return []

    rng = random.Random(42)
    k = min(num_colors, len(fg_samples))
    centers = [list(map(float, fg_samples[i])) for i in rng.sample(range(len(fg_samples)), k)]
    for _ in range(10):
        sums = [[0.0, 0.0, 0.0, 0] for _ in range(k)]
        for r, g, b in fg_samples:
            best_c = min(
                range(k),
                key=lambda c: (r - centers[c][0]) ** 2 + (g - centers[c][1]) ** 2 + (b - centers[c][2]) ** 2,
            )
            sums[best_c][0] += r
            sums[best_c][1] += g
            sums[best_c][2] += b
            sums[best_c][3] += 1
        for c in range(k):
            if sums[c][3] > 0:
                centers[c] = [sums[c][0] / sums[c][3], sums[c][1] / sums[c][3], sums[c][2] / sums[c][3]]

    # Sort darkest/largest first
    layers: list[tuple[str, list[list[float]], int, int]] = []
    for c_idx, ctr in enumerate(centers):
        mask = Image.new("L", (w, h), 0)
        mpx = mask.load()
        for y in range(h):
            for x in range(w):
                if dists[y * w + x] <= thresh:
                    continue
                r, g, b = px[x, y]
                best_c = min(
                    range(k),
                    key=lambda c: (r - centers[c][0]) ** 2 + (g - centers[c][1]) ** 2 + (b - centers[c][2]) ** 2,
                )
                if best_c == c_idx:
                    mpx[x, y] = 255
        mask_sm = mask.filter(ImageFilter.GaussianBlur(radius=0.8))
        spx = mask_sm.load()
        grid = [[-128.0] * (w + 2) for _ in range(h + 2)]
        for y in range(h):
            row = grid[y + 1]
            for x in range(w):
                row[x + 1] = float(spx[x, y]) - 127.5
        hx = f"#{round(ctr[0]):02X}{round(ctr[1]):02X}{round(ctr[2]):02X}"
        layers.append((hx, grid, w, h))
    return layers


# Marching squares segment table: edge pairs per 4-bit case (TL=8, TR=4, BR=2, BL=1)
# Edges on cell (x,y): 0=top, 1=right, 2=bottom, 3=left
MS_CASES: dict[int, list[tuple[int, int]]] = {
    0: [],
    1: [(3, 2)],
    2: [(2, 1)],
    3: [(3, 1)],
    4: [(1, 0)],
    5: [(3, 0), (1, 2)],  # saddle
    6: [(2, 0)],
    7: [(3, 0)],
    8: [(0, 3)],
    9: [(0, 2)],
    10: [(0, 1), (2, 3)],  # saddle
    11: [(0, 1)],
    12: [(1, 3)],
    13: [(1, 2)],
    14: [(2, 3)],
    15: [],
}


def marching_squares_loops(grid: list[list[float]], w: int, h: int, min_area: float) -> list[list[tuple[float, float]]]:
    """Extract sub-pixel closed contours (outer + inner holes) from padded (h+2)x(w+2) scalar field."""
    # Canonical edge key -> (x, y) float point, and adjacency from edge_key -> list[edge_key]
    edge_pts: dict[tuple[int, int, str], tuple[float, float]] = {}
    adj: dict[tuple[int, int, str], list[tuple[int, int, str]]] = {}

    def interp(va: float, vb: float) -> float:
        denom = va - vb
        if abs(denom) < 1e-9:
            return 0.5
        t = va / denom
        return max(0.02, min(0.98, t))

    def edge_key_and_pt(cx: int, cy: int, edge_id: int, v00: float, v10: float, v11: float, v01: float):
        # Cell corners in grid coordinates: (cx,cy) to (cx+1,cy+1); image coords = grid - 1
        ix, iy = cx - 1.0, cy - 1.0
        if edge_id == 0:
            key = (cx, cy, "H")
            if key not in edge_pts:
                edge_pts[key] = (ix + interp(v00, v10), iy)
            return key
        if edge_id == 1:
            key = (cx + 1, cy, "V")
            if key not in edge_pts:
                edge_pts[key] = (ix + 1.0, iy + interp(v10, v11))
            return key
        if edge_id == 2:
            key = (cx, cy + 1, "H")
            if key not in edge_pts:
                edge_pts[key] = (ix + interp(v01, v11), iy + 1.0)
            return key
        key = (cx, cy, "V")
        if key not in edge_pts:
            edge_pts[key] = (ix, iy + interp(v00, v01))
        return key

    rows = h + 1
    cols = w + 1
    for cy in range(rows):
        r0 = grid[cy]
        r1 = grid[cy + 1]
        for cx in range(cols):
            v00, v10, v11, v01 = r0[cx], r0[cx + 1], r1[cx + 1], r1[cx]
            case = (8 if v00 >= 0.0 else 0) | (4 if v10 >= 0.0 else 0) | (2 if v11 >= 0.0 else 0) | (1 if v01 >= 0.0 else 0)
            if case == 0 or case == 15:
                continue
            if case == 5:
                center = 0.25 * (v00 + v10 + v11 + v01)
                pairs = [(3, 0), (1, 2)] if center >= 0.0 else [(3, 2), (1, 0)]
            elif case == 10:
                center = 0.25 * (v00 + v10 + v11 + v01)
                pairs = [(0, 1), (2, 3)] if center >= 0.0 else [(0, 3), (2, 1)]
            else:
                pairs = MS_CASES[case]

            for ea, eb in pairs:
                ka = edge_key_and_pt(cx, cy, ea, v00, v10, v11, v01)
                kb = edge_key_and_pt(cx, cy, eb, v00, v10, v11, v01)
                adj.setdefault(ka, []).append(kb)
                adj.setdefault(kb, []).append(ka)

    visited_edges: set[tuple[tuple[int, int, str], tuple[int, int, str]]] = set()
    loops: list[list[tuple[float, float]]] = []

    for start_key in list(adj.keys()):
        for nxt in adj[start_key]:
            ek = (start_key, nxt) if start_key <= nxt else (nxt, start_key)
            if ek in visited_edges:
                continue
            loop_keys = [start_key]
            prev_k = start_key
            cur_k = nxt
            visited_edges.add(ek)

            while cur_k != start_key:
                loop_keys.append(cur_k)
                candidates = adj.get(cur_k, [])
                chosen = None
                for cand in candidates:
                    cek = (cur_k, cand) if cur_k <= cand else (cand, cur_k)
                    if cand != prev_k and cek not in visited_edges:
                        chosen = cand
                        visited_edges.add(cek)
                        break
                if chosen is None:
                    # Try closing back to start_key
                    if start_key in candidates and len(loop_keys) >= 3:
                        cek = (cur_k, start_key) if cur_k <= start_key else (start_key, cur_k)
                        visited_edges.add(cek)
                    break
                prev_k, cur_k = cur_k, chosen

            if len(loop_keys) >= 4:
                pts = [edge_pts[k] for k in loop_keys]
                if polygon_area(pts) >= min_area:
                    loops.append(pts)

    return loops


# --------------------------------------------------------------------------- RDP + Schneider Cubic Bezier fitting


def rdp_open(pts: list[tuple[float, float]], eps: float) -> list[tuple[float, float]]:
    if len(pts) <= 2:
        return pts[:]
    p0, p1 = pts[0], pts[-1]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    seg_len = math.hypot(dx, dy)
    max_d = -1.0
    max_i = 0
    for i in range(1, len(pts) - 1):
        if seg_len < 1e-9:
            d = dist(pts[i], p0)
        else:
            d = abs(dy * pts[i][0] - dx * pts[i][1] + p1[0] * p0[1] - p1[1] * p0[0]) / seg_len
        if d > max_d:
            max_d = d
            max_i = i
    if max_d > eps:
        left = rdp_open(pts[: max_i + 1], eps)
        right = rdp_open(pts[max_i:], eps)
        return left[:-1] + right
    return [p0, p1]


def simplify_closed_loop(pts: list[tuple[float, float]], eps: float = 0.4) -> list[tuple[float, float]]:
    if len(pts) < 6:
        return pts[:]
    # Split at farthest pair and apply open RDP to both halves
    p0 = pts[0]
    far_i = max(range(1, len(pts)), key=lambda i: dist2(p0, pts[i]))
    h1 = rdp_open(pts[: far_i + 1], eps)
    h2 = rdp_open(pts[far_i:] + [p0], eps)
    merged = h1[:-1] + h2[:-1]
    return merged if len(merged) >= 4 else pts[:]


def chord_length_params(pts: list[tuple[float, float]]) -> list[float]:
    u = [0.0]
    for i in range(1, len(pts)):
        u.append(u[-1] + dist(pts[i - 1], pts[i]))
    total = u[-1]
    if total < 1e-9:
        return [i / max(1, len(pts) - 1) for i in range(len(pts))]
    return [v / total for v in u]


def eval_bezier(bez: tuple[tuple[float, float], ...], t: float) -> tuple[float, float]:
    mt = 1.0 - t
    p0, p1, p2, p3 = bez
    return (
        mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
        mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1],
    )


def generate_bezier(
    pts: list[tuple[float, float]],
    u: list[float],
    t_hat1: tuple[float, float],
    t_hat2: tuple[float, float],
) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]:
    p0, p3 = pts[0], pts[-1]
    c = [[0.0, 0.0], [0.0, 0.0]]
    x_vec = [0.0, 0.0]

    for pt, ui in zip(pts, u):
        mt = 1.0 - ui
        b0 = mt * mt * mt
        b1 = 3.0 * ui * mt * mt
        b2 = 3.0 * ui * ui * mt
        b3 = ui * ui * ui
        a1 = mul(t_hat1, b1)
        a2 = mul(t_hat2, b2)
        c[0][0] += dot(a1, a1)
        c[0][1] += dot(a1, a2)
        c[1][0] = c[0][1]
        c[1][1] += dot(a2, a2)

        tmp = sub(pt, add(mul(p0, b0 + b1), mul(p3, b2 + b3)))
        x_vec[0] += dot(a1, tmp)
        x_vec[1] += dot(a2, tmp)

    det_c0_c1 = c[0][0] * c[1][1] - c[1][0] * c[0][1]
    alpha1 = alpha2 = 0.0
    if abs(det_c0_c1) > 1e-9:
        alpha1 = (x_vec[0] * c[1][1] - x_vec[1] * c[0][1]) / det_c0_c1
        alpha2 = (c[0][0] * x_vec[1] - c[1][0] * x_vec[0]) / det_c0_c1

    seg_len = dist(p0, p3)
    eps = 1e-6 * seg_len
    if alpha1 < eps or alpha2 < eps:
        alpha1 = alpha2 = seg_len / 3.0

    return (p0, add(p0, mul(t_hat1, alpha1)), add(p3, mul(t_hat2, alpha2)), p3)


def reparameterize(
    pts: list[tuple[float, float]],
    u: list[float],
    bez: tuple[tuple[float, float], ...],
) -> list[float]:
    p0, p1, p2, p3 = bez
    q1 = [mul(sub(p1, p0), 3.0), mul(sub(p2, p1), 3.0), mul(sub(p3, p2), 3.0)]
    q2 = [mul(sub(q1[1], q1[0]), 2.0), mul(sub(q1[2], q1[1]), 2.0)]

    new_u = []
    for pt, ui in zip(pts, u):
        qt = eval_bezier(bez, ui)
        mt = 1.0 - ui
        d1 = (
            mt * mt * q1[0][0] + 2 * mt * ui * q1[1][0] + ui * ui * q1[2][0],
            mt * mt * q1[0][1] + 2 * mt * ui * q1[1][1] + ui * ui * q1[2][1],
        )
        d2 = (
            mt * q2[0][0] + ui * q2[1][0],
            mt * q2[0][1] + ui * q2[1][1],
        )
        diff = sub(qt, pt)
        num = dot(diff, d1)
        den = dot(d1, d1) + dot(diff, d2)
        if abs(den) < 1e-9:
            new_u.append(ui)
        else:
            cand = ui - num / den
            new_u.append(cand if 0.0 <= cand <= 1.0 else ui)
    return new_u


def fit_cubic_span(
    pts: list[tuple[float, float]],
    t_hat1: tuple[float, float],
    t_hat2: tuple[float, float],
    max_err: float,
    depth: int = 0,
) -> list[tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]]:
    n = len(pts)
    if n == 2:
        d = dist(pts[0], pts[1]) / 3.0
        return [(pts[0], add(pts[0], mul(t_hat1, d)), add(pts[1], mul(t_hat2, d)), pts[1])]

    u = chord_length_params(pts)
    bez = generate_bezier(pts, u, t_hat1, t_hat2)

    def compute_max_error(u_cur: list[float], b_cur) -> tuple[float, int]:
        best_d2 = 0.0
        best_i = n // 2
        for i in range(1, n - 1):
            p_eval = eval_bezier(b_cur, u_cur[i])
            d2 = dist2(p_eval, pts[i])
            if d2 >= best_d2:
                best_d2 = d2
                best_i = i
        return math.sqrt(best_d2), best_i

    err, split_i = compute_max_error(u, bez)
    if err <= max_err:
        return [bez]

    if err < max_err * 4.0:
        for _ in range(3):
            u_new = reparameterize(pts, u, bez)
            bez_new = generate_bezier(pts, u_new, t_hat1, t_hat2)
            err_new, split_new = compute_max_error(u_new, bez_new)
            if err_new < err:
                u, bez, err, split_i = u_new, bez_new, err_new, split_new
                if err <= max_err:
                    return [bez]
            else:
                break

    if depth >= 10 or split_i <= 0 or split_i >= n - 1:
        return [bez]

    t_center = normalize(sub(pts[split_i - 1], pts[split_i + 1]))
    if t_center == (0.0, 0.0):
        t_center = normalize(sub(pts[0], pts[-1]))
    left = fit_cubic_span(pts[: split_i + 1], t_hat1, t_center, max_err, depth + 1)
    right = fit_cubic_span(pts[split_i:], (-t_center[0], -t_center[1]), t_hat2, max_err, depth + 1)
    return left + right


def _max_collinear_deviation(span: list[tuple[float, float]]) -> float:
    """Return max perpendicular distance (px) from interior span points to chord p0->p1."""
    if len(span) <= 2:
        return 0.0
    p0, p1 = span[0], span[-1]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    chord = math.hypot(dx, dy)
    if chord < 1e-6:
        return max(dist(p, p0) for p in span[1:-1])
    inv_chord = 1.0 / chord
    cross_const = p1[0] * p0[1] - p1[1] * p0[0]
    max_d = 0.0
    for pt in span[1:-1]:
        # Perpendicular distance to infinite line + projection check within segment bounds
        perp = abs(dy * pt[0] - dx * pt[1] + cross_const) * inv_chord
        t_proj = ((pt[0] - p0[0]) * dx + (pt[1] - p0[1]) * dy) * (inv_chord * inv_chord)
        if t_proj < 0.0:
            d = dist(pt, p0)
        elif t_proj > 1.0:
            d = dist(pt, p1)
        else:
            d = perp
        if d > max_d:
            max_d = d
    return max_d


def detect_corner_indices(pts: list[tuple[float, float]], corner_angle_deg: float) -> list[int]:
    n = len(pts)
    if n < 3:
        return []

    def _walk_chord(start: int, direction: int, target_len: float) -> tuple[float, float]:
        acc = 0.0
        cur = start
        for _ in range(n):
            nxt = (cur + direction) % n
            acc += dist(pts[cur], pts[nxt])
            cur = nxt
            if acc >= target_len or cur == start:
                break
        return pts[cur]

    def _turn_angle(i: int, min_chord: float) -> float:
        p_prev = _walk_chord(i, -1, min_chord) if min_chord > 0 else pts[(i - 1) % n]
        p_cur = pts[i]
        p_next = _walk_chord(i, 1, min_chord) if min_chord > 0 else pts[(i + 1) % n]
        v1 = normalize(sub(p_cur, p_prev))
        v2 = normalize(sub(p_next, p_cur))
        cos_a = max(-1.0, min(1.0, dot(v1, v2)))
        return math.degrees(math.acos(cos_a))

    # Compare ~6px and ~12px chord-walk angles so pixel staircases on diagonals never trigger false corners
    angles = [max(_turn_angle(i, 6.0), _turn_angle(i, 12.0)) for i in range(n)]
    window = 2 if n >= 12 else 1

    cand_indices: list[int] = []
    for i in range(n):
        ang = angles[i]
        if ang < corner_angle_deg:
            continue
        is_peak = True
        for off in range(-window, window + 1):
            if off == 0:
                continue
            j = (i + off) % n
            # Skip non-local suppression across long straight spans (>12px away)
            if dist(pts[i], pts[j]) > 14.0:
                continue
            other = angles[j]
            if other > ang + 1e-6 or (abs(other - ang) <= 1e-6 and off < 0):
                is_peak = False
                break
        if is_peak:
            cand_indices.append(i)

    corners: list[int] = []
    for i in cand_indices:
        if not corners:
            corners.append(i)
            continue
        if dist(pts[i], pts[corners[-1]]) >= 4.0 and dist(pts[i], pts[corners[0]]) >= 4.0:
            corners.append(i)
    return corners


def loop_to_svg_subpath(
    raw_pts: list[tuple[float, float]],
    smoothness: float,
    corner_angle: float,
    line_tol: float | None = None,
) -> str:
    pts = simplify_closed_loop(raw_pts, eps=0.45)
    n = len(pts)
    if n < 3:
        return ""

    eff_line_tol = max(1.15, smoothness * 0.85) if line_tol is None else float(line_tol)
    corners = detect_corner_indices(pts, corner_angle)
    if not corners:
        # Split smooth loop at two opposing extrema so closed curve fits accurately
        far_i = max(range(1, n), key=lambda i: dist2(pts[0], pts[i]))
        anchors = sorted({0, far_i})
    else:
        anchors = corners

    segs: list[tuple] = []
    m = len(anchors)
    for idx_a in range(m):
        i0 = anchors[idx_a]
        i1 = anchors[(idx_a + 1) % m]
        if i1 > i0:
            span = pts[i0 : i1 + 1]
        else:
            span = pts[i0:] + pts[: i1 + 1]
        if len(span) < 2:
            continue

        span_chord = dist(span[0], span[-1])
        span_tol = max(eff_line_tol, min(4.5, 0.018 * span_chord)) if eff_line_tol > 0.0 else 0.0
        if eff_line_tol > 0.0 and _max_collinear_deviation(span) <= span_tol:
            segs.append(("L", span[0], span[-1]))
            continue

        is_c0 = i0 in corners
        is_c1 = i1 in corners
        # Pick tangent point >= 6px away along span so 1-2px corner blur never hijacks tangent direction
        k_fwd = len(span) - 1
        acc = 0.0
        for si in range(1, len(span)):
            acc += dist(span[si - 1], span[si])
            if acc >= 6.0:
                k_fwd = si
                break
        k_bwd = 0
        acc = 0.0
        for si in range(len(span) - 2, -1, -1):
            acc += dist(span[si + 1], span[si])
            if acc >= 6.0:
                k_bwd = si
                break
        if is_c0:
            t1 = normalize(sub(span[k_fwd], span[0]))
        else:
            t1 = normalize(sub(pts[(i0 + 2) % n], pts[(i0 - 2) % n]))
        if is_c1:
            t2 = normalize(sub(span[k_bwd], span[-1]))
        else:
            t2 = normalize(sub(pts[(i1 - 2) % n], pts[(i1 + 2) % n]))

        for bp0, bc1, bc2, bp3 in fit_cubic_span(span, t1, t2, smoothness):
            segs.append(("C", bp0, bc1, bc2, bp3))

    if not segs:
        return ""
    parts = [f"M {fmt_num(segs[0][1][0])} {fmt_num(segs[0][1][1])}"]
    for seg in segs:
        if seg[0] == "L":
            p3 = seg[2]
            parts.append(f"L {fmt_num(p3[0])} {fmt_num(p3[1])}")
        else:
            _, _p0, c1, c2, p3 = seg
            parts.append(
                f"C {fmt_num(c1[0])} {fmt_num(c1[1])}, {fmt_num(c2[0])} {fmt_num(c2[1])}, {fmt_num(p3[0])} {fmt_num(p3[1])}"
            )
    parts.append("Z")
    return " ".join(parts)


# --------------------------------------------------------------------------- SVG path baking & lockup composition


def tokenize_path(d: str) -> list[str]:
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


def parse_abs_segments(d: str) -> list[list[tuple]]:
    """Parse SVG path d into subpaths of absolute ('L'|'C'|'Q', ...) segments."""
    tokens = tokenize_path(d)
    subpaths: list[list[tuple]] = []
    seg_list: list[tuple] = []
    cur = start = (0.0, 0.0)
    last_ctrl: tuple[float, float] | None = None
    last_cmd: str | None = None
    cmd: str | None = None
    i = 0

    def nxt() -> float:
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
        if i + need > len(tokens):
            break
        ox, oy = cur if rel else (0.0, 0.0)
        if up == "M":
            p = (nxt() + ox, nxt() + oy)
            if seg_list:
                subpaths.append(seg_list)
                seg_list = []
            cur = start = p
            cmd = "l" if rel else "L"
            last_ctrl = None
        elif up == "L":
            p = (nxt() + ox, nxt() + oy)
            seg_list.append(("L", cur, p))
            cur, last_ctrl = p, None
        elif up == "H":
            p = (nxt() + (cur[0] if rel else 0.0), cur[1])
            seg_list.append(("L", cur, p))
            cur, last_ctrl = p, None
        elif up == "V":
            p = (cur[0], nxt() + (cur[1] if rel else 0.0))
            seg_list.append(("L", cur, p))
            cur, last_ctrl = p, None
        elif up == "C":
            c1 = (nxt() + ox, nxt() + oy)
            c2 = (nxt() + ox, nxt() + oy)
            p = (nxt() + ox, nxt() + oy)
            seg_list.append(("C", cur, c1, c2, p))
            cur, last_ctrl = p, c2
        elif up == "S":
            c1 = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if (last_cmd in ("C", "S") and last_ctrl) else cur
            c2 = (nxt() + ox, nxt() + oy)
            p = (nxt() + ox, nxt() + oy)
            seg_list.append(("C", cur, c1, c2, p))
            cur, last_ctrl = p, c2
        elif up == "Q":
            c = (nxt() + ox, nxt() + oy)
            p = (nxt() + ox, nxt() + oy)
            seg_list.append(("Q", cur, c, p))
            cur, last_ctrl = p, c
        elif up == "T":
            c = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if (last_cmd in ("Q", "T") and last_ctrl) else cur
            p = (nxt() + ox, nxt() + oy)
            seg_list.append(("Q", cur, c, p))
            cur, last_ctrl = p, c
        elif up == "A":
            _rx, _ry, _rot, _fa, _fs = nxt(), nxt(), nxt(), nxt(), nxt()
            p = (nxt() + ox, nxt() + oy)
            seg_list.append(("L", cur, p))
            cur, last_ctrl = p, None
        last_cmd = up if up != "M" else "L"
    if seg_list:
        subpaths.append(seg_list)
    return subpaths


def extract_paths_from_svg(svg_path: Path) -> list[dict[str, str]]:
    tree = ET.parse(svg_path)
    root = tree.getroot()
    out: list[dict[str, str]] = []

    def _style_prop(elem: ET.Element, key: str) -> str | None:
        style_raw = elem.attrib.get("style", "")
        for part in style_raw.split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                if k.strip().lower() == key:
                    return v.strip()
        return None

    def _walk(elem: ET.Element, cur_fill: str, cur_rule: str) -> None:
        next_fill = _style_prop(elem, "fill") or elem.attrib.get("fill") or cur_fill
        next_rule = _style_prop(elem, "fill-rule") or elem.attrib.get("fill-rule") or cur_rule
        tag = elem.tag.split("}", 1)[-1]
        if tag == "path" and elem.attrib.get("d"):
            out.append(
                {
                    "id": elem.attrib.get("id", ""),
                    "fill": next_fill,
                    "fill_rule": next_rule,
                    "d": elem.attrib["d"],
                }
            )
        for child in elem:
            _walk(child, next_fill, next_rule)

    _walk(root, "#141414", "evenodd")
    return out


def _sample_seg_pts(seg: tuple, steps: int = 16) -> list[tuple[float, float]]:
    kind = seg[0]
    if kind == "L":
        return [seg[1], seg[2]]
    if kind == "Q":
        p0, c, p1 = seg[1], seg[2], seg[3]
        out: list[tuple[float, float]] = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            out.append((mt * mt * p0[0] + 2 * mt * t * c[0] + t * t * p1[0],
                        mt * mt * p0[1] + 2 * mt * t * c[1] + t * t * p1[1]))
        return out
    if kind == "C":
        p0, c1, c2, p1 = seg[1], seg[2], seg[3], seg[4]
        out = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            out.append((
                (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * c1[0] + 3 * mt * (t ** 2) * c2[0] + (t ** 3) * p1[0],
                (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * c1[1] + 3 * mt * (t ** 2) * c2[1] + (t ** 3) * p1[1],
            ))
        return out
    return [pt for pt in seg[1:] if isinstance(pt, tuple)]


def bbox_of_subpaths(paths: list[dict[str, str]]) -> tuple[float, float, float, float]:
    xs: list[float] = []
    ys: list[float] = []
    for p in paths:
        for sp in parse_abs_segments(p["d"]):
            for seg in sp:
                for pt in _sample_seg_pts(seg):
                    xs.append(pt[0])
                    ys.append(pt[1])
    return min(xs), min(ys), max(xs), max(ys)


def transform_d(d: str, sx: float, sy: float, tx: float, ty: float) -> str:
    def tp(pt: tuple[float, float]) -> tuple[float, float]:
        return (pt[0] * sx + tx, pt[1] * sy + ty)

    parts: list[str] = []
    for sp in parse_abs_segments(d):
        if not sp:
            continue
        start = tp(sp[0][1])
        parts.append(f"M {fmt_num(start[0])} {fmt_num(start[1])}")
        for seg in sp:
            kind = seg[0]
            if kind == "L":
                p1 = tp(seg[2])
                parts.append(f"L {fmt_num(p1[0])} {fmt_num(p1[1])}")
            elif kind == "C":
                c1, c2, p1 = tp(seg[2]), tp(seg[3]), tp(seg[4])
                parts.append(
                    f"C {fmt_num(c1[0])} {fmt_num(c1[1])}, {fmt_num(c2[0])} {fmt_num(c2[1])}, {fmt_num(p1[0])} {fmt_num(p1[1])}"
                )
            elif kind == "Q":
                c, p1 = tp(seg[2]), tp(seg[3])
                parts.append(f"Q {fmt_num(c[0])} {fmt_num(c[1])}, {fmt_num(p1[0])} {fmt_num(p1[1])}")
        parts.append("Z")
    return " ".join(parts)


def write_centered_submark_svg(submark_svg: Path, out_svg: Path, size: int = 400, pad_ratio: float = 0.14) -> Path:
    """Emit a centered 1:1 square pure-<path> <g id='submark'> master for wordmark_led micro-surfaces."""
    sub_paths = extract_paths_from_svg(submark_svg)
    sbb = bbox_of_subpaths(sub_paths)
    sw, sh = sbb[2] - sbb[0], sbb[3] - sbb[1]
    pad = pad_ratio * size
    avail = max(1.0, size - 2.0 * pad)
    scale = min(avail / max(1e-6, sw), avail / max(1e-6, sh))
    tx = (size - sw * scale) / 2.0 - sbb[0] * scale
    ty = (size - sh * scale) / 2.0 - sbb[1] * scale
    sub_xml = "\n".join(
        f'    <path id="{p["id"] or f"submark_path_{i}"}" fill="{p["fill"]}" fill-rule="{p["fill_rule"]}" '
        f'd="{transform_d(p["d"], scale, scale, tx, ty)}"/>'
        for i, p in enumerate(sub_paths, 1)
    )
    doc = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">\n'
        '  <g id="submark">\n'
        f"{sub_xml}\n"
        "  </g>\n"
        "</svg>\n"
    )
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(doc, encoding="utf-8")
    print(f"[✓] Composed pure-<path> 1:1 submark master ({size}x{size}) -> {out_svg}")
    return out_svg


def compose_lockup_svg(
    symbol_svg: Path | None,
    wordmark_svg: Path,
    out_svg: Path,
    layout: str,
    symbol_scale: float,
    gap_ratio: float,
    canvas_str: str,
    wordmark_width_ratio: float = 0.92,
    pad_ratio: float = 0.10,
    submark_svg: Path | None = None,
    submark_out: Path | None = None,
) -> None:
    cw_s, ch_s = canvas_str.lower().split("x", 1)
    cw, ch = int(float(cw_s)), int(float(ch_s))

    wm_paths = extract_paths_from_svg(wordmark_svg)
    wbb = bbox_of_subpaths(wm_paths)
    ww, wh = wbb[2] - wbb[0], wbb[3] - wbb[1]

    pad = pad_ratio * min(cw, ch)
    avail_w = cw - 2 * pad
    avail_h = ch - 2 * pad

    if symbol_svg is None:
        target_wm_w = avail_w * wordmark_width_ratio
        w_scale = min(target_wm_w / max(1e-6, ww), avail_h / max(1e-6, wh))
        wm_tx = (cw - ww * w_scale) / 2.0 - wbb[0] * w_scale
        wm_ty = (ch - wh * w_scale) / 2.0 - wbb[1] * w_scale
        wm_xml = "\n".join(
            f'    <path id="{p["id"] or f"wordmark_path_{i}"}" fill="{p["fill"]}" fill-rule="{p["fill_rule"]}" d="{transform_d(p["d"], w_scale, w_scale, wm_tx, wm_ty)}"/>'
            for i, p in enumerate(wm_paths, 1)
        )
        doc = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}">\n'
            '  <g id="wordmark">\n'
            f"{wm_xml}\n"
            "  </g>\n"
            "</svg>\n"
        )
        out_svg.parent.mkdir(parents=True, exist_ok=True)
        out_svg.write_text(doc, encoding="utf-8")
        print(f"[✓] Composed pure-<path> wordmark-only master ({cw}x{ch}) -> {out_svg}")
        if submark_svg is not None:
            dst_sub = submark_out if submark_out is not None else out_svg.with_name("_00_master_submark.svg")
            write_centered_submark_svg(submark_svg, dst_sub)
        return

    sym_paths = extract_paths_from_svg(symbol_svg)
    sbb = bbox_of_subpaths(sym_paths)
    sw, sh = sbb[2] - sbb[0], sbb[3] - sbb[1]

    if layout == "stacked":
        target_sym_w = avail_w * symbol_scale
        s_scale = target_sym_w / max(1e-6, sw)
        s_h_scaled = sh * s_scale
        w_scale = (avail_w * wordmark_width_ratio) / max(1e-6, ww)
        w_h_scaled = wh * w_scale
        gap = avail_h * gap_ratio
        total_h = s_h_scaled + gap + w_h_scaled
        if total_h > avail_h:
            # Adjust symbol scale first so stacked height fits without unexpectedly shrinking wordmark width
            max_sym_h = max(avail_h * 0.25, avail_h - w_h_scaled - gap)
            if s_h_scaled > max_sym_h and max_sym_h > 0:
                s_scale = max_sym_h / max(1e-6, sh)
                s_h_scaled = sh * s_scale
            total_h = s_h_scaled + gap + w_h_scaled
            if total_h > avail_h:
                fit = avail_h / total_h
                s_scale *= fit
                w_scale *= fit
                s_h_scaled *= fit
                w_h_scaled *= fit
                gap *= fit
                total_h = avail_h

        y_top = (ch - total_h) / 2.0
        sym_tx = (cw - sw * s_scale) / 2.0 - sbb[0] * s_scale
        sym_ty = y_top - sbb[1] * s_scale
        wm_tx = (cw - ww * w_scale) / 2.0 - wbb[0] * w_scale
        wm_ty = y_top + s_h_scaled + gap - wbb[1] * w_scale
    else:
        target_sym_h = avail_h * symbol_scale
        s_scale = target_sym_h / max(1e-6, sh)
        w_scale = (target_sym_h * 0.62) / max(1e-6, wh)
        gap = avail_w * gap_ratio
        total_w = sw * s_scale + gap + ww * w_scale
        if total_w > avail_w:
            fit = avail_w / total_w
            s_scale *= fit
            w_scale *= fit
            gap *= fit
            total_w = avail_w
        x_left = (cw - total_w) / 2.0
        sym_tx = x_left - sbb[0] * s_scale
        sym_ty = (ch - sh * s_scale) / 2.0 - sbb[1] * s_scale
        wm_tx = x_left + sw * s_scale + gap - wbb[0] * w_scale
        wm_ty = (ch - wh * w_scale) / 2.0 - wbb[1] * w_scale

    sym_xml = "\n".join(
        f'    <path id="{p["id"] or f"symbol_path_{i}"}" fill="{p["fill"]}" fill-rule="{p["fill_rule"]}" d="{transform_d(p["d"], s_scale, s_scale, sym_tx, sym_ty)}"/>'
        for i, p in enumerate(sym_paths, 1)
    )
    wm_xml = "\n".join(
        f'    <path id="{p["id"] or f"wordmark_path_{i}"}" fill="{p["fill"]}" fill-rule="{p["fill_rule"]}" d="{transform_d(p["d"], w_scale, w_scale, wm_tx, wm_ty)}"/>'
        for i, p in enumerate(wm_paths, 1)
    )

    doc = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}">\n'
        '  <g id="symbol">\n'
        f"{sym_xml}\n"
        "  </g>\n"
        '  <g id="wordmark">\n'
        f"{wm_xml}\n"
        "  </g>\n"
        "</svg>\n"
    )
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(doc, encoding="utf-8")
    print(f"[✓] Composed pure-<path> master lockup ({cw}x{ch}, {layout}) -> {out_svg}")


def trace_single_component(args: argparse.Namespace) -> int:
    src = Path(args.input).resolve()
    out_svg = Path(args.out).resolve()
    with Image.open(src) as raw:
        im = raw.convert("RGBA") if raw.mode in ("RGBA", "LA", "P") else raw.convert("RGB")

    if args.crop_norm:
        x0, y0, x1, y1 = (float(v.strip()) for v in args.crop_norm.split(","))
        w, h = im.size
        im = im.crop((int(round(x0 * w)), int(round(y0 * h)), int(round(x1 * w)), int(round(y1 * h))))

    # Normalize working resolution to ~960px on longest side for clean sub-pixel curves
    longest = max(im.size)
    if longest < 900:
        scale_up = 960.0 / max(1, longest)
        im = im.resize((round(im.width * scale_up), round(im.height * scale_up)), Image.Resampling.LANCZOS)
    elif longest > 1280:
        im.thumbnail((1280, 1280), Image.Resampling.LANCZOS)

    layers = build_scalar_fields(im, args.mode, args.colors, args.threshold, args.fill)
    if not layers:
        print("[✗] No foreground ink detected to trace.", file=sys.stderr)
        return 1

    line_tol = getattr(args, "line_tol", None)
    path_elems: list[str] = []
    all_pts: list[tuple[float, float]] = []
    for l_idx, (hx, grid, w, h) in enumerate(layers, 1):
        loops = marching_squares_loops(grid, w, h, min_area=args.min_area)
        subpaths: list[str] = []
        for loop in loops:
            sp_d = loop_to_svg_subpath(
                loop,
                smoothness=args.smoothness,
                corner_angle=args.corner_angle,
                line_tol=line_tol,
            )
            if sp_d:
                subpaths.append(sp_d)
                all_pts.extend(loop)
        if subpaths:
            pid = f"{args.group_id}_path" if len(layers) == 1 else f"{args.group_id}_layer_{l_idx}"
            path_elems.append(
                f'    <path id="{pid}" fill="{hx}" fill-rule="evenodd" d="{" ".join(subpaths)}"/>'
            )

    if not path_elems or not all_pts:
        print("[✗] Failed to extract closed contours above --min-area.", file=sys.stderr)
        return 1

    # Re-center using actual sampled Bezier curve bbox so rendered artwork is symmetrically padded
    parsed_paths = []
    for line in path_elems:
        m_id = re.search(r'\bid="([^"]+)"', line)
        m_fill = re.search(r'\bfill="([^"]+)"', line)
        m_d = re.search(r'\bd="([^"]+)"', line)
        assert m_id and m_fill and m_d
        parsed_paths.append({"id": m_id.group(1), "fill": m_fill.group(1), "d": m_d.group(1)})

    min_x, min_y, max_x, max_y = bbox_of_subpaths(parsed_paths)
    pad = args.padding
    vw = max(1, math.ceil((max_x - min_x) + 2 * pad))
    vh = max(1, math.ceil((max_y - min_y) + 2 * pad))
    tx = pad + (vw - 2 * pad - (max_x - min_x)) / 2.0 - min_x
    ty = pad + (vh - 2 * pad - (max_y - min_y)) / 2.0 - min_y

    shifted_elems: list[str] = []
    for item_p in parsed_paths:
        shifted_d = transform_d(item_p["d"], 1.0, 1.0, tx, ty)
        shifted_elems.append(
            f'    <path id="{item_p["id"]}" fill="{item_p["fill"]}" fill-rule="evenodd" d="{shifted_d}"/>'
        )

    svg_doc = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{vh}" viewBox="0 0 {vw} {vh}">\n'
        f'  <g id="{args.group_id}">\n'
        + "\n".join(shifted_elems)
        + "\n  </g>\n"
        "</svg>\n"
    )
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg_doc, encoding="utf-8")
    print(f"[✓] Traced {len(shifted_elems)} pure-<path> organic layer(s) ({vw}x{vh}) -> {out_svg}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Trace organic/wabi-sabi symbols & custom hand-lettered wordmarks into smooth Cubic Bezier <path> SVGs."
    )
    parser.add_argument("--compose-lockup", action="store_true", help="Compose symbol + wordmark SVGs (or wordmark alone) into one master")
    parser.add_argument("--symbol-svg", default=None, help="Optional Symbol SVG input for --compose-lockup (omit for wordmark_led)")
    parser.add_argument("--wordmark-svg", default=None, help="Wordmark SVG input for --compose-lockup")
    parser.add_argument(
        "--submark-svg",
        default=None,
        help="Optional 1:1 Submark/Monogram SVG for wordmark_led masters (writes paired _00_master_submark.svg)",
    )
    parser.add_argument(
        "--submark-out",
        default=None,
        help="Optional output path for paired wordmark_led submark master SVG (default: sibling _00_master_submark.svg)",
    )
    parser.add_argument(
        "--layout",
        choices=["stacked", "horizontal", "wordmark_only", "wordmark_led"],
        default="stacked",
        help="Lockup layout (use 'wordmark_only'/'wordmark_led' or omit --symbol-svg for wordmark-led masters)",
    )
    parser.add_argument("--symbol-scale", type=float, default=0.58, help="Symbol width/height ratio inside lockup (default 0.58)")
    parser.add_argument("--wordmark-width-ratio", type=float, default=0.92, help="Wordmark width ratio of available canvas width (default 0.92)")
    parser.add_argument("--pad-ratio", type=float, default=0.10, help="Outer padding ratio inside master canvas (default 0.10)")
    parser.add_argument("--gap-ratio", type=float, default=0.07, help="Gap ratio between symbol and wordmark (default 0.07)")
    parser.add_argument("--canvas", default="1000x1000", help="Master viewBox dimensions WxH (default 1000x1000)")

    parser.add_argument("--input", default=None, help="Input 2D raster image path")
    parser.add_argument("--out", required=True, help="Output SVG path")
    parser.add_argument("--crop-norm", default=None, help="Optional normalized crop box x0,y0,x1,y1")
    parser.add_argument("--mode", choices=["mono", "palette"], default="mono", help="Trace single ink or k-means palette layers")
    parser.add_argument("--colors", type=int, default=2, help="Number of foreground palette colors in palette mode")
    parser.add_argument("--threshold", type=float, default=None, help="Optional RGB distance threshold override")
    parser.add_argument("--fill", default=None, help="Override fill HEX (e.g. '#3E3524')")
    parser.add_argument("--group-id", default="symbol", help="Semantic <g id='...'> name (default: symbol)")
    parser.add_argument("--smoothness", type=float, default=1.4, help="Max Bezier fit error in px (lower = tighter, higher = smoother)")
    parser.add_argument("--corner-angle", type=float, default=65.0, help="Corner turning angle threshold in degrees (default 65)")
    parser.add_argument(
        "--line-tol",
        type=float,
        default=None,
        help="Max perpendicular deviation in px to emit straight L segment instead of Cubic C (default: max(1.15, 0.85*smoothness); 0 disables)",
    )
    parser.add_argument("--min-area", type=float, default=25.0, help="Minimum contour area in px^2 to keep (default 25)")
    parser.add_argument("--padding", type=float, default=24.0, help="SVG viewBox padding (default 24)")
    args = parser.parse_args()

    if args.compose_lockup:
        if not args.wordmark_svg:
            parser.error("--compose-lockup requires --wordmark-svg")
        effective_symbol = (
            None
            if args.layout in {"wordmark_only", "wordmark_led"}
            else (Path(args.symbol_svg).resolve() if args.symbol_svg else None)
        )
        effective_layout = "stacked" if args.layout in {"wordmark_only", "wordmark_led"} else args.layout
        compose_lockup_svg(
            symbol_svg=effective_symbol,
            wordmark_svg=Path(args.wordmark_svg).resolve(),
            out_svg=Path(args.out).resolve(),
            layout=effective_layout,
            symbol_scale=args.symbol_scale,
            gap_ratio=args.gap_ratio,
            canvas_str=args.canvas,
            wordmark_width_ratio=args.wordmark_width_ratio,
            pad_ratio=args.pad_ratio,
            submark_svg=Path(args.submark_svg).resolve() if args.submark_svg else None,
            submark_out=Path(args.submark_out).resolve() if args.submark_out else None,
        )
        return 0

    if not args.input:
        parser.error("Provide --input <image> (or --compose-lockup)")
    return trace_single_component(args)


if __name__ == "__main__":
    raise SystemExit(main())
