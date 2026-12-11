# Surface-First Physics, Framing Examples & Peer Taste Critique

> Load this file at **Stage 2** (Surface-First Problem Framing & Roster Locking) and **Stage 3A** (Peer Taste Gate Critique via `build_peer_sheet.py`). Combines the kit's 5-Step Surface-First Physics Framework with `kaankiziltug/logo-design-skill`'s 10-Dimension Critique & Diagnostic Scorecard (MIT).

---

## Part A: Surface-First Calibration Examples & Anti-Patterns (Stage 2)

In Stage 2, present **Part 1 (5-Step Solution-Neutral Problem Framing)** and **Part 2 (Surface-Mapped Spec & Roster)** together for Gate 2 lock. Adapt physical/micro rules strictly to the brand's real ecosystem — **never force Digital `16px` pixel-grid rules onto Physical F&B/Craft brands**.

### Calibration Example 1: Physical Consumer F&B / Craft (`uminu` — Takeaway Beverage Kiosk)
- **Customer:** Urban daily drinkers (18–32) grabbing fruit tea, matcha, or cold brew on the go, treating the cup in hand as a casual lifestyle cue.
- **First Principle:** *Handcrafted Hospitality with Single-Ink All-Liquid Survival* (unmistakable handmade character that decodes in `<3s` and survives 1-color screenprints/stamps across pale milk, green matcha, amber tea, and dark espresso).
- **Per-Surface Problem Questions (Solution-Neutral):**
  - *Street Kiosk & Blade Sign* -> How might we make passing commuters decode brand warmth and beverage offering in `<3s` amid cluttered street signage?
  - *Delivery App Avatars (`40–48px` circle-crop)* -> How might we anchor rapid thumb-scrollers on white merchant grids with zero unreadable micro-text or pale camouflage?
  - *Clear Cups (`360/500ml`) & Coldbrew Bottles* -> How might we keep crisp contrast across 4 opposing liquid colors while resisting condensation and lower-cup hand-grip occlusion?
  - *Kraft Bags & Vietnamese Menus* -> How might we preserve crisp rubber-stamp ink clarity (`>= 1.2mm` gaps) and full stacked Vietnamese diacritics (`ắ, ệ, ữ`) across packaging and menus?
- **Stage 2 Locked Physics:**
  - `Micro-Surface & Print Floor`: `40–48px` circle-crop avatar (`120–144px` `@3x`) + `>= 1.2mm` (`>= 2.0pt`) print clearance + upper-third cup placement.
  - `Execution & Camouflage Banlist`: Ban `<1.5pt` clip-art hairlines, gradients inside masters, `3+` stacked elements inside one tiny mark (Restraint Budget!), and pale low-contrast colors.
  - `Encouraged Tactile Category Cues`: Bold solid/negative craft silhouettes (within `<= 2` graphic moves) or `wordmark_led` letterform warmth rather than mute geometric blobs.

### Calibration Example 2: Digital Technical / SaaS (`Kestrel` — Developer CLI & Cloud Observability)
- **Customer:** Backend/infra engineers evaluating fast tooling across dark/light IDEs, terminals, and browser dashboards.
- **First Principle:** *Signal Precision First* (zero decorative clutter, crisp geometric legibility at low DPI).
- **Stage 2 Locked Physics:**
  - `Micro-Surface & Print Floor`: `16×16px` pixel-grid browser favicon + `32×32px` IDE/dock icon + `#0D1117` dark / `#FFFFFF` light header contrast.
  - `Execution & Camouflage Banlist`: Ban chat bubbles, generic padlocks, blue gradients, tiny `<1/48` details, and non-pixel-aligned thin stems.

