---
id: "dtcg-dimension-and-typography-types"
title: "W3C DTCG 2025.10 requires dimension $value to be an object containing a numeric value and "
object_type: "claim"
status: "active"
statement: "W3C DTCG 2025.10 requires dimension $value to be an object containing a numeric value and unit of px or rem."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a06", "a07"]
evidence:
  - atom: "a06"
    run: "brand-tokens-handoff-261210"
    source: "www-designtokens-org-tr-2025-10-format"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-format-2025-10.txt"
    quote: "The $type property MUST be set to the string dimension. The value MUST be an object containing a numeric value (integer or floating-point) and unit of measurement (\"px\" or \"rem\")."
  - atom: "a07"
    run: "brand-tokens-handoff-261210"
    source: "www-designtokens-org-tr-2025-10-format"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-format-2025-10.txt"
    quote: "lineHeight: The vertical spacing between lines of typography. The value of this property MUST be a valid number value or a reference to a number token. The number SHOULD be interpreted as a multiplier of the fontSize."
link_types:
  - link_type: "supported-by"
    target_id: "www-designtokens-org-tr-2025-10-format"
  - link_type: "about"
    target_id: "w3c-dtcg-2025-10"
---

## Statement

W3C DTCG 2025.10 requires dimension $value to be an object containing a numeric value and unit of px or rem.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
