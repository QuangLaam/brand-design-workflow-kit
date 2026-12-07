# DESIGN:OS Games — Brand Identity Handoff

> **First Principle:** *Quiet Tactile Precision Across Every Board* — crafted `DESIGN:OS` parent syntax (`Modular Grid + : Colon`) engineered to anchor `8+` tactile logic worlds (`Fill`, `Wayfill`, `Plotfill`, `Dewfill`, `Trayfill`, `Brookfill`, `Clayfill`, `Glowfill`, `Bridgefill`) from `16×16px` browser favicons to `1080×1080` share cards and physical matte stickers.

---

## 1. File Inventory

### Pure-`<path>` Vector Suite (`./logo-svg/`)
All 9 deliverables contain pure `<path>` geometry only (zero `<rect>`, `<circle>`, `<text>`, `<stroke>`, gradients, or filters), integer `viewBox`, and `fill-rule="nonzero"` on wordmarks. Verified `0` errors / `0` warnings via `verify_svg_suite.py audit --style geometric --check-cmyk --strict-warn`.

| File | Dimensions (`viewBox`) | Colorway | Primary Surface / Use Case |
| :--- | :--- | :--- | :--- |
| [`logo-svg/01_symbol_mono_dark.svg`](./logo-svg/01_symbol_mono_dark.svg) | `1000 × 1000` | `#111111` | `16×16px` light-mode browser favicon, light UI badges, monochrome print (`12%` margin, `1.5%` optical lift) |
| [`logo-svg/02_symbol_mono_light.svg`](./logo-svg/02_symbol_mono_light.svg) | `1000 × 1000` | `#FFFFFF` | Dark-mode favicon/UI badge, `40×40px` reversed dark avatar (`12%` margin, `1.5%` optical lift) |
| [`logo-svg/03_symbol_avatar_40.svg`](./logo-svg/03_symbol_avatar_40.svg) | `1000 × 1000` | `#E36323` | `40×40px` social & GitHub circular avatar (`18%` circle-safe margin, `1.5%` optical lift) |
| [`logo-svg/04_wordmark_mono_dark.svg`](./logo-svg/04_wordmark_mono_dark.svg) | `1000 × 160` | `#111111` | Horizontal light-mode web header & `44–48px` mobile top bar (`DESIGN:OS Games`) |
| [`logo-svg/05_wordmark_mono_light.svg`](./logo-svg/05_wordmark_mono_light.svg) | `1000 × 160` | `#FFFFFF` | Dark-mode web header & `16:9` / `9:16` intro-film end cards |
| [`logo-svg/06_lockup_horizontal.svg`](./logo-svg/06_lockup_horizontal.svg) | `1200 × 220` | `#E36323` + `#111111` | `jang.work/games` web hub hero & light header (cap-height optically aligned) |
| [`logo-svg/07_lockup_share_1080.svg`](./logo-svg/07_lockup_share_1080.svg) | `1000 × 800` | `#E36323` + `#111111` | Primary stacked lockup matching approved Board 2 (`1080×1080` share cards & square social) |
| [`logo-svg/08_stamp_sticker_mono.svg`](./logo-svg/08_stamp_sticker_mono.svg) | `1000 × 740` | `#111111` | `1-bit` monochrome die-cut studio sticker, rubber stamp, & enamel pin (`>= 1.2mm` print clearance) |
| [`logo-svg/09_app_icon_square_tile.svg`](./logo-svg/09_app_icon_square_tile.svg) | `1024 × 1024` | `#E36323` tile + `#FFFFFF` mark | Full-bleed iOS/Android/macOS app icon (smooth Cubic Bézier squircle `r=228`, `d=1.3r`, `h=0.6r`) |
| [`../assets/07_stage5_all_variants_cvd_proof.png`](../assets/07_stage5_all_variants_cvd_proof.png) | Composite PNG | `#EDEEEE` / `#121215` | Stage 5 composite proof sheet + Machado (2009) Deuteranopia & Protanopia CVD verification strip |

*(Gate 4 master lockup archived to [`../concepts/_00_master_lockup.svg`](../concepts/_00_master_lockup.svg).)*

### Design Tokens, Specs & Reproducible Offline Font Bundle
- [`tokens/brand-tokens.json`](./tokens/brand-tokens.json) — Two-tier W3C DTCG machine-readable tokens (`primitive` + `semantic` + WCAG/CMYK `$extensions`).
- [`tokens/tokens.css`](./tokens/tokens.css) — CSS custom properties for `:root` light theme and `[data-theme="dark"]` dark theme.
- [`DESIGN.md`](./DESIGN.md) — UI & agent design system contract (YAML frontmatter + layout/component tokens).
- **Offline Font Package (`1.57 MB` `.zip` excluded from git):** Regenerate the full SIL OFL bundle (`desktop/` static TTFs, self-hosted `web/*.woff2` for `latin`, `latin-ext`, `vietnamese`, `fonts.css`, and `design-os-games-google-fonts.zip`) deterministically from the repository root:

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

