# Post-Stage 5 Extension — Read-Only Applied Visual Studies (Daily / Campaign Moodboard)

> Load this file **ONLY** when the user asks for an applied visual study, campaign art-direction board, or recurring "Daily Moodboard" run on an **already-delivered brand** (`Stage 5` complete). Never use this extension to replace Stage 1–5 0→1 identity creation.

---

## 1. Core Purpose & Strict Read-Only Boundary

After a brand identity is approved and delivered (`BRIEF.md` + `deliverables/logo-svg/` + `deliverables/DESIGN.md` / `tokens/`), this extension acts as a **visual research partner** that translates `1–3` real-world category references into **ONE labelled `A–C` board of original visual studies** styled through the approved Brand Kit.

**Non-Negotiable Safety Boundaries:**
1. **Approved Brand Assets Stay Read-Only:** Never modify `BRIEF.md`, `deliverables/logo-svg/`, `deliverables/fonts/`, or `deliverables/tokens/`. `visual_study.py` seals every file under `BRIEF.md` and `deliverables/` with SHA-256 at start and **fails `finalize`** if any canonical file was touched.
2. **All Outputs Live Under `<project_dir>/studies/<YYYYMMDD>_<slug>/`:** Every board is explicitly labelled *"Visual Studies for Creative Review — Not Final Brand Assets"*.
3. **Human Ownership of State & Distribution:** Leave publishing, `BRIEF.md` / Memory updates, and recurring schedule changes strictly to the user.
4. **Hard Output Cap:** Generate **ONE** board per run (up to 3 panels `A–C`) — **no extra variants and no video**.

---

## 2. 4-Step Applied Visual Study Workflow

### Step 1 — Pre-Flight Gate & Read-Only Brand Snapshot
Run the pre-flight guard and snapshot the approved brand context + prior study history:
```bash
python3 scripts/gate_check.py <project_dir> --stage study
python3 .agents/skills/brand-design/scripts/visual_study.py context <project_dir> \
  --category "<CATEGORY>"
```
Read the generated `<study_dir>/study_brief.json` to load:
- Approved Brand Name, `Mark Architecture`, `Selected Aesthetic Lane(s)`, `Signature Hook & Personal Anti-Taste`, Palette Hexes, Companion Fonts, and `delivered_svgs`.
- `history_avoid_urls` and `history_avoid_brands` from `<project_dir>/studies/history.json` so every run stays varied.

### Step 2 — Bounded Primary-Source Discovery & Validation
Find up to **`3`** strong, real design references in `<CATEGORY>` (packaging, identity, photography, editorial, or advertising):
- **Source Knowledge Pack:** Load the verified legal & translation rules in `../../../../knowledge/visual-study-translation/` ([`copyright-idea-vs-expression.md`](../../../../knowledge/visual-study-translation/copyright-idea-vs-expression.md), [`trade-dress-packaging-boundaries.md`](../../../../knowledge/visual-study-translation/trade-dress-packaging-boundaries.md), [`formal-art-direction-translation.md`](../../../../knowledge/visual-study-translation/formal-art-direction-translation.md)) before selecting or framing references.
- **Primary Source & Archive Taxonomy:**
  - *Tier 1 (Preferred):* Original brand websites and design studio case studies (direct craft provenance).
  - *Tier 2 (Allowed Fallback):* Curated editorial identity/packaging archives that explicitly credit the creator studio and original project context.
  - *Blocked (Deterministic Reject):* Aggregator boards and stock farms (`pinterest.*`, `pinimg.*`, `shutterstock.*`, `istockphoto.*`, `freepik.*`, `vecteezy.*`, `dreamstime.*`, `123rf.*`, `depositphotos.*`, `alamy.*`, `gettyimages.*`).
- **Open & Inspect Actual Images:** Open every source page and inspect the actual image before recording `"image_inspected": true`.
- **Hard Research Budget:** Maximum **`2` search passes** and **`4` source pages**, then work with the verified examples found.
- **Verbatim Provenance & Evergreen Dates:** Copy `source_url` verbatim. Strong evergreen design is welcome — populate `source_date` **only** when explicitly stated on the source page (never estimate or guess).
- **One Actionable Principle Per Ref:** Record `english_title`, `brand_or_creator`, exact `source_url`, `image_url` (or local `image_path`), and **one concrete `design_principle`** naming specific formal mechanics (`>= 4` words, never vague filler like `"Warm lighting"` or trade-dress cloning instructions).

Write `<study_dir>/references.json` and validate deterministically:
```bash
python3 .agents/skills/brand-design/scripts/visual_study.py validate-refs \
  <study_dir>/references.json --project <project_dir>
```

### Step 3 — Cross-Brand Visual Translation (ONE `A–C` Board)
Generate original visual study panel(s) translating each reference's **specific formal lever** (`composition`, `lighting`, `crop`, or `material treatment`) *through* the attached brand's identity:

