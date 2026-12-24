# 5 stages. 5 hard gates. Pure-&lt;path&gt; SVGs.

### Brand Design Workflow Kit (`brand-design`)

**Ref-grounded Taste Contracts, decoupled Stage 3A peer critique, deterministic Google Font subset verification, Gate 4 Overlay IoU >= 85% pure-`<path>` SVGs, W3C DTCG tokens, and Machado CVD proofs.**

Transform raw moodboards (Finder folders, Pinterest drops, `NOTES.md`, or `.library` Eagle archives) or zero-moodboard text briefs into audited brand identities across a hard-gated 5-stage pipeline—compatible with **Google Antigravity**, **Claude Code**, **OpenAI Codex**, and **Cursor**.

| Skill | Use it for | Status |
| :--- | :--- | :--- |
| [`brand-design`](./.agents/skills/brand-design/SKILL.md) | Logos, brand identity, packaging concepts, pure-`<path>` SVG suites | Stable: scripts, tests, CI fixture, public case study |
| [`layout-design`](./.agents/skills/layout-design/SKILL.md) | Multi-page documents: proposals, brochures, reports, magazines | **Draft 0.2:** written guide drawn from two jobs (a proposal and a book chapter), plus two examples ([brochure](./examples/lo-may-brochure/README.md), [book chapter](./examples/chuong-sach/README.md)); the skill itself has no scripts yet |

Everything below describes `brand-design` unless it says otherwise.

<p align="center">
  <img src="docs/images/cover.png" alt="Brand Design Workflow Kit — 3-Stage Studio Showcase" width="840">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-202020?style=flat-square&labelColor=202020&color=444444" alt="MIT License"></a>
  <a href="https://github.com/QuangLaam/brand-design-workflow-kit/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-Kit_Engine-202020?style=flat-square&labelColor=202020&color=444444" alt="Kit Engine CI"></a>
  <img src="https://img.shields.io/badge/Antigravity_%C2%B7_Claude_Code_%C2%B7_Codex_%C2%B7_Cursor-skill-202020?style=flat-square&labelColor=202020&color=444444" alt="Compatible agents">
  <img src="https://img.shields.io/badge/Python-3.10%2B_%7C_stdlib_%2B_Pillow-202020?style=flat-square&labelColor=202020&color=444444" alt="Python 3.10+">
  <a href="https://quanglaam.github.io/brand-design-workflow-kit/"><img src="https://img.shields.io/badge/live_docs-GitHub_Pages-202020?style=flat-square&labelColor=202020&color=444444" alt="Live GitHub Pages"></a>
</p>

<p align="center">
  <strong>Live Interactive Pages (GitHub Pages):</strong>
  <a href="https://quanglaam.github.io/brand-design-workflow-kit/">Landing Page &amp; 5-Gate Pipeline</a> ·
  <a href="https://quanglaam.github.io/brand-design-workflow-kit/demo/gallery.html">Case-Study &amp; Pure-&lt;path&gt; SVG Workbench</a> ·
  <a href="https://quanglaam.github.io/brand-design-workflow-kit/assets/brand-design-promo.html">15s Interactive Film (<code>window.seek(t)</code>)</a>
</p>

<p align="center">
  <a href="#why-unified-brand-design--exemplary-taste-parity">Why this exists</a> · <a href="#15-second-motion-showreel-120-bpm--60fps-3x-tmix--bw--50-shades-of-gray">15s Showreel</a> · <a href="#master-skill-contents-agentsskillsbrand-design">Skill &amp; Scripts</a> · <a href="#layout-design-draft-agentsskillslayout-design">Layout Design (draft)</a> · <a href="#quickstart--cross-runtime-installation">Quickstart</a> · <a href="#testing-contributing--license">Tests &amp; License</a>
</p>

---

## Why Unified `brand-design` + `Exemplary Taste Parity`?