## 2. Locked Color Palette & WCAG Usage

| Role | HEX | RGB | Est. CMYK | Print Gamut | WCAG Contrast & Usage Rules |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Ink** | `#111111` | `17, 17, 17` | `C0 M0 Y0 K93` | Print-safe | **Light-ground text & mono marks:** `16.24:1` on `#EDEEEE` (AAA). Use for all UI copy, labels, and wordmarks on stone/white substrates. |
| **Brand Accent** | `#E36323` | `227, 99, 35` | `C0 M56 Y85 K11` | Print-safe | **Symbol, app tile, & dark-ground highlight:** `5.41:1` on `#121215` (AA), `3.46:1` with `#FFFFFF` icon fill (`>= 3:1` graphical UI), `2.97:1` on `#EDEEEE`. **Never use `#E36323` for small body text on `#EDEEEE` light surfaces.** |
| **Stone Light Ground** | `#EDEEEE` | `237, 238, 238` | `C0 M0 Y0 K7` | Print-safe | Primary quiet daylight UI & packaging ground (`#EBEAE7` allowed for recessed game-board cards). |
| **Obsidian Dark Ground** | `#121215` | `18, 18, 21` | `C14 M14 Y0 K92` | Print-safe | Dark-mode UI, `16:9` / `9:16` intro-film end cards, and studio showcase surfaces. |
| **Reversed Pure Ink** | `#FFFFFF` | `255, 255, 255` | `C0 M0 Y0 K0` | Print-safe | **Dark-ground & app-tile ink:** `18.70:1` on `#121215` (AAA) and `3.46:1` on `#E36323` app icon tile. |

---

## 3. Verified Typography Stack

All 3 families are licensed under **SIL Open Font License 1.1**, verified via `verify_google_fonts.py` for full `latin`, `latin-ext`, and `vietnamese` stacked diacritics, and reproducible via the `package_google_fonts.py` command in Section 1:

| Role | Font Family | Weights | CSS Variable | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **Display** | `Plus Jakarta Sans` | `600, 700, 800` | `--font-display` | Hub hero headlines, game-title headers, share-card callouts (`-0.02em` tracking at `48px`) |
| **UI / Body** | `Inter` | `400, 500, 600, 700` | `--font-sans` | Puzzle instructions, UI controls, captions, bilingual EN/VI body copy (`1.55` line height) |
| **Telemetry / Mono** | `JetBrains Mono` | `400, 500, 700` | `--font-mono` | Puzzle timers, move counters, `jang.work/games` URLs (pair with `.tabular-nums`) |

> **Wordmark Integrity:** Never re-typeset `DESIGN:OS Games` using live CSS `<text>` for brand logos. Always use the outlined pure-`<path>` SVGs (`04`–`08`).

---

## 4. Clearspace & Minimum Size Rules

- **Clearspace (`1×` Rule):** Maintain unobstructed padding around all lockups equal to at least the diameter of one colon dot (`~43%` of symbol height; already baked into `12%` margin on `01`/`02` and `18%` circle-safe margin on `03`).
- **Minimum Digital Sizes:**
  - **Browser Favicon (`01` / `02`):** `16 × 16px` minimum (`S2` preserves `>= 1.5px` internal open gaps at `16px`). Never render wordmarks below `120px` width.
  - **Circular Avatar (`03`):** `40 × 40px` minimum (`18%` safe padding prevents circular mask clipping).
  - **Mobile Top-Bar Wordmark (`04` / `05`):** `18px` minimum rendered height (`~22px` optical target inside `44–48px` bar).
- **Physical Print & Die-Cut Floor (`08`):**
  - Keep rendered width **`>= 25mm`** so `S2` colon gaps (`5.0%` width = `>= 1.25mm`) and symbol-to-wordmark clearance (`5.6%` width = `>= 1.40mm`) exceed the **`>= 1.2mm`** (`>= 2.0pt`) stamp/die-cut bleed floor.
  - Die-cut sticker outer border radius **`>= 2mm`**.

---

## 5. Hard Anti-Patterns (Never Ship)

- **Zero Purple / Violet AI Gradients:** Never introduce `#9747FF`, `#8755E9`, `#A259FF`, or iridescent SaaS glows.
- **Zero Gaming Clichés:** Never add controllers, gamepads, skulls, shields, lightning bolts, flame swooshes, emojis, or exclamation marks (`!`).
- **Zero Single-Game Bias:** Never substitute `Wayfill` path graphics or single-board motifs to represent `DESIGN:OS Games` as a whole.
- **Zero Unoutlined / Stroked Vector Hacks:** Never ship `<text>` tags, `<rect>`/`<circle>` primitives, unexpanded `stroke` attributes, `<1.5pt` hairlines, or fake white-over-dark knockout patches.
- **Zero Low-Contrast Small Amber Copy:** Never set small UI text (`< 18px` regular or `< 14px` bold) in `#E36323` on `#EDEEEE` light stone (`2.97:1 < 4.5:1`); keep light-ground copy in `#111111`.
