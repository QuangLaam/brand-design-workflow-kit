# Discovery, User Taste Contract & the 8 Mark Types

> Load this file at **Gate 1** (Moodboard / Reference Intake) and **Stage 2** (Zero-Moodboard Discovery or Problem Framing). Distilled in part from `kaankiziltug/logo-design-skill` (MIT) and fused with Ref-Grounded Taste Calibration.

---

## 1. Two Entry Modes (Moodboard vs. Zero-Moodboard)

### Mode A — Ref-Grounded Taste Interview (When `references/raw/` has images)
Never passively summarize references and force every brand into one generic `Combination Mark`. Real moodboards almost always mix conflicting structures (e.g., standalone wordmarks like `#09`, integrated letterforms like `#24`/`#08`, and symbol+text badges like `#10`/`#22`) and multiple `aesthetic_lane` clusters.

After running `ingest_refs.py` and `build_moodboard.py`, read `<project_dir>/references/north_star_digest.md`'s **`Gate 1 Taste & Architecture Signals`** and interview the user in `3–5` crisp multiple-choice questions (referencing exact `#ID` numbers) at **Gate 1** to lock the **5-Axis User Taste Contract**:
1. **Confirm `Mark Architecture`:** Does the user want **`wordmark_led`**, **`combination`**, or **`integrated`** (or exploratory contrast in Stage 3A)?
2. **Confirm `Hero Taste Anchors` (`1–2` `#ID`s):** Which `1–2` `5★` benchmark images set the non-negotiable aesthetic bar (e.g., `#13` / `#14` restraint & craft quality)?
3. **Confirm `Selected Aesthetic Lane(s)`:** Should Stage 3A go **Convergent** (deepen 1 chosen lane + `1` controlled Challenger) or **Divergent** (dedicate each Stage 3A option exclusively to 1 isolated lane — never averaging lanes)?
4. **Confirm `Abstraction & Form Tension` + `Signature Hook` + `Personal Anti-Taste`:** Lock what single detail wins the user's heart and what motifs are aesthetic vetoes even if industry-relevant.
   - **Form Grammar vs. Subject Separation:** Extract *how* an anchor constructs form (e.g., tilted negative-space clay seal), never blindly transferring its literal object (olive branch, matcha bowl) onto a different business.
   - **Multi-Offering Neutrality Rule (`>= 2` Core Pillars):** When `Category & Core Offering` covers `>= 2` equal product lines (e.g., *Tea + Coffee*, *Bakery + Drinks*), ban single-pillar literal ingredients (a standalone tea leaf OR standalone coffee bean alone) and ban jamming `3+` items together. Propose only: *(a)* a **Gestalt Dual-Meaning Cut** (e.g., leaf ⇄ coffee bean via one S-slit), *(b)* a **Shared Ritual / Pour / Takeaway Vessel**, or *(c)* a **Sculpted Brand Letterform / Monogram**.