Weak AI identity work fails in three places:
1. **Taste & Architecture Drift ("Stock Clip-Art & Lẩu Thập Cẩm"):** Fragmenting ideation across too many isolated skills or averaging mixed `5★` references pushes AI toward symmetric clip-art and stiff sausage lettering that drops below the aesthetic bar of your inspiration board—or forces an unwanted standalone icon when the brand should be `wordmark_led`.
2. **Artboard-First Failure:** A mark looks acceptable on a clean white artboard, then vanishes on dark liquid cups, gets hidden by the customer's hand, plugs shut on a rubber stamp, or breaks stacked Vietnamese diacritics (`ắ, ệ, ữ`).
3. **Gate Skipping & Vector Drift:** Without deterministic CLI pre-flight guards (`gate_check.py`), script-rendered `1-bit` & overlay visual diffs (`build_peer_sheet.py`, `verify_svg_suite.py gate4-diff`), and real outline extraction (`font_to_svg_path.py`, `trace_organic_svg.py`), agents silently skip user decisions or hand-code distorted SVGs.

This kit solves all three with **One Unified Master Skill for brand work (`.agents/skills/brand-design/`)** organized by progressive craft knowledge (`references/01..06_*.md`), backed by **`13` self-contained Python tools** (plus `2` thin root wrappers and `1` docs builder, using Python 3.10+ stdlib + `Pillow`; Stage 4–5 SVG rasterization uses an installed system backend such as `rsvg-convert`, ImageMagick, Chrome, or macOS `qlmanage`) across a strict **5-Stage, 5-Gate Pipeline** plus an optional **Post-Stage 5 Read-Only Applied Visual Study** extension:

```mermaid
flowchart LR
    S1["1. Curation &<br>Taste Interview"] ==>|"🛑 Gate 1<br>Lock Taste Contract<br>(or Skip if Brief-Only)"| S2["2. Surface-First Framing<br>& Prod Spec"]
    S2 ==>|"🛑 Gate 2<br>Lock Physics, Roster<br>& Wordmark Mode"| S3A["3A. Word-Map, 2D Drafts,<br>Peer Sheet & Blind Critic"]
    S3A ==>|"🛑 Gate 3A<br>Lock Core Symbol /<br>Wordmark (_locked_3a)"| S3B["3B. 16:9 Surface Boards<br>& Google Font Check"]
    S3B ==>|"🛑 Gate 3B<br>Select Board & Fonts"| S4["4. Master SVG &<br>Overlay IoU Receipt (>=85%)"]
    S4 ==>|"🛑 Gate 4<br>Approve Master Diff"| S5["5. SVG Suite, Fonts,<br>W3C Tokens & CVD/CMYK Proof"]
    S5 -.->|"Optional Post-Stage 5<br>SHA-256 Read-Only Seal"| S6["Applied Visual Studies<br>(1–3 Primary Refs → A–C Board)"]
```

### 15-Second Motion Showreel (`120 BPM` · `60fps 3x tmix` · `B&W + 50 Shades of Gray`)

<p align="center">
  <a href="docs/assets/brand-design-promo.mp4"><img src="docs/assets/brand-design-promo.gif" alt="Brand Design Workflow Kit 15-second 120BPM monochrome showreel" width="840"></a><br>
  <sub><a href="docs/assets/brand-design-promo.mp4"><b>Download 1080p 60fps Showreel (MP4)</b></a> · <a href="docs/assets/brand-design-promo.html"><b>Open Interactive Film <code>window.seek(t)</code> HTML</b></a> · <a href="https://quanglaam.github.io/brand-design-workflow-kit/demo/gallery.html"><b>Open SVG &amp; CVD Workbench</b></a></sub>
</p>

---

## Dynamic Mark Architectures, Dual Craft Branches & Blind-Critic Gate

Locked explicitly during the **Gate 1 Taste Interview** (citing `#ID`s from `moodboard.html` / `north_star_digest.md`, or chosen in Stage 2 Discovery if starting without images):

- **`wordmark_led`:** Concentrates Stage 3A exclusively on custom typographic character (`W1..W3`) with zero unrelated clip-art icons, deriving a paired `1:1` monogram/submark (`--submark-svg` → `_00_master_submark.svg` / `<g id="submark">`) strictly from the locked wordmark DNA for `1:1` avatars and `16×16px` favicons.
- **`combination`:** Runs completely decoupled **Track S (Symbol-Only, `0%` text)** and **Track W (Wordmark-Only, `0%` icons)** with clean cropped references (`stage_clean_refs.py`, `ImagePaths <= 3`).
- **`integrated`:** Crafts letter-integrated or container-glyph hybrids (`MORA`, `SUKU`, `Kiln`, `Brightdose` archetypes) and contrasts options cleanly at Stage 3A.

