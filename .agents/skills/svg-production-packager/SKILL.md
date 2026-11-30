---
name: svg-production-packager
description: >-
  Builds a complete, production-ready pure-<path> SVG brand asset suite
  dynamically derived from the locked surface roster in BRIEF.md, visually
  audits every file via a rendered composite proof sheet, and documents HEX/CMYK
  color specs. Activate at Stage 4–5 after a visual direction and art-direction
  refinements are approved.
---

# SVG Production Packager

Translate the approved visual concept and art-direction refinements into clean, mathematically precise, pure-vector `.svg` master files mapped directly to the project's locked touchpoint surfaces.

## Stage 4: Art-Direction Precision Check

Before writing or multiplying SVG variants, eliminate geometric ambiguity:
- **Verify exact transformations:** Distinguish clearly between **horizontal reflection / mirror (`scale(-1, 1)`)**, **vertical reflection (`scale(1, -1)`)**, and **180° rotation (`rotate(180)`)** whenever the user requests symmetry or inverted characters, confirming legibility impact upfront if a request is ambiguous.
- **Honor subtractive feedback consistently:** When an element is simplified or removed during critique, propagate that exact geometry across *every* variant in the suite so no stale details remain.

---

## Dynamic Deliverable Derivation (No Boilerplate Bloat)

Do **not** output a hardcoded template of irrelevant files. Derive the exact `.svg` file list in `./logo-svg/` directly from the **Surface-Mapped Deliverable Roster** locked in `./BRIEF.md`, combining:

1. **Core Identity Masters (Always Included):**
   - `01_<brand>_primary_color.svg` — Primary lockup in full brand palette
   - `02_<brand>_wordmark_color.svg` — Standalone horizontal wordmark (when applicable)
   - `03_<brand>_submark_icon.svg` & `1:1` avatar/favicon badge variant sized for the tightest digital/spatial micro-surface
2. **Project-Specific Surface Variants (Derived from `BRIEF.md`):**
   - Dedicated dark-mode / light-mode lockups, die-cut carrier labels/stickers, embossing stamps, or modular SKU badges **only as required by the project's locked surfaces**.
3. **Single-Color Knockout Masters (Always Included for Physical/Monochrome Survival):**
   - `1-color` dark (`#141414`) and `1-color` white (`#FFFFFF`) pure compound-path masters (`fill-rule="evenodd"`) with **zero** background rectangles or hidden multi-color strokes.

---

## Mandatory Technical SVG Standards

1. **100% Outlined `<path>` Geometry:** Never use `<text>` elements or system font dependencies, and never embed raster `<image>` bitmaps inside `.svg` deliverables.
2. **Semantic Grouping:** Organize paths into clean `<g id="...">` groups (e.g., `id="carrier"`, `id="symbol"`, `id="wordmark"`) for immediate editing in Illustrator, Figma, or Affinity.
3. **Physical Production Integrity:** Ensure clean boolean/compound cutouts that do not collapse at small scale; where physical die-cut labels are part of the brief, maintain smooth outer contours (`R >= 2mm` at print scale) to prevent edge lifting.

---

## Mandatory Visual Self-Verification

Never hand off unverified SVG code:
1. Render all generated `.svg` files onto realistic background swatches (light ground, dark ground, brand/substrate colors) into a single composite proof image `./logo-svg/_preview_all_variants.png`.
2. Inspect `./logo-svg/_preview_all_variants.png` via `read_file` to audit optical centering, kerning balance, small-scale counter openness, and `1-color` compound-path knockouts. Fix any defects before presenting.
3. Generate `./logo-svg/README.md` mapping each file to its intended surface context alongside exact **HEX** and **CMYK** color specifications.
