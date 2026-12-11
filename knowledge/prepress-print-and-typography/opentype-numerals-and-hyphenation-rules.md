---
id: "opentype-numerals-and-hyphenation-rules"
title: "OpenType Numeral Variants and Editorial Hyphenation Rules"
object_type: "guide"
domain: "typography-css"
description: "Deterministic CSS font-variant-numeric selection (oldstyle-nums, lining-nums, tabular-nums) and anti-river ragged-right / hyphenation controls."
when:
  - "Generating brand CSS typography tokens, DESIGN.md type rules, or EPUB editorial stylesheets in ebook-vn-studio."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/prepress-print-and-typography-261211/sources/mdn-font-variant-numeric.txt"
    sha256: "2f55ab73f6a62ee15cab456e1c888844d2e88ca539b6bf5f71337cd1653b2c3e"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/mdn-hyphens.txt"
    sha256: "ada17cd5add1a787bf7b115c86b97940ad91675d80d65b8ed6226490182f9e82"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/wiki-text-figures.txt"
    sha256: "2b2c58fe738f33320568efafaccaf158a28f1f45bf791a4aaeadc7527a3774bf"
link_types:
  - link_type: "cites"
    target_id: "opentype-numeral-variants-and-hyphenation"
  - link_type: "about"
    target_id: "w3c-css-fonts-and-text"
---

## Purpose

Standardize OpenType numeral glyph selection and anti-river ragged-right / hyphenation defaults across UI/brand CSS outputs (`03_form_typography_and_color_craft.md`) and Vietnamese ebook stylesheets (`ebook-vn-studio/kit/polish_typography.py`).

## When to Use / When NOT

- **Use when:** Styling running prose numerals vs. financial tables, telemetry readouts, uppercase headlines, callout boxes, blockquotes, or table cells in CSS or EPUB HTML.
- **Do NOT use for:** Non-OpenType fallback fonts that ship only single default tabular lining figures (verify the target font supports `onum`, `lnum`, and `tnum` tables before shipping).

## Core Knowledge Content

### 1. Deterministic `font-variant-numeric` Figure Mapping and Ragged-Right Hyphenation

CSS `font-variant-numeric` maps directly to OpenType numeral tables so figure proportions and heights match their reading context without ambiguous prose interpretation: use `oldstyle-nums proportional-nums` for running body copy so numerals harmonize with lowercase x-height; use `lining-nums tabular-nums` for UI telemetry, price lists, and numeric tables so cap-height and column widths stay strictly aligned; use `lining-nums` for all-caps headlines and short badges; and enforce `text-align: left; hyphens: none; -webkit-hyphens: none;` on narrow containers (`blockquote, td, th, p.callout-box`, as implemented in `ebook-vn-studio/kit/polish_typography.py`) so word-gap stretching and awkward breaks cannot tear narrow boxes.

<!-- ease:claim id=opentype-numeral-variants-and-hyphenation -->

## Failure Modes (Mandatory)

1. **White-Space Rivers in Narrow Justified Columns:** Setting `text-align: justify` with `hyphens: none` inside narrow sidebars, table cells, or callout boxes forces word spaces to stretch unevenly, forming vertical/diagonal white-space gaps ("rivers") that break reading rhythm. Lock narrow containers to ragged-right (`text-align: left`) without justification.
2. **Column Jitter and All-Caps Mismatch:** Using default proportional numerals (`proportional-nums`) inside numeric columns causes right-aligned totals to zigzag (`1` narrower than `8`), while mixing `oldstyle-nums` into uppercase headlines breaks the baseline/cap-height rectangle.
3. **Orphan Hyphenated Endings:** Leaving `hyphens: auto` on short callout headings or narrow display boxes splits short names and creates distracting stacked hyphens at the right margin.