5. **Discuss Coverage Gaps & Supplemental References *(Consent-Gated — Zero Auto-Injection)*:**
   - **Never** scrape or drop external web images into `references/raw/` or `00_north_star/` *before* consulting the user—an empty bucket (e.g. empty `symbol/`) may be an intentional `wordmark_led` choice, and unvetted internet picks pollute the user's initial taste DNA.
   - Report any thin/missing bucket or touchpoint vs. `BRIEF.md` alongside **3 explicit choices**:
     - *(a) Keep initial refs only* (e.g. skip `symbol/` when `wordmark_led` is chosen),
     - *(b) User supplies extra refs* into `references/raw/` using `3–4` search queries derived strictly from the initial refs' `aesthetic_lane` & materiality, or
     - *(c) User authorizes Agent Supplemental Search* (`3–8` vetted candidates anchored strictly to the initial refs' taste DNA, gathered under the **Supplemental Research Discipline** below, recorded in `references/supplemental_sources.json` with `"approved": false`, and promoted to `00_north_star/` only after explicit user review and `"approved": true`).

#### Supplemental Research Discipline *(Only When User Authorizes Option 5(c))*
1. **Primary Brand & Studio Sources First:** Prefer original brand pages, studio case studies, and verified editorial/identity archives. Avoid unattributed aggregator or stock-farm scrapers (`pinterest.*`, `pinimg.*`, `shutterstock.*`, `istockphoto.*`, `freepik.*`, `vecteezy.*`, `dreamstime.*`, `123rf.*`, `depositphotos.*`, `alamy.*`, `gettyimages.*`).
2. **Open & Inspect Actual Images Before Staging:** Never stage blind text-search results. Open each source page, inspect the actual image, and set `"image_inspected": true` only after visual inspection.
3. **Bounded Search Budget:** Cap research to **at most `2` search passes and `4` source pages per coverage gap**, then work strictly with the verified examples found.
4. **Verbatim Provenance & Evergreen Date Rule:** Copy exact `source_url` verbatim (`http://` or `https://`). Strong evergreen design is welcome — populate `source_date` **only** when explicitly stated on the source page (never estimate or fabricate dates).
5. **One Actionable `design_principle` Per Candidate:** Record `english_title`, `brand_or_creator`, exact `source_url`, and **one concrete design principle** worth exploring (e.g., `composition`, `lighting`, `crop`, `material treatment`, or `negative-space rhythm`) while keeping Form Grammar separated from literal subject matter.
6. **History Deduplication:** Check existing `source_manifest.json` and prior `supplemental_sources.json` entries (normalized `source_url` + file hash) so follow-up search passes never repeat already-reviewed references. Validate strict compliance via `ingest_refs.py <project_dir> --strict-supplemental`.

### Mode B — Zero-Moodboard Fast Discovery (When `Gate 1 = SKIPPED`)
Ask at most **5 concise questions** at Stage 2 start (or confirm stated assumptions against Section 1 of `BRIEF.md`) so the **User Taste Contract** is locked alongside Stage 2 framing before `gate_check.py --stage 3a`:
1. **Exact Name & Casing** (`uminu`, `Kestrel`, spacing, tagline).
2. **Primary Audience & Surfaces** (who must notice/trust it, and where it must survive).
3. **`3–5` Brand Adjectives & Selected Aesthetic Lane** (e.g., *warm, unpretentious, sharp, tactile* → `geometric_minimal` | `papercut_craft` | `fluid_ink_clay` | `woodcut_editorial`).
4. **Mark Architecture, Exemplary Archetype & Personal Anti-Taste** (lock `wordmark_led | combination | integrated`, pick `1–2` named exemplary archetypes from `02_exemplary_patterns_and_wit.md` as the Hero Taste Anchor bar, and name explicit clichés/motifs to veto).
5. **Hard Constraints** (target languages/subsets, physical substrates, colors to keep/ban).

---

## 2. The 5-Axis User Taste Contract (Locked in `BRIEF.md`)

| Axis | Valid Values | Downstream Effect (Stage 3A → Stage 5) |
| :--- | :--- | :--- |
| **`Mark Architecture`** | `wordmark_led` \| `combination` \| `integrated` | **`wordmark_led`:** Disables unrelated standalone pictorial icons; Stage 3A puts 100% creative focus into `W1..W3` signature custom wordmarks and derives a `1–2` letter monogram/submark (`locked_avatar_submark.png`) from the locked wordmark's stroke DNA strictly for `1:1` avatars/favicons.<br>**`combination`:** Runs both independent Track S (`S1..S3`) and Track W (`W1..W3`).<br>**`integrated`:** Builds letter-integrated marks (glyph swap, negative-space counter, cup-U) and optionally contrasts against a standalone pair before Gate 3A lock. |
| **`Hero Taste Anchors`** | `1–2` `#ID`s (or Named Exemplary Archetype) | Passed to `build_peer_sheet.py --refs` at Stage 3A as the quality bar for side-by-side Peer Taste Parity checking. |
| **`Selected Aesthetic Lane(s)`** | Isolated lane slugs + `#ID`s | Every `image-generator` call receives `ImagePaths` from **only one** lane — strictly forbidding cross-lane style mush. |
| **`Abstraction & Form Tension`** | Literal / Metaphoric / Pure Typo + Grid / Papercut / Fluid Clay | Governs word-mapping abstraction level and `--style geometric|organic` in Stage 4–5. |
| **`Signature Hook & Personal Anti-Taste`** | `1` ownable detail + explicit aesthetic vetoes | Any draft violating `Personal Anti-Taste` (e.g. symmetric clip-art, cartoon droplets, sterile blobs) is rejected internally before Gate 3A. |

---

## 3. Decision Matrix: The 8 Mark Types

Use at least **2 candidate mark types** during Stage 2–3A ideation when `Mark Architecture` is undecided:

| Mark Type | Best When | Strength | Watch Out For | Small-Size Rule |
| :--- | :--- | :--- | :--- | :--- |
| **1. Wordmark** | Distinctive/short coined name; founder prefers zero separate picture | Name is always read directly; high craft ownership via custom letters | Needs a signature hook (cut, join, rhythm, ligature) or it reads like plain stock font | Long names shrink into thin strips → extract a `1–2` letter monogram submark for `1:1` tiles |
| **2. Monogram / Lettermark** | Initials carry prestige (fashion, studios, architecture) or long multi-word names | Compact `1:1` footprint; thrives at `16–48px` and embossed/stamped seals | Low inherent meaning until earned; `I/l` offer weak chemistry compared to `M, U, W, R, K, S` | Keep overlaps/joins wide (`>= 1/12` canvas) so letters don't fuse into blobs |
| **3. Letterform (Single Letter)** | Tech, fintech, apps, modern consumer brands needing strong tile presence | Instantly owns `1:1` avatars/favicons while tying directly to the initial letter | Competes with every brand starting with that letter — must encode concept/metaphor in the cut | Preserve open counters so lowercase `b`/`h`/`a` never read as `D`/`n`/`o` at `16–40px` |
| **4. Pictorial Mark** | Business ties naturally to a crisp physical silhouette or brand attitude | Recognizable even without the name; strong emotional hook | Literal clip-art trap (drawing the product stiffly without attitude or craft distortion) | Must work as a single bold `1-bit` silhouette + `1–2` negative cuts max |
| **5. Abstract Mark** | Diversified offering or conceptual motion/speed/connection positioning | Unbounded geometric ownership; no category cliché overlap | Abstract meaning takes heavy repetition; small local shops lose `<3s` recognition if too cryptic | Anchor with at least `1` recognizable gesture/balance so it isn't a mute blob |
| **6. Negative-Space Mark** | Two closely related ideas can share positive figure & carved ground | Highest memorability and wit (`exemplary` signature across top identities) | Over-clever riddles nobody decodes in `2s`; tiny internal holes plug up on rubber stamps | Minimum internal gap `>= 1.2mm` print / `>= 1px` at `16px` digital |
| **7. Emblem / Seal** | Heritage craft, coffee/bakery stamps, packaging-heavy brands | Built-in container badge makes stickers/stamps feel cohesive | Crammed details inside badge rims vanish when reduced below `40px` | Strip inner rings/micro-text for micro-surface cut |
| **8. Combination Mark** | New brands needing both clear naming AND portable pictorial recognition | Separates flexibly: lockup for signage, symbol for `1:1` avatar, wordmark for wide header | AI often designs symbol and wordmark from mismatched visual languages | Symbol and wordmark MUST share stroke weight logic, corner softness, or axis slant |

### 4-Tier Symbol Abstraction Routing
1. **Similar** *(literal single object/action)* — permitted **only** when `BRIEF.md` has `1` core offering pillar and `Personal Anti-Taste` does not ban literal category nouns.
2. **Example** *(1 concrete tool/ritual object standing for a broader service)* — default choice when `BRIEF.md` requires `<3s` first-glance category decoding without literal product clichés.
3. **Symbolic** *(established cultural sign such as arch, shield, or bolt)* — permitted when `BRIEF.md` spans `>= 2` product pillars and category clichés are excluded in Stage 2 Banlist.
4. **Arbitrary** *(invented pure geometry with zero pictorial referent)* — permitted **only** with `Mark Architecture = combination` (never standalone symbol-only at launch) paired with `1` dedicated primary brand hue.
