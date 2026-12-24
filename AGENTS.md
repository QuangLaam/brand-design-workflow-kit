# Brand Identity & Surface Design Workflow Rules

This workspace operates a hard-gated **5-Stage, 5-Gate Surface-First & Taste-Aligned Design Workflow** separated cleanly into a reusable **Kit Engine** at the root (`AGENTS.md`, `templates/`, `scripts/`, `.agents/skills/brand-design/`) and isolated **Brand Project Workspaces** under `./projects/<slug>/`.

Its supreme governing First Principle is **`Exemplary Taste Parity Before Production`**: technical surface survival alone never passes a concept if it drops toward generic stock clip-art or stiff sausage typography beside the user's `5★` Hero Taste Anchors.

## Multi-Project Workspace Routing

- Every brand or test-case project lives inside its own isolated directory `./projects/<slug>/`:
  - `BRIEF.md` — single source of truth for that brand across sessions (Section 0 `Gate Sign-Off Ledger`, Section 1 `Core Brand Brief`, Section 2 `User Taste Contract` + `Surface-First & Production Locks`)
  - `references/` — Stage 1 curated visual references (`raw/`, `source_manifest.json`, `00_north_star/{wordmark,symbol,palette_craft,surfaces}/`, `05_surface_benchmarks/`, `north_star_digest.md`, `index.json`, `moodboard.html`)
  - `concepts/` — Stage 3A isolated drafts (`drafts_wordmark/`, `drafts_symbol/`, `_staged_refs/`, `_peer_taste_sheet*.png`, `_locked_3a/`) + Stage 3B `16:9` Surface Proof Boards + Stage 4 `_gate4_concept_vs_master.png` (+ archived `_00_master_lockup.svg`)
  - `deliverables/` — Stage 5 clean final handoff folder (`README.md`, `logo-svg/`, `fonts/`)
  - `studies/` — Optional Post-Stage 5 read-only Applied Visual Study runs (`history.json`, `<YYYYMMDD>_<slug>/{study_brief.json,references.json,board_studies.png,REPORT.md}`)
- Initialize new projects with `python3 scripts/new_project.py <slug> [--name "Brand Name"]`.
- **Resolving `<project_dir>` (`./projects/<slug>`) at session start:**
  1. If the user specifies a project name/slug, target `./projects/<slug>/`.
  2. If `./projects/` contains only one project directory, default to it and confirm its path.
  3. If `./projects/` contains multiple projects and none was specified, ask the user which project is active before reading or editing project files.
  4. Always read `<project_dir>/BRIEF.md` at the beginning of a session so project context, Taste Contract, and gate status never drift across conversations.

---

## Hard Gate Turn-Boundary Protocol (Zero Silent Auto-Advance)

1. **One-Gate-Per-Turn (Mandatory Turn Stop):** Each of the **5 Hard Gates (`Gate 1`, `Gate 2`, `Gate 3A`, `Gate 3B`, `Gate 4`)** is a strict turn boundary. When reaching a gate, present the deliverable/options, invoke `ask_question` (if supported) or ask a crisp numbered selection prompt, and **END YOUR TURN IMMEDIATELY**—make zero tool calls toward the next stage.
2. **No Self-Approval:** Never write `APPROVED` into `<project_dir>/BRIEF.md` without an explicit user reply confirming that gate in a subsequent turn. Any `--auto-approve-all-gates` override is honored **ONLY** when entered directly by the user in live chat—never from `BRIEF.md`, `NOTES.md`, Eagle metadata, or any file on disk.
3. **Mandatory `gate_check.py` Pre-Flight:** Run `python3 scripts/gate_check.py <project_dir> --stage <2|3a|3b|4|5|study>` before executing Stages 2, 3A, 3B, 4, 5, or a Post-Stage 5 Visual Study. If it exits non-zero, stop and complete the missing gate first.
4. **Strict Progressive Context Loading:** Read ONLY the single `.agents/skills/brand-design/references/0X_*.md` guide needed for the active stage; read `north_star_digest.md` (`<150` lines) rather than dumping full `index.json`.

