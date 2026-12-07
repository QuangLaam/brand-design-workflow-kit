#!/usr/bin/env python3
"""Reference isolation & ImagePaths batch validator for Stage 3A / Stage 3B.

Prevents text/symbol cross-contamination when passing visual references to
image-generator (max 3 images per call, max 4MB each).

Usage:
    # Crop and trim a clean mark-only or wordmark-only region into concepts/_staged_refs/
    python3 .agents/skills/brand-design/scripts/stage_clean_refs.py \
      --src ./projects/uminu/concepts/concept_f2_ucup_smile_duo.png \
      --crop-norm 0.14,0.08,0.36,0.36 --trim-bg --pad-ratio 0.12 \
      --out ./projects/uminu/concepts/_locked_3a/locked_symbol.png

    # Validate an ImagePaths batch before calling image-generator (1..3 files)
    python3 .agents/skills/brand-design/scripts/stage_clean_refs.py \
      --verify-batch ref1.png ref2.png
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFont

MAX_BATCH = 3
MAX_BYTES = 4 * 1024 * 1024


def parse_hex(hx: str) -> tuple[int, int, int]:
    s = hx.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        raise ValueError(f"Invalid HEX color: {hx!r}")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def estimate_border_color(im: Image.Image) -> tuple[int, int, int]:
    rgb = im.convert("RGB")
    w, h = rgb.size
    samples: list[tuple[int, int, int]] = []
    step_x = max(1, w // 32)
    step_y = max(1, h // 32)
    for x in range(0, w, step_x):
        samples.append(rgb.getpixel((x, 0)))
        samples.append(rgb.getpixel((x, h - 1)))
    for y in range(0, h, step_y):
        samples.append(rgb.getpixel((0, y)))
        samples.append(rgb.getpixel((w - 1, y)))
    rs = sorted(p[0] for p in samples)
    gs = sorted(p[1] for p in samples)
    bs = sorted(p[2] for p in samples)
    mid = len(samples) // 2
    return rs[mid], gs[mid], bs[mid]


def trim_uniform_bg(im: Image.Image, tolerance: int = 18) -> Image.Image:
    rgb = im.convert("RGB")
    bg_col = estimate_border_color(rgb)
    bg_img = Image.new("RGB", rgb.size, bg_col)
    diff = ImageChops.difference(rgb, bg_img).convert("L")
    mask = diff.point(lambda p: 255 if p > tolerance else 0)
    bbox = mask.getbbox()
    if not bbox:
        return im
    return im.crop(bbox)


def stage_clean_image(
    src_path: Path,
    out_path: Path,
    crop_norm: tuple[float, float, float, float] | None,
    crop_px: tuple[int, int, int, int] | None,
    trim_bg: bool,
    pad_ratio: float,
    bg_hex: str | None,
    max_dim: int,
    make_square: bool,
) -> Path:
    if not src_path.exists():
        raise FileNotFoundError(f"Source image not found: {src_path}")

    with Image.open(src_path) as raw:
        im = raw.convert("RGBA") if raw.mode in ("RGBA", "LA", "P") else raw.convert("RGB")

    w, h = im.size
    if crop_norm is not None:
        x0, y0, x1, y1 = crop_norm
        box = (
            max(0, min(w - 1, int(round(x0 * w)))),
            max(0, min(h - 1, int(round(y0 * h)))),
            max(1, min(w, int(round(x1 * w)))),
            max(1, min(h, int(round(y1 * h)))),
        )
        if box[2] <= box[0] or box[3] <= box[1]:
            raise ValueError(f"Invalid --crop-norm box {crop_norm} on {w}x{h}")
        im = im.crop(box)
    elif crop_px is not None:
        x, y, cw, ch = crop_px
        box = (
            max(0, min(w - 1, x)),
            max(0, min(h - 1, y)),
            max(1, min(w, x + cw)),
            max(1, min(h, y + ch)),
        )
        if box[2] <= box[0] or box[3] <= box[1]:
            raise ValueError(f"Invalid --crop-px box {crop_px} on {w}x{h}")
        im = im.crop(box)

    if trim_bg:
        im = trim_uniform_bg(im)

    fill_rgb = parse_hex(bg_hex) if bg_hex else estimate_border_color(im)
    if im.mode == "RGBA":
        flat = Image.new("RGB", im.size, fill_rgb)
        flat.paste(im, (0, 0), im)
        im = flat

    cw, ch = im.size
    pad_x = int(round(max(cw, ch) * pad_ratio))
    pad_y = pad_x
    if make_square:
        side = max(cw, ch) + pad_x * 2
        canvas = Image.new("RGB", (side, side), fill_rgb)
        canvas.paste(im, ((side - cw) // 2, (side - ch) // 2))
    else:
        canvas = Image.new("RGB", (cw + pad_x * 2, ch + pad_y * 2), fill_rgb)
        canvas.paste(im, (pad_x, pad_y))

    if max(canvas.size) > max_dim:
        canvas.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG", optimize=True)
    print(f"[✓] Staged clean ref ({canvas.width}x{canvas.height}) -> {out_path}")
    return out_path


def extract_foreground_rgba(
    src_path: Path, recolor_hex: str | None = None, tolerance: int = 16
) -> Image.Image:
    """Extract tightly cropped foreground RGBA with smooth anti-aliased alpha mask."""
    with Image.open(src_path) as raw:
        has_alpha = raw.mode in ("RGBA", "LA", "PA") or "transparency" in raw.info
        im_rgba = raw.convert("RGBA") if has_alpha else None
        im_rgb = raw.convert("RGB")

    if im_rgba is not None and im_rgba.getchannel("A").getextrema()[0] < 250:
        alpha_band = im_rgba.getchannel("A")
        bbox = alpha_band.point(lambda p: 255 if p > tolerance else 0).getbbox()
        if not bbox:
            bbox = (0, 0, im_rgba.width, im_rgba.height)
        alpha = alpha_band.crop(bbox)
        if recolor_hex:
            fg = Image.new("RGBA", alpha.size, (*parse_hex(recolor_hex), 255))
        else:
            fg = im_rgba.crop(bbox)
        fg.putalpha(alpha)
        return fg

    bg_col = estimate_border_color(im_rgb)
    diff = ImageChops.difference(im_rgb, Image.new("RGB", im_rgb.size, bg_col)).convert("L")

    mask_bin = diff.point(lambda p: 255 if p > tolerance else 0)
    bbox = mask_bin.getbbox()
    if not bbox:
        bbox = (0, 0, im_rgb.width, im_rgb.height)

    diff_crop = diff.crop(bbox)
    mx = max(diff_crop.getextrema()[1], tolerance + 40)
    denom = max(mx * 0.72, 40.0)
    alpha = diff_crop.point(
        lambda p: 0 if p <= tolerance else min(255, int(round((p - tolerance) * 255.0 / denom)))
    )

    if recolor_hex:
        fg = Image.new("RGBA", alpha.size, (*parse_hex(recolor_hex), 255))
    else:
        fg = im_rgb.crop(bbox).convert("RGBA")
    fg.putalpha(alpha)
    return fg


def _load_label_font(size: int = 13) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for cand in (
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(cand).exists():
            try:
                return ImageFont.truetype(cand, size)
            except Exception:
                pass
    return ImageFont.load_default()


def compose_3b_specimen_panel(
    board_path: Path,
    out_path: Path,
    wordmark_path: Path,
    symbol_path: Path | None = None,
    submark_path: Path | None = None,
    layout: str = "stacked",
    panel_width_ratio: float = 0.45,
    ground_hex: str | None = None,
    symbol_hex: str | None = None,
    wordmark_hex: str | None = None,
    swatches: list[str] | None = None,
    dark_chip_hex: str | None = None,
) -> dict[str, Any]:
    """Composite exact Stage 3A 2D lockup onto left panel while keeping right mockups untouched."""
    if not board_path.exists():
        raise FileNotFoundError(f"Board image not found: {board_path}")
    if not (0.2 <= panel_width_ratio <= 0.7):
        raise ValueError(f"panel_width_ratio must be in [0.2, 0.7], got {panel_width_ratio}")

    board = Image.open(board_path).convert("RGB")
    bw, bh = board.size
    split_x = int(round(bw * panel_width_ratio))

    if ground_hex:
        ground_rgb = parse_hex(ground_hex)
    else:
        sx = max(0, min(split_x - 1, 8))
        sy = max(0, min(bh - 1, 8))
        ground_rgb = board.getpixel((sx, sy))

    draw = ImageDraw.Draw(board)
    draw.rectangle([0, 0, split_x - 1, bh - 1], fill=ground_rgb)

    wm_rgba = extract_foreground_rgba(wordmark_path, recolor_hex=wordmark_hex)
    sym_rgba = extract_foreground_rgba(symbol_path, recolor_hex=symbol_hex) if symbol_path else None

    eff_dark_chip = dark_chip_hex or ("#1E1712" if (submark_path and not symbol_path) else None)
    has_footer = bool(swatches) or bool(eff_dark_chip)
    hero_y0 = int(round(0.08 * bh)) if has_footer else int(round(0.10 * bh))
    hero_y1 = int(round(0.76 * bh)) if has_footer else int(round(0.90 * bh))
    hero_h = max(1, hero_y1 - hero_y0)

    def _fit_box(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
        sc = min(target_w / max(1, im.width), target_h / max(1, im.height))
        nw = max(1, int(round(im.width * sc)))
        nh = max(1, int(round(im.height * sc)))
        return im.resize((nw, nh), Image.Resampling.LANCZOS)

    placed_boxes: list[tuple[int, int, int, int]] = []
    stage4_params: dict[str, Any]

    if sym_rgba is None:
        wm_fit = _fit_box(wm_rgba, int(round(split_x * 0.78)), int(round(hero_h * 0.62)))
        px = (split_x - wm_fit.width) // 2
        py = hero_y0 + (hero_h - wm_fit.height) // 2
        board.paste(wm_fit, (px, py), wm_fit)
        placed_boxes.append((px, py, px + wm_fit.width, py + wm_fit.height))
        stage4_params = {
            "canvas": "1200x440",
            "layout": "wordmark_only",
            "wordmark_width_ratio": round(wm_fit.width / max(1, split_x), 3),
            **({"submark_mode": True} if submark_path else {}),
        }
    elif layout == "horizontal":
        max_total_w = int(round(split_x * 0.84))
        sym_target_h = int(round(min(hero_h * 0.44, max_total_w * 0.28)))
        sym_fit = _fit_box(sym_rgba, sym_target_h, sym_target_h)
        gap_px = max(10, int(round(split_x * 0.036)))
        wm_max_w = max(40, max_total_w - sym_fit.width - gap_px)
        wm_fit = _fit_box(wm_rgba, wm_max_w, int(round(sym_fit.height * 0.95)))
        tot_w = sym_fit.width + gap_px + wm_fit.width
        sx0 = (split_x - tot_w) // 2
        mid_y = hero_y0 + hero_h // 2
        sy0 = mid_y - sym_fit.height // 2
        wy0 = mid_y - wm_fit.height // 2
        board.paste(sym_fit, (sx0, sy0), sym_fit)
        board.paste(wm_fit, (sx0 + sym_fit.width + gap_px, wy0), wm_fit)
        placed_boxes.extend(
            [
                (sx0, sy0, sx0 + sym_fit.width, sy0 + sym_fit.height),
                (sx0 + sym_fit.width + gap_px, wy0, sx0 + tot_w, wy0 + wm_fit.height),
            ]
        )
        canvas_w = 1400
        wm_ratio = round(min(0.72, wm_fit.width / max(1, tot_w) * 0.88), 3)
        sym_scale = round((wm_ratio * canvas_w) * (sym_fit.height / max(1, wm_fit.width)) / canvas_w, 3)
        stage4_params = {
            "canvas": "1400x480",
            "layout": "horizontal",
            "symbol_scale": sym_scale,
            "wordmark_width_ratio": wm_ratio,
            "gap_ratio": round(gap_px / max(1, tot_w) * 0.88, 3),
        }
    else:
        wm_fit = _fit_box(wm_rgba, int(round(split_x * 0.74)), int(round(hero_h * 0.34)))
        sym_max = int(round(min(wm_fit.width * 0.44, hero_h * 0.48)))
        sym_fit = _fit_box(sym_rgba, sym_max, sym_max)
        gap_px = max(10, int(round(hero_h * 0.05)))
        tot_h = sym_fit.height + gap_px + wm_fit.height
        top_y = hero_y0 + (hero_h - tot_h) // 2
        sx0 = (split_x - sym_fit.width) // 2
        wx0 = (split_x - wm_fit.width) // 2
        wy0 = top_y + sym_fit.height + gap_px
        board.paste(sym_fit, (sx0, top_y), sym_fit)
        board.paste(wm_fit, (wx0, wy0), wm_fit)
        placed_boxes.extend(
            [
                (sx0, top_y, sx0 + sym_fit.width, top_y + sym_fit.height),
                (wx0, wy0, wx0 + wm_fit.width, wy0 + wm_fit.height),
            ]
        )
        canvas_w = 1000
        wm_ratio = 0.88
        sym_scale = round((wm_ratio * canvas_w) * (sym_fit.height / max(1, wm_fit.width)) / canvas_w, 3)
        stage4_params = {
            "canvas": "1000x800",
            "layout": "stacked",
            "symbol_scale": sym_scale,
            "wordmark_width_ratio": wm_ratio,
            "gap_ratio": round(gap_px / max(1, tot_h) * 0.72, 3),
        }

    if has_footer:
        sw_list = [s.strip() for s in (swatches or []) if s.strip()][:6]
        pad_side = max(16, int(round(split_x * 0.04)))
        footer_y = int(round(bh * 0.82))
        chip_h = int(round(bh * 0.13))
        items_cnt = len(sw_list) + (1 if eff_dark_chip else 0)
        gap_f = max(8, int(round(split_x * 0.018)))
        avail_w = split_x - 2 * pad_side - gap_f * max(0, items_cnt - 1)
        dark_w = int(round(avail_w * 0.30)) if (eff_dark_chip and sw_list) else (avail_w if eff_dark_chip else 0)
        sw_w = max(24, (avail_w - dark_w) // max(1, len(sw_list))) if sw_list else 0
        f_hex = _load_label_font(max(11, int(round(bh * 0.017))))

        cur_x = pad_side
        for hx in sw_list:
            rgb = parse_hex(hx)
            lum = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255.0
            txt_c = (43, 29, 22) if lum > 0.65 else (250, 247, 240)
            outline = (196, 188, 174) if abs(rgb[0] - ground_rgb[0]) + abs(rgb[1] - ground_rgb[1]) + abs(rgb[2] - ground_rgb[2]) < 35 else None
            draw.rounded_rectangle(
                [cur_x, footer_y, cur_x + sw_w, footer_y + chip_h],
                radius=max(6, int(round(chip_h * 0.14))),
                fill=rgb,
                outline=outline,
                width=2 if outline else 0,
            )
            lbl = hx.upper() if hx.startswith("#") else f"#{hx.upper()}"
            tb = draw.textbbox((0, 0), lbl, font=f_hex)
            draw.text((cur_x + (sw_w - (tb[2] - tb[0])) // 2, footer_y + chip_h - (tb[3] - tb[1]) - 8), lbl, fill=txt_c, font=f_hex)
            cur_x += sw_w + gap_f

        if eff_dark_chip:
            d_rgb = parse_hex(eff_dark_chip)
            draw.rounded_rectangle(
                [cur_x, footer_y, cur_x + dark_w, footer_y + chip_h],
                radius=max(6, int(round(chip_h * 0.14))),
                fill=d_rgb,
            )
            wm_rev = extract_foreground_rgba(wordmark_path, recolor_hex="#FAF7F0")
            badge_src = symbol_path or submark_path
            if badge_src:
                sym_rev = extract_foreground_rgba(badge_src, recolor_hex="#FAF7F0")
                sr = _fit_box(sym_rev, int(round(dark_w * 0.24)), int(round(chip_h * 0.62)))
                wr = _fit_box(wm_rev, int(round(dark_w * 0.56)), int(round(chip_h * 0.52)))
                mgap = max(6, int(round(dark_w * 0.04)))
                tot_mw = sr.width + mgap + wr.width
                mx = cur_x + (dark_w - tot_mw) // 2
                board.paste(sr, (mx, footer_y + (chip_h - sr.height) // 2), sr)
                board.paste(wr, (mx + sr.width + mgap, footer_y + (chip_h - wr.height) // 2), wr)
            else:
                wr = _fit_box(wm_rev, int(round(dark_w * 0.78)), int(round(chip_h * 0.55)))
                board.paste(wr, (cur_x + (dark_w - wr.width) // 2, footer_y + (chip_h - wr.height) // 2), wr)

    ux0 = min(b[0] for b in placed_boxes)
    uy0 = min(b[1] for b in placed_boxes)
    ux1 = max(b[2] for b in placed_boxes)
    uy1 = max(b[3] for b in placed_boxes)
    pad_m = int(round(0.03 * bw))
    ref_crop = (
        round(max(0.0, ux0 - pad_m) / bw, 4),
        round(max(0.0, uy0 - pad_m) / bh, 4),
        round(min(float(split_x - 2), float(ux1 + pad_m)) / bw, 4),
        round(min(float(hero_y1 + int(round(0.02 * bh))) if has_footer else float(bh), float(uy1 + pad_m)) / bh, 4),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    board.save(out_path, format="PNG", optimize=True)
    crop_str = ",".join(f"{v:.4f}" for v in ref_crop)
    print(f"[✓] Composited 3B specimen panel ({bw}x{bh}, split_x={split_x}) -> {out_path}")
    print(f"    --ref-crop {crop_str}")
    print(f"    Stage 4 match: {stage4_params}")
    return {"out_path": str(out_path), "ref_crop": ref_crop, "stage4_params": stage4_params}


def verify_batch(paths: list[str]) -> int:
    if not (1 <= len(paths) <= MAX_BATCH):
        print(
            f"[✗] ImagePaths batch must contain 1..{MAX_BATCH} images, got {len(paths)}.",
            file=sys.stderr,
        )
        return 1
    for raw in paths:
        p = Path(raw)
        if not p.exists() or not p.is_file():
            print(f"[✗] Missing reference image: {p}", file=sys.stderr)
            return 1
        sz = p.stat().st_size
        if sz > MAX_BYTES:
            print(f"[✗] Reference exceeds 4MB ({sz} bytes): {p}", file=sys.stderr)
            return 1
        try:
            with Image.open(p) as im:
                im.verify()
        except Exception as exc:
            print(f"[✗] Invalid image {p}: {exc}", file=sys.stderr)
            return 1
    print(f"[✓] Verified ImagePaths batch ({len(paths)}/{MAX_BATCH} images valid)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Crop/pad clean isolated visual references and validate ImagePaths batches (<=3)."
    )
    parser.add_argument("--src", default=None, help="Source image path")
    parser.add_argument("--out", default=None, help="Output PNG path")
    parser.add_argument("--crop-norm", default=None, help="Normalized crop box x0,y0,x1,y1 (0..1)")
    parser.add_argument("--crop-px", default=None, help="Pixel crop box x,y,w,h")
    parser.add_argument("--trim-bg", action="store_true", help="Trim uniform border background around subject")
    parser.add_argument("--pad-ratio", type=float, default=0.12, help="Padding ratio around cropped subject (default 0.12)")
    parser.add_argument("--bg-hex", default=None, help="Optional padding HEX color (default: auto border median)")
    parser.add_argument("--max-dim", type=int, default=1400, help="Max output width/height (default 1400)")
    parser.add_argument("--square", action="store_true", help="Pad output into a 1:1 square canvas")
    parser.add_argument("--verify-batch", nargs="+", default=None, help="Verify 1..3 image paths for ImagePaths")
    parser.add_argument("--compose-3b-panel", default=None, help="Stage 3B 16:9 board PNG to replace left 2D specimen panel deterministically")
    parser.add_argument("--wordmark", default=None, help="Locked Stage 3A wordmark PNG for --compose-3b-panel")
    parser.add_argument("--symbol", default=None, help="Optional locked Stage 3A symbol PNG for --compose-3b-panel")
    parser.add_argument(
        "--submark",
        default=None,
        help="Optional locked Stage 3A 1:1 submark/monogram PNG for wordmark_led footer chip",
    )
    parser.add_argument("--layout", choices=["stacked", "horizontal"], default="stacked", help="2D lockup layout for --compose-3b-panel")
    parser.add_argument("--panel-width-ratio", type=float, default=0.45, help="Left specimen panel width ratio (default 0.45)")
    parser.add_argument("--ground-hex", default=None, help="Optional solid left panel ground HEX (default: sample board top-left)")
    parser.add_argument("--symbol-hex", default=None, help="Optional solid HEX recolor for locked symbol")
    parser.add_argument("--wordmark-hex", default=None, help="Optional solid HEX recolor for locked wordmark")
    parser.add_argument("--swatches", nargs="+", default=None, help="Optional footer color swatch HEXs")
    parser.add_argument("--dark-chip-hex", default=None, help="Optional reversed dark chip HEX in footer")
    args = parser.parse_args()

    if args.verify_batch is not None:
        return verify_batch(args.verify_batch)

    if args.compose_3b_panel is not None:
        if not args.wordmark:
            parser.error("--compose-3b-panel requires --wordmark <locked_wordmark.png>")
        board_p = Path(args.compose_3b_panel).resolve()
        out_p = Path(args.out).resolve() if args.out else board_p
        compose_3b_specimen_panel(
            board_path=board_p,
            out_path=out_p,
            wordmark_path=Path(args.wordmark).resolve(),
            symbol_path=Path(args.symbol).resolve() if args.symbol else None,
            submark_path=Path(args.submark).resolve() if args.submark else None,
            layout=args.layout,
            panel_width_ratio=args.panel_width_ratio,
            ground_hex=args.ground_hex,
            symbol_hex=args.symbol_hex,
            wordmark_hex=args.wordmark_hex,
            swatches=args.swatches,
            dark_chip_hex=args.dark_chip_hex,
        )
        return 0

    if not args.src or not args.out:
        parser.error("Provide --verify-batch ..., --compose-3b-panel ..., or both --src and --out")

    crop_norm = None
    if args.crop_norm:
        parts = [float(v.strip()) for v in args.crop_norm.split(",")]
        if len(parts) != 4:
            parser.error("--crop-norm must have 4 comma-separated floats: x0,y0,x1,y1")
        crop_norm = (parts[0], parts[1], parts[2], parts[3])

    crop_px = None
    if args.crop_px:
        parts_i = [int(float(v.strip())) for v in args.crop_px.split(",")]
        if len(parts_i) != 4:
            parser.error("--crop-px must have 4 comma-separated ints: x,y,w,h")
        crop_px = (parts_i[0], parts_i[1], parts_i[2], parts_i[3])

    stage_clean_image(
        src_path=Path(args.src).resolve(),
        out_path=Path(args.out).resolve(),
        crop_norm=crop_norm,
        crop_px=crop_px,
        trim_bg=args.trim_bg,
        pad_ratio=args.pad_ratio,
        bg_hex=args.bg_hex,
        max_dim=args.max_dim,
        make_square=args.square,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
