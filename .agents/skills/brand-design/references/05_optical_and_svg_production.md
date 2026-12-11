# Optical Corrections, SVG Construction & Stage 4–5 Production Recipes

> Load this file at **Stage 4** (Master Vector Construction & Gate 4 Visual Diff) and **Stage 5** (Production Suite Multiplication & Offline Font Packaging). Combines empirical complexity targets from `kaankiziltug/logo-design-skill` (`1,432` commercial SVGs, MIT) with this kit's Dual-Branch Geometric + Organic Bézier & Multi-Language Packaging engine.

---

## 1. Visual Anatomy Lock & Verbal Geometric Spec (Stage 4 First Step)

Before writing SVG code or running `trace_organic_svg.py`, inspect the approved Stage 3B Concept Board + `_locked_3a/` assets via `read_file` and record in `<project_dir>/BRIEF.md` (`Visual Anatomy Lock`):
- **Mark Architecture & Symbol Style:** Declare `wordmark_led | combination | integrated` and `--style geometric | organic`.
- **Empirical Complexity Budget** *(calibrated from 1,432 commercial marks)*:
  - Target median for crisp `geometric` marks: **`~53` anchors** (`<= 274` ceiling), **`~3–6` subpaths** (`<= 24` ceiling), **`1–3` active colors** (`<= 6` ceiling).
  - Target ceiling for textured `organic` / *wabi-sabi* masters: **`<= 650` anchors**, **`<= 40` subpaths**, **`<= 6` active colors** (enforced automatically by `verify_svg_suite.py audit`).
- **Base Grid & Physical Clearances:** Integer `viewBox`, grid unit `u`, gap/bar ratios (`>= 1.2mm` print gap or `>= 1px` at `16px`), corner radius (`R >= 2mm` for die-cut stickers).

---

## 2. Smooth Tangents & Generalized Anti-"Bone Effect"

Whenever a circular arc meets a straight segment (squircles, capsules, rounded polygons, or limbs), raw tangent `A r r ...` joins create an inward optical pinch ("bone effect"):
- **Squircle / Die-Cut Corners:** For nominal radius `r`, start the Cubic Bézier **`1.3 * r`** before the vertex and end **`1.3 * r`** past it, with handle length **`0.6 * r`** toward the vertex (top-left `(x, y)`, `d = 1.3 * r`, `h = 0.6 * r`: `L x (y + d) C x (y + d - h) (x + d - h) y (x + d) y`).
- **Capsules & Rounded Polygons (`4`- vs. `10`-Anchor Rule):** Forbid `6`-anchor raw circle-to-line joins; construct either **`4` extrema anchors** (extended Cubic handles) or **`10` anchors** (`3` anchors per quadrant), unless `BRIEF.md` `Visual Anatomy Lock` explicitly specifies concave waisting.

---

## 3. Six Optical Corrections & 4-Part Craft Pass

1. **Overshoot:** Extend circular arcs/bowls **`1–3%`** and pointed triangular apexes **`3–6%`** past flat baselines/cap heights.
2. **Irradiation & `Same-Sized Look` (Reversed White-on-Dark):** White artwork blooms `2–5%` on dark grounds; scale `mono_white` / `mono_light` masters to **`95–98%`** (or inset outer contour by `1–2%` of stem width) and widen tight internal cutouts by **`+2–5%`** relative to `mono_dark`.
3. **Horizontal vs. Vertical Stroke Balance:** Horizontal bars look heavier than vertical stems of identical width; thin horizontals by **`5–8%`** in geometric marks.
4. **Optical Vertical Center:** Nudge `1:1` centered symbols/monograms **`~1.5–2%`** above mathematical Y-center.
5. **Centroid Weighting:** Center triangles, arrows, bowls, and asymmetrical glyphs by visual mass rather than raw bounding box.
6. **Cap-Height Lockup Alignment:** Align `<g id="symbol">` against wordmark cap/x-height body (ignoring dangling descenders `g, j, p, q, y`).

