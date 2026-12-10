---
id: "wcag-contrast-thresholds"
title: "WCAG 2.2 Contrast Thresholds for Text vs. UI Components"
object_type: "decision-record"
domain: "brand-tokens-handoff"
description: "Mandatory WCAG 2.2 AA contrast floors for normal text, large text, active UI components, no-rounding rule, logotype exemptions, and sRGB luminance threshold reconciliation."
when:
  - "Enforcing WCAG 2.2 pass/fail gates in export_brand_tokens.py, verify_svg_suite.py, and test_tokens_and_cvd.py."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/brand-tokens-handoff-261210/sources/wcag22-spec.txt"
    sha256: "015113a730fecc9c472f5789c184b694b8acc0dc1c1e729b1674132dee92948d"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/wcag22-contrast-minimum.txt"
    sha256: "967bd5192a783c0beb11f0308653f06db42af252823b944e90000d653bd1520b"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/wcag22-non-text-contrast.txt"
    sha256: "6c97c0990c83d8f149e0e13624170235cdd58916c23e6dfd7fd7d1c49b3863f0"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/webaim-contrast.txt"
    sha256: "b309cdeba043cf0650624e26b7d874a23fa6ad8a910e40c6b54403128faf3cda"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/mdn-color-contrast.txt"
    sha256: "79e37627b5d8fa32d50a3dee5f4c3d16acdc33cc4f9b4cf9943c4bd28bf808c9"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/exec-audit-repo-rules.txt"
    sha256: "9a39c840e9e8642e74a2d128ed43a58ac9bb3e6f43b77729c321ec915af1c09d"
link_types:
  - link_type: "cites"
    target_id: "wcag-text-contrast-thresholds"
  - link_type: "cites"
    target_id: "wcag-non-text-contrast-threshold"
  - link_type: "cites"
    target_id: "wcag-logo-exemption-boundary"
  - link_type: "cites"
    target_id: "wcag-luminance-linearization-threshold"
  - link_type: "cites"
    target_id: "wcag-no-rounding-failure-mode"
  - link_type: "cites"
    target_id: "wcag-luminance-legacy-threshold-contradiction"
  - link_type: "about"
    target_id: "wcag-2-2"
  - link_type: "depends-on"
    target_id: "dtcg-token-structure"
---

## Purpose

Define the mandatory WCAG 2.2 AA contrast thresholds separating text from UI components/graphical objects, establish the strict no-rounding comparison rule, and resolve the sRGB relative luminance linearization constant mismatch (`0.03928` vs `0.04045`) across `export_brand_tokens.py` and `verify_svg_suite.py`.

## When to Use / When NOT

- **Use when:** Computing contrast ratios, enforcing Pass/Fail contrast gates in `export_brand_tokens.py` or `verify_svg_suite.py`, or validating brand-to-UI color token pairs (such as `Wing`'s `#2DD4BF` accent and `#646E7A` muted grey) in `tests/test_tokens_and_cvd.py`.
- **Do NOT use for:** Subjective brand color harmony, CMYK ink gamut warnings, or WCAG AAA (7:1) targets unless explicitly requested by a project brief.

## Core Knowledge Content

### 1. Text Contrast Thresholds (WCAG 2.2 SC 1.4.3 — Level AA)

Normal text and images of text must achieve a minimum contrast ratio of **4.5:1** against their background. Large-scale text—defined as at least **18pt** regular (24px) or **14pt** bold (18.66px)—must achieve at least **3:1**.

<!-- ease:claim id=wcag-text-contrast-thresholds -->

### 2. UI Component & Graphical Object Thresholds (WCAG 2.2 SC 1.4.11 — Level AA)

Active user interface components (buttons, borders, focus indicators, selected states) and meaningful graphical objects (standalone icons, chart lines) must achieve at least **3:1** contrast against **every adjacent color**, not just a single page background.

<!-- ease:claim id=wcag-non-text-contrast-threshold -->

### 3. Logotype and Inactive-Control Exemption Boundary

Pure brand logotypes/wordmarks and disabled/inactive UI controls are exempt from WCAG contrast minimums; however, once a brand color is handed off into active UI controls, links, focus rings, or body/label copy, full SC 1.4.3 / SC 1.4.11 thresholds apply.

<!-- ease:claim id=wcag-logo-exemption-boundary -->

### 4. Canonical sRGB Relative Luminance Constant (`0.04045`)

WCAG 2.2 defines sRGB channel linearization using threshold **`0.04045`** (updated in May 2021 from the legacy WCAG 2.0 value `0.03928`). Although W3C notes the difference has no practical effect on standard 8-bit contrast outcomes, unifying all scripts on `0.04045` eliminates internal formula drift.

<!-- ease:claim id=wcag-luminance-linearization-threshold -->

## Failure Modes (Mandatory)

- **Rounding Up Marginal Contrast Ratios:** WCAG 2.2 and WebAIM explicitly prohibit rounding computed ratios up to pass (e.g., `4.499:1` or `#777777` at `4.47:1` fails `4.5:1`; `2.999:1` fails `3:1`). Because `export_brand_tokens.py` currently returns `round((hi + 0.05) / (lo + 0.05), 2)`, threshold checks must compare the **unrounded** float before formatting for display.

<!-- ease:claim id=wcag-no-rounding-failure-mode -->

- **Internal Formula Contradiction (`0.03928` vs `0.04045`):** Execution inspection proves `export_brand_tokens.py` (`relative_luminance`) and `verify_svg_suite.py` (`relative_luminance`) still hardcode `0.03928`, contradicting `simulate_cvd_image` in `verify_svg_suite.py` (`0.04045`) and WCAG 2.2 (`0.04045`). Resolution: standardize every sRGB linearization helper in the kit on `0.04045`.

<!-- ease:claim id=wcag-luminance-legacy-threshold-contradiction -->