Supports both **Geometric / `ttf_derived`** (constructed grids + `font_to_svg_path.py` with `GPOS` kerning + `1,432`-logo empirical anchor caps + `--line-tol` straight `L` polygon fitting and `[bowed-bezier]` geometric edge auditing) and **Organic / `custom_bezier`** (*wabi-sabi* stoneware, scissor papercut, calligraphic ribbons traced via `trace_organic_svg.py` sub-pixel Marching Squares + Philip Schneider Cubic Bézier fitting).

- **Independent Blind-Critic Separation of Duties:** Read-only critic subagents evaluate Stage 3A (`_peer_taste_sheet*.png`), Stage 4 (`_gate4_concept_vs_master.png`), and Post-Stage 5 Visual Studies (`board_studies.png`) strictly against locked `BRIEF.md` Taste Contracts and rendered visuals—omitting generator rationale—returning `PASS | REVISE | REFUSE`.

---

## Master Skill Contents (`.agents/skills/brand-design/`)

### Craft Knowledge (`references/` — Progressive Stage Loading)
| File | Loaded At | Purpose |
| :--- | :--- | :--- |
| [`01_discovery_taste_and_mark_types.md`](./.agents/skills/brand-design/references/01_discovery_taste_and_mark_types.md) | Gate 1 / Stage 2 | Ref-Grounded Taste Interview (with Consent-Gated Supplemental Research Discipline: primary sources, `<= 2` search passes / `<= 4` pages, `1` design principle), Form Grammar vs. Subject Separation, Multi-Offering Neutrality, **5-Axis Taste Contract** & **8 Mark Types** matrix |
| [`02_exemplary_patterns_and_wit.md`](./.agents/skills/brand-design/references/02_exemplary_patterns_and_wit.md) | Stage 3A | Word-Mapping (`8–12` one-liners → Top `3`), Multi-Offering Neutrality & Local Cultural `1-Bit` Silhouette Read, and sector-balanced **Visual Wit** archetypes |
| [`03_form_typography_and_color_craft.md`](./.agents/skills/brand-design/references/03_form_typography_and_color_craft.md) | Stage 3A / 3B | **6-Point Micro-Form Grammar** (defeats stock clip-art & sausage script) + `1-bit` order of ops + **4 Type Ownership Levels** |
| [`04_surface_physics_and_peer_critique.md`](./.agents/skills/brand-design/references/04_surface_physics_and_peer_critique.md) | Stage 2 / Stage 3A | Physical (`40–48px` circle + `>=1.2mm` print gap) vs Digital (`16px` pixel-grid) framing, **10-Dimension Peer Critique Scorecard**, **Independent Blind-Critic Pass**, and Single-Track Client Revision Loop |
| [`05_optical_and_svg_production.md`](./.agents/skills/brand-design/references/05_optical_and_svg_production.md) | Stage 4 / Stage 5 | Anti-bone-effect squircle (`1.3r` / `0.6r`), 6 optical corrections, empirical anchor ceilings, exact Stage 4–5 CLI recipes (`W3C DTCG` tokens, `--check-cmyk`, `--cvd-strip`) |
| [`06_post_delivery_visual_studies.md`](./.agents/skills/brand-design/references/06_post_delivery_visual_studies.md) | Post-Stage 5 | Read-only Applied Visual Study / Daily Moodboard workflow: **4-Axis Formal Lever Matrix**, Copyright/Trade-Dress boundaries, **5-Dimension Rubric**, and ONE `A–C` creative-review board |

