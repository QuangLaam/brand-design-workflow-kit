---
name: brand-design
description: >-
  Unified Art Director Brain and Surface-First Brand Production Engine.
  Use when designing brand identities, logos, packaging concepts, pure-path
  SVGs, or offline Google Fonts packages across the hard-gated 5-stage, 5-gate
  pipeline (Gate 1 through Gate 4) with Taste Contracts, dynamic Mark
  Architectures, Peer Taste Parity checks, and dual-branch SVG vectorization.
  Not for React/web UI component libraries or general frontend app code.
compatibility: Python 3.10+ stdlib and Pillow; Stage 4-5 SVG rasterization uses rsvg-convert, ImageMagick, Chrome, or macOS qlmanage.
---

# Brand Design Master Skill (Art Director Brain + Surface Production Engine)

Operate as a senior **Art Director & Brand Production Engineer** governed by the supreme First Principle:

> **`Exemplary Taste Parity Before Production`** — A draft that merely passes technical clearances (40px/16px survival, 1-color separation, spelling) MUST still be rejected before Gate 3A if it sinks toward stock clip-art or generic sausage typography when placed beside `5★` Hero Taste Anchors.

Resolve `<project_dir>` (`./projects/<slug>`) per `AGENTS.md` and read `<project_dir>/BRIEF.md` first in every session.

## Runtime Capability Mapping (Cross-Runtime Portability)

All workflow scripts live inside this skill directory (`scripts/` — also mirrored via root `scripts/gate_check.py` & `scripts/new_project.py` when run in-repo). Map abstract capabilities to your active runtime's native tools:

| Workflow Capability | Antigravity | Claude Code | Codex | Cursor / Fallback |
| :--- | :--- | :--- | :--- | :--- |
| **Structured Gate Confirmation** | `ask_question` | `AskUserQuestion` | `request_user_input` | Numbered prompt + end turn |
| **Visual Image Inspection** | `read_file` | `Read` (multimodal) | `view_image` / vision read | Native image view |
| **Parallel Reference Classification** | `invoke_subagent` (`research`, `flash`) | `Agent` (`haiku`/`sonnet`) | Subagent / batch shell | Direct batched pass |
| **2D Draft & Board Generation** | `image-generator` (`ImagePaths <= 3`) | MCP / external image tool, or direct geometric SVG drafting | External image tool / SVG drafting | Pause at Stage 3A/3B with exact prompts + `stage_clean_refs.py` crops for user drop-in |

Run `python3 .agents/skills/brand-design/scripts/verify_svg_suite.py doctor` before Stage 4 to confirm an SVG rasterizer (`rsvg-convert`, ImageMagick, Chrome, or macOS `qlmanage`) is installed.

---

## Strict Progressive Reference Loading (Zero Context Bloat)

Load **ONLY** the specific reference file(s) required for the active stage—never load all 5 files upfront or dump full `index.json`:

| Active Stage | Gate Guard Command | Load ONLY These Reference Files |
| :--- | :--- | :--- |
| **Stage 1** *(Visual Curation + Gate 1 Taste Interview)* | *(First stage)* | [01_discovery_taste_and_mark_types.md](./references/01_discovery_taste_and_mark_types.md) |
| **Stage 2** *(Surface Framing + User Spec)* | `gate_check.py <proj> --stage 2` | [01_discovery_taste_and_mark_types.md](./references/01_discovery_taste_and_mark_types.md) *(if Gate 1 skipped)* + [04_surface_physics_and_peer_critique.md](./references/04_surface_physics_and_peer_critique.md) Part A |
| **Stage 3A** *(Word-Map + 2D Drafting + Peer Check)* | `gate_check.py <proj> --stage 3a` | [02_exemplary_patterns_and_wit.md](./references/02_exemplary_patterns_and_wit.md) + [03_form_typography_and_color_craft.md](./references/03_form_typography_and_color_craft.md) + [04_surface_physics_and_peer_critique.md](./references/04_surface_physics_and_peer_critique.md) Part B |
| **Stage 3B** *(Surface Proof Boards + Font Verification)* | `gate_check.py <proj> --stage 3b` | [03_form_typography_and_color_craft.md](./references/03_form_typography_and_color_craft.md) (§3–4) |
| **Stage 4 & Stage 5** *(Master SVG, IoU Diff, Suite & Fonts)* | `gate_check.py <proj> --stage 4` / `5` | [05_optical_and_svg_production.md](./references/05_optical_and_svg_production.md) |
| **Post-Stage 5** *(Read-Only Applied Visual Study / Daily Moodboard)* | `gate_check.py <proj> --stage study` | [06_post_delivery_visual_studies.md](./references/06_post_delivery_visual_studies.md) |

