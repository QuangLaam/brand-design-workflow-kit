---
id: "dtcg-extensions-and-repo-drift"
title: "W3C DTCG 2025.10 requires vendor-specific keys under $extensions and forbids circular refe"
object_type: "claim"
status: "active"
statement: "W3C DTCG 2025.10 requires vendor-specific keys under $extensions and forbids circular reference chains."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a08", "a14", "a18"]
evidence:
  - atom: "a08"
    run: "brand-tokens-handoff-261210"
    source: "www-designtokens-org-tr-2025-10-format"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/dtcg-format-2025-10.txt"
    quote: "The optional $extensions property is an object where tools MAY add proprietary, user-, team- or vendor-specific data to a design token. When doing so, each tool MUST use a vendor-specific key whose value MAY be any valid JSON data."
  - atom: "a14"
    run: "brand-tokens-handoff-261210"
    source: "local-evidence-brand-tokens-handoff-261210-sources-exec"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/exec-audit-repo-rules.txt"
    quote: "VSS_CVD_KEYS: ['deuteranopia', 'protanopia']\nDTCG_SCHEMA_FIELD: https://tr.designtokens.org/format/\nDTCG_COLOR_PRIM_TYPE_OF_VALUE: str '#23272e'\nDTCG_DIM_TYPE_OF_VALUE: str '16px'\nDTCG_TYPO_LINEHEIGHT_TYPE: str '1.1'\nWING_CONTRAST_EXT: {'primary_on_light': 12.3, 'accent_on_light': 1.53, 'ink_on_light': 15.12, 'ink_on_dark': 13.88}"
  - atom: "a18"
    run: "brand-tokens-handoff-261210"
    source: "styledictionary-com-info-dtcg"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/style-dictionary-dtcg.txt"
    quote: "It does not refactor type values commonly used to the DTCG types (for example: \"$type\": \"size\" -> \"$type\": \"dimension\")."
link_types:
  - link_type: "supported-by"
    target_id: "www-designtokens-org-tr-2025-10-format"
  - link_type: "supported-by"
    target_id: "local-evidence-brand-tokens-handoff-261210-sources-exec"
  - link_type: "supported-by"
    target_id: "styledictionary-com-info-dtcg"
  - link_type: "about"
    target_id: "w3c-dtcg-2025-10"
---

## Statement

W3C DTCG 2025.10 requires vendor-specific keys under $extensions and forbids circular reference chains.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