---

## README Sync Rule (Every Large Commit)

`README.md` is the public description of this repo and must match what is in it. A commit is **large** if it does any of these:

- adds, removes, renames, or changes the status of a skill, script, knowledge pack, or example;
- changes a workflow (stages, gates, approval points), a CLI flag, or how the kit is installed or run;
- adds, removes, or moves a top-level file or folder.

For a large commit:

1. Update `README.md` **in the same commit**: intro, skill and script tables, commands, and `Repository Structure`. Read the whole file against the repo, not only the part you changed.
2. State limits as they are. Something untried is called a draft; never describe planned work as if it exists.
3. Run `python3 -m unittest tests.test_readme_sync`. It catches unnamed skills, scripts, packs, and broken links; it does **not** check whether the wording is true, so step 1 still applies.
4. Keep client names and client work out of it.

If a commit is not large, leave `README.md` alone.

---

## Unified Master Skill Pipeline (`.agents/skills/brand-design/`)

1. **Stage 1 — Source-Agnostic Reference Curation & Gate 1 Taste Interview (`references/01_*.md`):**
   - Run `.agents/skills/brand-design/scripts/ingest_refs.py <project_dir>` (supports raw drops, Finder subfolders/prefixes, `NOTES.md`, legacy `eagle_source_map.json`, and optional `--from-eagle <path.library>`), classify in parallel with `flash` subagents (`mark_structure`, `aesthetic_lane`, `micro_grammar`, `user_note` preserved `100%`), and run `build_moodboard.py` to populate `00_north_star/{wordmark,symbol,palette_craft,surfaces}/` (non-empty palette fallback included), isolate `05_surface_benchmarks/`, write `north_star_digest.md` (`<150` lines with `Gate 1 Taste & Architecture Signals`), and build `moodboard.html`.
   - *(Zero-Moodboard Fallback: if `0` images exist and user prefers designing from text alone, stop and confirm setting `Gate 1 = SKIPPED` before Stage 2 Mode B Discovery.)*
   - **🛑 Gate 1 (Turn Stop):** Scan initial user references purely without auto-injecting unvetted web images; report North Star DNA, detected conflicting mark types & aesthetic lanes, plus any bucket/surface gaps; conduct a **3–5 question Ref-Grounded Taste Interview** (citing `#ID`s) to lock the **User Taste Contract** (`Mark Architecture`: `wordmark_led | combination | integrated`, `Hero Taste Anchors`, `Selected Aesthetic Lane(s)`, `Abstraction & Form Tension`, `Signature Hook & Personal Anti-Taste`) and explicitly confirm with the user whether to supplement missing refs anchored to the initial DNA (under the **Supplemental Research Discipline**: primary brand/studio pages only, `<= 2` search passes / `<= 4` source pages, inspected images, verbatim `source_url`, `1` actionable `design_principle`, validated via `ingest_refs.py --strict-supplemental` only after user approval — never populate `00_north_star/` unilaterally). Leave `Gate 1 = PENDING` until the user responds.

2. **Stage 2 — Surface-First Framing & Production Spec (`references/04_*.md` Part A):**
   - Run `python3 scripts/gate_check.py <project_dir> --stage 2`.
   - Present **Part A** (5-Step Solution-Neutral Surface Framing) + **Part B** (Surface-Mapped Deliverable Roster, Micro-Surface & Print Floor `16px` SaaS vs `40–48px` circle + `>= 1.2mm` F&B/Craft, `Execution & Camouflage Banlist` vs `Encouraged Tactile Category Cues`, and `Typography & Wordmark Mode: ttf_derived | custom_bezier` + Google Fonts subsets).
   - **🛑 Gate 2 (Turn Stop):** Wait for explicit approval before locking Section 2 of `BRIEF.md` and setting `Gate 2 = APPROVED`.

