---
id: "repo-prepress-and-typography-verification"
title: "Verification Record: Distilled Prepress, Typography, and Signage Rules Across Kit Repos"
object_type: "decision-record"
domain: "brand-workflow-verification"
description: "Cross-check of distilled single-meaning quantitative thresholds in brand-design-workflow-kit, ebook-vn-studio, and design-os-origami against public specs and executable tests."
when:
  - "Reviewing provenance, test coverage, and regulatory calibration (including ADA 703.5.5 vs general wayfinding floor) for distilled print and typography rules."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/prepress-print-and-typography-261211/sources/exec-cmyk-safety-probe.txt"
    sha256: "5d82a17c176ff112ef31a15a36d5d23c3c10089812b017a7f1b88db6fce38dc5"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/exec-unittest-tokens-cvd.txt"
    sha256: "151a99a5b503d021abf1c899ad5b4c5b37fbfe87e532c0710e5ab8363099f2fe"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/icc-fogra39.txt"
    sha256: "5b4388fff1dcf2cacfc5c438c55ca1c8fa33b7c9430a3f8787ac76d487556582"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/doj-ada-2010.txt"
    sha256: "4d2a0fcd1d12499b46b4ca80320409e146bdc362147c23db1cb5cff61909d726"
link_types:
  - link_type: "cites"
    target_id: "repo-cmyk-and-typography-guards-verified"
  - link_type: "cites"
    target_id: "cmyk-total-ink-coverage-limits"
  - link_type: "cites"
    target_id: "halftone-minimum-tint-and-small-text-plate"
  - link_type: "cites"
    target_id: "opentype-numeral-variants-and-hyphenation"
  - link_type: "cites"
    target_id: "packaging-bleed-and-ink-free-glue-reserve"
  - link_type: "cites"
    target_id: "signage-viewing-distance-cap-height"
  - link_type: "about"
    target_id: "iso-12647-fogra-prepress"
  - link_type: "about"
    target_id: "w3c-css-fonts-and-text"
  - link_type: "about"
    target_id: "ada-703-and-carton-prepress"
  - link_type: "depends-on"
    target_id: "cmyk-ink-and-halftone-thresholds"
  - link_type: "depends-on"
    target_id: "opentype-numerals-and-hyphenation-rules"
  - link_type: "depends-on"
    target_id: "packaging-bleed-glue-and-signage-scale"
---

## Purpose

Record deterministic cross-verification of the quantitative prepress, OpenType typography, packaging dieline, and signage thresholds distilled from design literature into `brand-design-workflow-kit`, `ebook-vn-studio`, and `design-os-origami`, anchoring each threshold to independent public specifications and live Python execution results.

## When to Use / When NOT

- **Use when:** Auditing whether repo rule numbers match real prepress/accessibility specifications or updating `03_*`, `04_*`, `export_brand_tokens.py`, `verify_svg_suite.py`, `polish_typography.py`, or `es-origami-cad`.
- **Do NOT use for:** Aesthetic taste decisions (`Mark Architecture`, `Hero Taste Anchors`, or color palette mood).

## Core Knowledge Content

### 1. Executable Verification of CMYK Prepress Guards (`export_brand_tokens.py` & `tests/test_tokens_and_cvd.py`)

Direct execution of `export_brand_tokens.evaluate_cmyk_print_safety` and `tests/test_tokens_and_cvd.py` confirms that coated TAC `> 300%`, uncoated TAC `> 280%`, faint highlight tints `< 7%` (`max_plate < 7`), and non-`100%` small-text inks (`max_plate < 100`) are deterministically caught alongside W3C DTCG export and CVD simulation tests.

<!-- ease:claim id=repo-cmyk-and-typography-guards-verified -->

### 2. Corroborated Public Thresholds Across All 3 Repos

1. **CMYK TAC Limits (`<= 300%` coated / `<= 280%` uncoated):** Confirmed against ICC Fogra39 (`300%–330%`), SWOP (`300%`), uncoated/non-heatset web (`240%–260%` / Fogra47), and Prepressure TAC documentation.

<!-- ease:claim id=cmyk-total-ink-coverage-limits -->

2. **Highlight Tint Floor (`>= 7%`) & `100%` Single-Plate Small Text:** Confirmed via Ghent Workgroup (GWG) preflight minimum-tint checks, PrintWiki tint definitions, and offset registration guidance.

<!-- ease:claim id=halftone-minimum-tint-and-small-text-plate -->

3. **OpenType Numerals (`oldstyle-nums`, `lining-nums`, `tabular-nums`) & Anti-River Hyphenation:** Confirmed directly against MDN CSS `font-variant-numeric`, `hyphens`, and Wikipedia Text Figures specifications (`ebook-vn-studio/kit/polish_typography.py` enforces `text-align: left; hyphens: none` on narrow `blockquote, td, th, p.callout-box`).

<!-- ease:claim id=opentype-numeral-variants-and-hyphenation -->

4. **Packaging Bleed (`>= 3 mm`), Ink-Free Glue Flaps, and Inward Fold Shrinkage:** Confirmed against Ghent Workgroup packaging specs, Prepressure bleed/folding documentation, and folding carton standards enforced in `design-os-origami`.

<!-- ease:claim id=packaging-bleed-and-ink-free-glue-reserve -->

### 3. Calibration Note: Regulated ADA Signage vs. General Legibility Floor

`04_surface_physics_and_peer_critique.md` sets a general graphic-design absolute legibility floor of `>= 25 mm` per `10 m` (`2.5 mm/m`, e.g., `7.5 mm` at `3 m`). Verification against **U.S. DOJ / Access Board ADA 2010 Standards Table 703.5.5** establishes a critical regulatory boundary: ADA-regulated accessible architectural signage requires `16 mm` (`5/8 in`) up to `1830 mm` (`6 ft`), plus `3.2 mm` (`1/8 in`) per additional `305 mm` (`1 ft`, roughly `~10.5 mm/m`, yielding `~102 mm` at `10 m`). Thus, `2.5 mm/m` applies strictly as an unregulated display minimum, never as an architectural accessibility threshold.

<!-- ease:claim id=signage-viewing-distance-cap-height -->

## Failure Modes (Mandatory)

1. **Over-Claiming Unregulated Floors as Legal Compliance:** Applying the `2.5 mm/m` graphic-design eye-legibility minimum to regulated architectural wayfinding fails ADA §703.5.5 (`16 mm` base + `3.2 mm/ft` above `6 ft`).
2. **Threshold Ambiguity Without Automated Gates:** Leaving print/typography rules as prose suggestions instead of boolean checks (`tac_exceeded`, `[cmyk-tint-floor]`, deterministic CSS rules) allows subjective interpretation across agent turns.
3. **Exempted Asset False Positives:** Auditing white/off-white reversed logos (`02_symbol_mono_white.svg`) under highlight-dot rules without filename/carrier exemptions creates false prepress failures.
