---
id: "dtcg-token-structure"
title: "W3C DTCG 2025.10 JSON Structure for brand-tokens.json"
object_type: "guide"
domain: "brand-tokens-handoff"
description: "Mandatory W3C DTCG 2025.10 token schema, value types, aliasing, extensions, and drift audit for export_brand_tokens.py and test_tokens_and_cvd.py."
when:
  - "Updating export_brand_tokens.py or validating brand-tokens.json handoff to Style Dictionary v4+ and UI design systems."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-format-2025-10.txt"
    sha256: "02d15de1fab953d98be0e383c07b0e4005a19430d283486a3e54ce9649921e25"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-color-2025-10.txt"
    sha256: "18b899720c6a6364c99f7582ea448df37a52d7679638631e254173ce59353ab8"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/style-dictionary-dtcg.txt"
    sha256: "11e2c4d8a917dbc96bd73b2efefa5745164925a184a18213f432ddaa4623da8d"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/exec-audit-repo-rules.txt"
    sha256: "9a39c840e9e8642e74a2d128ed43a58ac9bb3e6f43b77729c321ec915af1c09d"
  - uri: "_evidence/brand-tokens-handoff-261210/sources/exec-unittest-tokens-cvd.txt"
    sha256: "f87e28f88b04f2ee549e74a9d3b3b7b654d965fcfc687531ac05fd9beee20178"
link_types:
  - link_type: "cites"
    target_id: "dtcg-value-and-type-properties"
  - link_type: "cites"
    target_id: "dtcg-alias-reference-syntax"
  - link_type: "cites"
    target_id: "dtcg-color-object-format"
  - link_type: "cites"
    target_id: "dtcg-dimension-and-typography-types"
  - link_type: "cites"
    target_id: "dtcg-extensions-and-repo-drift"
  - link_type: "cites"
    target_id: "repo-current-test-coverage-baseline"
  - link_type: "about"
    target_id: "w3c-dtcg-2025-10"
---

## Purpose

Lock the mandatory W3C Design Tokens Community Group (DTCG) **2025.10** JSON structure rules for `tokens/brand-tokens.json` emitted by `.agents/skills/brand-design/scripts/export_brand_tokens.py` and verified by `tests/test_tokens_and_cvd.py` when handing off brand tokens to downstream UI toolchains (Style Dictionary v4+, Figma Variables, and design-system builds).

## When to Use / When NOT

- **Use when:** Updating `build_dtcg_tokens()` in `export_brand_tokens.py`, writing schema assertions in `tests/test_tokens_and_cvd.py`, or validating `brand-tokens.json` compatibility with Style Dictionary v4+ and W3C DTCG 2025.10 parsers.
- **Do NOT use for:** Color psychology, aesthetic palette taste, brand naming, or CMYK press-proof profiles (out of scope for this pack).

## Core Knowledge Content

### 1. Reserved Token Properties (`$value` and `$type`)

Every token object in `brand-tokens.json` is identified by the reserved `$value` property; token keys cannot be named `$value`. The `$type` property must be a case-sensitive JSON string matching a defined DTCG type (either on the token itself or inherited from an ancestor group), and Style Dictionary v4+ supports this `$value`/`$type` format natively.

<!-- ease:claim id=dtcg-value-and-type-properties -->

### 2. Two-Tier Aliasing (`primitive` → `semantic`)

Semantic tokens reference primitive tokens using curly-brace dot-path syntax (`{primitive.color.primary}`), which W3C DTCG 2025.10 retains for developer ergonomics alongside optional JSON Pointer (`$ref`) syntax for fine-grained property references.

<!-- ease:claim id=dtcg-alias-reference-syntax -->

### 3. Color Token Value Object (DTCG Color Module 2025.10)

Under W3C DTCG Color Module 2025.10, a `color` token's `$value` is a structured object with required `colorSpace` (e.g., `"srgb"`) and `components` array (normalized numeric channels), plus an optional `alpha` (default `1`) and an optional 6-digit CSS `hex` fallback string (`#RRGGBB` — never 8-digit hex, to avoid conflicting with `alpha`).

<!-- ease:claim id=dtcg-color-object-format -->

### 4. Dimension and Typography Composite Token Value Types

In W3C DTCG 2025.10, `dimension` tokens (spacing, radius, fontSize, letterSpacing) must store `$value` as an object `{ "value": <number>, "unit": "px" | "rem" }` rather than a concatenated CSS string. Inside `typography` composite tokens, `lineHeight` must be a numeric multiplier of `fontSize` (e.g., `1.1`, `1.55`), not a quoted string.

<!-- ease:claim id=dtcg-dimension-and-typography-types -->

### 5. Current Test Suite Baseline in `brand-design-workflow-kit`

Running `tests/test_tokens_and_cvd.py` confirms the existing 3-test suite currently passes while asserting legacy draft string values (`"#0f172a"`) rather than DTCG 2025.10 object structures, so any migration to strict 2025.10 compliance requires updating both `export_brand_tokens.py` and `tests/test_tokens_and_cvd.py` together.

<!-- ease:claim id=repo-current-test-coverage-baseline -->

## Failure Modes (Mandatory)

- **Draft-to-2025.10 Value Drift & Vendor Extension Discipline:** Tool-specific metadata (such as `wcag_contrast` and `print_cmyk`) must live under a vendor-specific key inside `$extensions` (e.g., `$extensions.brandkit`), and converters such as Style Dictionary's helper do not auto-fix non-standard `$type` names (like `"size"` instead of `"dimension"`). Execution proof against `export_brand_tokens.py` shows it currently emits bare strings for color (`'#23272e'`), dimension (`'16px'`), and typography `lineHeight` (`'1.1'`), which will fail strict W3C DTCG 2025.10 schema validators unless migrated to object/numeric forms or explicitly documented as legacy draft-compatible output.

<!-- ease:claim id=dtcg-extensions-and-repo-drift -->
