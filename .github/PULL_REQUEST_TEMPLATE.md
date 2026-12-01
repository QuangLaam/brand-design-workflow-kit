## Summary
<!-- Concisely describe what this PR fixes or improves and why. -->

## Affected Stage(s) / Component(s)
- [ ] Stage 1 — Reference Curation & Gate 1 Taste Interview (`ingest_refs.py`, `build_moodboard.py`, `01_*.md`)
- [ ] Stage 2 — Surface-First Framing & Production Spec (`04_*.md`, `BRIEF.template.md`)
- [ ] Stage 3A — Ideation, Isolated Drafting & Peer Taste Gate (`stage_clean_refs.py`, `build_peer_sheet.py`, `02_*.md`, `03_*.md`)
- [ ] Stage 3B — Lockups, Surface Boards & Font Verification (`verify_google_fonts.py`, `--compose-3b-panel`)
- [ ] Stage 4 & 5 — SVG Master, Overlay Diff & Production Suite (`font_to_svg_path.py`, `trace_organic_svg.py`, `verify_svg_suite.py`, `package_google_fonts.py`, `05_*.md`)
- [ ] Kit Infrastructure (`AGENTS.md`, `scripts/gate_check.py`, `scripts/new_project.py`, `README.md`, `tests/`)

## Contributor Checklist
- [ ] Ran `python3 -m unittest discover -s tests -v` locally and all tests pass
- [ ] Used Python 3 stdlib + `Pillow` only (no extra runtime dependencies added)
- [ ] Verified `git ls-files projects/` contains only `projects/.gitkeep` (no private/client project files)
- [ ] Preserved the 5-Gate approval rules and `Exemplary Taste Parity Before Production`
- [ ] Updated documentation (`README.md`, `SKILL.md`, or `references/`) if behavior or CLI flags changed