**4-Part Pre-Delivery Craft Pass:** (1) *Letter Test* at `40px`/`16px` so stylized letters aren't misread; (2) *Junction Check* at acute vertices (`V, A, K, M`) to prevent ink traps; (3) *True Knockouts Only* (zero `<stroke>` left unexpanded, zero white-fill patches over dark fills outside `<g id="carrier">`, real `fill-rule="evenodd"` holes); (4) *Micro-Surface Floor* (`favicon_16px` simplified & snapped for SaaS vs `avatar_badge_48px` circle-tested with ink-spread check for F&B/Craft).

### Vector Extrema, Stage-4 Gridding & Lockup Rules
- **Extrema Anchors & Integer Angles (`--style geometric`):** Place curve anchors at `0°/90°` `(dx=0 or dy=0)` extrema, remove collinear/duplicate nodes, snap segments within **`±2°`** of `0°, 30°, 45°, 60°, 90°` to that exact angle, and round all other geometric angles to whole degrees.
- **Stage-4-Only Geometric Gridding:** Apply modular/circle/`1.618` grids **only in Stage 4** and **only to `--style geometric`** primitives; **never** snap `--style organic` / `custom_bezier` curves onto circle grids.
- **Lockup Pairing & Single-Motif Echo:** Pair multi-subpath symbols (`> 8` subpaths) with plain sans/grotesque wordmarks, repeating **at most `1`** geometric parameter (terminal angle or corner radius `r`) between symbol and wordmark.
- **Module-Based Clearspace & Minimum Size:** Define clearspace as a dimensionless mark ratio (`>= 0.25×` symbol height or `>= 1×` wordmark `x`-height; **never** fixed `px`/`mm`), and set `minimum_size` at the smallest integer `px`/`mm` width where every internal gap stays **`>= 1.0px` digital** and **`>= 1.2mm` print**.

### Prepress CMYK Ink & Halftone Thresholds (Physical Deliverables)
- **Total Ink Coverage (`TAC`):** Keep `C + M + Y + K <= 300%` on coated stock and **`<= 280%`** on uncoated/kraft stock.
- **Minimum Screen Tint Floor:** Every non-zero CMYK plate must be **`>= 7%`** on coated stock (**`>= 10%`** on uncoated stock); for lighter tones, specify a **`100%` solid Pantone spot ink**.
- **`100%` Plate Rule for Printed Text:** Set printed body text `<= 10pt` to **`C0 M0 Y0 K100` overprint**; any colored printed text `<= 14pt` must hold **`100%` on at least `1` process or spot plate**.

---

## 4. Stage 4 & Stage 5 Exact CLI Recipes

### A. Dual-Branch Master SVG Construction (`deliverables/logo-svg/_00_master_lockup.svg`)
- **Branch 1 (`custom_bezier` / `organic` wordmark or symbol):** Trace directly from locked Stage 3A clean crops (`concepts/_locked_3a/`):
  ```bash
  # Trace symbol (or 1:1 submark for wordmark_led)
  python3 .agents/skills/brand-design/scripts/trace_organic_svg.py \
    --input <project_dir>/concepts/_locked_3a/locked_symbol.png \
    --mode palette --colors 2 --smoothness 1.35 --group-id symbol \
    --out /tmp/sym.svg

  # Trace custom hand-lettered / woodblock wordmark
  python3 .agents/skills/brand-design/scripts/trace_organic_svg.py \
    --input <project_dir>/concepts/_locked_3a/locked_wordmark.png \
    --mode mono --fill "#2B1B12" --smoothness 1.25 --group-id wordmark \
    --out /tmp/wm.svg

  # Compose Combination Lockup (or use --layout wordmark_led + --submark-svg /tmp/sub.svg for wordmark_led masters)
  python3 .agents/skills/brand-design/scripts/trace_organic_svg.py \
    --compose-lockup --symbol-svg /tmp/sym.svg --wordmark-svg /tmp/wm.svg \
    --layout stacked --symbol-scale 0.50 --wordmark-width-ratio 0.90 --gap-ratio 0.06 \
    --canvas 1000x1000 --out <project_dir>/deliverables/logo-svg/_00_master_lockup.svg
  ```
