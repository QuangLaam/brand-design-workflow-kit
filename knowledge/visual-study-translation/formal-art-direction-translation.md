---
id: "formal-art-direction-translation"
title: "Formal Art-Direction Translation & Substantial-Similarity Filtering"
object_type: "guide"
domain: "visual-study-translation"
description: "Operational guide separating transferable formal art-direction levers (composition, lighting, crop, material physics) from protected trade dress and expression, addressing visual_study.py baseline regex blind spots."
when:
  - "Authoring design_principle entries for references.json, generating A-C study panels, and enforcing automated validation in visual_study.py."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/visual-study-translation-261210/sources/wiki-substantial-similarity.txt"
    sha256: "b0ec94f615acb1c038d43695ac31204667ee2ae751a1036e8227ccc98d849fa9"
  - uri: "_evidence/visual-study-translation-261210/sources/wiki-composition-visual-arts.txt"
    sha256: "6b967103e427127eb9410967bb4a634d0ad112c2d81a8927c8e5dc0c717384f2"
  - uri: "_evidence/visual-study-translation-261210/sources/wiki-three-point-lighting.txt"
    sha256: "32a0001732c8be48344b699fef93f1415a52ecde701bee68ea37fdb483ec1b9a"
  - uri: "_evidence/visual-study-translation-261210/sources/exec-baseline-visual-study-audit.txt"
    sha256: "06df4b07f4c2a22093ab8f16e26fc8239aff358f0fbdbebc41d885286f5e85ef"
  - uri: "_evidence/visual-study-translation-261210/sources/exec-baseline-visual-study-tests.txt"
    sha256: "52f0b071df8df480c39279808dd3d40807b3d683b4096dc84d54c5ceec1f8218"
link_types:
  - link_type: "cites"
    target_id: "substantial-similarity-filters-unprotectable-elements"
  - link_type: "cites"
    target_id: "formal-levers-composition-and-lighting-are-transferable"
  - link_type: "cites"
    target_id: "visual-study-baseline-tests-green"
  - link_type: "cites"
    target_id: "visual-study-regex-blindspot-baseline"
  - link_type: "cites"
    target_id: "total-concept-and-feel-imitation-risk"
  - link_type: "about"
    target_id: "formal-art-direction-levers"
  - link_type: "depends-on"
    target_id: "copyright-idea-vs-expression"
  - link_type: "depends-on"
    target_id: "trade-dress-packaging-boundaries"
---

## Purpose

Provide an operational protocol for `visual_study.py` and `06_post_delivery_visual_studies.md` to extract transferable formal art-direction levers (composition, lighting, crop, generic material physics), filter out protected expression/trade dress, and verify automated test enforcement.

## When to Use / When NOT

- **Use when:** Writing `design_principle` statements in `references.json`, prompting `A–C` study panels, running the 5-Dimension Visual Study Quality Rubric, or maintaining `visual_study.py`.
- **Do NOT use for:** Stage 3A 2D logo vectorization or font packaging checks.

## Core Knowledge Content

### 1. Abstraction–Filtration Before Cross-Brand Translation

Because copyright infringement under substantial similarity applies even when surface details are modified, cross-brand translation must apply an abstraction–filtration step: strip away unprotectable ideas, functional constraints, *scènes à faire*, and protected competitor assets/trade dress, leaving only abstract formal levers to apply to the client's own approved brand kit.

<!-- ease:claim id=substantial-similarity-filters-unprotectable-elements -->

### 2. Transferable Formal Art-Direction Levers (Composition & Lighting)

Visual composition (placement, rule of thirds, rule of odds, tonal value contrast, and balance between detailed focal zones and negative rest areas) and studio lighting geometry (key light off-axis `30–45°` and elevated `30–45°`, off-camera fill reflectors controlling shadow softness) define 3D form and visual hierarchy independently of any competitor's subject matter or proprietary assets.

<!-- ease:claim id=formal-levers-composition-and-lighting-are-transferable -->

### 3. Pre-Hardening Test Baseline

Executing `tests/test_research_discipline_and_visual_study.py` before wiring these rules passes all 6 existing provenance and SHA-256 read-only integrity tests, establishing a green baseline prior to adding trade-dress cloning guards and quality-rubric enforcement.

<!-- ease:claim id=visual-study-baseline-tests-green -->

## Failure Modes (Mandatory)

- **Vague Keyword-Only Principles & Cloning Prompts:** Baseline audit demonstrates that `visual_study.py` passes both vague 2-word fillers (`"Warm lighting"`) and explicit trade-dress cloning instructions (`"Copy exact bottle silhouette and packaging trade dress lighting"`) with zero errors and zero warnings. Every `design_principle` must specify concrete formal levers (`>= 4` descriptive words naming angle/crop/material/balance) and exclude affirmative copying of competitor shapes or assets.

<!-- ease:claim id=visual-study-regex-blindspot-baseline -->

- **Total Concept & Feel Overlap in Final Boards:** Even with valid `references.json` metadata, an image-generator panel that reproduces the exact setting, material combination, and subject staging of a reference risks "total concept and feel" similarity. Run the 5-Dimension Visual Study Quality Rubric before `visual_study.py finalize` to confirm distance from source trade dress.

<!-- ease:claim id=total-concept-and-feel-imitation-risk -->
