# DESIGN:OS Games — End-to-End 5-Stage, 5-Gate Brand Production Case Study

A complete, verifiable walkthrough of the **Brand Design Workflow Kit** executed end-to-end across all **5 Stages** and **5 Hard Gates** on **DESIGN:OS Games** (`jang.work/games`) — an indie tactile logic-puzzle studio uniting `8+` WebGL2 games (`Wayfill`, `Plotfill`, `Dewfill`, `Trayfill`, `Brookfill`, `Clayfill`, `Glowfill`, `Bridgefill`) and the `Fill` unified hub app.

Every artifact, SHA-256 receipt, pure-`<path>` SVG, and visual proof below is checked in cleanly for inspection and CI verification while keeping `projects/` untouched.

---

## Overview

| Dimension | Locked Specification / Verified Result |
| :--- | :--- |
| **Brand** | `DESIGN:OS Games` (`jang.work/games`, hub app: `Fill`) |
| **Architecture** | `combination` (standalone `1-bit` symbol + independent `ttf_derived` wordmark) |
| **First Principle** | `"Quiet Tactile Precision Across Every Board"` |
| **Final Palette** | `#E36323` (Burnt-Amber) / `#111111` (Primary Ink) / `#EDEEEE` (Stone Paper) / `#121215` (Obsidian) |
| **Final Typography** | `Plus Jakarta Sans` + `Inter` + `JetBrains Mono` (SIL OFL, `latin, latin-ext, vietnamese` + static `ttf_glyf`) |
| **Gate 4 IoU** | `94.0%` (`93.96%` exact receipt, `99.64%` symbol match) |
| **Symbol Anchors** | `22` (`14` pillar anchors + `4` top colon dot + `4` bottom colon dot) |
| **Audit** | `9/9 PASS, 0 warnings` (`verify_svg_suite.py audit --style geometric --strict-warn`) |

---

## Stage 1 → Gate 1: Reference Curation & Taste Interview

Fourteen studio and game-world references were ingested via `ingest_refs.py` and grouped by `build_moodboard.py` into role-scoped `00_north_star/` buckets (`wordmark/`, `symbol/`, `palette_craft/`, `surfaces/`) plus the `<150`-line context digest [`./references/north_star_digest.md`](./references/north_star_digest.md).

- **3 Isolated Aesthetic Lanes (never averaged in one draft):**
  1. `swiss_monolith_precision` (`#01`, `#02`) — crisp uppercase grotesk + light/dark polarity.
  2. `geometric_tile_grid` (`#06`, `#08`) — bold rounded-square tile rhythm surviving `16px` and `40px`.
  3. `sculpted_tactile_toy` (`#03`, `#13`) — chubby pillowed seam tension reduced to flat `1-bit` silhouette.
- **Signature Hook Locked at Gate 1:** `Modular Grid + Colon (:)` — tying parent `DESIGN:OS` syntax neutrally across all `8+` games without favoring `Wayfill`'s single path mechanic, while banning purple/violet gradients, game controllers, shields, skulls, and exclamation marks.

![Stage 1 Moodboard](./assets/01_stage1_moodboard.jpg)

- **Artifact:** [`./references/north_star_digest.md`](./references/north_star_digest.md) (`30` lines, `< 150`-line budget)

---

## Stage 2 → Gate 2: Surface-First Problem Frame & Production Lock

Stage 2 translated the Gate 1 Taste Contract into surface physics and a concrete 9-SVG deliverable roster in [`./BRIEF.md`](./BRIEF.md):

- **5-Step Surface-First Problem Frame:**
  - *Micro-Surfaces (`16×16px` favicon, `40×40px` avatar, `1024×1024` app icon):* Recognize `DESIGN:OS Games` in `< 1s` in `1-bit` polarity with `>= 1px` open gaps at `16×16px` (`--micro-mode favicon16`).
  - *Hub & Share Cards (`jang.work/games`, `1080×1080`):* Anchor `8+` colorful tactile game worlds without visually competing with any board.
  - *Print & Stickers:* Hold `>= 1.2mm` (`>= 2.0pt`) die-cut and rubber-stamp gap clearance on `08_stamp_sticker_mono.svg`.
- **9-SVG Surface-Mapped Roster:** `01_symbol_mono_dark.svg` through `09_app_icon_square_tile.svg`.
- **Wordmark Mode & Subsets:** `ttf_derived` pure-`<path>` extraction locked for exact casing `DESIGN:OS Games`, with `latin` + `vietnamese` language requirements enforced ahead of Stage 3B.
- **Gate 2 Sign-Off:** `APPROVED` (comparing Fill Emerald `#147D58` vs. DESIGN:OS Burnt-Amber `#E36323` on neutral `#EDEEEE` / `#121215` grounds).

- **Artifact:** [`./BRIEF.md`](./BRIEF.md) (all 5 gates `APPROVED`)

---

## Stage 3A → Gate 3A: Decoupled 2D Drafting & Peer Taste Check

