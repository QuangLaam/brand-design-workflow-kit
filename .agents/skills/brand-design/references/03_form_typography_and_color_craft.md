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

### Form Polarity Locks (Stage 3A Pre-Prompt)
- **Solid vs. Line:** Use **Solid** fills whenever primary touchpoints include outdoor signage, `<= 48px` avatars, or uncoated/kraft print. Use **Line** marks only when all strokes are `>= 1/12` of mark height (`>= 1.5pt` at minimum print size) and within `0.75×–1.35×` of the paired wordmark's main stem width.
- **Sharp vs. Round Radii:** Lock corners across symbol and wordmark to either **Sharp** (`R = 0`) or **Rounded** (`R >= 1/20` of primary stem/module width) — never mix uncalibrated radii within one mark.
- **Asymmetry Rule (Handmade Lanes):** For `papercut_craft`, `fluid_ink_clay`, and `woodcut_editorial` lanes, forbid bilateral mirror cloning (`0` `scale(-1, 1)` mirrored halves).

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
- **Type Integrity Bans (`ttf_derived` & Display):** Forbid non-uniform scaling (`scaleX != scaleY`), synthetic oblique shear (`skewX` or CSS `oblique` on roman), outline `<stroke>` thickening on glyph paths, and raster/SVG filter effects.
- **Companion Font & Numeral Rules:** (1) Body font family **MUST** ship a native `italic` static TTF and `>= 2` roman weights (`400` + `600`/`700`); (2) use **at most `1` serif family** per brand system (`0` serif-on-serif pairings); (3) apply `lining-nums tabular-nums` to `ALL CAPS` headings, prices, and tables, and `oldstyle-nums proportional-nums` only to mixed-case running prose; (4) when mixing inline sans-serif words inside serif body copy, set sans font-size to **`92–96%`** of serif size (and bump serif italic by **`+0.5pt`** in print body specs if its `x-height` is `< 95%` of roman).

---

## 4. Color Strategy: Own a Hue & Pass Value Contrast

1. **Subvert Category Camouflage:** List the dominant colors of `05_surface_benchmarks/` (e.g., bank blue in fintech, pale pastel cream on white GrabFood tiles) and forbid any primary mark ink that camouflages against target substrates.
2. **1–2 Hero Hues + Companion Neutral:** Keep primary marks printable in `<= 2` active spot inks + neutral ground/ink (`>75%` of `1,432` commercial marks use `<= 3` colors).
3. **Value Separation Check:** Colors equal in HSV brightness vibrate and turn muddy in greyscale or low-light storefronts. Ensure `>= 3:1` luminance contrast (`>= 4.5:1` for menu/UI copy) across every approved ground (`light_bg`, `dark_bg`, transparent cup liquid matrices).
4. **Stepped Tonal Bands (`0` Smooth Gradients):** Quantize any multi-tone brand graphic transition into **`3–5` discrete solid color bands** (`0` `<linearGradient>` or `<radialGradient>` elements).
5. **Complementary Separation & Packaging `-5%` Press Spec:** Never place two high-chroma (`HSV S >= 0.75`) complementary colors edge-to-edge when their relative luminance difference is `< 0.15` (`contrast < 3:1`) — separate them with a neutral gap/border or shift one color's luminance until contrast is `>= 3:1`. On commercial offset/flexo packaging color specs, record a **`-5%` CMYK tint compensation** note for press dot-gain.

---

## 5. Graphic Devices & Derived Brand Patterns (Stage 3B System)

1. **Aspect-Matched `Graphic Device` (Carrier):** When placing a multi-edge mark over photography or busy patterns, enclose it in a solid `circle` (only when mark `W:H` is `0.85–1.15`) or `rectangle/pill` whose aspect ratio stays within **`±25%`** of the mark's `W:H`, with equal padding **`>= 1×`** primary stem/module width on all sides.
2. **Brand Pattern Grid & Ink Cap:** Build identity patterns on `45°` diamond, `60°` triangular, or hexagonal grids — or alternate motif rotation/color across adjacent cells (`0` unvaried `0°` square-tile repeats) — and cap print pattern colors at **`TAC <= 280%`**.
