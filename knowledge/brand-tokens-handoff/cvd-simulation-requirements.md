---
id: "cvd-simulation-requirements"
title: "Color Vision Deficiency (CVD) Simulation Requirements for Brand Handoff"
object_type: "guide"
domain: "brand-tokens-handoff"
description: "Required CVD deficiency axes (protan, deutan, tritan), anomalous trichromacy scope, linear-sRGB matrix pipeline requirements, and coverage gaps in verify_svg_suite.py."
when:
  - "Auditing or extending simulate_cvd_image in verify_svg_suite.py and CVD tests in test_tokens_and_cvd.py."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/brand-tokens-handoff-261210/sources/colorspace-cvd.txt"
    sha256: "e6d94e4f7e8731d3f1b085f84ba29c0ef101449de63508aad8064dc3f260c689"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/daltonlens-understanding-cvd.txt"
    sha256: "b1d99201982c9da1b248f510b94aae0c8bc2c23ba782abd7da9b7114ed124e4c"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/nei-nih-cvd.txt"
    sha256: "357cfc73e9c0c58cd31316db7253fa80d27199258816dd00afe302592a7ffe37"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/chrome-devtools-a11y.txt"
    sha256: "d11a964b0229dacbb33c8257da5a6c4dadd2ec7eed93b30319f244ac2bb61ea3"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/exec-audit-repo-rules.txt"
    sha256: "9a39c840e9e8642e74a2d128ed43a58ac9bb3e6f43b77729c321ec915af1c09d"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/exec-unittest-tokens-cvd.txt"
    sha256: "f87e28f88b04f2ee549e74a9d3b3b7b654d965fcfc687531ac05fd9beee20178"
link_types:
  - link_type: "cites"
    target_id: "cvd-machado-three-types"
  - link_type: "cites"
    target_id: "repo-current-test-coverage-baseline"
  - link_type: "cites"
    target_id: "cvd-linear-srgb-pitfall"
  - link_type: "cites"
    target_id: "dtcg-extensions-and-repo-drift"
  - link_type: "about"
    target_id: "machado-2009-cvd"
  - link_type: "depends-on"
    target_id: "wcag-contrast-thresholds"
---

## Purpose

Specify which Color Vision Deficiency (CVD) types and mathematical pipeline invariants must be verified in `verify_svg_suite.py` (`simulate_cvd_image`, `--cvd-strip`) and `tests/test_tokens_and_cvd.py` before approving brand palettes and UI handoff tokens.

## When to Use / When NOT

- **Use when:** Auditing or extending `_CVD_MATRICES` and `simulate_cvd_image()` in `verify_svg_suite.py`, adding CVD regression tests to `tests/test_tokens_and_cvd.py`, or reviewing brand color differentiation in Stage 5 proof strips.
- **Do NOT use for:** Medical diagnosis, artistic color-grading preferences, or replacing luminance contrast checks (CVD simulation complements WCAG 2.2 contrast rather than replacing it).

## Core Knowledge Content

### 1. Mandatory Three Cone-Deficiency Axes + Anomalous Trichromacy Scope

Complete brand CVD verification must cover all three cone-deficiency axes—**protan** (L-cone / red), **deutan** (M-cone / green), and **tritan** (S-cone / blue-yellow, where tritanopia collapses blue/green, purple/red, and yellow/pink distinctions)—and account for the fact that anomalous trichromacy (partial severity `0 < s < 1`) is more common than full dichromacy (`severity = 1.0`), as unified in Machado et al. (2009) and exposed in browser tooling such as Chrome DevTools vision deficiency emulation.

<!-- ease:claim id=cvd-machado-three-types -->

### 2. Current Automated CVD Test Baseline

Executing `tests/test_tokens_and_cvd.py` passes all 3 tests while only verifying pixel transformation on `deuteranopia` and `protanopia`, leaving `tritanopia` and severity sweeps untested in CI.

<!-- ease:claim id=repo-current-test-coverage-baseline -->

## Failure Modes (Mandatory)

- **Applying CVD Matrices in Gamma-Encoded sRGB Instead of Linear RGB:** Applying 3×3 Machado (2009) matrices directly to gamma-encoded sRGB values distorts simulated colors—a documented bug later fixed in `colorspace` 2.1-0 and highlighted by DaltonLens. `verify_svg_suite.py` already decodes sRGB to linear RGB (`0.04045` threshold) before matrix multiplication and re-encodes afterward; future refactors must preserve this linear-RGB pipeline invariant.

<!-- ease:claim id=cvd-linear-srgb-pitfall -->

- **Omitting `tritanopia` in `_CVD_MATRICES`:** Execution audit of `verify_svg_suite.py` proves `_CVD_MATRICES` currently defines only `['deuteranopia', 'protanopia']` (omitting `tritanopia`), while `export_brand_tokens.py` simultaneously emits low-contrast mint accents (`#2DD4BF` on `#E5E9EF` = `1.53:1`) with no failure gate—creating a blind spot for blue-yellow / cyan-grey brand palettes.

<!-- ease:claim id=dtcg-extensions-and-repo-drift -->
