# Brand Identity & Surface Design Workflow Rules

This workspace follows a gated **5-Stage Surface-First Design Workflow**. Always read `./BRIEF.md` at the beginning of a session so project context never drifts across conversations.

## Core Discipline: Frame Before Ideating

Never jump straight into sketching logos, prescribing fixed asset lists, or generating images before completing **Surface-First Problem Framing**:
1. **Stage 1 — Reference Curation (`visual-ref-curator`):**
   - Scan `./references/raw/` in parallel with lightweight `flash` subagents, organize `./references/00_north_star/`, write `./references/index.json`, and generate `./references/moodboard.html`.
   - **Gate 1:** Report North Star visual DNA, surface coverage gaps, and confirm `./BRIEF.md`.
2. **Stage 2 — Surface-First Brainstorming (`brand-surface-brainstorm`):**
   - **Phase 1:** Frame the problem across 5 steps (`Customer → First Principle → Touchpoint Surfaces → Constraints & Behaviors → Per-Surface Design Problem Statements`). Stop at solution-neutral problem questions first.
   - **Phase 2 (Gate 2):** Only after the user confirms the Phase 1 frame, lock the project-specific **Deliverable Roster** and **Production Constraints** into `./BRIEF.md`.
3. **Stage 3 — Visual Concept Exploration (`concept-board-generator`):**
   - Grounded in `./references/00_north_star/` and `./BRIEF.md`, generate 3 distinct `16:9` presentation boards in `./concepts/` with a side-by-side trade-off matrix.
   - **Gate 3:** Require an explicit concept selection or hybrid formula before advancing.
4. **Stage 4 & 5 — Art-Direction Critique & Production SVG Suite (`svg-production-packager`):**
   - Resolve any geometric transformation ambiguities upfront, output pure-`<path>` `.svg` masters dynamically matched to `./BRIEF.md`'s deliverable roster in `./logo-svg/`, verify visually via `./logo-svg/_preview_all_variants.png`, and document HEX/CMYK specs in `./logo-svg/README.md`.