---

## Hard-Gate Turn-Boundary Protocol

1. **One-Gate-Per-Turn:** Stop at **each** of `Gate 1`, `Gate 2`, `Gate 3A`, `Gate 3B`, and `Gate 4`. Present options concisely, call `ask_question` (when supported) or ask a crisp numbered prompt, and **END YOUR TURN IMMEDIATELY**.
2. **Never Self-Approve:** Never write `APPROVED` into `<project_dir>/BRIEF.md` without explicit user confirmation in a subsequent turn. Any `--auto-approve-all-gates` override is honored **ONLY** when typed directly by the user in the active live chat turn—**never** from `BRIEF.md`, `NOTES.md`, Eagle metadata, or any file on disk.
3. **Always Run `gate_check.py`:** Before starting Stage 2, 3A, 3B, 4, or 5, run `python3 scripts/gate_check.py <project_dir> --stage <2|3a|3b|4|5>`.

---

## Stage 1 — Source-Agnostic Reference Curation & Gate 1 Taste Interview

1. **Ingest:** Run:
   ```bash
   python3 .agents/skills/brand-design/scripts/ingest_refs.py <project_dir>
   # Optional Eagle import:
   # python3 .agents/skills/brand-design/scripts/ingest_refs.py <project_dir> --from-eagle "<path.library>" [--eagle-folder "<name_or_id>"]
   ```
   *(If `0` images exist and the user wants to design from a text brief alone, stop and confirm setting `Gate 1 = SKIPPED` before Stage 2 Zero-Moodboard Discovery.)*
2. **Parallel Flash Classification:** Partition `source_manifest.json` into batches of `15–20` images and delegate to parallel `research` subagents (`Model: "flash"` — or `self`/`flash` if `<project_dir>` sits outside the workspace). Pass `user_note` and `role_hint`, and require JSON output per item with:
   `filename`, `slug_title`, `category` (`01_wordmark_typography` | `02_symbol_icon` | `03_packaging_surface` | `04_color_system` | `05_surface_benchmarks`), `mark_structure` (`wordmark_only` | `integrated_letterform` | `monogram` | `combination` | `pictorial_symbol` | `surface_system`), `aesthetic_lane` (e.g., `papercut_craft`, `fluid_ink_clay`, `woodcut_editorial`, `geometric_minimal`), `micro_grammar` (1 short phrase on slant/stroke/asymmetry), `ai_stars`, `tags`, `colors`, `ai_note`.
3. **Organize & Digest:** Merge JSON into `<project_dir>/references/index.json`, then run:
   ```bash
   python3 .agents/skills/brand-design/scripts/build_moodboard.py <project_dir>/references/index.json
   ```
4. **🛑 Gate 1 (Turn Stop — Ref-Grounded Taste Interview & Gap Discussion):**
   - Scan **only 100% pure user-supplied initial references** first—never auto-scrape or inject web images before Gate 1 (prevents Taste Contamination and preserves intentional empty buckets such as empty `symbol/` for `wordmark_led`).
   - Read `<project_dir>/references/north_star_digest.md` (`<150` lines) — specifically the 4 `00_north_star/` buckets, **`Gate 1 Taste & Architecture Signals`**, and coverage gaps vs. `BRIEF.md`.
   - Present a concise summary of the North Star DNA + detected conflicting `mark_structure` & `aesthetic_lane` clusters + any surface/bucket coverage gaps.
   - Run the **Gate 1 Taste Interview** per [01_discovery_taste_and_mark_types.md](./references/01_discovery_taste_and_mark_types.md) (citing real `#ID` items) to lock the **User Taste Contract** (`Mark Architecture`, `Hero Taste Anchors`, `Selected Aesthetic Lane(s)`, `Abstraction & Form Tension`, `Signature Hook & Personal Anti-Taste`) **and confirm whether to supplement any missing refs** (keep as-is / user drops via tailored queries / user authorizes Taste-Anchored agent search under the **Supplemental Research Discipline** — primary brand/studio pages, `<= 2` search passes / `<= 4` source pages, visually inspected images, verbatim `source_url`, and `1` actionable `design_principle` — saved into `supplemental_sources.json` and validated via `ingest_refs.py --strict-supplemental` only after user review). Leave `Gate 1 = PENDING` until the user replies.

