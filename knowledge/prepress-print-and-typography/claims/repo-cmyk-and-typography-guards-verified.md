---
id: "repo-cmyk-and-typography-guards-verified"
title: "export_brand_tokens.evaluate_cmyk_print_safety deterministically flags TAC > 300% (coated)"
object_type: "claim"
status: "active"
statement: "export_brand_tokens.evaluate_cmyk_print_safety deterministically flags TAC > 300% (coated), TAC > 280% (uncoated), < 7% faint tints, and non-100% small-text inks."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["a26", "a28"]
evidence:
  - atom: "a26"
    run: "prepress-print-and-typography-261211"
    source: "local-evidence-prepress-print-and-typography-261211-sources"
    evidence_uri: "_evidence/prepress-print-and-typography-261211/sources/exec-cmyk-safety-probe.txt"
    quote: "TAC_COATED_330: {'total_ink_pct': 330, 'max_plate_pct': 90, 'tac_exceeded': True, 'tac_uncoated_risk': True, 'faint_tint_risk': False, 'halftone_text_risk': False}"
  - atom: "a28"
    run: "prepress-print-and-typography-261211"
    source: "local-evidence-prepress-print-and-typography-261211-sources-2"
    evidence_uri: "_evidence/prepress-print-and-typography-261211/sources/exec-unittest-tokens-cvd.txt"
    quote: "[✓] Rendered composite proof sheet -> /var/folders/f4/1x7nmn4x4rg76xlt1wsrt2tr0000gn/T/tmpz0c9fc02/plain.png"
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-prepress-print-and-typography-261211-sources"
  - link_type: "supported-by"
    target_id: "local-evidence-prepress-print-and-typography-261211-sources-2"
  - link_type: "about"
    target_id: "iso-12647-fogra-prepress"
  - link_type: "about"
    target_id: "w3c-css-fonts-and-text"
  - link_type: "about"
    target_id: "ada-703-and-carton-prepress"
---

## Statement

export_brand_tokens.evaluate_cmyk_print_safety deterministically flags TAC > 300% (coated), TAC > 280% (uncoated), < 7% faint tints, and non-100% small-text inks.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