Following `combination` architecture isolation, **Track S (Symbol-Only, `0%` text)** and **Track W (Wordmark-Only, `0%` icons)** were drafted across the 3 locked lanes and composited beside Hero Taste Anchors (`#06`, `#03`, `#01`) with Otsu `1-bit` positive/reversed reductions and `32px`/`16px @ 5x` pixel survival via `build_peer_sheet.py`.

Independent read-only 10-dimension peer critique evaluated every draft against the Hero Anchors:
- **Track S (`S2 Tile Colon` — `5.00/5` LOCKED):** Pinched 2-tile vertical monolith paired with two circular colon dots; cleanly bridges `DESIGN:OS` punctuation syntax with tactile tile blocks and holds crisp open channels at `16×16px`. Rejected `S1 Swiss Monolith` (overly rigid bracket silhouette) and `S3 Tactile Ribbon` (diagonal slit + asymmetric dots risked reading like `%`).
- **Track W (`W2 Tactile Bold` — `4.90/5` LOCKED):** Unified geometric grotesk weight across `DESIGN:OS Games` with balanced circular colon geometry. Rejected `W1 Swiss Contrast` (over-split weight contrast) and `W3 Studio Mono` (excessive horizontal spread at `160px` height).

![Track S Peer Sheet](./assets/02_stage3a_peer_sheet_symbol.png)

![Track W Peer Sheet](./assets/03_stage3a_peer_sheet_wordmark.png)

---

## Stage 3B → Gate 3B: Google Font Verification & 16:9 Surface Boards

### Deterministic Google Fonts Check (`verify_google_fonts.py`)
Running `verify_google_fonts.py --brief BRIEF.md` before final board selection caught a real localization failure early:
- `Atkinson Hyperlegible Next` failed verification with **37 missing Vietnamese glyphs**, blocking deployment for bilingual EN/VI game copy.
- **`Plus Jakarta Sans`** (`600, 700, 800`), **`Inter`** (`400, 500, 600, 700`), and **`JetBrains Mono`** (`400, 500, 700`) all passed `latin`, `latin-ext`, and `vietnamese` coverage with static `ttf_glyf` outlines available for Stage 4 extraction.

### Two-Board Accent Comparison (`--compose-3b-panel`)
Two `16:9` boards (`1376×768`) were built with deterministic left-panel 2D specimen lockups and swatch strips via `stage_clean_refs.py --compose-3b-panel`, paired with real surface mockups on the right:
- **Board 1 — Fill Emerald (`#147D58`):** Strong app-tile calm, but closer to single-title `Wayfill` emerald identity.
- **Board 2 — DESIGN:OS Burnt-Amber (`#E36323`):** **APPROVED at Gate 3B** — unifies the `DESIGN:OS` parent system across all `8+` game worlds on `#EDEEEE` stone paper and `#121215` obsidian dark cards while remaining CMYK print-safe.

![Board 1 Emerald](./assets/04_stage3b_board1_emerald.jpg)

![Board 2 Burnt-Amber](./assets/05_stage3b_board2_amber.jpg)

---

## Stage 4 → Gate 4: Mathematical Master SVG & Overlay IoU Diff

Stage 4 translated the locked Board 2 primary region into [`./concepts/_00_master_lockup.svg`](./concepts/_00_master_lockup.svg):
- **Symbol (`99.64%` fidelity, `22` anchors):** Constructed mathematically in pure `<path>` Cubic Bézier + orthogonal segments (`symbol_pillar` + `symbol_colon_top` + `symbol_colon_bottom`) — zero strokes, zero primitive shapes.
- **Wordmark (`ttf_derived`):** Extracted directly from static `Inter` Bold TrueType outlines via `font_to_svg_path.py` and composited via `trace_organic_svg.py --compose-lockup` with `fill-rule="nonzero"` preserved on `<g id="wordmark">`.
- **Gate 4 Visual Diff (`verify_svg_suite.py gate4-diff`):** **`94.0%` Overlay IoU** (`93.96%` recorded in [`./concepts/_gate4_receipt.json`](./concepts/_gate4_receipt.json)), **`0` AST errors / `0` warnings**, verified `1-bit` knockout, and `16×16px` / `32×32px` pixel survival.

![Stage 4 Gate 4 Diff](./assets/06_stage4_gate4_diff.png)

- **Artifacts:** [`./concepts/_00_master_lockup.svg`](./concepts/_00_master_lockup.svg) · [`./concepts/_gate4_receipt.json`](./concepts/_gate4_receipt.json)

---

## Stage 5: Production Suite, CVD Proof, Tokens & Handoff

All 9 pure-`<path>` production variants in [`./deliverables/logo-svg/`](./deliverables/logo-svg/01_symbol_mono_dark.svg) pass `verify_svg_suite.py audit --style geometric --strict-warn` (`9/9 PASS, 0 warnings`), CMYK gamut verification, and Machado (2009) Deuteranopia & Protanopia CVD simulation:

