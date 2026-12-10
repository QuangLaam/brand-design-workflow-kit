---
id: "dtcg-color-object-format"
title: "W3C DTCG Color Module 2025.10 requires color $value to be an object with required colorSpa"
object_type: "claim"
status: "active"
statement: "W3C DTCG Color Module 2025.10 requires color $value to be an object with required colorSpace and components properties rather than a bare hex string."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a04", "a05"]
evidence:
  - atom: "a04"
    run: "brand-tokens-handoff-261210"
    source: "www-designtokens-org-tr-2025-10-color"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-color-2025-10.txt"
    quote: "colorSpace (required): A string that specifies the color space or color model. For supported color spaces, see the supported color spaces section below.\ncomponents (required): An array representing the color components. The number of components depends on the color space."
  - atom: "a05"
    run: "brand-tokens-handoff-261210"
    source: "www-designtokens-org-tr-2025-10-color"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-color-2025-10.txt"
    quote: "hex (optional): A string that represents a fallback value of the color. The fallback color MUST be formatted in 6 digit CSS hex color notation format to avoid conflicts with the provided alpha value."
link_types:
  - link_type: "supported-by"
    target_id: "www-designtokens-org-tr-2025-10-color"
  - link_type: "about"
    target_id: "w3c-dtcg-2025-10"
---

## Statement

W3C DTCG Color Module 2025.10 requires color $value to be an object with required colorSpace and components properties rather than a bare hex string.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