### Deterministic Scripts (`.agents/skills/brand-design/scripts/` + `scripts/`)
| Script | Responsibility |
| :--- | :--- |
| [`scripts/new_project.py`](./scripts/new_project.py) | Thin root wrapper mirroring `.agents/skills/brand-design/scripts/new_project.py` (scaffolds isolated `./projects/<slug>/` workspaces from [`templates/BRIEF.template.md`](./templates/BRIEF.template.md)) |
| [`scripts/gate_check.py`](./scripts/gate_check.py) | Thin root wrapper mirroring `.agents/skills/brand-design/scripts/gate_check.py` (enforces Hard-Gate preconditions `--stage 2\|3a\|3b\|4\|5\|study` and Taste/Roster/Concept/Delivery locks) |
| [`scripts/build_docs_demo.py`](./scripts/build_docs_demo.py) | Maintainer tool: rebuilds the GitHub Pages demo assets and `docs/images/cover.png`. Takes no flags and overwrites files in `docs/` as soon as it runs |
| [`ingest_refs.py`](./.agents/skills/brand-design/scripts/ingest_refs.py) | Source-agnostic importer: raw drops, Finder subfolders/prefixes, `NOTES.md`, legacy `eagle_source_map.json`, optional `--from-eagle <.library>`, URL/SHA-256 dedup, and `--strict-supplemental` primary-source provenance guard |
| [`build_moodboard.py`](./.agents/skills/brand-design/scripts/build_moodboard.py) | Lossless metadata merge, role-scoped `00_north_star/` buckets (with non-empty `palette_craft/` fallback), `aesthetic_lane` signals, `<150`-line digest, and interactive `moodboard.html` |
| [`stage_clean_refs.py`](./.agents/skills/brand-design/scripts/stage_clean_refs.py) | Crops clean mark-only / wordmark-only anchors, enforces `ImagePaths <= 3` batch hygiene, and composites deterministic Stage 3B 2D specimen panels (`--compose-3b-panel`) |
| [`build_peer_sheet.py`](./.agents/skills/brand-design/scripts/build_peer_sheet.py) | Builds deterministic Stage 3A **Peer Taste Sheet**: `5★` Hero Anchors beside drafts + Otsu `1-bit` positive/reversed + `40px` circle ink-spread or `16px` pixel survival |
| [`verify_google_fonts.py`](./.agents/skills/brand-design/scripts/verify_google_fonts.py) | Verifies required language subsets (`--brief` auto-inferred, e.g. `latin` or `vietnamese`) & static `glyf` TTF availability *before* Stage 3B proposals |
| [`font_to_svg_path.py`](./.agents/skills/brand-design/scripts/font_to_svg_path.py) | Zero-dependency TrueType + OpenType `GPOS` kerning extractor → pure-`<path>` glyph outlines |
| [`trace_organic_svg.py`](./.agents/skills/brand-design/scripts/trace_organic_svg.py) | Marching Squares + Philip Schneider Cubic Bézier (`C`) + `--line-tol` straight `L` polygon fitting + `evenodd` tracer + `--compose-lockup` (`stacked`, `horizontal`, or `wordmark_led` with paired `--submark-svg` → `_00_master_submark.svg`) |
| [`verify_svg_suite.py`](./.agents/skills/brand-design/scripts/verify_svg_suite.py) | AST & optical auditor (`--style geometric\|organic`, `[bowed-bezier]`, `--check-cmyk`), `gate4-diff` (Overlay `IoU %`, `--min-iou`, `--receipt` SHA-256 lock, `avatar40`/`favicon16`), luminance-aware `render-proof` (`--cvd-strip`), and `doctor` preflight |
| [`package_google_fonts.py`](./.agents/skills/brand-design/scripts/package_google_fonts.py) | Bundles offline `.ttf`, `OFL.txt`, `.woff2`, `fonts.css`, and client-ready `.zip` |
| [`export_brand_tokens.py`](./.agents/skills/brand-design/scripts/export_brand_tokens.py) | Emits Stage 5 W3C DTCG `tokens/brand-tokens.json`, `tokens/tokens.css`, and Google Labs `DESIGN.md` for downstream UI/Figma handoff |
| [`visual_study.py`](./.agents/skills/brand-design/scripts/visual_study.py) | Post-Stage 5 Read-Only Applied Visual Study engine: SHA-256 brand-kit integrity seal, search-budget & primary-source validator, trade-dress cloning guardrails, `A–C` board composer, `--critic-verdict` quality gate, `REPORT.md`, & `studies/history.json` dedup |

