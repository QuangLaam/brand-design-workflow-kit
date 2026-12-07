#!/usr/bin/env python3
"""Deterministic Stage 3A Peer Taste & Silhouette Overview Sheet Generator.

Places 5-star Hero Taste Anchors side-by-side with Stage 3A draft candidates at
comparable visual scale and computes true Python PIL 1-bit Otsu silhouettes +
micro-surface survival previews (40px circle-crop / ink-spread or 16px pixel grid)
so taste parity and silhouette strength are judged before Stage 3B or Stage 4.

Usage:
    python3 .agents/skills/brand-design/scripts/build_peer_sheet.py \
      --refs projects/uminu/concepts/_staged_refs/ref_inori_connected_script.jpg \
      --drafts concepts/drafts_wordmark/wordmark_w1.png concepts/drafts_wordmark/wordmark_w2.png \
      --labels "W1 Woodblock" "W2 Fluid Ribbon" \
      --micro-mode avatar40 \
      --out concepts/_peer_taste_sheet_w.png
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _load_font(size: int = 16) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNS.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _fit_box(img: Image.Image, box_w: int, box_h: int) -> Image.Image:
    copy_img = img.copy()
    copy_img.thumbnail((max(1, box_w), max(1, box_h)), Image.Resampling.LANCZOS)
    return copy_img


def _paste_centered(canvas: Image.Image, img: Image.Image, x0: int, y0: int, w: int, h: int) -> None:
    x = x0 + (w - img.width) // 2
    y = y0 + (h - img.height) // 2
    if img.mode == "RGBA":
        canvas.paste(img, (x, y), img)
    else:
        canvas.paste(img, (x, y))


def _otsu_mask(rgb_img: Image.Image) -> Image.Image:
    """Compute crisp foreground binary mask relative to sampled border ground via Otsu threshold."""
    w, h = rgb_img.size
    if w == 0 or h == 0:
        return Image.new("L", (1, 1), 0)
    px = rgb_img.load()
    rs, gs, bs = [], [], []
    sx = max(1, w // 24)
    sy = max(1, h // 24)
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
    best_t = 24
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
    return mask


def _flatten_alpha_to_rgb(img: Image.Image) -> Image.Image:
    """Composite transparent RGBA/LA/P artwork onto a contrasting studio ground before RGB conversion."""
    has_alpha = img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info
    if not has_alpha:
        return img.convert("RGB")
    rgba = img.convert("RGBA")
    alpha = rgba.getchannel("A")
    if alpha.getextrema()[0] >= 250:
        return rgba.convert("RGB")
    # Pick dark studio ground if visible ink is light, else warm white ground
    pix = list(getattr(rgba, "get_flattened_data", rgba.getdata)())
    vis_lums = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b, a in pix if a > 32]
    avg_lum = (sum(vis_lums) / len(vis_lums)) if vis_lums else 0.0
    bg = (24, 24, 24, 255) if avg_lum > 180.0 else (247, 245, 240, 255)
    canvas = Image.new("RGBA", rgba.size, bg)
    canvas.alpha_composite(rgba)
    return canvas.convert("RGB")


def _extract_hero_region(img: Image.Image, is_draft: bool) -> Image.Image:
    """Isolate the primary artwork from a Stage 3A 70/30 specimen sheet or full crop."""
    rgb = _flatten_alpha_to_rgb(img)
    if is_draft and rgb.width / max(1, rgb.height) >= 1.25:
        # Stage 3A specimen sheets reserve top ~66% for hero artwork above bottom QA strip
        rgb = rgb.crop((0, 0, rgb.width, int(round(rgb.height * 0.67))))
    mask = _otsu_mask(rgb)
    bbox = mask.getbbox()
    if not bbox:
        return rgb
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    pad_x = max(8, int(round(bw * 0.08)))
    pad_y = max(8, int(round(bh * 0.08)))
    crop_box = (
        max(0, bbox[0] - pad_x),
        max(0, bbox[1] - pad_y),
        min(rgb.width, bbox[2] + pad_x),
        min(rgb.height, bbox[3] + pad_y),
    )
    return rgb.crop(crop_box)


def _silhouette_rgba(hero_rgb: Image.Image, fg_rgba: tuple[int, int, int, int]) -> Image.Image:
    mask = _otsu_mask(hero_rgb)
    bbox = mask.getbbox()
    if bbox:
        mask = mask.crop(bbox)
    out = Image.new("RGBA", mask.size, fg_rgba)
    out.putalpha(mask)
    return out


def _circle_avatar(sil_rgba: Image.Image, size_px: int, bg_rgb: tuple[int, int, int]) -> Image.Image:
    tile = Image.new("RGBA", (size_px, size_px), (*bg_rgb, 255))
    fit = _fit_box(sil_rgba, max(4, round(size_px * 0.76)), max(4, round(size_px * 0.76)))
    _paste_centered(tile, fit, 0, 0, size_px, size_px)
    cm = Image.new("L", (size_px * 2, size_px * 2), 0)
    ImageDraw.Draw(cm).ellipse([0, 0, size_px * 2 - 1, size_px * 2 - 1], fill=255)
    cm = cm.resize((size_px, size_px), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (size_px, size_px), (0, 0, 0, 0))
    out.paste(tile, (0, 0), cm)
    return out


def build_peer_sheet(
    ref_paths: list[Path],
    draft_paths: list[Path],
    labels: list[str],
    out_path: Path,
    micro_mode: str = "avatar40",
    title: str | None = None,
) -> None:
    cols_spec: list[tuple[str, Path, bool]] = []
    for idx, rp in enumerate(ref_paths, 1):
        cols_spec.append((f"5★ HERO ANCHOR {idx}: {rp.name}", rp, False))
    for idx, dp in enumerate(draft_paths, 1):
        lbl = labels[idx - 1] if idx - 1 < len(labels) else f"DRAFT {idx}: {dp.name}"
        cols_spec.append((lbl, dp, True))

    n_cols = len(cols_spec)
    col_w = 420 if n_cols <= 4 else 350
    pad = 24
    header_h = 84
    hero_h = 280
    sil_h = 150
    micro_h = 165 if micro_mode != "none" else 0
    col_h = 36 + hero_h + 14 + sil_h + (14 + micro_h if micro_mode != "none" else 0) + 18

    canvas_w = pad * (n_cols + 1) + col_w * n_cols
    canvas_h = header_h + col_h + pad
    canvas = Image.new("RGB", (canvas_w, canvas_h), "#16191F")
    draw = ImageDraw.Draw(canvas)

    f_title = _load_font(20)
    f_sub = _load_font(13)
    f_badge = _load_font(12)

    hdr_title = title or "STAGE 3A PEER TASTE & SILHOUETTE CHECK — HERO ANCHOR VS. DRAFTS"
    draw.text((pad, 20), hdr_title, fill="#F5F3EE", font=f_title)
    draw.text(
        (pad, 50),
        f"Anchors: {len(ref_paths)}   |   Drafts: {len(draft_paths)}   |   Micro-Surface Mode: {micro_mode}   |   Principle: Exemplary Taste Parity Before Production",
        fill="#9BA3B0",
        font=f_sub,
    )

    for c_idx, (col_label, img_path, is_draft) in enumerate(cols_spec):
        x0 = pad + c_idx * (col_w + pad)
        y0 = header_h
        is_anchor = not is_draft
        outline = "#E09F3E" if is_anchor else "#2E3542"
        card_bg = "#1D1B17" if is_anchor else "#0F1115"
        draw.rounded_rectangle([x0, y0, x0 + col_w, y0 + col_h], radius=12, fill=card_bg, outline=outline, width=2)

        tag_col = "#F5B942" if is_anchor else "#D0D6E0"
        draw.text((x0 + 14, y0 + 10), col_label[:48], fill=tag_col, font=f_badge)

        with Image.open(img_path) as im:
            hero_rgb = _extract_hero_region(im, is_draft=is_draft)

        # Row 1: Full-Color / Native Hero View
        r1_y = y0 + 36
        draw.rounded_rectangle([x0 + 12, r1_y, x0 + col_w - 12, r1_y + hero_h], radius=8, fill="#F5EFE4")
        hero_fit = _fit_box(hero_rgb, col_w - 44, hero_h - 24)
        _paste_centered(canvas, hero_fit, x0 + 12, r1_y, col_w - 24, hero_h)

        # Row 2: True 1-Bit Otsu Silhouette (Dark on White + White on Dark)
        r2_y = r1_y + hero_h + 14
        half_w = (col_w - 32) // 2
        sil_black = _silhouette_rgba(hero_rgb, (20, 20, 20, 255))
        sil_white = _silhouette_rgba(hero_rgb, (250, 247, 240, 255))

        draw.rounded_rectangle([x0 + 12, r2_y, x0 + 12 + half_w, r2_y + sil_h], radius=8, fill="#FFFFFF")
        _paste_centered(canvas, _fit_box(sil_black, half_w - 24, sil_h - 36), x0 + 12, r2_y + 20, half_w, sil_h - 24)
        draw.text((x0 + 18, r2_y + 6), "1-Bit Positive", fill="#444444", font=f_badge)

        rx_r = x0 + 20 + half_w
        draw.rounded_rectangle([rx_r, r2_y, rx_r + half_w, r2_y + sil_h], radius=8, fill="#141414")
        _paste_centered(canvas, _fit_box(sil_white, half_w - 24, sil_h - 36), rx_r, r2_y + 20, half_w, sil_h - 24)
        draw.text((rx_r + 6, r2_y + 6), "1-Bit Reversed", fill="#CCCCCC", font=f_badge)

        # Row 3: Deterministic Micro-Surface Survival
        if micro_mode != "none":
            r3_y = r2_y + sil_h + 14
            draw.rounded_rectangle([x0 + 12, r3_y, x0 + 12 + half_w, r3_y + micro_h], radius=8, fill="#F7F5F0")
            draw.rounded_rectangle([rx_r, r3_y, rx_r + half_w, r3_y + micro_h], radius=8, fill="#22262E")

            if micro_mode == "avatar40":
                av40 = _circle_avatar(sil_white, 40, (184, 93, 59))
                av_zoom = av40.resize((108, 108), Image.Resampling.NEAREST)
                _paste_centered(canvas, av_zoom, rx_r, r3_y + 24, half_w, micro_h - 28)
                draw.text((rx_r + 6, r3_y + 6), "40px Circle @2.7x", fill="#B8C0CC", font=f_badge)

                # Simulated 1-bit ink-spread gain
                spread_fit = _fit_box(sil_black, half_w - 28, micro_h - 42)
                alpha_sp = spread_fit.getchannel("A").filter(ImageFilter.MaxFilter(3))
                sp_rgba = Image.new("RGBA", spread_fit.size, (20, 20, 20, 255))
                sp_rgba.putalpha(alpha_sp)
                _paste_centered(canvas, sp_rgba, x0 + 12, r3_y + 24, half_w, micro_h - 28)
                draw.text((x0 + 18, r3_y + 6), "Ink-Spread Stamp", fill="#444444", font=f_badge)
            else:
                # favicon16 mode
                f16 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
                _paste_centered(f16, _fit_box(sil_white, 14, 14), 0, 0, 16, 16)
                f16_z = f16.resize((80, 80), Image.Resampling.NEAREST)
                _paste_centered(canvas, f16_z, rx_r, r3_y + 24, half_w, micro_h - 28)
                draw.text((rx_r + 6, r3_y + 6), "16x16px @5x", fill="#B8C0CC", font=f_badge)

                f32 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
                _paste_centered(f32, _fit_box(sil_black, 28, 28), 0, 0, 32, 32)
                _paste_centered(canvas, f32, x0 + 12, r3_y + 24, half_w, micro_h - 28)
                draw.text((x0 + 18, r3_y + 6), "32x32px Actual", fill="#444444", font=f_badge)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)
    print(f"[✓] Built Peer Taste & Silhouette Sheet ({n_cols} columns) -> {out_path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build deterministic Stage 3A Peer Taste & Silhouette Overview Sheet."
    )
    parser.add_argument("--refs", nargs="*", default=[], help="0..3 Hero 5-star reference image paths")
    parser.add_argument("--drafts", nargs="+", required=True, help="1..4 Stage 3A draft image paths")
    parser.add_argument("--labels", nargs="*", default=[], help="Optional labels matching --drafts")
    parser.add_argument("--out", required=True, help="Output PNG path")
    parser.add_argument(
        "--micro-mode",
        choices=["avatar40", "favicon16", "none"],
        default="avatar40",
        help="Micro-surface check strip mode",
    )
    parser.add_argument("--title", default=None, help="Optional header title")
    args = parser.parse_args()

    ref_paths = [Path(p) for p in args.refs]
    draft_paths = [Path(p) for p in args.drafts]
    missing = [str(p) for p in (ref_paths + draft_paths) if not p.exists()]
    if missing:
        print(f"[✗] Missing input image(s): {', '.join(missing)}", file=sys.stderr)
        return 1

    build_peer_sheet(
        ref_paths=ref_paths,
        draft_paths=draft_paths,
        labels=list(args.labels),
        out_path=Path(args.out),
        micro_mode=args.micro_mode,
        title=args.title,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
