# Micro-Form Aesthetic Grammar, Typography & Color Strategy

> Load this file right before writing **Stage 3A** `image-generator` prompts (or Stage 4 geometric SVG specs) and **Stage 3B** palette/typography systems. Prevents the "Semantic Noun Trap" where AI turns exquisite handmade references into generic Canva clip-art or stiff sausage text.

---

## 1. Defeating the Semantic Noun Trap (6-Point Micro-Form Grammar)

When you prompt an image model with coarse English nouns (*"handcrafted terracotta U-cup with leaf cutout"* or *"chunky connected cursive lowercase wordmark"*), the model reverts to internet averages:
- **Clip-Art Failure:** Dead-center bilateral symmetry, smooth vector-like oval curves, overly saturated orange-red, and stuffed multi-element icons inside a static U-shape.
- **Sausage-Lettering Failure:** Perfectly vertical `90°` stems, uniform tube thickness, flat horizontal baselines, and kitschy raindrop-shaped `i` dots.

Before writing ANY Stage 3A prompt or SVG path spec, **inspect the Hero Taste Anchor(s) via `read_file` and extract all 6 Micro-Grammar Traits explicitly**:

1. **Axis & Slant Angle:** Is the lettering strictly upright (`0°`), subtly cantilevered (`4–8°`), or dynamically italicized (`14–20°` forward momentum like `inori`)? Is the vessel upright or gently hand-thrown asymmetric?
2. **Baseline & Bounce Rhythm:** Perfectly flat ruler line, gentle alternating stagger (`+2% / -2%`), or a single continuous undulating wave baseline where bowls lift and tuck?
3. **Stroke Modulation & Edge Tectonics:**
   - *Fluid Ink / Clay:* Noticeably thicker ink-pooling at upper arches/downstrokes, noticeably pinched/tapered horizontal entrance bridges, soft organic bellyswell.
   - *Scissor Paper-Cut / Woodblock:* Straight crisp scissor chords, slight subtle facet breaks (`3–6` flat segments replacing clinical compass arcs), blunt hand-carved corners.
   - *Geometric Monoline:* Equal stem weights (except `-5–8%` horizontal optical thinning), locked radii.
4. **Symmetry vs. Intentional Asymmetry:** For artisan/handmade directions (`wabi-sabi`, stoneware, woodblock), **explicitly forbid** sterile mirror symmetry (*"left rim slightly taller/wider than right; non-uniform hand-cut bottom sweep; organic off-center counter"*).
5. **Restraint Budget (`<= 2` Graphic Moves):** Never jam 3–4 items together. Limit every symbol concept to **at most 2 graphic elements** (e.g., 1 asymmetric vessel silhouette + 1 bold negative cut, OR 1 integrated letterform counter + 1 clean accent). If an element does not strengthen the 1-sentence idea, delete it.
6. **Chroma & Ground Discipline:** Match the anchor's real color temperature and saturation — e.g., muted earthy umber `#3E3524` / terracotta `#C64D2B` / oat cream `#F2ECE1`, vs. vivid category subversion (`pulsewave` / `zestly`) — never letting default neon orange/AI gradients sneak in.

### Form Polarity Axes (Lock Before Stage 3A Prompting)
- **Solid vs. Line:** Choose **Solid** fills for high distance legibility, small avatars (`<= 48px`), and rough print substrates; reserve **Line** marks for secondary UI/interior signage or ensure stroke width stays bold enough when scaled down. Never pair thin hairline icons with heavy solid logotypes without weight compensation.
- **Sharp vs. Round:** Sharp/acute geometry projects authority, speed, or edge; rounded contours signal warmth and approachability. Match corner sharpness deliberately to `Brand Adjectives` rather than defaulting to generic rounding.
- **Asymmetric Tension:** Break sterile bilateral mirroring via subtle weight, height, or detail offsets so the eye keeps moving across the composition.

---

## 2. Black-First Order of Operations & Character/Dot-Count Lock

1. **Test Form in `1-Bit` Monochrome First:** A mark or wordmark that needs gradients, texture overlays, or 3+ colors to look appealing fails `First Principle` survival. Always inspect `1-bit` black-on-white and reversed white-on-dark strips (`build_peer_sheet.py`).
2. **Mandatory Character & Dot-Count Lock (Stage 3A Track W):**
   - Spell out exact letters and casing character-by-character: e.g., `u - m - i - n - u` (all lowercase, 5 letters).
   - Lock exact diacritic/dot placement: e.g., *"EXACTLY ONE natural pebble-like oval dot above central `i`; ZERO dots above first `u` or final `u`; ZERO `®`/`™` marks; ZERO stray ligature loops turning `n` into `ri`."*
   - Remember to match the anchor's slant, counter shape, and bridge tapering rather than describing "bubble letters".