---

## Layout Design (Draft) (`.agents/skills/layout-design/`)

A seven-step guide for taking a client's text to a finished PDF plus an editable file, covering both clean typesetting and art direction (cut-out images, text that follows a shape, one big idea per spread). It has its own **4 approval points** and does not use the 5 gates, `BRIEF.md`, or `gate_check.py`; each job keeps its rules in `projects/<slug>/STYLE-RULES.md`.

| File | Purpose |
| :--- | :--- |
| [`SKILL.md`](./.agents/skills/layout-design/SKILL.md) | The seven steps, the approval points, and what must happen before "draft" is dropped |
| [`references/rules.md`](./.agents/skills/layout-design/references/rules.md) | Type, grid, and art-direction rules, each labelled approved, seen in practice, or assumed, with how it held up in the second job |
| [`references/checks.md`](./.agents/skills/layout-design/references/checks.md) | Checks for text, pages, and images before delivery |

**Examples:** [Lò Mây](./examples/lo-may-brochure/README.md) (Vietnamese), an 8-page A4 brochure for a fictional pottery workshop, with what was offered and chosen at each of the 4 approval points, the reading PDF, and an IDML file checked in Affinity. [Book chapter](./examples/chuong-sach/README.md) (Vietnamese), 12 pages on first-principles thinking: the layout comes from a real book job, while the text was written new for this repo.

<p align="center">
  <a href="./examples/lo-may-brochure/README.md"><img src="examples/lo-may-brochure/xem-truoc.png" alt="Lò Mây brochure: back cover, cover and three spreads" width="840"></a>
</p>

**Current limits:** the guide is written in Vietnamese and has been used on one A4 proposal and on the fictional brochure above. It has not been tried on a second client job, on press, or in InDesign. The scripts that built the proposal are not included; the ones in the example are specific to that brochure.

---

## Knowledge Packs (`knowledge/`)

[`knowledge/MAP.md`](./knowledge/MAP.md) (Vietnamese) routes each question to one guide.

| Pack | Covers |
| :--- | :--- |
| [`knowledge/brand-tokens-handoff/`](./knowledge/brand-tokens-handoff/) | W3C DTCG tokens, WCAG 2.2 contrast, colour-vision simulation |
| [`knowledge/prepress-print-and-typography/`](./knowledge/prepress-print-and-typography/) | CMYK ink and halftone limits, bleed and glue areas, signage scale, OpenType numerals, hyphenation |
| [`knowledge/visual-study-translation/`](./knowledge/visual-study-translation/) | Copyright, trade dress, translating a reference into formal direction |

`MAP.md` also lists an `editorial-layout` pack. It is distilled from copyrighted books, so it stays on the author's machine and those links do not open here.

---

## Quickstart & Cross-Runtime Installation

