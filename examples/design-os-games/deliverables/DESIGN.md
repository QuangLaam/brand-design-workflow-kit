---
name: "DESIGN:OS Games"
description: "Tactile indie logic-puzzle game studio & multi-platform puzzle hub under the DESIGN:OS ecosystem (`Wayfill`, `Plotfill`, `Dewfill`, `Trayfill`, `Brookfill`, `Clayfill`, `Glowfill`, `Bridgefill` + `Fill` unified hub app). Multi-offering across 8+ distinct WebGL2 logic games (path, polyomino/jelly, droplet, tray, river/timber, clay diorama)."
version: "alpha"

colors:
  brand:
    primary: "#111111"
    accent: "#e36323"
  neutral:
    bg: "#edeeee"
    bg-dark: "#121215"
    fg: "#111111"
    fg-dark: "#ffffff"
    muted: "#64748b"

typography:
  display:
    lg:
      fontFamily: '"Plus Jakarta Sans", sans-serif'
      fontSize: "48px"
      fontWeight: 800
      lineHeight: "1.1"
      letterSpacing: "-0.02em"
  body:
    md:
      fontFamily: '"Inter", sans-serif'
      fontSize: "16px"
      fontWeight: 400
      lineHeight: "1.55"

rounded:
  sm: "4px"
  md: "10px"
  lg: "18px"
  full: "9999px"

spacing:
  "0": "0px"
  "1": "4px"
  "2": "8px"
  "4": "16px"
  "8": "32px"
  "16": "64px"

components:
  button-primary:
    backgroundColor: "{colors.brand.primary}"
    textColor: "{colors.neutral.fg-dark}"
    typography: "{typography.body.md}"
    rounded: "{rounded.md}"
    padding: "{spacing.2} {spacing.4}"
  card:
    backgroundColor: "{colors.neutral.bg}"
    textColor: "{colors.neutral.fg}"
    rounded: "{rounded.lg}"
    padding: "{spacing.4}"
---

## Overview
DESIGN:OS Games (Tactile indie logic-puzzle game studio & multi-platform puzzle hub under the DESIGN:OS ecosystem (`Wayfill`, `Plotfill`, `Dewfill`, `Trayfill`, `Brookfill`, `Clayfill`, `Glowfill`, `Bridgefill` + `Fill` unified hub app). Multi-offering across 8+ distinct WebGL2 logic games (path, polyomino/jelly, droplet, tray, river/timber, clay diorama). Governing first principle: *Quiet Tactile Precision Across Every Board* — unmistakably crafted and playful-without-noise while yielding the stage to `8+` distinct tactile puzzle worlds and surviving `16×16px` favicons to `1080×1080` share cards in `1-bit` silhouette.

## Colors
| Role | HEX | Approx. CMYK | Contrast (Light / Dark) | Print Gamut |
| :--- | :--- | :--- | :--- | :--- |
| `primary` | `#111111` | `C0 M0 Y0 K93` | `16.24:1` / `1.01:1` | Print-safe |
| `accent` | `#e36323` | `C0 M56 Y85 K11` | `2.97:1` / `5.41:1` | Print-safe |
| `surface-light` | `#edeeee` | `C0 M0 Y0 K7` | `1.0:1` / `16.09:1` | Print-safe |
| `surface-dark` | `#121215` | `C14 M14 Y0 K92` | `16.09:1` / `1.0:1` | Print-safe |
| `ink-on-light` | `#111111` | `C0 M0 Y0 K93` | `16.24:1` / `1.01:1` | Print-safe |
| `ink-on-dark` | `#ffffff` | `C0 M0 Y0 K0` | `1.16:1` / `18.7:1` | Print-safe |
| `muted` | `#64748b` | `C28 M17 Y0 K45` | `4.09:1` / `3.93:1` | Print-safe |

## Typography
| Slot | Font Family | Size | Weight | Line Height |
| :--- | :--- | :--- | :--- | :--- |
| Display (`display.lg`) | `Plus Jakarta Sans` | `48px` | `800` | `1.1` |
| Body (`body.md`) | `Inter` | `16px` | `400` | `1.55` |

## Layout
Use a `4px` base spacing grid (`4, 8, 12, 16, 24, 32, 48, 64px`) with clearspace around logo marks equal to at least `1x` the primary mark stroke/cap height.

## Elevation & Depth
Prefer flat tonal separation between `#edeeee` and `#121215` surfaces; keep drop shadows subtle and brand-neutral rather than heavy glow effects.

## Shapes
Radius preset: `soft` (`sm: 4px`, `md: 10px`, `lg: 18px`, `full: 9999px`). Keep nested rounded corners concentric (`outer = inner + padding`).

## Components
- `button-primary`: High-contrast brand primary fill (`{colors.brand.primary}`) paired with light ink and `10px` radius.
- `card`: Clean tonal container on `{colors.neutral.bg}` with `18px` radius and `16px` inner padding.

## Do's and Don'ts
- **Do:** Keep all logo masters in pure `<path>` SVG outlines and verify `>= 3:1` mark contrast (`>= 4.5:1` body text).
- **Do:** Consume semantic tokens from `tokens/brand-tokens.json` or `tokens/tokens.css` rather than hardcoding hex values.
- **Don't:** Generic gamepads/controllers, neon purple/violet AI gradients (`#9747FF`, `#8755E9`, `#A259FF`), esports shields/skulls/lightning/flames, single-game Wayfill path lock-in, bubbly childish gaming fonts, emojis, exclamation marks.
- **Don't:** Ban `<1.5pt` hairlines, 3D gradients/drop-shadows inside vector masters, `3+` stacked motifs (`Restraint Budget <= 2 moves`), purple/violet (`#9747FF`, `#8755E9`, `#A259FF`), gaming clichés (controllers, shields, lightning, flames, skulls), Wayfill-only single-path symbol, emojis, exclamation marks.
