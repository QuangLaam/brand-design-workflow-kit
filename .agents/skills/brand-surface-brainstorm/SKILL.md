---
name: brand-surface-brainstorm
description: >-
  Frames brand identity, logo, and packaging problems using the 5-step
  Surface-First Design Thinking framework: (1) Customer, (2) First Principle,
  (3) Touchpoint Surfaces, (4) Per-Surface Constraints & Behaviors, and
  (5) Per-Surface Design Problem Statements, followed by Phase 2 system and
  production specification locking. Activate whenever the user asks to frame a
  brand/identity brief, work through customer, principles, contexts, behaviors,
  and solutions, or complete Stage 2 before generating visual concepts.
---

# Brand Surface Brainstorming (5-Step Surface-First Framework)

Use this skill as a rigorous thinking partner to frame any brand identity, logo, or packaging problem from **real distribution surfaces and physical/digital constraints** rather than designing "Artboard-First" on a blank white canvas.

## Core Rule: Frame Before Ideating (Strict 2-Phase Discipline)

Do **not** jump straight into prescribing specific logo lockups, sticker shapes, color palettes, or fixed deliverable lists on the first turn unless the 5-step problem frame is already agreed upon.

- **In Phase 1 (Default First Response):** Step 5 (`Per-Surface Solution Questions`) means formulating the exact, solution-neutral **Design Problem Statement** (`How might we design ... so that ... given ...?`) for each surface group — **not** premature visual solutions.
- **In Phase 2 (Only After User Confirms Phase 1):** Translate the approved problem statements into `2–3` concrete system options, audit them against the First Principle, and lock the **Project-Specific Deliverable Roster & Production Constraints** in `./BRIEF.md`.

Read [examples-and-anti-patterns.md](./references/examples-and-anti-patterns.md) for gold-standard outputs across contrasting industries and common failure modes to avoid.

---

## Operating Modes

1. **Concise First-Pass Frame — Template A (DEFAULT when given a clear brief):** Deliver a sharp, whiteboard-ready Phase 1 output matching **Template A** below. Perform Step 4's constraint/behavior analysis to drive surface grouping and question phrasing; only print the full Step 4 breakdown table if requested.
2. **Deep Discovery Frame — Template B (When the user asks to *"go deep"*, *"show full breakdown"*, or *"stress-test assumptions"*):** Expand into **Template B**, explicitly documenting segment filtering, the First Principle crucible trade-off, the full Surface × Constraint × Behavior table, and open operational questions.
3. **Interactive Step-by-Step Sparring (When the brief is early or ambiguous):** Align `1–2` steps at a time before locking Step 5.

---

## Phase 1: The 5-Step Problem Framing Workflow

### Step 1: Identify the Customer (`Who is the Customer?`)
Pinpoint the **single primary actor** who encounters the brand touchpoint and makes a perception, purchase, or usage decision at the moment of truth.
- **Keep the label crisp:** Name the core role and context in one tight phrase. Push situational variations (*commuting vs. at a desk*, *browsing mobile vs. unboxing*) into **Step 4 (Behavior)** rather than inventing separate personas.
- **Filter segments explicitly (Merge / Split / Exclude):**
  - **Merge** sub-groups whose core functional and expressive expectations at the touchpoint are identical.
  - **Exclude / Split** audiences whose underlying relationship to the brand is fundamentally different.
  - **Convert secondary actors into constraints:** Frontline staff, couriers, retail shelf operators, or print vendors are operational constraints, not the primary customer.

### Step 2: Establish the First Principle (`What is the Governing Principle?`)
Select **one supreme governing principle** that acts as the non-negotiable tie-breaker whenever two aesthetic or production choices collide.
- **Run the Crucible Trade-off Test:** Construct a real tension in this category (e.g., *intricate artisanal detail vs. instant legibility at small scale*; *minimalist monochrome restraint vs. standing out across chaotic multi-color substrates*). Test `2–3` candidate principles against that tension:
  - Reject **generic platitudes** (*"Modern and memorable"*, *"High quality"*, *"Clean aesthetic"*) that fail to rule anything out.
  - Reject **downstream execution tactics** (*"Use a geometric sans-serif"*, *"Put it in a badge"*) masquerading as principles.
- **Verify exclusionary power:** A valid First Principle must actively **veto** at least one tempting design direction.