### 1. Install Dependencies, Preflight & Scaffold a Brand Workspace
```bash
git clone https://github.com/QuangLaam/brand-design-workflow-kit.git my-brand-studio
cd my-brand-studio
python3 -m pip install Pillow   # or: pip install -e .
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py doctor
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

### Cross-Runtime & Standalone Installation
Both plugin manifests point at `.agents/skills/`, so they include `layout-design` too. Only `CLAUDE.md` routes layout jobs to it automatically; in other runtimes, name `.agents/skills/layout-design/SKILL.md` in your prompt.

| Runtime | Entry / Manifest | Skill Path |
| :--- | :--- | :--- |
| **Google Antigravity / Cursor** | [`AGENTS.md`](./AGENTS.md) | [`.agents/skills/brand-design/`](./.agents/skills/brand-design/SKILL.md) |
| **Claude Code** | [`CLAUDE.md`](./CLAUDE.md) + [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json) | [`.agents/skills/brand-design/`](./.agents/skills/brand-design/SKILL.md) |
| **OpenAI Codex** | [`AGENTS.md`](./AGENTS.md) + [`.codex-plugin/plugin.json`](./.codex-plugin/plugin.json) | [`.agents/skills/brand-design/`](./.agents/skills/brand-design/SKILL.md) |
| **Standalone Skill Copy** | Copy `.agents/skills/brand-design/` into any project's skills folder | Bundles `templates/BRIEF.template.md`, `scripts/{new_project,gate_check}.py`, & co-located `scripts/tests/` |

---

## Post-Stage 5 Extension — Read-Only Applied Visual Studies (`visual_study.py`)

Once a brand's Stage 5 deliverables are signed off, run bounded category visual research (`1–3` verified primary brand/studio references) to explore campaign, packaging, photography, or editorial art direction **without mutating `BRIEF.md` or `deliverables/`**:

```bash
python3 scripts/gate_check.py projects/acme --stage study
python3 .agents/skills/brand-design/scripts/visual_study.py context projects/acme --category "packaging & editorial"
python3 .agents/skills/brand-design/scripts/visual_study.py validate-refs <study_dir>/references.json --project projects/acme
python3 .agents/skills/brand-design/scripts/visual_study.py compose-board --panels ... --refs <study_dir>/references.json --brand "Acme" --out <study_dir>/board_studies.png
python3 .agents/skills/brand-design/scripts/visual_study.py finalize <study_dir> --project projects/acme --recommend C --critic-verdict PASS --rationale "..."
```

- **SHA-256 Read-Only Seal:** `context` hashes `BRIEF.md` and every file under `deliverables/`; `finalize` aborts non-zero if any canonical file changed.
- **Research & Legal Boundaries:** Caps discovery at `<= 2` search passes and `<= 4` primary pages, blocks stock/aggregator domains (`pinterest.*`, `shutterstock.*`, `freepik.*`, etc.), enforces visually inspected images + history deduplication, and translates **transferable formal levers** (composition, lighting geometry, crop, material physics) while blocking copyright/trade-dress cloning—backed by [`knowledge/visual-study-translation/`](./knowledge/visual-study-translation/) and [`knowledge/brand-tokens-handoff/`](./knowledge/brand-tokens-handoff/).

---

## Repository Structure

```text
.
├── README.md
├── AGENTS.md                                              # Hard-Gate routing, Taste Contract & Turn-Boundary rules
├── CLAUDE.md                                              # Claude Code entry point (imports AGENTS.md)
├── CONTRIBUTING.md, LICENSE, NOTICE
├── .claude/skills/{brand-design,layout-design}            # Symlinks → .agents/skills/
├── .github/                                               # CI workflow, issue & PR templates
├── pyproject.toml                                         # Python 3.10+ & Pillow package metadata
├── .claude-plugin/plugin.json                             # Claude Code plugin manifest
├── .codex-plugin/plugin.json                              # OpenAI Codex plugin manifest
├── templates/
│   └── BRIEF.template.md                                  # Project brief template with 5-Gate Ledger & Taste Contract
├── scripts/
│   ├── new_project.py                                     # Thin root wrapper → skill scripts/new_project.py
│   ├── build_docs_demo.py                                 # Rebuilds docs/ demo assets (maintainers)
│   └── gate_check.py                                      # Thin root wrapper → skill scripts/gate_check.py
├── .agents/
│   └── skills/
│       ├── brand-design/                                  # Self-contained Unified Master Skill
│       │   ├── SKILL.md                                   # Includes Runtime Capability Mapping table
│       │   ├── templates/BRIEF.template.md                # Bundled brief template for standalone installs
│       │   ├── references/01..06_*.md                     # Progressive-loaded Art Direction, Production & Visual Study guides
│       │   └── scripts/                                   # 13 stdlib + Pillow tools + co-located tests/
│       └── layout-design/                                 # Draft: multi-page document layout (no scripts yet)
│           ├── SKILL.md
│           └── references/{rules,checks}.md
├── docs/                                                  # GitHub Pages site, SVG workbench & showreel
├── knowledge/
│   ├── MAP.md                                             # Routes each question to one guide
│   ├── brand-tokens-handoff/                              # Ontology-first W3C DTCG, WCAG 2.2 & Machado CVD knowledge pack
│   ├── prepress-print-and-typography/                     # Ontology-first CMYK, bleed, signage & OpenType pack
│   └── visual-study-translation/                          # Ontology-first Copyright, Trade-Dress & Formal Lever translation pack
├── examples/
│   ├── design-os-games/                                   # End-to-end 5-Stage, 5-Gate DESIGN:OS Games case study
│   ├── kestrel-demo/                                      # Tracked anonymized Stage 1→5 demo fixture for CI & users
│   ├── lo-may-brochure/                                   # layout-design example: fictional 8-page brochure (PDF, IDML, approval history)
│   └── chuong-sach/                                       # layout-design example: 12-page book chapter with newly written text (PDF, IDML)
├── tests/
│   └── test_*.py                                          # Automated kit, tokens, wordmark, visual-study, packaging & README-sync suites
└── projects/                                              # Git-ignored per-project workspaces
    └── <slug>/                                            # Brand project shown; layout jobs keep STYLE-RULES.md instead of BRIEF.md
        ├── BRIEF.md                                       # Single source of truth across chat sessions
        ├── references/                                    # raw/, 00_north_star/, 05_surface_benchmarks/, moodboard.html
        ├── concepts/                                      # drafts_*/, _locked_3a/, _peer_taste_sheet*.png, boards, _gate4_receipt.json, archived _00_master_*.svg
        ├── deliverables/                                  # Clean client/dev handoff (README.md, DESIGN.md, logo-svg/, fonts/, tokens/)
        └── studies/                                       # Optional Post-Stage 5 read-only Applied Visual Studies (history.json + A-C boards)