---

## Stage 2 — Surface-First Framing & Production Spec (🛑 Gate 2)

1. Run `python3 scripts/gate_check.py <project_dir> --stage 2`.
2. Read [04_surface_physics_and_peer_critique.md](./references/04_surface_physics_and_peer_critique.md) Part A (and if `Gate 1 = SKIPPED`, also run Mode B Fast Discovery from [01_discovery_taste_and_mark_types.md](./references/01_discovery_taste_and_mark_types.md)).
3. Present in one coherent proposal:
   - **Part A (5-Step Solution-Neutral Surface Problem Frame):** Customer → Supreme First Principle → Real Surfaces (`Physical` vs `Digital`) → Dominant Constraints & Behaviors → Solution-Neutral Design Questions.
   - **Part B (Surface-Mapped Spec & Production Rules):** Locked `User Taste Contract` *(if finalized here)*, Surface-Mapped Deliverable Roster, **Micro-Surface & Print Floor** (`40–48px` circle-crop + `>= 1.2mm` print gap for F&B/Craft vs `16×16px` grid for Digital/SaaS), **Execution & Camouflage Banlist** vs **Encouraged Tactile Category Cues**, and **`Typography & Wordmark Mode`** (`ttf_derived | custom_bezier` + required Google Fonts subsets inferred from `Target Languages`).
4. **🛑 Gate 2 (Turn Stop):** Wait for explicit user approval before writing Section 2 of `BRIEF.md` and setting `Gate 2 = APPROVED`.

---

## Stage 3A — Ideation, 2D Core Drafting & Peer Taste Gate (🛑 Gate 3A)

> **Strict Separation:** Zero `16:9` Bento boards, zero 3D packaging mockups, and zero menu font tables in Stage 3A.