- **Branch 2 (`ttf_derived` wordmark):** Extract real glyph paths with OpenType `GPOS` kerning:
  ```bash
  python3 .agents/skills/brand-design/scripts/font_to_svg_path.py \
    --ttf <static_ttf_path> --text "<ExactBrandName>" --fill "#HEX" \
    --group-id wordmark --standalone-svg /tmp/wm.svg
  ```

### B. Stage 4 Gate 4 Visual Diff (`concepts/_gate4_concept_vs_master.png`)
```bash
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py gate4-diff \
  --concept <project_dir>/concepts/<approved_board.png> \
  --master-svg <project_dir>/deliverables/logo-svg/_00_master_lockup.svg \
  --style <geometric|organic> --micro-mode <avatar40|favicon16> \
  --light-bg "#F5EFE0" --dark-bg "#1E1712" \
  --min-iou 85 --receipt <project_dir>/concepts/_gate4_receipt.json \
  --out <project_dir>/concepts/_gate4_concept_vs_master.png
```
Target **Overlay IoU `>= 85%`** and clean survival on the `1-bit` & `avatar40`/`favicon16` cards before stopping at Gate 4.

### C. Stage 5 Production Audit, Proof Sheet & Offline Font Pack
1. Derive all approved roster SVGs strictly from `_00_master_lockup.svg` / `/tmp/{sym,wm}.svg`, then move `_00_master_lockup.svg` into `<project_dir>/concepts/_00_master_lockup.svg` (keeping `<g id="submark">` or `<g id="monogram">` for `wordmark_led` micro assets).
2. Run audit + luminance-aware proof sheet (add `--check-cmyk` for physical print brands and `--cvd-strip` for color-vision accessibility verification):
   ```bash
   python3 .agents/skills/brand-design/scripts/verify_svg_suite.py audit \
     <project_dir>/deliverables/logo-svg --style <geometric|organic> --check-cmyk --strict-warn
   python3 .agents/skills/brand-design/scripts/verify_svg_suite.py render-proof \
     <project_dir>/deliverables/logo-svg --light-bg "#F5EFE0" --dark-bg "#1E1712" \
     --cvd-strip --out <project_dir>/deliverables/logo-svg/_preview_all_variants.png
   ```
3. Inspect `_preview_all_variants.png` via `read_file` (zero invisible dark-on-dark or light-on-light cards, legible CVD strip).
4. Bundle verified offline Google Fonts + CSS tokens + `.zip`:
   ```bash
   python3 .agents/skills/brand-design/scripts/package_google_fonts.py \
     --brand "<slug>" --brief <project_dir>/BRIEF.md \
     --out <project_dir>/deliverables/fonts \
     --font "display=<Family>:600,700" --font "sans=<Family>:400,500,600" --zip
   ```
5. *(Optional Design-System Handoff)* Export machine-readable W3C DTCG tokens (`tokens/brand-tokens.json`), `tokens/tokens.css`, and `DESIGN.md`:
   ```bash
   python3 .agents/skills/brand-design/scripts/export_brand_tokens.py \
     --brand "<BrandName>" --brief <project_dir>/BRIEF.md \
     --svg-dir <project_dir>/deliverables/logo-svg \
     --font "display=<Family>:600,700" --font "sans=<Family>:400,500,600" \
     --radius-style <sharp|soft|pill> --out <project_dir>/deliverables
   ```
6. Write complete HEX/CMYK/Substrate/Typography usage handoff in `<project_dir>/deliverables/README.md`.
