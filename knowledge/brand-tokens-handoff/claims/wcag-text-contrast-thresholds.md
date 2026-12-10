---
id: "wcag-text-contrast-thresholds"
title: "WCAG 2.2 SC 1.4.3 requires at least 4.5:1 contrast for normal text and 3:1 for large-scale"
object_type: "claim"
status: "active"
statement: "WCAG 2.2 SC 1.4.3 requires at least 4.5:1 contrast for normal text and 3:1 for large-scale text."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a09", "a19", "a20"]
evidence:
  - atom: "a09"
    run: "brand-tokens-handoff-261210"
    source: "www-w3-org-wai-wcag22-understanding-contrast-minimum-html"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/wcag22-contrast-minimum.txt"
    quote: "The visual presentation of text and images of text has a contrast ratio of at least 4.5:1, except for the following:\nLarge Text\nLarge-scale text and images of large-scale text have a contrast ratio of at least 3:1;"
  - atom: "a19"
    run: "brand-tokens-handoff-261210"
    source: "webaim-org-articles-contrast"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/webaim-contrast.txt"
    quote: "Large text is easier to read, so the contrast requirement is reduced to 3:1. WCAG defines large text as text that is 18pt and larger, or 14pt and larger if it is bold."
  - atom: "a20"
    run: "brand-tokens-handoff-261210"
    source: "developer-mozilla-org-en-us-docs-web-accessibility-guides"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/mdn-color-contrast.txt"
    quote: "Text and its background should have a contrast ratio of at least 4.5:1.\nHeading (or just larger) text should have a ratio of at least 3:1. Larger text is defined as at least 18pt, or 14pt bold.\n1.4.6 Enhanced contrast (AAA)\nThis follows, and builds on, criterion 1.4.3.\nText and its background should have a contrast ratio of at least 7:1.\nHeading (or just larger) text should have a ratio of at least 4.5:1."
link_types:
  - link_type: "supported-by"
    target_id: "www-w3-org-wai-wcag22-understanding-contrast-minimum-html"
  - link_type: "supported-by"
    target_id: "webaim-org-articles-contrast"
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-accessibility-guides"
  - link_type: "about"
    target_id: "wcag-2-2"
---

## Statement

WCAG 2.2 SC 1.4.3 requires at least 4.5:1 contrast for normal text and 3:1 for large-scale text.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