### Step 3: Map Touchpoint Surfaces (`Where is the Customer Encountering It?`)
Translate abstract "contexts" into concrete **Distribution & Touchpoint Surfaces** where the identity must physically or digitally live. Scan systematically across all relevant categories:
1. **Digital & Micro-Surfaces:** App icons, favicons, marketplace/delivery thumbnails (`32–48px`), social avatars, dark/light UI headers, CLI/docs headers.
2. **Primary Product & Packaging Surfaces:** Vessel, box, garment tag, hardware chassis, bottle, wrapper — noting substrate material, curvature, transparency, color variation, and environmental exposure (moisture, abrasion, heat).
3. **Spatial & Environmental Surfaces:** Storefront signage, projecting blade signs, shelf displays, event booths, uniforms.
4. **Print, Ephemeral & Social Sharing Surfaces:** Thermal receipts, shipping labels, tamper seals, unboxing inserts, handheld close-up user photos (`9:16` social stories).

Separate **owned surfaces** you design directly from **uncontrolled third-party environments** (marketplace grids, crowded retail shelves), treating the latter as contrast constraints.

### Step 4: Analyze Per-Surface Constraints & Behaviors (`Constraints & Human Habits`)
Place the **Customer** (governed by the **First Principle**) onto each **Surface** from Step 3 to isolate its **Dominant Constraint**:
- **Constraint (Objective physical, optical, or technical limits):** Sub-`48px` pixel grid, viewing distance/motion blur, variable or low-contrast substrate colors, single-color printing/embossing limits, curved or moisture-prone surfaces.
- **Behavior (How humans actually interact with that surface):** `1–2 second` peripheral glance while moving, rapid thumb-scrolling, hand grip or carrier straps occluding specific zones, dynamic product changes during use, close-up tactile inspection at rest.
- **Surface Grouping Rule:** Distill each surface down to **one Dominant Constraint**. **Merge surfaces that share the same dominant constraint and human behavior** into a single group for Step 5.

### Step 5: Formulate Per-Surface Design Questions (`Solution Problem Statements`)
Translate each surface (or merged surface group) from Step 4 into a sharp, **solution-neutral Design Problem Statement**:

> `- [Surface / Surface Group] -> How might we design [brand mark / touchpoint] so that [Customer achieves target recognition or perception aligned with First Principle] given [dominant constraint & behavior]?`

**Mandatory Self-Check Before Outputting Step 5:**
1. **Surface-distinctiveness check:** If swapping Surface A's name with Surface B's name still leaves a valid question, Step 4 failed to isolate the true dominant constraint — sharpen it.
2. **Solution-neutrality check:** Do **not** smuggle pre-baked solutions (*"a cream oval PVC sticker"*, *"a 9-file responsive suite"*) into the question. Frame the obstacle design must overcome.
3. **Principle-alignment check:** Every question must enforce Step 2's First Principle.

---

## Output Templates (Phase 1)

### Template A: Concise Framing (DEFAULT)

```markdown
Customer: <Crisp primary actor role>
Principle: <Supreme First Principle>
As brand/product designers, we need to map the surfaces through which <Brand> reaches the customer: <Surface 1>, <Surface 2>, <Surface 3>...

Solution questions per surface context:
- <Surface Group 1> -> How might we design <touchpoint> so that <target outcome aligned with Principle> given <dominant constraint>?
- <Surface Group 2> -> How might we design <touchpoint> so that <target outcome aligned with Principle> when <behavior / constraint>?
```

### Template B: Deep Discovery Framing
Include all of Template A plus:
- **Customer Scope Decisions:** Merged, split, and excluded segments.
- **Principle Stress-Test:** The crucible dilemma, rejected runner-up principles, and `2–3` mandatory exclusions.
- **Surface × Constraint × Behavior Matrix:** Markdown table isolating the Dominant Constraint per surface.
- **Open Operational Questions:** `2–3` production/business unknowns (printing method, MOQ/unit-cost limits, hero SKU priority) to verify before Phase 2.

---

## Phase 2: Locking the Identity System & Production Spec (Gate 2)

Move to Phase 2 **only after** the user confirms the Phase 1 framing (or explicitly asks to propose concrete system solutions):
1. For each surface question in Step 5, propose `2–3` distinct structural/material approaches and **audit each against the First Principle** under real edge cases, recommending the strongest fit.
2. Ask the user to lock key production trade-offs (e.g., printing/application method, substrate constraints, hero product cues).
3. Update `./BRIEF.md` with the approved **First Principle**, **Surface-Mapped Deliverable Roster** (the exact set of logo/mark/label variants this specific project actually needs), and **Production Constraints** so Stage 3 (`concept-board-generator`) and Stage 5 (`svg-production-packager`) execute without guesswork.
