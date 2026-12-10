---
id: "trade-dress-packaging-boundaries"
title: "Product Packaging Trade Dress & Anti-Imitation Boundaries"
object_type: "decision-record"
domain: "visual-study-translation"
description: "Defines how distinctive non-functional packaging silhouettes, color combinations, and overall commercial image are protected under trademark/trade dress law."
when:
  - "Translating real-world packaging, bottle, box, or surface photography references into applied brand visual studies."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/visual-study-translation-261210/sources/uspto-what-trademark.txt"
    sha256: "5d1418b79d8e41634d2d86a09d9406c972992ea08d9ae0f26ba0471a8a2e29d0"
  - uri: "_evidence/visual-study-translation-261210/sources/uspto-strong-trademarks.txt"
    sha256: "9105e83d856a6c3ee35ab1ac1452821cdbe8d683142887b51d71974a392c3dca"
  - uri: "_evidence/visual-study-translation-261210/sources/wipo-trademarks.txt"
    sha256: "fb16450bc54ace314429bcc949c675416a8c7e6b56a847a4d507aa2094943c4e"
  - uri: "_evidence/visual-study-translation-261210/sources/wiki-trade-dress.txt"
    sha256: "cbffccc49f6e0205d188a2399f735a58c905598893acb68406bd7713a4e9a26f"
link_types:
  - link_type: "cites"
    target_id: "trade-dress-protects-distinctive-nonfunctional-packaging"
  - link_type: "cites"
    target_id: "trade-dress-confusion-failure-mode"
  - link_type: "cites"
    target_id: "visual-study-regex-blindspot-baseline"
  - link_type: "about"
    target_id: "packaging-trade-dress-doctrine"
---

## Purpose

Define why trademark and trade-dress law protects distinctive, non-functional product packaging and overall visual appearance even when copyright law permits borrowing abstract layout ideas or lighting styles.

## When to Use / When NOT

- **Use when:** Evaluating packaging, container, bottle, box, storefront, or color-blocking references during Stage 1/Stage 3B or Post-Stage 5 `visual_study.py` translation.
- **Do NOT use for:** Evaluating pure software/code similarity or purely utilitarian shipping engineering features.

## Core Knowledge Content

### 1. Packaging Trade Dress, Distinctiveness & the Functionality Bar

Under USPTO, WIPO, and Lanham Act principles, trademark and trade-dress protection covers signs, three-dimensional packaging shapes, container silhouettes, and distinguishing color combinations that identify commercial source to consumers. Product packaging can be inherently distinctive (unlike product design, which always requires acquired secondary meaning), provided the claimed features are non-functional—meaning utilitarian handles or structural shapes essential to basic packaging function are excluded from monopoly.

<!-- ease:claim id=trade-dress-protects-distinctive-nonfunctional-packaging -->

## Failure Modes (Mandatory)

- **Likelihood of Confusion via Packaging Imitation:** Copying or closely mimicking a competitor's distinctive packaging trade dress (e.g., exact bottle contour, signature box proportion, or recognizable color-blocking trade dress) creates actionable likelihood of confusion as to commercial origin, sponsorship, or approval under Lanham Act standards—even if the brand name or wordmark is swapped.

<!-- ease:claim id=trade-dress-confusion-failure-mode -->

- **Unchecked Trade-Dress Cloning in `visual_study.py`:** Baseline execution audit proves `visual_study.py`'s `validate_study_references` previously accepted explicit trade-dress cloning instructions (e.g., `"Copy exact bottle silhouette and packaging trade dress lighting"`) with `errors: []` because `PRINCIPLE_LEVER_RE` only matched the word `"lighting"`. Hardening `validate_study_references` to reject affirmative trade-dress/expression cloning phrases is mandatory to enforce this boundary deterministically.

<!-- ease:claim id=visual-study-regex-blindspot-baseline -->
