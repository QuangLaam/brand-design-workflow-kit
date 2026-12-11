#!/usr/bin/env python3
"""Stage 5 machine-readable brand handoff exporter (W3C DTCG tokens + CSS + DESIGN.md).

Zero external dependencies beyond Python 3.10+ stdlib.
Emits:
  1. <out>/tokens/brand-tokens.json  — W3C DTCG two-tier tokens (primitive + semantic aliases)
  2. <out>/tokens/tokens.css         — :root & [data-theme="dark"] CSS custom properties
  3. <out>/DESIGN.md                 — YAML token frontmatter + 8 fixed sections for UI/agent handoff

Usage:
    python3 .agents/skills/brand-design/scripts/export_brand_tokens.py \
      --brand "Kestrel" \
      --brief ./projects/kestrel/BRIEF.md \
      --svg-dir ./projects/kestrel/deliverables/logo-svg \
      --color "primary=#0F172A" --color "accent=#EA580C" \
      --color "surface-light=#F8FAFC" --color "surface-dark=#0B0D10" \
      --font "display=Space Grotesk:600,700" --font "sans=Inter:400,500,600" \
      --radius-style sharp \
      --out ./projects/kestrel/deliverables
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")

RADIUS_PRESETS: dict[str, dict[str, str]] = {
    "sharp": {"sm": "2px", "md": "4px", "lg": "8px", "full": "9999px"},
    "soft": {"sm": "4px", "md": "10px", "lg": "18px", "full": "9999px"},
    "pill": {"sm": "8px", "md": "16px", "lg": "28px", "full": "9999px"},
}

SPACING_SCALE: dict[str, str] = {
    "0": "0px",
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "6": "24px",
    "8": "32px",
    "12": "48px",
    "16": "64px",
}


def normalize_hex(raw: str) -> str:
    m = HEX_RE.fullmatch(raw.strip())
    if not m:
        raise ValueError(f"Invalid HEX color: {raw!r}")
    h = m.group(1).lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return f"#{h}"


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    h = normalize_hex(hx)
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def relative_luminance(hx: str) -> float:
    def _lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hx)
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def wcag_contrast(hx1: str, hx2: str) -> float:
    l1 = relative_luminance(hx1)
    l2 = relative_luminance(hx2)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def srgb_to_cmyk(hx: str) -> tuple[int, int, int, int]:
    r, g, b = (c / 255.0 for c in hex_to_rgb(hx))
    k = 1.0 - max(r, g, b)
    if k >= 0.999:
        return 0, 0, 0, 100
    c = (1.0 - r - k) / (1.0 - k)
    m = (1.0 - g - k) / (1.0 - k)
    y = (1.0 - b - k) / (1.0 - k)
    return round(c * 100), round(m * 100), round(y * 100), round(k * 100)


def is_out_of_cmyk_gamut(hx: str) -> bool:
    """Flag vivid screen-only sRGB hues (neon greens, electric cyans, vivid magentas/blues) that dull in CMYK."""
    r, g, b = (c / 255.0 for c in hex_to_rgb(hx))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    hue_deg = h * 360.0
    if s < 0.78 or v < 0.72:
        return False
    # High-chroma green/cyan (85..215 deg), electric blue (215..255 deg), neon magenta (285..335 deg)
    if 85.0 <= hue_deg <= 255.0 and s >= 0.80 and v >= 0.78:
        return True
    if 285.0 <= hue_deg <= 335.0 and s >= 0.85 and v >= 0.82:
        return True
    return False


def evaluate_cmyk_print_safety(
    cmyk: tuple[int, int, int, int],
    *,
    is_small_text_ink: bool = False,
    uncoated: bool = False,
) -> dict[str, Any]:
    """Evaluate CMYK Total Ink Coverage (TAC <= 300%/280%), >= 7% screen tint floor, and 100% small-text plate rule."""
    total_ink_pct = sum(cmyk)
    max_plate_pct = max(cmyk)
    tac_limit = 280 if uncoated else 300
    return {
        "total_ink_pct": total_ink_pct,
        "max_plate_pct": max_plate_pct,
        "tac_exceeded": total_ink_pct > tac_limit,
        "tac_uncoated_risk": total_ink_pct > 280,
        "faint_tint_risk": 0 < max_plate_pct < 7,
        "halftone_text_risk": bool(is_small_text_ink and 0 < max_plate_pct < 100),
    }


def extract_svg_palette(svg_dir: Path) -> list[str]:
    """Extract unique non-white/non-black chromatic and primary hex colors from logo-svg/*.svg."""
    if not svg_dir.exists():
        return []
    found: list[str] = []
    for p in sorted(svg_dir.glob("*.svg")):
        try:
            root = ET.fromstring(p.read_text(encoding="utf-8"))
        except (OSError, ET.ParseError):
            continue
        for elem in root.iter():
            raw = elem.attrib.get("fill")
            if not raw:
                style = elem.attrib.get("style", "")
                for part in style.split(";"):
                    if ":" in part and part.split(":", 1)[0].strip().lower() == "fill":
                        raw = part.split(":", 1)[1].strip()
            if raw and HEX_RE.fullmatch(raw.strip()):
                hx = normalize_hex(raw)
                if hx not in found:
                    found.append(hx)
    return found


def parse_brief_hints(brief_path: Path | None) -> dict[str, str]:
    hints: dict[str, str] = {}
    if not brief_path or not brief_path.exists():
        return hints
    text = brief_path.read_text(encoding="utf-8")
    for label, key in [
        ("Brand Name (exact character spelling)", "brand_name"),
        ("Category & Core Offering", "category"),
        ("First Principle", "first_principle"),
        ("Mark Architecture", "mark_architecture"),
        ("Signature Hook & Personal Anti-Taste", "anti_taste"),
        ("Execution & Camouflage Banlist", "banlist"),
    ]:
        m = re.search(
            rf"^\s*-\s+\*\*{re.escape(label)}:\*\*\s*(.+)$",
            text,
            re.MULTILINE,
        )
        if m:
            val = m.group(1).strip()
            if not re.search(r"^\*\(Pending\b|^<e\.g\.,", val, re.IGNORECASE):
                hints[key] = val
    return hints


def parse_color_args(raw_colors: list[str], svg_palette: list[str]) -> dict[str, str]:
    colors: dict[str, str] = {}
    for item in raw_colors:
        if "=" not in item:
            raise ValueError(f"Expected --color 'role=#RRGGBB', got {item!r}")
        k, v = item.split("=", 1)
        role = re.sub(r"[^a-z0-9-]+", "-", k.strip().lower()).strip("-")
        if not role:
            raise ValueError(f"Invalid color role in {item!r}")
        colors[role] = normalize_hex(v)

    if "primary" not in colors:
        non_white = [c for c in svg_palette if relative_luminance(c) < 0.85]
        colors["primary"] = non_white[0] if non_white else "#141414"
    if "accent" not in colors:
        chrom = [c for c in svg_palette if c != colors["primary"] and 0.05 < relative_luminance(c) < 0.85]
        colors["accent"] = chrom[0] if chrom else colors["primary"]
    colors.setdefault("surface-light", "#f8f6f1")
    colors.setdefault("surface-dark", "#121316")
    colors.setdefault("ink-on-light", "#141414")
    colors.setdefault("ink-on-dark", "#f8f6f1")
    colors.setdefault("muted", "#64748b")
    return colors


def parse_font_args(raw_fonts: list[str]) -> dict[str, dict[str, Any]]:
    fonts: dict[str, dict[str, Any]] = {}
    for item in raw_fonts:
        if "=" not in item:
            raise ValueError(f"Expected --font 'role=Family:400,600', got {item!r}")
        role_s, rest = item.split("=", 1)
        role = re.sub(r"[^a-z0-9-]+", "-", role_s.strip().lower()).strip("-")
        if ":" in rest:
            fam, weights_s = rest.rsplit(":", 1)
            weights = [int(w.strip()) for w in weights_s.split(",") if w.strip().isdigit()]
        else:
            fam, weights = rest, [400, 600]
        fam_clean = fam.strip()
        if not role or not fam_clean:
            raise ValueError(f"Invalid --font spec: {item!r}")
        fallback = "monospace" if role == "mono" else ("serif" if "serif" in fam_clean.lower() else "sans-serif")
        fonts[role] = {
            "family": fam_clean,
            "stack": f'"{fam_clean}", {fallback}',
            "weights": weights or [400],
        }
    if "display" not in fonts:
        fonts["display"] = {"family": "Inter", "stack": '"Inter", sans-serif', "weights": [600, 700]}
    if "sans" not in fonts:
        fonts["sans"] = fonts["display"] if "body" not in fonts else fonts["body"]
    return fonts


def build_dtcg_tokens(
    brand: str,
    colors: dict[str, str],
    fonts: dict[str, dict[str, Any]],
    radius_style: str,
) -> dict[str, Any]:
    radii = RADIUS_PRESETS[radius_style]
    prim_colors = {
        k: {"$value": v, "$type": "color"}
        for k, v in colors.items()
    }
    prim_spacing = {
        k: {"$value": v, "$type": "dimension"}
        for k, v in SPACING_SCALE.items()
    }
    prim_radius = {
        k: {"$value": v, "$type": "dimension"}
        for k, v in radii.items()
    }
    prim_fonts = {
        role: {"$value": info["stack"], "$type": "fontFamily"}
        for role, info in fonts.items()
    }

    contrast_report = {
        "primary_on_light": wcag_contrast(colors["primary"], colors["surface-light"]),
        "accent_on_light": wcag_contrast(colors["accent"], colors["surface-light"]),
        "ink_on_light": wcag_contrast(colors["ink-on-light"], colors["surface-light"]),
        "ink_on_dark": wcag_contrast(colors["ink-on-dark"], colors["surface-dark"]),
    }
    cmyk_report = {}
    for role, hx in colors.items():
        cmyk_tuple = srgb_to_cmyk(hx)
        safety = evaluate_cmyk_print_safety(cmyk_tuple, is_small_text_ink=(role == "ink-on-light"))
        cmyk_report[role] = {
            "cmyk": list(cmyk_tuple),
            "out_of_cmyk_gamut": is_out_of_cmyk_gamut(hx),
            **safety,
        }

    display_w = max(fonts["display"]["weights"])
    body_w = min(fonts["sans"]["weights"])

    return {
        "$schema": "https://tr.designtokens.org/format/",
        "$description": f"Two-tier W3C DTCG brand tokens for {brand}",
        "primitive": {
            "color": prim_colors,
            "spacing": prim_spacing,
            "radius": prim_radius,
            "fontFamily": prim_fonts,
        },
        "semantic": {
            "color": {
                "brand-primary": {"$value": "{primitive.color.primary}", "$type": "color"},
                "brand-accent": {"$value": "{primitive.color.accent}", "$type": "color"},
                "surface-light": {"$value": "{primitive.color.surface-light}", "$type": "color"},
                "surface-dark": {"$value": "{primitive.color.surface-dark}", "$type": "color"},
                "ink-on-light": {"$value": "{primitive.color.ink-on-light}", "$type": "color"},
                "ink-on-dark": {"$value": "{primitive.color.ink-on-dark}", "$type": "color"},
                "muted": {"$value": "{primitive.color.muted}", "$type": "color"},
            },
            "typography": {
                "display": {
                    "$type": "typography",
                    "$value": {
                        "fontFamily": "{primitive.fontFamily.display}",
                        "fontSize": "48px",
                        "fontWeight": display_w,
                        "lineHeight": "1.1",
                        "letterSpacing": "-0.02em",
                    },
                },
                "body": {
                    "$type": "typography",
                    "$value": {
                        "fontFamily": "{primitive.fontFamily.sans}",
                        "fontSize": "16px",
                        "fontWeight": body_w,
                        "lineHeight": "1.55",
                        "letterSpacing": "0em",
                    },
                },
            },
            "radius": {
                "control": {"$value": "{primitive.radius.md}", "$type": "dimension"},
                "card": {"$value": "{primitive.radius.lg}", "$type": "dimension"},
            },
        },
        "$extensions": {
            "brandkit": {
                "wcag_contrast": contrast_report,
                "print_cmyk": cmyk_report,
            }
        },
    }


def build_tokens_css(colors: dict[str, str], fonts: dict[str, dict[str, Any]], radius_style: str) -> str:
    radii = RADIUS_PRESETS[radius_style]
    lines = [":root {"]
    for role, hx in colors.items():
        lines.append(f"  --brand-primitive-{role}: {hx};")
    for role, info in fonts.items():
        lines.append(f"  --brand-font-{role}: {info['stack']};")
    for k, v in radii.items():
        lines.append(f"  --brand-radius-{k}: {v};")
    for k, v in SPACING_SCALE.items():
        lines.append(f"  --brand-space-{k}: {v};")
    lines.extend(
        [
            "  --brand-color-primary: var(--brand-primitive-primary);",
            "  --brand-color-accent: var(--brand-primitive-accent);",
            "  --brand-color-surface: var(--brand-primitive-surface-light);",
            "  --brand-color-ink: var(--brand-primitive-ink-on-light);",
            "  --brand-color-muted: var(--brand-primitive-muted);",
            "}",
            "",
            '[data-theme="dark"] {',
            "  --brand-color-surface: var(--brand-primitive-surface-dark);",
            "  --brand-color-ink: var(--brand-primitive-ink-on-dark);",
            "}",
            "",
        ]
    )
    return "\n".join(lines)


def build_design_md(
    brand: str,
    colors: dict[str, str],
    fonts: dict[str, dict[str, Any]],
    radius_style: str,
    brief_hints: dict[str, str],
) -> str:
    radii = RADIUS_PRESETS[radius_style]
    disp = fonts["display"]
    body = fonts["sans"]
    disp_w = max(disp["weights"])
    body_w = min(body["weights"])

    fp = brief_hints.get("first_principle") or "Surface-first craft with clear contrast across physical and digital touchpoints."
    cat = brief_hints.get("category") or "Brand Identity System"
    anti = brief_hints.get("anti_taste") or "Avoid generic gradients, unexpanded strokes, and low-contrast pairings."
    ban = brief_hints.get("banlist") or "Avoid hairlines under 1.5pt and platform-camouflaging pale inks."

    color_rows = []
    for role, hx in colors.items():
        c, m, y, k = srgb_to_cmyk(hx)
        gamut_note = "Out of CMYK gamut (verify Pantone/proof)" if is_out_of_cmyk_gamut(hx) else "Print-safe"
        cr_l = wcag_contrast(hx, colors["surface-light"])
        cr_d = wcag_contrast(hx, colors["surface-dark"])
        color_rows.append(
            f"| `{role}` | `{hx}` | `C{c} M{m} Y{y} K{k}` | `{cr_l}:1` / `{cr_d}:1` | {gamut_note} |"
        )

    return f"""---
name: "{brand}"
description: "{cat}"
version: "alpha"

colors:
  brand:
    primary: "{colors['primary']}"
    accent: "{colors['accent']}"
  neutral:
    bg: "{colors['surface-light']}"
    bg-dark: "{colors['surface-dark']}"
    fg: "{colors['ink-on-light']}"
    fg-dark: "{colors['ink-on-dark']}"
    muted: "{colors['muted']}"

typography:
  display:
    lg:
      fontFamily: '{disp["stack"]}'
      fontSize: "48px"
      fontWeight: {disp_w}
      lineHeight: "1.1"
      letterSpacing: "-0.02em"
  body:
    md:
      fontFamily: '{body["stack"]}'
      fontSize: "16px"
      fontWeight: {body_w}
      lineHeight: "1.55"

rounded:
  sm: "{radii['sm']}"
  md: "{radii['md']}"
  lg: "{radii['lg']}"
  full: "{radii['full']}"

spacing:
  "0": "0px"
  "1": "4px"
  "2": "8px"
  "4": "16px"
  "8": "32px"
  "16": "64px"

components:
  button-primary:
    backgroundColor: "{{colors.brand.primary}}"
    textColor: "{{colors.neutral.fg-dark}}"
    typography: "{{typography.body.md}}"
    rounded: "{{rounded.md}}"
    padding: "{{spacing.2}} {{spacing.4}}"
  card:
    backgroundColor: "{{colors.neutral.bg}}"
    textColor: "{{colors.neutral.fg}}"
    rounded: "{{rounded.lg}}"
    padding: "{{spacing.4}}"
---

## Overview
{brand} ({cat}). Governing first principle: {fp}

## Colors
| Role | HEX | Approx. CMYK | Contrast (Light / Dark) | Print Gamut |
| :--- | :--- | :--- | :--- | :--- |
{chr(10).join(color_rows)}

## Typography
| Slot | Font Family | Size | Weight | Line Height |
| :--- | :--- | :--- | :--- | :--- |
| Display (`display.lg`) | `{disp["family"]}` | `48px` | `{disp_w}` | `1.1` |
| Body (`body.md`) | `{body["family"]}` | `16px` | `{body_w}` | `1.55` |

## Layout
Use a `4px` base spacing grid (`4, 8, 12, 16, 24, 32, 48, 64px`) with clearspace around logo marks equal to at least `1x` the primary mark stroke/cap height.

## Elevation & Depth
Prefer flat tonal separation between `{colors['surface-light']}` and `{colors['surface-dark']}` surfaces; keep drop shadows subtle and brand-neutral rather than heavy glow effects.

## Shapes
Radius preset: `{radius_style}` (`sm: {radii['sm']}`, `md: {radii['md']}`, `lg: {radii['lg']}`, `full: {radii['full']}`). Keep nested rounded corners concentric (`outer = inner + padding`).

## Components
- `button-primary`: High-contrast brand primary fill (`{{colors.brand.primary}}`) paired with light ink and `{radii['md']}` radius.
- `card`: Clean tonal container on `{{colors.neutral.bg}}` with `{radii['lg']}` radius and `16px` inner padding.

## Do's and Don'ts
- **Do:** Keep all logo masters in pure `<path>` SVG outlines and verify `>= 3:1` mark contrast (`>= 4.5:1` body text).
- **Do:** Consume semantic tokens from `tokens/brand-tokens.json` or `tokens/tokens.css` rather than hardcoding hex values.
- **Don't:** {anti}
- **Don't:** {ban}
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export Stage 5 W3C DTCG brand tokens (brand-tokens.json), tokens.css, and DESIGN.md."
    )
    parser.add_argument("--brand", required=True, help="Exact brand name (e.g. 'Kestrel')")
    parser.add_argument("--brief", default=None, help="Optional path to <project_dir>/BRIEF.md")
    parser.add_argument("--svg-dir", default=None, help="Optional deliverables/logo-svg directory to auto-read ink colors")
    parser.add_argument(
        "--color",
        action="append",
        default=[],
        help="Color token 'role=#RRGGBB' (e.g. primary=#0F172A, accent=#EA580C, surface-light=#F8FAFC, surface-dark=#0B0D10)",
    )
    parser.add_argument(
        "--font",
        action="append",
        default=[],
        help="Typography token 'role=Family:400,600' (e.g. display=Space Grotesk:600,700, sans=Inter:400,500)",
    )
    parser.add_argument(
        "--radius-style",
        choices=sorted(RADIUS_PRESETS.keys()),
        default="soft",
        help="Corner radius family matching mark geometry (default: soft)",
    )
    parser.add_argument("--out", required=True, help="Deliverables output directory (writes tokens/ and DESIGN.md)")
    args = parser.parse_args()

    svg_palette = extract_svg_palette(Path(args.svg_dir).resolve()) if args.svg_dir else []
    brief_hints = parse_brief_hints(Path(args.brief).resolve() if args.brief else None)
    colors = parse_color_args(args.color, svg_palette)
    fonts = parse_font_args(args.font)

    out_dir = Path(args.out).resolve()
    tokens_dir = out_dir / "tokens"
    tokens_dir.mkdir(parents=True, exist_ok=True)

    dtcg = build_dtcg_tokens(args.brand.strip(), colors, fonts, args.radius_style)
    dtcg_path = tokens_dir / "brand-tokens.json"
    dtcg_path.write_text(json.dumps(dtcg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    css_path = tokens_dir / "tokens.css"
    css_path.write_text(build_tokens_css(colors, fonts, args.radius_style), encoding="utf-8")

    design_md_path = out_dir / "DESIGN.md"
    design_md_path.write_text(
        build_design_md(args.brand.strip(), colors, fonts, args.radius_style, brief_hints),
        encoding="utf-8",
    )

    gamut_warns = [r for r, hx in colors.items() if is_out_of_cmyk_gamut(hx)]
    if gamut_warns:
        print(
            f"[!] CMYK gamut warning: {', '.join(gamut_warns)} may visibly dull in CMYK print; verify Pantone/press proof.",
            file=sys.stderr,
        )
    print(f"[✓] Exported W3C DTCG tokens + CSS + DESIGN.md -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
