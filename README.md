# Brand Design Workflow Kit (Surface-First Framework)

A structured, gated **AI Agent Workflow & Skills Kit** that takes any brand, logo, or packaging project from raw moodboard references and **Surface-First Problem Framing** all the way to **verified, pure-`<path>` SVG production masters**.

Compatible out of the box with **Google Antigravity**, **Claude Code**, **Cursor**, and any agent supporting `.agents/skills/`.

---

## Why Surface-First?

Most weak identity work fails because it is designed **Artboard-First**: a mark looks great centered on a blank white canvas, then blurs at `32px` in an app header, vanishes against dark packaging substrates, or gets covered by the user's hand in real life.

This kit enforces a strict **Frame Before Ideating** discipline across 5 gated stages:

```mermaid
flowchart LR
    S1["1. Visual Curation<br>(visual-ref-curator)"] -->|Gate 1: 00_north_star + Brief| S2["2. Surface-First Framing<br>(brand-surface-brainstorm)"]
    S2 -->|Gate 2: Lock System & Prod Spec| S3["3. 3 Visual Directions<br>(concept-board-generator)"]
    S3 -->|Gate 3: Select / Hybridize| S4["4. Art-Direction Critique"]
    S4 -->|Gate 4: Lock Geometry| S5["5. Production SVG Suite<br>(svg-production-packager)"]
```

---

## Included Skills

| Skill | Responsibility | Key Outputs |
| :--- | :--- | :--- |
| **`visual-ref-curator`** | Scans raw inspiration images in `./references/raw/` in parallel using lightweight `flash` subagents, scores `1–5★` matches, extracts `00_north_star/`, flags coverage blind spots, and builds a static browser viewer. | `references/index.json` + interactive `references/moodboard.html` (tag filters, `5★` filter, HEX swatches, lightbox) |
| **`brand-surface-brainstorm`** | Runs a strict 2-phase **5-Step Surface-First** workflow: Phase 1 frames solution-neutral *Design Problem Statements* per touchpoint surface; Phase 2 locks the project-specific deliverable roster and production constraints. | Problem framing brief + locked specification in `BRIEF.md` |
| **`concept-board-generator`** | Synthesizes `00_north_star/` DNA with locked surface constraints to generate 3 parallel `16:9` presentation boards (flat 2D vector system + context-accurate mockups) and a decision matrix. | 3 presentation boards in `concepts/` + trade-off comparison table |
| **`svg-production-packager`** | Dynamically derives and builds pure-`<path>` `.svg` masters matched to the project's locked surfaces (including `1-color` compound-path knockouts), verified via a rendered composite proof sheet. | Custom `.svg` suite in `logo-svg/` + `_preview_all_variants.png` + HEX/CMYK spec `README.md` |

---

## Quickstart in 3 Steps

### 1. Create a New Project from This Template
Click **`Use this template` → `Create a new repository`** on GitHub, or clone directly:

```bash
git clone https://github.com/QuangLaam/brand-design-workflow-kit.git my-brand-project
cd my-brand-project
```

### 2. Add References & Fill Out `BRIEF.md`
1. Drop `15–50` inspiration images (logotypes, symbols, packaging, UI headers, palettes) into `./references/raw/`.
2. Fill in Section 1 of [`BRIEF.md`](./BRIEF.md) with your brand name, story, offering, and primary touchpoints.

### 3. Run the Starter Prompt in Your AI Agent

**Option A — Start with Visual Reference Curation (when `./references/raw/` has images):**
```text
Read BRIEF.md and use a lightweight model with visual-ref-curator to scan all images in ./references/raw/, organize 00_north_star, and build moodboard.html.
Also let me know what surface or style blind spots are missing before we move to brand-surface-brainstorm.
```

**Option B — Start Directly with 5-Step Surface-First Framing:**
```text
Read BRIEF.md and use brand-surface-brainstorm to frame this brief through the 5-step Way of Thinking:
1. Who is the Customer?
2. What is the First Principle?
3. Through which Touchpoint Surfaces does the customer encounter the brand?
4. What are the Dominant Constraints & Behaviors on each surface?
5. What is the Design Problem Question for each surface context?
Stop after Phase 1 so we can align on the problem statements before locking concrete deliverables.
```

---

## Repository Structure

```text
.
├── README.md                                                    # Overview and quickstart guide
├── BRIEF.md                                                     # Single source of truth across sessions
├── AGENTS.md                                                    # Workspace orchestration rules and gates
├── references/
│   └── raw/                                                     # Drop raw inspiration images here
└── .agents/
    └── skills/
        ├── visual-ref-curator/
        │   ├── SKILL.md
        │   └── scripts/build_moodboard.py                       # Zero-dependency organizer & HTML viewer builder
        ├── brand-surface-brainstorm/
        │   ├── SKILL.md
        │   └── references/examples-and-anti-patterns.md         # Cross-industry calibration examples
        ├── concept-board-generator/
        │   └── SKILL.md
        └── svg-production-packager/
            └── SKILL.md
```

---

## Best Practices for Clean Execution

1. **Anchor new sessions on `BRIEF.md`:** Whenever you start a fresh chat window mid-project, begin with *"Read `BRIEF.md` first"* so locked constraints carry forward seamlessly.
2. **Respect Phase 1 before Phase 2:** Let `brand-surface-brainstorm` align on *what problem each surface poses* before choosing materials, container shapes, or asset counts.
3. **Give explicit instructions at Gate 3:** When reviewing Concept Boards `A, B, C`, state your exact selection or hybrid formula along with what to keep or strip away rather than approving with an empty message.
