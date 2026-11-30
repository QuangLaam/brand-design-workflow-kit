---
name: visual-ref-curator
description: >-
  Curates, classifies, and scores visual design references in parallel using
  lightweight Flash subagents. Organizes local images from references/raw/ into
  structured category folders (including references/00_north_star/), writes
  references/index.json, builds an interactive references/moodboard.html viewer,
  and surfaces visual coverage gaps against BRIEF.md. Activate at Stage 1 of any
  brand, logo, packaging, or visual identity project, or whenever the user wants
  to organize and analyze moodboard images.
---

# Visual Reference Curator

Turn an unstructured pile of inspiration images into a scored, searchable visual library and extract actionable design DNA before problem framing or concept generation begins.

## Input Modes

1. **Local Directory (Default):** Scan image files inside `./references/raw/` (`.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`, `.svg`). If the user points to another local directory, read from that path and write organized outputs into `./references/`.
2. **Public Web Links (Optional):** If the user provides public URLs or showcase boards instead of local files, capture/download the target reference images into `./references/raw/` first, then run the standard local pipeline.

---

## Step-by-Step Procedure

### Step 1: Read Project Context & Inventory Images
1. Read `./BRIEF.md` (if populated) to understand the brand name, positioning, product category, and target touchpoints.
2. List all images in `./references/raw/`. If none exist and no URLs were supplied, ask the user to drop `15–50` inspiration images into `./references/raw/` (or proceed directly to `brand-surface-brainstorm` if they prefer to frame the problem before collecting references).

### Step 2: Parallel Visual Classification (`flash` Subagents)
Keep latency and token cost low by delegating visual inspection in parallel:
1. Partition the image list into batches of `15–20` files.
2. Invoke parallel `research` subagents with `Model: "flash"` to inspect every image via `read_file`.
3. Require each subagent to return a JSON array with **no skipped items**, using this exact schema:
   - `filename`: exact filename inside `references/raw/`
   - `slug_title`: concise `4–8` word English descriptive title
   - `category`: one of:
     - `01_wordmark_typography` (logotypes, custom lettering, type specimens)
     - `02_symbol_icon` (pictorial marks, monograms, badges, stamps, submarks)
     - `03_packaging_surface` (real-world physical packaging, digital UI surfaces, signage, mockups)
     - `04_color_system` (color palettes, illustration/graphic systems, layouts, editorial direction)
   - `stars`: integer `1` to `5` (`5` = strongest North Star fit for `BRIEF.md`; reserve `5` for the top `20–30%` of references)
   - `tags`: array of `3–5` short lowercase tags (e.g., `["geometric-sans", "monogram", "matte-box", "high-contrast"]`)
   - `colors`: array of `2–4` dominant HEX values observed (e.g., `["#F5F2EB", "#1E1D1B", "#D95D39"]`)
   - `note`: `1–2` crisp sentences stating **which specific structural or visual traits to borrow** (e.g., stroke weight, counter aperture, container geometry, material finish) and **what pitfalls to avoid**.

### Step 3: Generate Structured Library & `moodboard.html`
1. Merge all batch outputs into `./references/index.json`.
2. Run the zero-dependency organizer script to populate category folders (copying all `5★` items into `./references/00_north_star/`) and build the browser viewer:
   ```bash
   python3 .agents/skills/visual-ref-curator/scripts/build_moodboard.py ./references/index.json
   ```
   See [build_moodboard.py](./scripts/build_moodboard.py) for implementation details.
3. Verify that `./references/00_north_star/` and `./references/moodboard.html` were created cleanly.

### Step 4: DNA Synthesis & Coverage Gap Check (Gate 1)
Present a concise summary covering:
1. **North Star Visual DNA:** Dominant typographic traits (especially how characters in the brand name behave), recurring form language, and palette/material tendencies across the `5★` set.
2. **Surface Coverage Gaps:** Flag any mismatch between the reference pool and `./BRIEF.md` (e.g., *"Strong flat logotype references on white backgrounds, but zero examples tested on dark substrates or small digital avatars"*).
3. **Precision Search Queries:** When gaps exist, provide `3–4` targeted search phrases the user can run on Behance, Fonts In Use, Dieline, Cosmos, or Pinterest to drop `5–10` supplemental images into `./references/raw/` if desired.
4. **Gate 1 Confirmation:** Ask the user to confirm `./BRIEF.md` before advancing to Stage 2 (`brand-surface-brainstorm`).
