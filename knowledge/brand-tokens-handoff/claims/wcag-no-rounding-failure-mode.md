---
id: "wcag-no-rounding-failure-mode"
title: "WCAG 2.2 contrast thresholds are strict floors and computed ratios must not be rounded up "
object_type: "claim"
status: "active"
statement: "WCAG 2.2 contrast thresholds are strict floors and computed ratios must not be rounded up to pass."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a12", "a23"]
evidence:
  - atom: "a12"
    run: "brand-tokens-handoff-261210"
    source: "www-w3-org-wai-wcag22-understanding-non-text-contrast-html"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/wcag22-non-text-contrast.txt"
    quote: "When comparing the computed contrast ratio to the success criterion ratio, the computed values should not be rounded (e.g. 2.999:1 would not meet the 3:1 threshold)."
  - atom: "a23"
    run: "brand-tokens-handoff-261210"
    source: "webaim-org-articles-contrast"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/webaim-contrast.txt"
    quote: "You cannot round a contrast ratio up to 4.5:1. For example, #777777—a commonly-used shade of gray with a 4.47:1 contrast ratio—does not meet this requirement"
link_types:
  - link_type: "supported-by"
    target_id: "www-w3-org-wai-wcag22-understanding-non-text-contrast-html"
  - link_type: "supported-by"
    target_id: "webaim-org-articles-contrast"
  - link_type: "about"
    target_id: "wcag-2-2"
---

## Statement

WCAG 2.2 contrast thresholds are strict floors and computed ratios must not be rounded up to pass.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
