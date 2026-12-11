---
id: "packaging-bleed-glue-and-signage-scale"
title: "Packaging Bleed, Ink-Free Glue Flaps, Fold Compensation, and Signage Cap Height"
object_type: "guide"
domain: "packaging-signage"
description: "Deterministic >= 3 mm packaging bleed, 100% ink-free adhesive flap reserve, inward fold panel reduction, and viewing-distance signage cap-height floors."
when:
  - "Specifying Stage 2 surface constraints in brand-design-workflow-kit or generating folding carton dielines in es-origami-cad and es-origami-studio."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-bleed.txt"
    sha256: "cfca872d0d60f5b071b0b4b0c8a34f612c0ed79bfd2705dd73d8615fbe23c9f1"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/wiki-bleed.txt"
    sha256: "76af50b9170b7caf76738c148adb8eef9eabd94ac2a83f89b193318cde303f94"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/gwg-packaging.txt"
    sha256: "185802410125e1dca106d38782d9f78e193d7786af8222e39625530210f8263e"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/wiki-folding-carton.txt"
    sha256: "a93e04083634331803239af05c9cc63bec087efd7060524fbd15840404807c9b"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-folding.txt"
    sha256: "2765304c29dcbef4e401bca8bb0f0c7f4ea06c7355644fc0f0ed8c81a541b405"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/access-board-ada.txt"
    sha256: "04173a3cc7e94cd0cb009b9f0619e49622510ad04ffa2a63c3a7e6070427ea90"
  - uri: "_evidence/prepress-print-and-typography-261211/sources/doj-ada-2010.txt"
    sha256: "4d2a0fcd1d12499b46b4ca80320409e146bdc362147c23db1cb5cff61909d726"
link_types:
  - link_type: "cites"
    target_id: "packaging-bleed-and-ink-free-glue-reserve"
  - link_type: "cites"
    target_id: "signage-viewing-distance-cap-height"
  - link_type: "cites"
    target_id: "bleed-omission-and-creep-failure"
  - link_type: "about"
    target_id: "ada-703-and-carton-prepress"
---

## Purpose

Codify structural dieline bleed (`>= 3 mm`), ink/varnish-free adhesive flap exclusion, inward-folding panel width compensation, and physical signage viewing-distance cap-height formulas for `design-os-origami` (`es-origami-cad`, `es-origami-studio`) and `brand-design-workflow-kit` Stage 2 surface briefs.

## When to Use / When NOT

- **Use when:** Preparing carton dielines, structural fold panels, or physical signage/wayfinding Stage 2 specifications.
- **Do NOT use for:** Digital-only screen mockups (`16px` favicon / `40px` avatar) or purely decorative packaging patterns that do not cross cut lines or structural glue tabs.

## Core Knowledge Content

### 1. Packaging Bleed (`>= 3 mm`), Ink-Free Glue Reserves, and Inward Fold Compensation

Commercial sheetfed and packaging prepress require full-bleed graphics extending at least `3 mm` (`1/8 in`, expanding to `5 mm` for heavy corrugated/board stock or multi-page runs) past every cut/trim contour, while keeping carton glue tabs strictly uncoated and free of CMYK ink, varnish, or lamination so structural adhesives bond directly to raw paperboard fibers. Simultaneously, multi-panel folding layouts (`roll-fold` brochures and nested carton flaps) must shrink each inward-tucking panel incrementally relative to outer panels to compensate for substrate caliper and mechanical fold crease buildup.

<!-- ease:claim id=packaging-bleed-and-ink-free-glue-reserve -->

### 2. Signage Viewing-Distance Cap Height (General Floor vs. ADA §703.5.5)

Physical sign typography height scales directly with horizontal viewing distance and finish legibility: regulated accessible architectural signage under **ADA 2010 Standards Table 703.5.5** measures uppercase `"I"` height at `5/8 in (16 mm)` minimum for distances up to `72 in (1830 mm)` plus `1/8 in (3.2 mm)` per additional `1 ft (305 mm)` (`~10.5 mm/m`, or `~102 mm` at `10 m`) with a non-glare contrasting finish (§703.5.1), whereas the unregulated graphic-design minimum floor in `04_surface_physics_and_peer_critique.md` (`>= 25 mm` per `10 m` = `2.5 mm/m`, e.g., `7.5 mm` at `3 m`) serves strictly as an unassisted physical legibility floor for decorative non-regulated display signage.

<!-- ease:claim id=signage-viewing-distance-cap-height -->

## Failure Modes (Mandatory)

### 1. Missing Bleed Exposed by Die-Cut Tolerance Shift

Stopping artwork or flood coats flush on the CAD cut/trim vector causes thin white unprinted slivers along finished edges whenever guillotine cuts, die-cut dies, or nested booklet creep shift by even `0.5–1.5 mm`. Every background fill crossing a cut path must carry explicit `>= 3 mm` bleed (`>= 5 mm` on heavy board/saddle-stitched builds), while varnish/ink over glue tabs causes carton seams to pop open during cold/hot-melt gluing.

<!-- ease:claim id=bleed-omission-and-creep-failure -->
