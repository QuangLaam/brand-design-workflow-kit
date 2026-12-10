# Brand Design Workflow Kit (Art Director Brain + Surface Production Engine)

[![Kit Engine CI](https://github.com/QuangLaam/brand-design-workflow-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/QuangLaam/brand-design-workflow-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.10+ | stdlib + Pillow](https://img.shields.io/badge/Python-3.10%2B%20%7C%20stdlib%20%2B%20Pillow-3776AB.svg)](#testing-contributing--license)

A hard-gated **AI Agent Brand Identity Workflow Kit** that transforms either a raw moodboard (Finder folders, Pinterest drops, `NOTES.md`, or local `.library` Eagle archives) **or** a zero-moodboard text brief into **taste-matched brand concepts and pure-`<path>` SVG + offline Google Fonts production masters**.

Compatible out of the box with **Google Antigravity**, **Claude Code** (`CLAUDE.md` + `.claude-plugin/`), **OpenAI Codex** (`.codex-plugin/`), **Cursor**, and any agent supporting self-contained `.agents/skills/` packages.

---

## Why Unified `brand-design` + `Exemplary Taste Parity`?

Weak AI identity work fails in three places:
1. **Taste & Architecture Drift ("Stock Clip-Art & Lẩu Thập Cẩm"):** Fragmenting ideation across too many isolated skills or averaging mixed `5★` references pushes AI toward symmetric clip-art and stiff sausage lettering that drops below the aesthetic bar of your inspiration board—or forces an unwanted standalone icon when the brand should be `wordmark_led`.
2. **Artboard-First Failure:** A mark looks acceptable on a clean white artboard, then vanishes on dark liquid cups, gets hidden by the customer's hand, plugs shut on a rubber stamp, or breaks stacked Vietnamese diacritics (`ắ, ệ, ữ`).
3. **Gate Skipping & Vector Drift:** Without deterministic CLI pre-flight guards (`gate_check.py`), script-rendered `1-bit` & overlay visual diffs (`build_peer_sheet.py`, `verify_svg_suite.py gate4-diff`), and real outline extraction (`font_to_svg_path.py`, `trace_organic_svg.py`), agents silently skip user decisions or hand-code distorted SVGs.

This kit solves all three with **One Unified Master Skill (`.agents/skills/brand-design/`)** organized by progressive craft knowledge (`references/01..06_*.md`), backed by **`13` self-contained Python tools** (plus `2` thin root wrappers using Python 3.10+ stdlib + `Pillow`; Stage 4–5 SVG rasterization uses an installed system backend such as `rsvg-convert`, ImageMagick, Chrome, or macOS `qlmanage`) across a strict **5-Stage, 5-Gate Pipeline** plus an optional **Post-Stage 5 Read-Only Applied Visual Study** extension:

```mermaid
flowchart LR
    S1["1. Curation &<br>Taste Interview"] ==>|"🛑 Gate 1<br>Lock Taste Contract<br>(or Skip if Brief-Only)"| S2["2. Surface-First Framing<br>& Prod Spec"]
    S2 ==>|"🛑 Gate 2<br>Lock Physics, Roster<br>& Wordmark Mode"| S3A["3A. Word-Map, 2D Drafts<br>& Peer Taste Check"]
    S3A ==>|"🛑 Gate 3A<br>Lock Core Symbol /<br>Wordmark (_locked_3a)"| S3B["3B. 16:9 Surface Boards<br>& Google Font Check"]
    S3B ==>|"🛑 Gate 3B<br>Select Board & Fonts"| S4["4. Master SVG &<br>Overlay IoU Diff"]
    S4 ==>|"🛑 Gate 4<br>Approve Master Diff"| S5["5. Full SVG Suite,<br>Proof & Font Pack"]
```

---

## Dynamic Mark Architectures & Dual Craft Branches

Locked explicitly during the **Gate 1 Taste Interview** (citing `#ID`s from `moodboard.html` / `north_star_digest.md`, or chosen in Stage 2 Discovery if starting without images):

- **`wordmark_led`:** Concentrates Stage 3A exclusively on custom typographic character (`W1..W3`) with zero unrelated clip-art icons, deriving a cohesive `1–2` letter monogram/submark strictly from the locked wordmark DNA for `1:1` avatars and favicons.
- **`combination`:** Runs completely decoupled **Track S (Symbol-Only, `0%` text)** and **Track W (Wordmark-Only, `0%` icons)** with clean cropped references (`stage_clean_refs.py`, `ImagePaths <= 3`).
- **`integrated`:** Crafts letter-integrated or container-glyph hybrids (`MORA`, `SUKU`, `Kiln`, `Brightdose` archetypes) and contrasts options cleanly at Stage 3A.

Supports both **Geometric / `ttf_derived`** (constructed grids + `font_to_svg_path.py` with `GPOS` kerning + `1,432`-logo empirical anchor caps) and **Organic / `custom_bezier`** (*wabi-sabi* stoneware, scissor papercut, calligraphic ribbons traced via `trace_organic_svg.py` sub-pixel Marching Squares + Philip Schneider Cubic Bézier fitting).

---

## Master Skill Contents (`.agents/skills/brand-design/`)

### Craft Knowledge (`references/` — Progressive Stage Loading)
| File | Loaded At | Purpose |
| :--- | :--- | :--- |
| [`01_discovery_taste_and_mark_types.md`](./.agents/skills/brand-design/references/01_discovery_taste_and_mark_types.md) | Gate 1 / Stage 2 | Ref-Grounded Taste Interview (with Consent-Gated Supplemental Research Discipline: primary sources, `<= 2` search passes / `<= 4` pages, `1` design principle), Form Grammar vs. Subject Separation, Multi-Offering Neutrality, **5-Axis Taste Contract** & **8 Mark Types** matrix |
| [`02_exemplary_patterns_and_wit.md`](./.agents/skills/brand-design/references/02_exemplary_patterns_and_wit.md) | Stage 3A | Word-Mapping (`8–12` one-liners → Top `3`), Multi-Offering Neutrality & Local Cultural `1-Bit` Silhouette Read, and sector-balanced **Visual Wit** archetypes |
| [`03_form_typography_and_color_craft.md`](./.agents/skills/brand-design/references/03_form_typography_and_color_craft.md) | Stage 3A / 3B | **6-Point Micro-Form Grammar** (defeats stock clip-art & sausage script) + `1-bit` order of ops + **4 Type Ownership Levels** |
| [`04_surface_physics_and_peer_critique.md`](./.agents/skills/brand-design/references/04_surface_physics_and_peer_critique.md) | Stage 2 / Stage 3A | Physical (`40–48px` circle + `>=1.2mm` print gap) vs Digital (`16px` pixel-grid) framing, **10-Dimension Peer Critique Scorecard**, and Single-Track Client Revision Loop |
| [`05_optical_and_svg_production.md`](./.agents/skills/brand-design/references/05_optical_and_svg_production.md) | Stage 4 / Stage 5 | Anti-bone-effect squircle (`1.3r` / `0.6r`), 6 optical corrections, empirical anchor ceilings, exact Stage 4–5 CLI recipes |
| [`06_post_delivery_visual_studies.md`](./.agents/skills/brand-design/references/06_post_delivery_visual_studies.md) | Post-Stage 5 | Read-only Applied Visual Study / Daily Moodboard workflow: translates `1–3` verified primary-source refs into ONE `A–C` creative-review board through the delivered Brand Kit |

### Deterministic Scripts (`.agents/skills/brand-design/scripts/` + `scripts/`)
| Script | Responsibility |
| :--- | :--- |
| [`scripts/new_project.py`](./scripts/new_project.py) | Scaffolds isolated `./projects/<slug>/` workspaces from [`templates/BRIEF.template.md`](./templates/BRIEF.template.md) |
| [`scripts/gate_check.py`](./scripts/gate_check.py) | Enforces Hard-Gate preconditions (`--stage 2\|3a\|3b\|4\|5\|study`) and Taste/Roster/Concept/Delivery locks (backward-compatible with 4-gate ledgers) |
| [`ingest_refs.py`](./.agents/skills/brand-design/scripts/ingest_refs.py) | Source-agnostic importer: raw drops, Finder subfolders/prefixes, `NOTES.md`, legacy `eagle_source_map.json`, optional `--from-eagle <.library>`, URL/SHA-256 dedup, and `--strict-supplemental` primary-source provenance guard |
| [`build_moodboard.py`](./.agents/skills/brand-design/scripts/build_moodboard.py) | Lossless metadata merge, role-scoped `00_north_star/` buckets (with non-empty `palette_craft/` fallback), `aesthetic_lane` signals, `<150`-line digest, and interactive `moodboard.html` |
| [`stage_clean_refs.py`](./.agents/skills/brand-design/scripts/stage_clean_refs.py) | Crops clean mark-only / wordmark-only anchors, enforces `ImagePaths <= 3` batch hygiene, and composites deterministic Stage 3B 2D specimen panels (`--compose-3b-panel`) |
| [`build_peer_sheet.py`](./.agents/skills/brand-design/scripts/build_peer_sheet.py) | Builds deterministic Stage 3A **Peer Taste Sheet**: `5★` Hero Anchors beside drafts + Otsu `1-bit` positive/reversed + `40px` circle ink-spread or `16px` pixel survival |
| [`verify_google_fonts.py`](./.agents/skills/brand-design/scripts/verify_google_fonts.py) | Verifies required language subsets (`--brief` auto-inferred, e.g. `latin` or `vietnamese`) & static `glyf` TTF availability *before* Stage 3B proposals |
| [`font_to_svg_path.py`](./.agents/skills/brand-design/scripts/font_to_svg_path.py) | Zero-dependency TrueType + OpenType `GPOS` kerning extractor → pure-`<path>` glyph outlines |
| [`trace_organic_svg.py`](./.agents/skills/brand-design/scripts/trace_organic_svg.py) | Marching Squares + Philip Schneider Cubic Bézier (`C`) + `evenodd` tracer + `--compose-lockup` (`stacked`, `horizontal`, or omit `--symbol-svg` for `wordmark_led`) |
| [`verify_svg_suite.py`](./.agents/skills/brand-design/scripts/verify_svg_suite.py) | AST & optical auditor (`--style geometric\|organic`, `--check-cmyk`), `gate4-diff` (Overlay `IoU %` + `avatar40`/`favicon16`), luminance-aware `render-proof` (`--cvd-strip`), and `doctor` preflight |
| [`package_google_fonts.py`](./.agents/skills/brand-design/scripts/package_google_fonts.py) | Bundles offline `.ttf`, `OFL.txt`, `.woff2`, `fonts.css`, and client-ready `.zip` |
| [`export_brand_tokens.py`](./.agents/skills/brand-design/scripts/export_brand_tokens.py) | Emits Stage 5 W3C DTCG `tokens/brand-tokens.json`, `tokens/tokens.css`, and Google Labs `DESIGN.md` for downstream UI/Figma handoff |
| [`visual_study.py`](./.agents/skills/brand-design/scripts/visual_study.py) | Post-Stage 5 Read-Only Applied Visual Study engine: SHA-256 brand-kit integrity seal, search-budget & primary-source validator, `A–C` board composer, `REPORT.md` & `studies/history.json` dedup |

---

## Quickstart in 3 Steps

### 1. Scaffold a Brand Workspace
```bash
git clone https://github.com/QuangLaam/brand-design-workflow-kit.git my-brand-studio
cd my-brand-studio
python3 scripts/new_project.py acme --name "Acme"
```

### 2. Fill `projects/acme/BRIEF.md` (+ Optional Visual References)
- Fill in Section 1 of `projects/acme/BRIEF.md` (Brand Name exact spelling, story, offering, touchpoints, `Target Languages`).
- **Option A (Moodboard Mode):** Drop `15–50` inspiration images into `projects/acme/references/raw/` (optionally organize `star/`, `wordmark/`, `symbol/`, `surfaces/`, `NOTES.md`, or import via `--from-eagle`).
- **Option B (Zero-Moodboard Mode):** Leave `references/raw/` empty and proceed from brief discovery alone.

### 3. Run the Starter Prompt in Your AI Agent
```text
Read projects/acme/BRIEF.md and run .agents/skills/brand-design/SKILL.md.
Start Stage 1 (or Stage 2 Discovery if references/raw/ is empty), run the Gate 1 Taste Interview to lock my Mark Architecture and Taste Contract, and stop at Gate 1 before drafting concepts.
```

---

## Repository Structure

```text
.
├── README.md
├── AGENTS.md                                              # Hard-Gate routing, Taste Contract & Turn-Boundary rules
├── CLAUDE.md                                              # Thin Claude Code entry point → AGENTS.md
├── pyproject.toml                                         # Python 3.10+ & Pillow package metadata
├── .claude-plugin/plugin.json                             # Claude Code plugin manifest
├── .codex-plugin/plugin.json                              # OpenAI Codex plugin manifest
├── templates/
│   └── BRIEF.template.md                                  # Project brief template with 5-Gate Ledger & Taste Contract
├── scripts/
│   ├── new_project.py                                     # Thin root wrapper → skill scripts/new_project.py
│   └── gate_check.py                                      # Thin root wrapper → skill scripts/gate_check.py
├── .agents/
│   └── skills/
│       └── brand-design/                                  # Self-contained Unified Master Skill
│           ├── SKILL.md                                   # Includes Runtime Capability Mapping table
│           ├── templates/BRIEF.template.md                # Bundled brief template for standalone installs
│           ├── references/01..06_*.md                     # Progressive-loaded Art Direction, Production & Visual Study guides
│           └── scripts/                                   # 13 stdlib + Pillow tools + co-located tests/
├── examples/
│   ├── design-os-games/                                   # End-to-end 5-Stage, 5-Gate DESIGN:OS Games case study
│   └── kestrel-demo/                                      # Tracked anonymized Stage 1→5 demo fixture for CI & users
├── tests/
│   └── test_*.py                                          # Automated kit & packaging test suites
└── projects/                                              # Git-ignored per-brand workspaces
    └── <slug>/
        ├── BRIEF.md                                       # Single source of truth across chat sessions
        ├── references/                                    # raw/, 00_north_star/, 05_surface_benchmarks/, moodboard.html
        ├── concepts/                                      # drafts_*/, _locked_3a/, _peer_taste_sheet*.png, boards, _gate4_concept_vs_master.png
        ├── deliverables/                                  # Clean client/dev handoff (README.md, logo-svg/, fonts/)
        └── studies/                                       # Optional Post-Stage 5 read-only Applied Visual Studies (history.json + A-C boards)
```

---

## Public Case Study

Explore a complete end-to-end 5-Stage, 5-Gate walkthrough on [**DESIGN:OS Games**](./examples/design-os-games/README.md) (`examples/design-os-games/`), covering reference curation, decoupled Stage 3A peer taste sheets, bilingual EN/VI Google Fonts verification, Gate 4 Overlay IoU diffing, and full Stage 5 production deliverables.

- **Verified Output:** `combination` architecture · `#E36323` / `#111111` / `#EDEEEE` / `#121215` · `Plus Jakarta Sans` + `Inter` + `JetBrains Mono` · `94.0%` Gate 4 Overlay IoU (`22` symbol anchors) · `9/9` pure-`<path>` SVGs passing `--style geometric --strict-warn` with `0` warnings.

---

## Testing, Contributing & License

Run the full automated verification suite (zero external dependencies beyond Python 3 stdlib + `Pillow`):

```bash
python3 -m unittest discover -s tests -v
```

- **Open Source License:** Released freely for personal and commercial use under the [**MIT License**](./LICENSE).
- **Contribute:** Pull Requests, new surface physics benchmarks, and craft improvements are welcome — see [**CONTRIBUTING.md**](./CONTRIBUTING.md).
- **Community:** Ask questions or share showcase outputs in [**GitHub Discussions**](https://github.com/QuangLaam/brand-design-workflow-kit/discussions) or report bugs via [**Issues**](https://github.com/QuangLaam/brand-design-workflow-kit/issues).

*Acknowledgments:* Universal logo principles, 8 mark-type frameworks, empirical complexity benchmarks (`1,432`-logo dataset statistics), and 10-dimension peer critique checklists distilled and adapted under MIT License from [`kaankiziltug/logo-design-skill`](https://github.com/kaankiziltug/logo-design-skill), fused with this kit's original **Surface-First Physics**, **Ref-Grounded User Taste Contract**, **Organic Cubic Bézier Tracing**, and **Multilingual Google Fonts Verification**.
