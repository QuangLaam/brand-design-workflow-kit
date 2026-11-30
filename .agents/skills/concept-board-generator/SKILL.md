---
name: concept-board-generator
description: >-
  Generates 3 distinct 16:9 Brand Identity Presentation Boards grounded in the
  curated North Star references (references/00_north_star/) and the locked
  Phase 2 specification in BRIEF.md, complete with a side-by-side trade-off
  matrix. Activate at Stage 3 once problem framing, production constraints, and
  visual references are locked.
---

# Concept Board Generator

Bridge strategic framing and visual execution by generating **3 structurally distinct visual directions (Concepts A, B, C)** anchored in the project's curated references and locked surface constraints.

## Pre-Flight Checklist (Mandatory Before Calling `image-generator`)

Prevent cold-start drift (wasting generations on generic stock styles):
1. Read `./BRIEF.md` to verify exact brand-name spelling, naming story, First Principle, locked deliverable roster, and physical/digital surface constraints from Stage 2.
2. If `./BRIEF.md` has not completed Phase 2 locking yet, run `brand-surface-brainstorm` first rather than guessing production specs.
3. If `./references/index.json` and `./references/00_north_star/` exist, inspect `6–10` top `5★` images via `read_file` so generation prompts inherit exact typographic anatomy, line quality, form geometry, and color warmth.

---

## Structuring the 3 Visual Directions (A, B, C)

Ensure all 3 directions honor the First Principle and curated aesthetic DNA while exploring **genuinely different structural solutions** to the Stage 2 surface challenges:
- **Concept A — Iconic Symbol + Wordmark Lockup:** Leads with a high-memorability standalone pictorial or abstract mark paired with tailored typography.
- **Concept B — Typographic / Container-Led Architecture:** Leads with distinctive custom letterforms or a signature framing/carrier geometry engineered for maximum cross-surface contrast.
- **Concept C — Modular / Expressive Graphic System:** Leads with a flexible visual motif, badge family, or multi-variant layout system suited to differentiating product lines or touchpoint states.

---

## Parallel Presentation Board Generation (`16:9` Split Layout)

Invoke 3 `image-generator` subagents **in parallel**, specifying for each board:
- **Canvas:** `16:9` landscape brand identity presentation board on an intentional studio/paper ground.
- **Left Half (Flat 2D Vector System):** Crisp 2D primary lockup, standalone wordmark with **exact character-by-character spelling**, compact `1:1` micro-surface icon/avatar, and `1-color` monochrome mark. Explicitly forbid extra placeholder or gibberish text.
- **Right Half (Context-Accurate Surface Mockups):** Realistic mockups staging the **exact primary surfaces and constraints locked in `./BRIEF.md`** (matching real substrates, viewing angles, dark/light backgrounds, or placement zones).
- Save the 3 boards into `./concepts/` (if regenerating after a pivot, move prior boards into `./concepts/_archive_v1/` to preserve history cleanly).

---

## Gate 3: Trade-Off Matrix & Explicit Selection Prompt

Present all 3 boards (using a markdown carousel artifact + links to `./concepts/`) alongside a **Comparison Matrix** evaluating A vs. B vs. C against:
1. Alignment with the **First Principle**
2. Recognition speed on the tightest micro-surface
3. Contrast & durability across primary product/digital surfaces
4. Implementation & production practicality

**Gate 3 Rule:** Ask the user to state an explicit choice or hybrid formula before Stage 4/5 (e.g., *"Select Concept A, B, C, or specify a hybrid combination plus any elements to add, simplify, or remove"*). Never guess silently on a blank approval.