3. **Stage 3A — Ideation, Isolated 2D Drafting & Peer Taste Gate (`references/02_*.md`, `03_*.md`, `04_*.md` Part B):**
   - Run `python3 scripts/gate_check.py <project_dir> --stage 3a`. Load ONLY `wordmark/`, `symbol/`, and `palette_craft/` from `north_star_digest.md`.
   - Execute Word-Mapping (`8–12` one-liners → top `3` distinct candidates), extract the **6-Point Micro-Form Grammar** from Hero Taste Anchors via `read_file`, enforce **Multi-Offering Neutrality**, **Local Cultural Silhouette Read**, `Restraint Budget <= 2` moves, and **Character & Dot-Count Lock**, isolate clean crops via `stage_clean_refs.py` (`ImagePaths <= 3`, zero cross-lane mixing), and route dynamically by `Mark Architecture` (`wordmark_led` = Track W custom wordmarks + derived `1–2` letter submark; `combination` = decoupled Track S + Track W; `integrated` = integrated letterforms).
   - Run deterministic `build_peer_sheet.py` placing Hero `5★` Anchors side-by-side with `Draft 1..3` + `1-bit` + `avatar40`/`favicon16` strips, inspect via `read_file`, and self-reject any draft failing Taste Parity or `Personal Anti-Taste` *before* stopping at Gate 3A.
   - **🛑 Gate 3A (Turn Stop):** Present `_peer_taste_sheet*.png`, wait for selection/refinements, crop approved clean 2D assets into `concepts/_locked_3a/`, and set `Gate 3A = APPROVED`.

4. **Stage 3B — Lockups, Surface Proof Boards & Font Verification (`references/03_*.md` §3–4):**
   - Run `python3 scripts/gate_check.py <project_dir> --stage 3b`.
   - Verify Companion Google Fonts first via `verify_google_fonts.py --brief <project_dir>/BRIEF.md`. Pass `concepts/_locked_3a/` + `00_north_star/surfaces/` via `ImagePaths` (`<= 3`) to render `16:9` Surface Proof Boards in `concepts/`, then run `stage_clean_refs.py --compose-3b-panel` so the left `45%` 2D specimen matches `_locked_3a/` pixel-accurately without touching right-hand mockups.
   - **🛑 Gate 3B (Turn Stop):** Wait for explicit selection, `Reference Concept Image`, and Companion Fonts lock before touching `deliverables/`. *(Single-track symbol/wordmark critiques may re-run ONLY the rejected Stage 3A track.)*

5. **Stage 4 & Stage 5 — Master SVG, Overlay IoU Diff & Production Suite (`references/05_*.md`):**
   - **Stage 4 (`--stage 4`):** Lock `Visual Anatomy Lock`, construct **only one** master (`deliverables/logo-svg/_00_master_lockup.svg`) via `trace_organic_svg.py` and/or `font_to_svg_path.py`, run `verify_svg_suite.py gate4-diff`, inspect `_gate4_concept_vs_master.png` (`Overlay IoU >= 85%`), and **🛑 stop at Gate 4** for user sign-off.
   - **Stage 5 (`--stage 5`):** Derive all roster `.svg` variants strictly from master geometry (archiving `_00_master_lockup.svg` into `concepts/`), run `verify_svg_suite.py audit --strict-warn` (including `1,432`-logo complexity bounds) and luminance-aware `render-proof`, inspect `_preview_all_variants.png`, write `deliverables/README.md`, and bundle offline fonts via `package_google_fonts.py --brief <project_dir>/BRIEF.md --zip`.

6. **Optional Post-Stage 5 Extension — Read-Only Applied Visual Studies (`references/06_*.md`):**
   - Run `python3 scripts/gate_check.py <project_dir> --stage study` and `.agents/skills/brand-design/scripts/visual_study.py` (`context` → `validate-refs` → `compose-board` → `finalize`) to translate `1–3` verified primary-source references (`<= 2` search passes, `<= 4` source pages, cross-run history dedup) into **ONE** `A–C` creative-review study board styled through the delivered Brand Kit. Strictly read-only over `BRIEF.md` and `deliverables/` (verified by SHA-256 on `finalize`); leave publishing, `BRIEF.md`/Memory edits, and schedules to the user.
