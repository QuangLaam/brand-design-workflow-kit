---
id: "dtcg-value-and-type-properties"
title: "In W3C DTCG 2025.10, a design token is any JSON object with a reserved $value property."
object_type: "claim"
status: "active"
statement: "In W3C DTCG 2025.10, a design token is any JSON object with a reserved $value property."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a01", "a02", "a17"]
evidence:
  - atom: "a01"
    run: "brand-tokens-handoff-261210"
    source: "www-designtokens-org-tr-2025-10-format"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-format-2025-10.txt"
    quote: "An object with a $value property is a token. Thus, $value is a reserved word in our spec, meaning you can't have a token whose name is \"$value\"."
  - atom: "a02"
    run: "brand-tokens-handoff-261210"
    source: "www-designtokens-org-tr-2025-10-format"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-format-2025-10.txt"
    quote: "The $type property MUST be a plain JSON string, whose value is one of the values specified in this specification's respective type definitions. The value of $type is case-sensitive."
  - atom: "a17"
    run: "brand-tokens-handoff-261210"
    source: "styledictionary-com-info-dtcg"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/style-dictionary-dtcg.txt"
    quote: "As of version 4, Style Dictionary has first-class support for the DTCG format."
link_types:
  - link_type: "supported-by"
    target_id: "www-designtokens-org-tr-2025-10-format"
  - link_type: "supported-by"
    target_id: "styledictionary-com-info-dtcg"
  - link_type: "about"
    target_id: "w3c-dtcg-2025-10"
---

## Statement

In W3C DTCG 2025.10, a design token is any JSON object with a reserved $value property.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