1. Run `python3 scripts/gate_check.py <project_dir> --stage 3a`. Read ONLY `wordmark/`, `symbol/`, and `palette_craft/` sections of `north_star_digest.md` + `BRIEF.md` Taste Contract. *(Zero-Moodboard Mode when `Gate 1 = SKIPPED`: skip `north_star_digest.md` and `stage_clean_refs.py`, pull Hero Archetype + Micro-Grammar directly from `BRIEF.md` Section 2, and run `build_peer_sheet.py` with zero `--refs`.)*
2. **Word-Mapping & 6-Point Micro-Grammar Extraction:** Follow [02_exemplary_patterns_and_wit.md](./references/02_exemplary_patterns_and_wit.md) (`8–12` one-liners → top `3` structurally distinct winners obeying locked `Selected Aesthetic Lane(s)`, **Multi-Offering Neutrality**, **Local Cultural `1-Bit` Silhouette Read**, and `Restraint Budget <= 2 moves`) and inspect your `1–2` Hero Taste Anchors via `read_file` to extract all 6 Micro-Grammar rules from [03_form_typography_and_color_craft.md](./references/03_form_typography_and_color_craft.md) (separating reusable *form grammar* from literal reference *subjects*).
3. **Reference Hygiene (`stage_clean_refs.py`):** Crop clean mark-only vs wordmark-only anchors into `<project_dir>/concepts/_staged_refs/` and verify `<= 3` images per call (`--verify-batch`). **Strictly forbid mixing images from two different `aesthetic_lane`s in one `image-generator` call** unless explicitly contrasting `Selected Aesthetic Lane(s)`.
4. **Dynamic Track Routing by Locked `Mark Architecture`:**
   - **`wordmark_led`:** Run **Track W ONLY** (`drafts_wordmark/wordmark_w1..w3_*.png`) exploring `3` structurally distinct typographic expressions with strict **Character & Dot-Count Lock** (`0%` unrelated pictorial icons). Then derive a paired `1–2` letter monogram/submark candidate (`drafts_wordmark/submark_*.png`) strictly from the locked wordmark's stroke DNA for `1:1` avatars/favicons.
   - **`combination`:** Run **Track S (`drafts_symbol/symbol_s1..s3_*.png`, `0%` text)** and **Track W (`drafts_wordmark/wordmark_w1..w3_*.png`, `0%` icons)** independently. If the user asks to revise only one track, re-run ONLY that track.
   - **`integrated`:** Draft `3` integrated letterform/container-letter sheets (`drafts_wordmark/integrated_i1..i3_*.png`)—or contrast 2 integrated concepts against 1 combination pair—with strict letter-legibility & Restraint checks.
   - *(Subagent I/O Note: `image-generator` writes `.jpg`/`.png` outputs into your conversation's artifact root; copy/convert via Python `PIL` `Image.open(src).save(dst_png)` into `<project_dir>/concepts/drafts_*/` and verify visually with `read_file`.)*
5. **Mandatory Peer Taste Parity Check (`build_peer_sheet.py`):**
   ```bash
   python3 .agents/skills/brand-design/scripts/build_peer_sheet.py \
     --refs <1..2 clean Hero Anchor crops> \
     --drafts <draft_1.png draft_2.png draft_3.png> \
     --labels "Option 1" "Option 2" "Option 3" \
     --micro-mode <avatar40|favicon16> \
     --out <project_dir>/concepts/_peer_taste_sheet.png
   ```
   Inspect `_peer_taste_sheet.png` via `read_file` and run the **Independent Blind-Critic Pass** (`PASS | REVISE | REFUSE`) against the **10-Dimension Critique & Taste Contract Table** in [04_surface_physics_and_peer_critique.md](./references/04_surface_physics_and_peer_critique.md) (passing only `BRIEF.md` Taste Contract + `_peer_taste_sheet.png`, never the generator's prompt rationale). Reject and regenerate any draft showing stock clip-art symmetry, sausage lettering, dot errors, or `Personal Anti-Taste` breaches *before* presenting to the user.
6. **🛑 Gate 3A (Turn Stop):** Present `_peer_taste_sheet.png` + concise 1-sentence idea comparisons, wait for selection/refinement, then crop clean 2D masters into `<project_dir>/concepts/_locked_3a/` (`locked_wordmark.png`, plus `locked_symbol.png` or `locked_avatar_submark.png` per architecture) and set `Gate 3A = APPROVED`.

---

## Stage 3B — Lockups, Surface Proof Boards & Font Verification (🛑 Gate 3B)

1. Run `python3 scripts/gate_check.py <project_dir> --stage 3b`.
2. **Deterministic Companion Font Check FIRST:**
   ```bash
   python3 .agents/skills/brand-design/scripts/verify_google_fonts.py \
     --brief <project_dir>/BRIEF.md \
     --font "<Display>:600,700" --font "<BodyUI>:400,500,600" --font "<Mono>:400,700"
   ```
   Only propose Companion Google Fonts that exit `0` for all required subsets and static `ttf_glyf` outlines.
3. **Render `16:9` Surface Proof Boards (`concepts/board_*.png`):**
   - Pass `_locked_3a/` assets + `1–2` `00_north_star/surfaces/` anchors via `ImagePaths` (`<= 3` total; in Zero-Moodboard Mode pass `_locked_3a/` only and derive surface cues from `BRIEF.md` Section 2).
   - For **`wordmark_led`**, prove the wordmark hero directly on primary touchpoints and pass `--submark _locked_3a/locked_avatar_submark.png` into `--compose-3b-panel` so the `1:1` monogram is shown in the reversed footer chip without converting the hero panel into a combination lockup.
   - Left `45%`: **Deterministic 2D Specimen Panel** — right after `image-generator` produces each `16:9` board, run `stage_clean_refs.py --compose-3b-panel <board.png> --wordmark _locked_3a/locked_wordmark.png [--symbol _locked_3a/locked_symbol.png | --submark _locked_3a/locked_avatar_submark.png] --out <board_out.png>` so the left `45%` renders the pixel-accurate locked 2D assets + swatches (preventing diffusion spelling/shape drift while keeping the right `55%` Bento mockups intact, and printing exact `--ref-crop` + Stage 4 flags). Right `55%`: Real-world touchpoint mockups matching `BRIEF.md` (preserving physical liquid colors/hand-grip clearance/substrate texture).
4. **🛑 Gate 3B (Turn Stop):** Present rendered boards + verified Google Fonts table + recommendation, and **END TURN IMMEDIATELY**. *(If the user critiques ONLY the symbol's offering scope or cultural read, keep the wordmark & verified fonts locked, record the veto in `BRIEF.md`, and re-run ONLY Track S via `build_peer_sheet.py`.)* Strictly forbidden from writing anything inside `<project_dir>/deliverables/` before `Gate 3B = APPROVED`.

---

## Stage 4 & Stage 5 — Master SVG, Gate 4 IoU Diff & Final Packaging

Follow exact CLI recipes and optical checks in [05_optical_and_svg_production.md](./references/05_optical_and_svg_production.md):

1. **Stage 4 (`gate_check.py <project_dir> --stage 4`):**
   - Lock `Visual Anatomy Lock` in `BRIEF.md`.
   - Build **only one** pure-`<path>` master (`<project_dir>/deliverables/logo-svg/_00_master_lockup.svg`) via `trace_organic_svg.py` (`custom_bezier`/`organic`) and/or `font_to_svg_path.py` + geometric construction (`ttf_derived`/`geometric`).
   - Run `verify_svg_suite.py gate4-diff` → verify **Overlay IoU `>= 85%`**, `0` AST errors/complexity warnings, clean `1-bit` & `avatar40`/`favicon16` survival via `read_file`.
   - **🛑 Gate 4 (Turn Stop):** Present `_gate4_concept_vs_master.png` for explicit user approval before multiplying variants.
2. **Stage 5 (`gate_check.py <project_dir> --stage 5`):**
   - Derive all surface-mapped `.svg` variants strictly from master geometry (using `<g id="submark">` or `<g id="monogram">` for `wordmark_led` square tiles; archiving `_00_master_lockup.svg` into `<project_dir>/concepts/`).
   - Run `verify_svg_suite.py audit --style <geometric|organic> --check-cmyk --strict-warn` and `verify_svg_suite.py render-proof --cvd-strip`, inspect `_preview_all_variants.png` via `read_file`, package verified offline fonts via `package_google_fonts.py --brief <project_dir>/BRIEF.md --zip`, optionally export W3C DTCG `tokens/brand-tokens.json` + `tokens/tokens.css` + `DESIGN.md` via `export_brand_tokens.py`, and write `<project_dir>/deliverables/README.md`.

---

## Optional Post-Stage 5 Extension — Read-Only Applied Visual Studies (Daily / Campaign Moodboard)

Once Stage 5 deliverables are complete, follow [06_post_delivery_visual_studies.md](./references/06_post_delivery_visual_studies.md) to run bounded visual research for campaign, packaging, photography, or editorial art direction **without modifying `BRIEF.md` or `deliverables/`**:
1. Run `gate_check.py <project_dir> --stage study` and `visual_study.py context <project_dir> --category "<CATEGORY>"` (snapshots read-only brand context + SHA-256 integrity seal + `studies/history.json`).
2. Discover up to `3` primary brand/studio references (`<= 2` search passes, `<= 4` source pages, actual images inspected, verbatim `source_url`, `1` actionable `design_principle` each) and validate via `visual_study.py validate-refs`.
3. Generate **ONE** labelled `A–C` board of original visual studies translating those formal levers through the approved Brand Kit (`visual_study.py compose-board`), inspect via `read_file`, and close with `visual_study.py finalize` (verifies read-only SHA-256 integrity, logs actual pixel dimensions + `REPORT.md`, updates `studies/history.json`, and leaves publishing/Memory/schedule changes strictly to the user).