```

---

## Public Case Study & CI Demo Fixture

- **Full End-to-End Case Study — [**DESIGN:OS Games**](./examples/design-os-games/README.md) (`examples/design-os-games/`):** Reference curation, decoupled Stage 3A peer taste sheets, bilingual EN/VI Google Fonts verification, Gate 4 Overlay IoU diffing (`94.0%`, `22` symbol anchors), and `9/9` pure-`<path>` SVGs passing `--style geometric --strict-warn` with `0` warnings plus W3C DTCG tokens.
- **Anonymized CI Fixture — [`examples/kestrel-demo/`](./examples/kestrel-demo/BRIEF.md):** Tracked Stage 1→5 reference project verified continuously in GitHub Actions CI (`gate_check.py --stage 5`, `verify_svg_suite.py audit --strict-warn`, and `render-proof`).
- **Layout Example (Vietnamese) — [`examples/lo-may-brochure/`](./examples/lo-may-brochure/README.md):** Fictional 8-page brochure made with the draft `layout-design` skill: approval history, reading PDF, IDML, and its build scripts (these also need PyMuPDF and Google Chrome on macOS; not run in CI).
- **Layout Example (Vietnamese) — [`examples/chuong-sach/`](./examples/chuong-sach/README.md):** 12-page book chapter on first-principles thinking, with newly written text and self-made 3D images: reading PDF, IDML, and its build scripts (same extra requirements; not run in CI).

---

## Testing, Contributing & License

Run the rasterizer preflight and full automated verification suites (zero external Python dependencies beyond Python 3 stdlib + `Pillow`):

```bash
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py doctor
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s .agents/skills/brand-design/scripts/tests -v
```

- **Open Source License:** Released freely for personal and commercial use under the [**MIT License**](./LICENSE).
- **Contribute:** Pull Requests, new surface physics benchmarks, and craft improvements are welcome — see [**CONTRIBUTING.md**](./CONTRIBUTING.md).
- **Community:** Ask questions or share showcase outputs in [**GitHub Discussions**](https://github.com/QuangLaam/brand-design-workflow-kit/discussions) or report bugs via [**Issues**](https://github.com/QuangLaam/brand-design-workflow-kit/issues).

*Acknowledgments:* Universal logo principles, 8 mark-type frameworks, empirical complexity benchmarks (`1,432`-logo dataset statistics), and 10-dimension peer critique checklists distilled and adapted under MIT License from [`kaankiziltug/logo-design-skill`](https://github.com/kaankiziltug/logo-design-skill), fused with this kit's original **Surface-First Physics**, **Ref-Grounded User Taste Contract**, **Organic Cubic Bézier Tracing**, and **Multilingual Google Fonts Verification**.