---

## 3. Wordmark Modes & 4 Levels of Typographic Ownership

Lock **`Wordmark Mode`** explicitly in `BRIEF.md` at Gate 2:
- **`custom_bezier`** — Hand-lettered, connected brush/clay script, scissor papercut woodblock, flared serif/display, or heavily customized ligature wordmark. Drafted visually in Stage 3A via `image-generator` (with `stage_clean_refs.py` crops passed via `ImagePaths`), then traced into clean Cubic Bézier `<path>` outlines via `trace_organic_svg.py` in Stage 4.
- **`ttf_derived`** — Clean grotesque, geometric sans, slab, or editorial serif built from verified static OpenType/TrueType fonts (`font_to_svg_path.py` with `GPOS` kerning + Level 1–3 optical/structural customizations in SVG).

**Four Levels of Custom Type Ownership** *(avoid raw, untouched stock fonts)*:
1. Optical kerning tightened/opened specifically for display scale + stroke weight balance.
2. Modified `1–2` hero terminals, `a`/`g`/`e` counters, ligatures, or a shared `15°`/curved cut echoing the symbol.
3. Unified geometric grid or baseline rhythm across adjacent letters.
4. Full custom draw (`custom_bezier` / constructed SVG paths) — impossible to forge by typing a stock system font.

*Mandatory Stage 3B Verification:* **Companion Google Fonts (`SIL OFL`)** used for menus, packaging specs, pricing tables (`tabular-nums`), and UI MUST be verified deterministically with `verify_google_fonts.py --brief <project_dir>/BRIEF.md` *before* proposing them on Stage 3B Concept Boards (ensuring required subsets such as `vietnamese` or `latin` + static `glyf` outlines exist).
- **Type Integrity Bans (`ttf_derived` & Display):** Never distort type via non-uniform horizontal/vertical scaling, fake sloped romans in place of true italics, outline strokes that choke letter counters, or raster/filter effects; choose native condensed/bold/italic cuts and edit anchor geometry cleanly.
- **Companion Font & Numeral Pairing:** Select body families with true italics and `>= 2–3` usable weights; never pair two near-identical serifs in one layout. Use **lining/tabular figures** with `ALL CAPS` and pricing tables, and **oldstyle figures** inside running mixed-case prose when available. When mixing serif and sans inline, scale the sans down slightly (and true serif italics up `~0.5pt` if optically light) for uniform typographic color.

---

## 4. Color Strategy: Own a Hue & Pass Value Contrast

1. **Subvert Category Camouflage:** List the dominant colors of `05_surface_benchmarks/` (e.g., bank blue in fintech, pale pastel cream on white GrabFood tiles) and forbid any primary mark ink that camouflages against target substrates.
2. **1–2 Hero Hues + Companion Neutral:** Keep primary marks printable in `<= 2` active spot inks + neutral ground/ink (`>75%` of `1,432` commercial marks use `<= 3` colors).
3. **Value Separation Check:** Colors equal in HSV brightness vibrate and turn muddy in greyscale or low-light storefronts. Ensure `>= 3:1` luminance contrast (`>= 4.5:1` for menu/UI copy) across every approved ground (`light_bg`, `dark_bg`, transparent cup liquid matrices).
4. **Stepped Gradation Over Smooth Fades:** When dimensional color transition is justified, quantize smooth gradients into `3–5` discrete stepped tonal bands so transitions stay crisp at small scale and reproduce predictably across RGB and CMYK.
5. **Ambient Shift, Chromatic Vibration & Press Darkening:** Complex hues (violets, pale yellows) shift more under store lighting than pure primaries — verify physical proofs under target lighting. Never butt max-chroma complementaries at equal value/area without neutral separation, and anticipate **`~5%` ink darkening** on commercial packaging press runs.

---

## 5. Graphic Devices & Derived Brand Patterns (Stage 3B System)

1. **Aspect-Matched Containment (`Graphic Device`):** When a multi-edge mark requires separation from photography, patterns, or cluttered signage, enclose it inside a simple geometric carrier (`circle` for projecting/outdoor signage, `square/rectangle` for rectangular UI and print) whose **aspect ratio matches the logo's footprint** (square mark → square carrier; wide wordmark → horizontal carrier) with uniform optical margin.
2. **Non-Tessellated Brand Patterns:** Derive scalable identity patterns from geometric primitives of the approved mark, favoring `45°` rotated diamonds, triangular, or hexagonal grids with unit/color variation over monotonous square grids or uniform tessellations. Keep contrast balanced and avoid heavy 4-color CMYK ink oversaturation on print collateral.