### Framing Anti-Patterns to Catch Before Gate 2
1. **Smuggling Solutions into Step 5:** Never say *"Design an oval cream PVC sticker"* in Problem Statements; frame the physical obstacle (*"contrast across 4 opposing liquid colors with condensation"*), then lock the sticker in Roster/Constraints.
2. **Toothless Principles:** Reject *"Modern, clean, memorable"*. A real First Principle explicitly vetoes tempting ideas.
3. **Domain Bias Bleed:** Never derive beverage cup stickers for a CLI tool, or `16px` terminal favicons for a street drink stand (unless it ships a web app).

### Print & Signage Physical Locks (Stage 2)
- **Exterior Signage Cap-Height & Contrast Floor:** Size outdoor signage lettering to **`>= 25mm` cap-height per `10m` viewing distance** (`>= 7.5mm` at `3m` sidewalk) with figure-ground contrast **`>= 7:1`**.
- **Print Reversal & Silkscreen Floor:** Forbid reversed light-on-dark print text **`<= 6pt`** (`<= 8pt` on rich black or serif faces); supply silkscreen artwork exclusively as `100%` solid vector paths or explicit halftone dot screens (`0` opacity/alpha tints).
- **Tactile Finish Terms:** Specify **`Emboss`** only for raised relief above stock, **`Deboss`** (inked/foiled) or **`Blind Deboss`** (uninked) only for recessed indentation below stock, **`Matte Lamination`** for diffuse low-glare film, and **`Gloss Lamination`** for high-chroma specular film.

---

## Part B: Mandatory Stage 3A Peer Taste Check & 10-Dimension Critique

Before presenting ANY Stage 3A draft at Gate 3A, run `build_peer_sheet.py`:
```bash
python3 .agents/skills/brand-design/scripts/build_peer_sheet.py \
  --refs <1..2 Hero 5★ Anchors or clean crops> \
  --drafts <concepts/drafts_*/...png> \
  --labels "W1 ..." "W2 ..." "W3 ..." \
  --micro-mode <avatar40|favicon16> \
  --out <project_dir>/concepts/_peer_taste_sheet_<track>.png
```
Inspect `_peer_taste_sheet_<track>.png` with `read_file` and ruthlessly audit every candidate against this **10-Dimension Critique + Taste Contract Table** (scale `1–5`):

| Dimension | Critical Check Question | Auto-Reject Triggers (Fix Before Gate 3A) |
| :--- | :--- | :--- |
| **1. Taste Parity** *(Crucial)* | Does the draft sit comfortably as a *peer* next to the `5★` Hero Anchors on the sheet? | Looks cheaper, stiff, boxy, or "Canva template" beside the Hero Anchor |
| **2. Taste Contract Compliance** | Does it obey locked `Mark Architecture`, `Aesthetic Lane`, and `Anti-Taste`? | Wrong architecture (drew detached clip-art icon in `wordmark_led`), wrong slant/baseline, or breached `Anti-Taste` |
| **3. Idea, Restraint & Offering Fit** | Can the twist be stated in 1 sentence? Is it `<= 2` moves and covers ALL `BRIEF.md` offerings? | Busy collage (`cup + leaf + bean + drop`), zero distinct idea, OR single-pillar literalism excluding half a multi-offering brief (e.g. leaf-only for *Tea + Coffee*) |
| **4. Wordmark Accuracy** | Exact letter count, casing, and dot count? | Wrong letterforms (`m`/`nn`, `n`/`ri`), extra dots on `u`, stray `®` |
| **5. Simplicity (`1-Bit` Row)** | Does the `1-bit` Otsu silhouette hold up cleanly without color crutches? | Form collapses or depends on shading/outlines |
| **6. Micro-Surface Survival** | Does the `40px` circle/ink-spread (or `16px` pixel zoom) row stay legible? | Gaps weld shut under ink-spread `MaxFilter`, or tiny details vanish |
| **7. Distinction** | Avoids industry clichés & competitor look-alikes? | Generic stock sans/cursive or symmetric coffee/tech clip-art |
| **8. Craft & Balance** | Intentional weight distribution, no unintended tilt, balanced counters? | Dead symmetry where handmade asymmetry was locked (or crooked angles in `geometric`) |
| **9. Tone, Voice & Cultural Read** | Matches `3–5` brief adjectives AND reads right in the local target culture? | Cold corporate look for playful F&B, OR unintended local silhouette misread in `1-bit` (e.g. wide shallow bowl `W:H > 1.6` reading as dinner *"chén cơm"* in Vietnam) |
| **10. Longevity & System Fit** | Will it anchor Stage 3B cups/signage/UI without visual clash? | Relies on transient filter/shadow tricks |

