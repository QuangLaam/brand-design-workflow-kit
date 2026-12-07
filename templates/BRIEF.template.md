# Brand Brief & Locked Specification

> Fill in Section 1 before starting. Section 0 and Section 2 are updated by the agent only after explicit user confirmation at each Hard Gate so new chat sessions always inherit verified state.

## 0. Gate Sign-Off Ledger (Hard-Stop State)

> **Agent Rule:** Never set a Gate status to `APPROVED` without an explicit user reply in a subsequent turn.

| Gate | Stage Transition | Status (`PENDING` / `APPROVED` / `SKIPPED`) | User Decision / Notes |
| :--- | :--- | :--- | :--- |
| **Gate 1** | Stage 1 → Stage 2 (Reference DNA, Taste Interview & Brief) | `PENDING` | *(Awaiting user Taste Interview & confirmation)* |
| **Gate 2** | Stage 2 → Stage 3A (Problem Frame, Roster & Prod/Font Constraints) | `PENDING` | *(Awaiting user confirmation)* |
| **Gate 3A** | Stage 3A → Stage 3B (2D Core Drafting & Peer Taste Check Lock) | `PENDING` | *(Awaiting user choice after `_peer_taste_sheet.png`)* |
| **Gate 3B** | Stage 3B → Stage 4 (Lockup, Surface Proof & Google Fonts Lock) | `PENDING` | *(Awaiting explicit user choice)* |
| **Gate 4** | Stage 4 → Stage 5 (Master SVG vs. Concept Overlay Diff) | `PENDING` | *(Awaiting user visual sign-off)* |

---

## 1. Core Brand Brief
- **Brand Name (exact character spelling):** `<e.g., Kestrel / Lumina / Verve>`
- **Name Origin / Story:** `<e.g., Meaning, linguistic hook, or brand attitude>`
- **Category & Core Offering:** `<e.g., Lead product/service + secondary lines>`
- **Distribution Model & Primary Touchpoints:** `<e.g., Physical retail packaging, e-commerce unboxing, mobile app, CLI/web dashboard>`
- **Initial Aesthetic Direction:** `<e.g., Keywords or notes pointing to ./references/raw/>`
- **Target Languages & Font Licensing:** `<e.g., English-only (latin) OR Multilingual e.g. English + Vietnamese (latin + latin-ext + vietnamese); prioritize open-source Google Fonts (SIL OFL)>`

---

## 2. Locked Surface-First & Taste Specification *(Updated at Gate 1, Gate 2, Gate 3A, Gate 3B & Gate 4)*

### User Taste Contract *(Locked at Gate 1, or Gate 2 if Stage 1 skipped)*
- **Mark Architecture:** *(Pending Gate 1/2 — `wordmark_led` | `combination` | `integrated`)*
- **Hero Taste Anchors:** *(Pending Gate 1/2 — `1–2` `#ID` `5★` exemplars from `00_north_star/` or Zero-Moodboard Exemplary Archetype)*
- **Selected Aesthetic Lane(s) & Form Grammar:** *(Pending Gate 1/2 — isolated lane `#ID`s + axis slant, stroke modulation, asymmetry, and restraint budget; forbid cross-lane averaging)*
- **Signature Hook & Personal Anti-Taste:** *(Pending Gate 1/2 — `1` ownable visual twist + explicit personal aesthetic vetoes)*

### Surface-First Physics, Concept & Production Locks
- **Customer:** *(Pending Gate 2)*
- **First Principle:** *(Pending Gate 2)*
- **Per-Surface Problem Statements:** *(Pending Gate 2)*
- **Surface-Mapped Deliverable Roster:** *(Pending Gate 2)*
- **Production & Technical Constraints:**
  - **Micro-Surface & Print Floor:** *(Pending Gate 2 — e.g., `16×16px` pixel-grid for Digital/CLI vs. `40–48px` circle-crop avatar + `>= 1.2mm` silkscreen/stamp gap for Physical F&B/Craft)*
  - **Palette & Substrates:** *(Pending Gate 2)*
  - **Execution & Camouflage Banlist:** *(Pending Gate 2 — technical anti-patterns e.g. `< 1.5pt` clip-art hairlines, gradients, micro-subtext, and platform-camouflaging colors)*
  - **Encouraged Tactile Category Cues:** *(Pending Gate 2 — solid/knockout craft motifs within Restraint Budget `<= 2` moves, never symmetric stock clip-art)*
  - **Typography & Wordmark Mode:** *(Pending Gate 2 — declare `Wordmark Mode: ttf_derived | custom_bezier` + required language subsets e.g. `latin` for English-only or `latin,latin-ext,vietnamese` for multilingual Companion Google Fonts)*
  - **Physical & Vector Integrity:** *(Pending Gate 2)*
- **Locked Stage 3A Drafts:** *(Pending Gate 3A — `wordmark_led`: `concepts/_locked_3a/locked_wordmark.png` + optional `locked_avatar_submark.png`; `combination`: `concepts/_locked_3a/locked_symbol.png` + `locked_wordmark.png`; `integrated`: `concepts/_locked_3a/locked_wordmark.png`)*
- **Approved Concept / Lockup Direction:** *(Pending Gate 3B)*
- **Reference Concept Image:** *(Pending Gate 3B — e.g., `concepts/board_1_surface_proof.png`)*
- **Visual Anatomy Lock:** *(Pending Gate 3B/4 — symbol style `geometric|organic`, complexity budget, geometry/cutouts, wordmark construction/glyph story)*
- **Companion Brand Typography (Google Fonts):** *(Pending Gate 3B — verified via `verify_google_fonts.py`)*
- **Art-Direction Refinements:** *(Pending Gate 4)*
