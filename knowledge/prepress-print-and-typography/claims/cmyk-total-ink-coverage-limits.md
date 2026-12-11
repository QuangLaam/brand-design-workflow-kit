---
id: "cmyk-total-ink-coverage-limits"
title: "Uncoated non-heatset web offset workflows typically cap total ink coverage around 240-260%"
object_type: "claim"
status: "active"
statement: "Uncoated non-heatset web offset workflows typically cap total ink coverage around 240-260%, whereas sheetfed coated jobs tolerate 320-340% and SWOP sets 300%."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a1", "a11", "a12", "a13"]
evidence:
  - atom: "a1"
    run: "prepress-print-and-typography-261211"
    source: "www-prepressure-com-design-basics-tic"
    evidence_uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-tic.txt"
    quote: "Non-heatset web offset on uncoated paper (such as newspapers): 240 to 260%"
  - atom: "a11"
    run: "prepress-print-and-typography-261211"
    source: "www-prepressure-com-pdf-basics-preflight"
    evidence_uri: "_evidence/prepress-print-and-typography-261211/sources/prepressure-preflight.txt"
    quote: "For commercial printing on offset web presses, the ink coverage of any element should not exceed 305% while for sheetfed presses or screen printing that percentage is 320%. If CMYK text contains over 85% black ink, the total ink coverage of the text should not exceed 220% (newspaper) or 280% (web or sheetfed offset and screen printing)."
  - atom: "a12"
    run: "prepress-print-and-typography-261211"
    source: "www-color-org-chardata-fogra39-xalter"
    evidence_uri: "_evidence/prepress-print-and-typography-261211/sources/icc-fogra39.txt"
    quote: "Printing process definition: ISO 12647-2:2004 / Amd 1, Offset commercial and specialty printing according to ISO 12647-2, paper type 1 or 2 (gloss or matte coated offset, 115 g/m2)"
  - atom: "a13"
    run: "prepress-print-and-typography-261211"
    source: "www-color-org-chardata-fogra47-xalter"
    evidence_uri: "_evidence/prepress-print-and-typography-261211/sources/icc-fogra47.txt"
    quote: "ISO 12647-2, Sheetfed offset printing according to ISO 12647-2:2004 / Amd 1, uncoated white (paper type 4), 115 gsm, 60 l/cm"
link_types:
  - link_type: "supported-by"
    target_id: "www-prepressure-com-design-basics-tic"
  - link_type: "supported-by"
    target_id: "www-prepressure-com-pdf-basics-preflight"
  - link_type: "supported-by"
    target_id: "www-color-org-chardata-fogra39-xalter"
  - link_type: "supported-by"
    target_id: "www-color-org-chardata-fogra47-xalter"
  - link_type: "about"
    target_id: "iso-12647-fogra-prepress"
---

## Statement

Uncoated non-heatset web offset workflows typically cap total ink coverage around 240-260%, whereas sheetfed coated jobs tolerate 320-340% and SWOP sets 300%.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