### 5-Point `1-Bit` Structural Balance Gate (Pre-Color)
Audit every Stage 3A draft in `1-bit` monochrome *before* applying brand hues:
1. **Base Gravity:** Bottom `50%` of upright marks must hold **`>= 50%` of ink pixels** (`0°` accidental axis lean).
2. **Symbol Aspect Ratio:** Standalone symbol bounding `W:H` must stay within **`0.75 – 1.33`** (exempting `wordmark_led`).
3. **Minimum Gap Ratio:** Every internal negative cutout/gap must measure **`>= 1/12`** of symbol width (`>= 1.2mm` at minimum print size).
4. **Stroke Ratio Bound:** Thickest-to-thinnest stroke ratio in geometric/monoline marks must stay **`<= 2.5:1`**.
5. **Positive/Reversed Footprint Parity:** `mono_white` rendered on dark ground must not appear wider/heavier than `mono_dark` on light ground (apply `95–98%` scale or `1–2%` contour inset when bloom occurs).

### Independent Blind-Critic Pass (Separation of Duties)
When your runtime supports read-only subagents, do **not** let the same prompt-authoring context grade its own Gate 3A / Gate 4 outputs alone. Spawn an independent read-only critic subagent given **only**:
1. Section 2 (`User Taste Contract` + `First Principle`) of `<project_dir>/BRIEF.md`, and
2. The rendered `_peer_taste_sheet*.png` (Stage 3A) or `_gate4_concept_vs_master.png` (Stage 4) — **omitting** the generator's prompt rationale.

Require a concise 10-Dimension scorecard ending with an explicit verdict: **`PASS`** (ready to present to user), **`REVISE`** (fix named defects before stopping at gate), or **`REFUSE`** (missing/unreadable visual evidence — never treat refusal as pass). Also require the critic to inspect a horizontally flipped (`scaleX(-1)`) and `40px`/`16px` downscaled view, returning `REVISE` if either view triggers an unintended animal/anatomical double-read or left/right axis tilt.

### Quick Diagnosis & Regeneration Fixes
- **Reads like stock clip-art next to `5★` Anchor?** Strip 1 element (enforce Restraint Budget `<= 2` moves), break bilateral symmetry explicitly, pass ONLY crisp mark/wordmark crops (`<= 3` in `ImagePaths`), and specify the 6-Point Micro-Grammar angles/weights.
- **Sausage script / wrong `i` dots?** Re-crop anchor letterform to exclude neighbors/watermarks via `stage_clean_refs.py`, restate exact angle (`e.g., 16° italic wave`), thick-to-thin modulation, and explicit `Character & Dot-Count Lock`.
- **Internal cutout fills in on ink-spread strip?** Widen internal negative gap proportionally (`>= 1/10` mark width) before locking `_locked_3a/`.
- **Single-Track Client Revision Loop (Gate 3A or Gate 3B feedback):** If the user critiques *only* the symbol's offering scope or cultural read (e.g., *"looks like a rice bowl / omits coffee"*) while loving the wordmark, keep the locked wordmark (`_locked_3a/locked_wordmark.png`) + verified Google Fonts `100%` intact, record the critique under `Personal Anti-Taste` in `BRIEF.md`, and re-run **ONLY** the rejected track (`Track S`) through `build_peer_sheet.py` before refreshing Stage 3B boards.
