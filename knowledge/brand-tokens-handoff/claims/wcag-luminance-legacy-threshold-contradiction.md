---
id: "wcag-luminance-legacy-threshold-contradiction"
title: "export_brand_tokens.py and verify_svg_suite.py still hardcode legacy WCAG 2.0 threshold 0."
object_type: "claim"
status: "active"
statement: "export_brand_tokens.py and verify_svg_suite.py still hardcode legacy WCAG 2.0 threshold 0.03928 in relative_luminance while WCAG 2.2 and simulate_cvd_image use 0.04045."
claim_type: "CONTRADICTION"
confidence: "HIGH"
atom_ids: ["a15"]
evidence:
  - atom: "a15"
    run: "brand-tokens-handoff-261210"
    source: "local-evidence-brand-tokens-handoff-261210-sources-exec"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/exec-audit-repo-rules.txt"
    quote: "EBT_REL_LUM_LINE: ['return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4']\nVSS_REL_LUM_LINE: ['return cf / 12.92 if cf <= 0.03928 else ((cf + 0.055) / 1.055) ** 2.4']\nVSS_CVD_LIN_LINE: ['(i / 255.0) / 12.92 if (i / 255.0) <= 0.04045 else ((i / 255.0 + 0.055) / 1.055) ** 2.4']"
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-brand-tokens-handoff-261210-sources-exec"
  - link_type: "contradicts"
    target_id: "wcag-luminance-linearization-threshold"
  - link_type: "about"
    target_id: "wcag-2-2"
resolution: "WCAG 2.2 (May 2021 update) supersedes legacy 0.03928 with canonical 0.04045; unify export_brand_tokens.py and verify_svg_suite.py relative_luminance on 0.04045 to match simulate_cvd_image and WCAG 2.2."
---

## Statement

export_brand_tokens.py and verify_svg_suite.py still hardcode legacy WCAG 2.0 threshold 0.03928 in relative_luminance while WCAG 2.2 and simulate_cvd_image use 0.04045.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