| Variant | Deliverable | Purpose |
| :--- | :--- | :--- |
| `01`–`03` | [`01_symbol_mono_dark.svg`](./deliverables/logo-svg/01_symbol_mono_dark.svg) · [`02_symbol_mono_light.svg`](./deliverables/logo-svg/02_symbol_mono_light.svg) · [`03_symbol_avatar_40.svg`](./deliverables/logo-svg/03_symbol_avatar_40.svg) | `16×16px` favicons, light/dark mono marks, `40×40px` circular avatars |
| `04`–`05` | [`04_wordmark_mono_dark.svg`](./deliverables/logo-svg/04_wordmark_mono_dark.svg) · [`05_wordmark_mono_light.svg`](./deliverables/logo-svg/05_wordmark_mono_light.svg) | Light/dark horizontal web headers & `44–48px` mobile top bars |
| `06`–`07` | [`06_lockup_horizontal.svg`](./deliverables/logo-svg/06_lockup_horizontal.svg) · [`07_lockup_share_1080.svg`](./deliverables/logo-svg/07_lockup_share_1080.svg) | Hub header horizontal lockup & `1080×1080` square share-card lockup |
| `08`–`09` | [`08_stamp_sticker_mono.svg`](./deliverables/logo-svg/08_stamp_sticker_mono.svg) · [`09_app_icon_square_tile.svg`](./deliverables/logo-svg/09_app_icon_square_tile.svg) | `>= 1.2mm` sticker/stamp master & `1024×1024` Cubic Bézier squircle app tile |

![Stage 5 All 9 SVGs and CVD Proof](./assets/07_stage5_all_variants_cvd_proof.png)

### Tokens, Design Contract & Reproducible Font Pack
- **W3C DTCG Tokens:** [`./deliverables/tokens/brand-tokens.json`](./deliverables/tokens/brand-tokens.json) (`primitive` + `semantic` tiers + WCAG contrast & CMYK `$extensions`)
- **CSS Variables:** [`./deliverables/tokens/tokens.css`](./deliverables/tokens/tokens.css) (`:root` light theme + `[data-theme="dark"]`)
- **Design System Spec:** [`./deliverables/DESIGN.md`](./deliverables/DESIGN.md)
- **Client Handoff Guide:** [`./deliverables/README.md`](./deliverables/README.md)
- **Offline Fonts (`.zip` / `.ttf` / `.woff2` excluded from git to keep clone size lean):** Reproduce the exact `1.57 MB` bundle via:

```bash
python3 .agents/skills/brand-design/scripts/package_google_fonts.py \
  --brand design-os-games \
  --brief examples/design-os-games/BRIEF.md \
  --out projects/design-os-games/deliverables/fonts \
  --subsets latin,latin-ext,vietnamese \
  --font "display=Plus Jakarta Sans:600,700,800" \
  --font "sans=Inter:400,500,600,700" \
  --font "mono=JetBrains Mono:400,500,700" \
  --zip
```

---

## Dogfood Takeaways & Issue Tracking

Running the complete 5-Stage / 5-Gate workflow live on `DESIGN:OS Games` surfaced 8 concrete script edge cases tracked in [**Issue #8**](https://github.com/QuangLaam/brand-design-workflow-kit/issues/8):

1. **Stage 4 · `trace_organic_svg.py` (`--compose-lockup`):** Forces `fill-rule="evenodd"` onto `ttf_derived` glyph paths unless `fill-rule="nonzero"` is preserved on `<g id="wordmark">` (preventing knockout holes in overlapping contours like `Inter` Bold `'D'`).
2. **Stage 4 · `trace_organic_svg.py` (`parse_abs_segments`):** Flattens SVG `A` arc commands into `L` chords during `--compose-lockup`, requiring circles to be expressed as 4-segment Cubic Bézier (`C`) curves.
3. **Stage 4 · `font_to_svg_path.py` (`parse_kern_overrides`):** Splitting `--kern` overrides on `:` and calling `.strip()` breaks literal-colon brand names (e.g., `DESIGN:OS`) or space pairs (`" :G=-40"`).
4. **Stage 5 · Design-System / Token Export:** Extracting anti-taste hints from `BRIEF.md` can carry over the `**Signature Hook:**` prefix into `- **Don't:**` and emit double periods (`...).).`) when category prose ends with a period (manually sanitized in [`./deliverables/DESIGN.md`](./deliverables/DESIGN.md)).
5. **Stage 5 · CVD Proof Strip Spacing:** Needs `~+8px` vertical padding between `"Deuteranopia (Red-Green)"` / `"Protanopia (Red-Weak)"` labels and thumbnail top borders.
6. **Stage 5 · `package_google_fonts.py`:** Benefits from CSS2 fetch retries and preserving exact `BRIEF.md` brand casing (`DESIGN:OS Games`) rather than title-casing slugs (`design-os-games` -> `Design Os Games`).
7. **Stage 3A · `build_peer_sheet.py`:** Renders `5★` as `5□` when the default macOS fallback font lacks the Unicode star glyph.
8. **Stage 1 · `ingest_refs.py` & `build_moodboard.py`:** Visually identical images across differing filenames/resolutions are not yet deduplicated, and `north_star_digest.md` truncates long craft notes mid-word at `170` characters.
