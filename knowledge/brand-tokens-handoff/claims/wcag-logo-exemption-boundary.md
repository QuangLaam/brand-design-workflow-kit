---
id: "wcag-logo-exemption-boundary"
title: "WCAG exempts text that is purely part of a logo or brand name from mandatory contrast thre"
object_type: "claim"
status: "active"
statement: "WCAG exempts text that is purely part of a logo or brand name from mandatory contrast thresholds."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a24", "a25"]
evidence:
  - atom: "a24"
    run: "brand-tokens-handoff-261210"
    source: "webaim-org-articles-contrast"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/webaim-contrast.txt"
    quote: "Text that is part of a logo or brand name has no contrast requirement.\nHere are some examples of text with almost exactly 4.5:1 contrast.\nGray (#767676) on white\nPurple (#CC21CC) white\nBlue (#000063) on gray (#808080)\nRed (#E60000) on yellow (#FFFF47)\nFor many of us, some of these combinations are not very readable. That is why 4.5:1 is the minimum required by WCAG..\nImportant\nYou cannot round a contrast ratio up to 4.5:1. For example, #777777—a commonly-used shade of gray with a 4.47:1 contrast ratio—does not meet this requirement\nImages of text\nThese contrast requirements also apply to text within a graphic, called \"images of text\" in WCAG 2.\nExample\nThe white text in the image below has insufficient contrast.\nOutline and halo\nText effects, like outlines, can impact perceived contrast. WCAG 2 states that the color of a text outline or border can be used as the text or foreground color when measuring contrast.\nA text glow/halo around the letters can be used as the background color.\nExceptions\nThere are three exceptions to the 4.5:1 contrast requirement: large text, incidental text, and logotypes.\nLarge text\nLarge text is easier to read, so the contrast requirement is reduced to 3:1. WCAG defines large text as text that is 18pt and larger, or 14pt and larger if it is bold.\nFor example:\nGray (#949494) 18 point text on white\nPurple (#C86ff1) 14 point + bold text on white\nNote\nIn web pages, pixels are much more common for text size than points. 18 points maps to 24 pixels and 14 points to approximately 18.67 pixels.\nIn CSS, bold text typically has font-weight:bold, or font-weight:700 or greater.\nImages of text have the same requirements, but it can be difficult or impossible to measure text size or font weight in an image.\nIncidental\nWCAG 2.0 defines four types of \"incidental\" text that are not required to meet the contrast requirements.\nInactive: An inactive element, like a disabled Submit button (\nSubmit\n), is identified visually by its lower-contrast state.\nPure decoration: Decorative text that is not meant to be read. An example of this might be a picture of a bookshelf on a library homepage. The titles of the books are not meant to be read by the user.\nNot visible to anyone: Text that is meant to be hidden, like an invisible skip link would not need to meet any contrast requirements until it becomes visible.\nPart of a picture that contains significant other visual content: Text that is not an important part of the information in the image, like a name tag on the shirt of a person in a photo of a party, does not need to meet any contrast requirements.\nNote\nAs a rule of thumb, text that would be part of the image's alternative text should probably meet contrast requirements while text that would not be added to alternative text can usually be considered incidental.\nLogotypes\nText that is part of a logo or brand name has no contrast requirement."
  - atom: "a25"
    run: "brand-tokens-handoff-261210"
    source: "www-w3-org-wai-wcag22-understanding-non-text-contrast-html"
    evidence_uri: "_evidence/brand-tokens-handoff-261210/sources/wcag22-non-text-contrast.txt"
    quote: "User Interface Components that are not available for user interaction (e.g., a disabled control in HTML) are not required to meet contrast requirements."
link_types:
  - link_type: "supported-by"
    target_id: "webaim-org-articles-contrast"
  - link_type: "supported-by"
    target_id: "www-w3-org-wai-wcag22-understanding-non-text-contrast-html"
  - link_type: "about"
    target_id: "wcag-2-2"
---

## Statement

WCAG exempts text that is purely part of a logo or brand name from mandatory contrast thresholds.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