#### 4-Axis Formal Art-Direction Lever Matrix
| Axis | Concrete Transferable Descriptors (Good) | Vague Filler (Avoid) |
| :--- | :--- | :--- |
| **Composition & Balance** | Overhead flat-lay on `12`-col grid, rule-of-thirds anchor with `40%` negative rest space | `"Nice composition"` |
| **Lighting Geometry** | `30–45°` off-axis raking key light + matte reflector fill, crisp architectural shadow | `"Warm lighting"` |
| **Camera Angle & Crop** | Tight macro `3/4` crop bleeding off left edge, low-angle hero perspective | `"Good crop"` |
| **Material & Surface** | Uncoated cotton pulp stock, brushed anodized aluminum, piqué knit textile grain | `"Cool texture"` |

#### Legal Translation Boundary (Idea/Style vs. Trade Dress & Copyrighted Expression)
| Element Category | Status | Concrete Rule |
| :--- | :--- | :--- |
| **Transferable Formal Levers** | **ALLOWED** | Camera angle, lighting geometry, grid/negative-space balance, generic material physics, *scènes à faire* staging |
| **Protected Copyright Expression** | **FORBIDDEN** | Copying bespoke illustrations, characters/mascots, proprietary photographs, or overall "total concept and feel" scene clones |
| **Protected Trade Dress** | **FORBIDDEN** | Cloning distinctive non-functional container silhouettes (bottle/box contours), signature competitor color-packaging combinations, or brand marks |

- Preserve approved colors, visual character, tone, and `Personal Anti-Taste` vetoes from `study_brief.json`.
- Create **original interpretations** — borrow formal art direction, never imitate or copy the reference brand's assets or literal product trade dress.
- Keep `ImagePaths <= 3` per `image-generator` call (reference approved brand mark/board + clean source cue).

#### Photography Framing & Copy-Visual Rules
- **Declared `Face-ism` Tier (Gender-Consistent):** For any human subject, lock framing to either **Headshot (`head >= 50%` of subject height)** for authority/expertise focus or **Body/Environment (`head <= 25%` of subject height)** for apparel/action/setting focus, applying the **same tier across all genders** in the study.
- **Orientation Match (`0` Cross-Axis Center Crops):** Match source composition orientation to panel orientation (`W > H` → landscape; `H > W` → portrait); **never** crop a horizontal composition into a vertical panel (or vice versa) — re-stage natively for the target aspect ratio.
- **Zero Noun-Echo Copy (`Anti-Flash-Card`):** Panel headlines/captions **MUST NOT** repeat the literal noun of the depicted object (e.g., showing a cup with copy `"Cup"` / `"Coffee"`); state the outcome, ritual, or contrast instead.

Assemble the single labelled `A–C` creative review board deterministically:
```bash
python3 .agents/skills/brand-design/scripts/visual_study.py compose-board \
  --panels <study_dir>/panel_a.png <study_dir>/panel_b.png <study_dir>/panel_c.png \
  --refs <study_dir>/references.json \
  --brand "<Brand Name>" \
  --swatches "#HEX1,#HEX2,#HEX3" \
  --out <study_dir>/board_studies.png
```
*(Or pass `--single-board <raw_board.png>` if a single unified `A–C` board image was rendered directly.)*

#### Mandatory 5-Dimension Visual Study Quality Rubric (Before `finalize`)
Inspect `<study_dir>/board_studies.png` via `read_file` and grade all 5 dimensions (`PASS | REVISE | REFUSE`):
1. **Brand Mark Fidelity:** Delivered mark/wordmark geometry stays crisp and undistorted on surfaces.
2. **Approved Token & Contrast Adherence:** Palette matches `study_brief.json` hexes and preserves legible contrast.
3. **Formal Lever Transfer Clarity:** Each panel `A–C` visibly demonstrates its declared `references.json` lever (`composition/lighting/crop/material`).
4. **Trade-Dress & Substantial-Similarity Distance:** Distinct from the source brand's packaging silhouette, proprietary art, and "total concept and feel".
5. **Personal Anti-Taste Compliance:** Zero banned motifs from `BRIEF.md`.

Pass `--critic-verdict PASS` to `finalize` once verified (or `REVISE` / `REFUSE` to block release and regenerate).

### Step 4 — Traceable Review Handoff & Read-Only Integrity Verification
Finalize the study run to verify read-only integrity of `BRIEF.md` + `deliverables/`, measure exact pixel dimensions, write `<study_dir>/REPORT.md` (in English), and update `<project_dir>/studies/history.json`:
```bash
python3 .agents/skills/brand-design/scripts/visual_study.py finalize <study_dir> \
  --project <project_dir> \
  --recommend <A|B|C> \
  --critic-verdict PASS \
  --rationale "<One concise reason why this direction merits further development>" \
  --panel-note "A=<How Panel A translates Reference A's principle>" \
  --panel-note "B=<How Panel B translates Reference B's principle>" \
  --panel-note "C=<How Panel C translates Reference C's principle>"
```
Return the `REPORT.md` summary, board file link, actual pixel dimensions, panel-to-reference mapping, and single recommended direction for creative review.
