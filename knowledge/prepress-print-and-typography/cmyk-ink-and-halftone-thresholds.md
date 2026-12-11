---
id: "cmyk-ink-and-halftone-thresholds"
title: "CMYK Total Ink Coverage, Halftone Tint Floor, and Reversed Type Thresholds"
object_type: "guide"
domain: "print-prepress"
description: "Deterministic CMYK TAC limits (<= 300% coated, <= 280% uncoated), >= 7% halftone tint floor, 100% single-plate small text, and reversed type rules."
when:
  - "Auditing brand color tokens or SVG assets for offset/packaging CMYK print safety in export_brand_tokens.py and verify_svg_suite.py."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/prepress-print-and-typography-261211/sources/icc-fogra39.txt"
    sha256: "5b4388fff1dcf2cacfc5c438c55ca1c8fa33b7c9430a3f8787ac76d487556582"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/icc-fogra47.txt"
    sha256: "93dac0f957d50705eab8f7e2158d14897091aab9507634c2fb50992e41fdf5b2"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-tic.txt"
    sha256: "4b8ac84b3117fe3aea554de5794a441c46ed8deaba46f3bc954fca7677242e8a"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-preflight.txt"
    sha256: "bf381f75af604c78c3ff33580a91bb9b6753d152a14e6214ddaee1333eb51aaf"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/pw-tint.txt"
    sha256: "ea47da52a024bcbb758cab321e9c7f6594c3df044bfda774f0c1caa04f9a786d"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-rich-black.txt"
    sha256: "b8d3f3b499f2fa85ff2dce6319781ec588c18e21d0976fd8e02335702f34c0fd"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-reversed-type.txt"
    sha256: "214a581e8f5a6224f7ed16806e9b8aac8c4a8fcfe44a61fa06d80261b88d1c58"
link_types:
  - link_type: "cites"
    target_id: "cmyk-total-ink-coverage-limits"
  - link_type: "cites"
    target_id: "halftone-minimum-tint-and-small-text-plate"
  - link_type: "cites"
    target_id: "rich-black-small-text-registration-failure"
  - link_type: "cites"
    target_id: "reversed-type-serif-clog-failure"
  - link_type: "about"
    target_id: "iso-12647-fogra-prepress"
---

## Purpose

Establish unambiguous CMYK Total Area Coverage (TAC) ceilings, halftone highlight dot floors, single-plate small-text rules, and reversed-type minimums for `brand-design-workflow-kit` token export and SVG audit tooling (`export_brand_tokens.py`, `verify_svg_suite.py`).

## When to Use / When NOT

- **Use when:** Defining or validating CMYK print color roles, running `verify_svg_suite.py --check-cmyk`, or locking small-text and knockout typography specs for offset, web offset, or carton print surfaces.
- **Do NOT use for:** Screen-only sRGB contrast checks (use WCAG 2.2 luminance gates instead) or reversed white-ink (`mono_white`, `on_dark`) SVG variants printed over dark substrates or solid carrier shapes.

## Core Knowledge Content

### 1. Substrate-Calibrated CMYK Total Ink Coverage (TAC / TIC) Ceilings

Commercial offset profiles and prepress references calibrate maximum Total Area Coverage (`C + M + Y + K`) to paper absorbency and drying mechanism: SWOP sets a `300%` baseline ceiling, coated sheetfed profiles tolerate roughly `300%–340%` (e.g., Fogra39), whereas uncoated and non-heatset stocks must remain lower (`240%–260%` for web non-heatset, `<= 280%` conservative repo ceiling across uncoated sheetfed/Fogra47 jobs). Across `brand-design-workflow-kit`, `export_brand_tokens.py` deterministically flags `total_ink_pct > 300` as `tac_exceeded` (coated) and `total_ink_pct > 280` as `tac_uncoated_risk`.

<!-- ease:claim id=cmyk-total-ink-coverage-limits -->

### 2. Halftone Minimum Tint Floor and Single-Plate Small Text

Ghent Workgroup (GWG) preflight rules verify that subtle screen tints do not fall below the press highlight dot floor, because very faint screens disappear inconsistently on plate or blanket transfer. In addition, small black/dark body type and fine rules should stay on a single `100%` process ink plate (`max_plate_pct == 100`) rather than halftone screens (`< 100%`) or multi-plate builds, which break dot edges and lose crisp stroke definition (`verify_svg_suite.py --check-cmyk` flags `0 < max_plate < 7` via `[cmyk-tint-floor]`, while exempting carrier-backed and reversed dark-background variants).

<!-- ease:claim id=halftone-minimum-tint-and-small-text-plate -->

## Failure Modes (Mandatory)

### 1. Multi-Plate Rich Black on Small Text and Thin Rules

Setting small typography (`< 10 pt` / fine hairlines) in multi-plate rich black (`C+M+Y+K` builds intended only for large solids) causes chromatic color fringing along glyph edges whenever press registration shifts even fractionally. Small black text and thin borders must stay pure `0/0/0/100` (`K100`) single-plate black.

<!-- ease:claim id=rich-black-small-text-registration-failure -->

### 2. Ink Spread and Stroke Clogging in Reversed (Knockout) Type

On offset presses, wet ink surrounding reversed white-on-dark typography spreads slightly inward into the unprinted letterforms, swelling strokes and closing narrow counters—particularly in thin serif horizontals and delicate terminals. Avoid delicate high-contrast serifs in small dark-field knockouts, and enforce `>= 10 pt` offset (`>= 8 pt` digital press) floors or open sans/slab letterforms.

<!-- ease:claim id=reversed-type-serif-clog-failure -->
