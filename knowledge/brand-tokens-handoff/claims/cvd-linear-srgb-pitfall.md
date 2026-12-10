---
id: "cvd-linear-srgb-pitfall"
title: "Accurate CVD simulation requires converting gamma-encoded sRGB to linear RGB before applyi"
object_type: "claim"
status: "active"
statement: "Accurate CVD simulation requires converting gamma-encoded sRGB to linear RGB before applying 3x3 cone-deficiency matrices."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a27", "a28"]
evidence:
  - atom: "a27"
    run: "brand-tokens-handoff-261210"
    source: "daltonlens-org-understanding-cvd-simulation"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/daltonlens-understanding-cvd.txt"
    quote: "One extra complexity is that images are typically encoded in sRGB to get properly displayed on digital monitors. So our first step will be to go from sRGB to linear RGB, and then from there to LMS."
  - atom: "a28"
    run: "brand-tokens-handoff-261210"
    source: "colorspace-r-forge-r-project-org-articles-color-vision"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/colorspace-cvd.txt"
    quote: "Up to version 2.0-3 of the package, the CVD\ntransformations had been applied to the gamma-corrected sRGB coordinates\n(following the illustrations of Machado et al.\n2009) instead of the more appropriate linear RGB coordinates.\nThe latter is the default starting from version 2.1-0 of the\npackage."
link_types:
  - link_type: "supported-by"
    target_id: "daltonlens-org-understanding-cvd-simulation"
  - link_type: "supported-by"
    target_id: "colorspace-r-forge-r-project-org-articles-color-vision"
  - link_type: "about"
    target_id: "machado-2009-cvd"
---

## Statement

Accurate CVD simulation requires converting gamma-encoded sRGB to linear RGB before applying 3x3 cone-deficiency matrices.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
