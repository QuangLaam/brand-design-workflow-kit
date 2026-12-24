# Contributing to Brand Design Workflow Kit

Thank you for helping improve **Brand Design Workflow Kit**! Contributions—whether craft knowledge refinements, optical/SVG tooling improvements, bug reports, or new surface physics benchmarks—are welcome under the [MIT License](./LICENSE).

---

## Ways to Contribute

- **Craft Knowledge & Taste Rules (`.agents/skills/brand-design/references/01..05_*.md`):** Improve critique criteria, cultural silhouette checks, multilingual font handling, or surface physics rules.
- **Deterministic Scripts (`.agents/skills/brand-design/scripts/` & `scripts/`):** Enhance ingestion, peer sheets, font outline extraction, organic Bezier tracing, or SVG/optical verification.
- **Tests (`tests/test_kit_engine.py`):** Add regression tests covering edge cases in SVG auditing, font subsetting, gate progression, or layout compositing.
- **Bug Reports & Feature Ideas:** Open an [Issue](https://github.com/QuangLaam/brand-design-workflow-kit/issues) or start a thread in [GitHub Discussions](https://github.com/QuangLaam/brand-design-workflow-kit/discussions).

---

## Core Design & Engineering Guardrails

Please make sure every Pull Request preserves these four non-negotiable kit invariants:

1. **Preserve the 5-Stage, 5-Gate Pipeline & `Exemplary Taste Parity Before Production`:** Never weaken `scripts/gate_check.py` preconditions, turn-boundary approvals, or Peer Critique parity checks.
2. **Zero Extra Python Dependencies:** All scripts must run using **Python 3.10+ stdlib + `Pillow` (`PIL`) only**—do not introduce heavy runtime dependencies (e.g., `cairosvg`, `numpy`, `potrace` binaries as hard requirements).
3. **No Private Project Artifacts in Git (`projects/*`):** The `projects/` directory is git-ignored except for `projects/.gitkeep`. Never force-add client/test brand workspaces, personal references, or rendered assets into a commit.
4. **Progressive Context Discipline:** Keep `references/01..05_*.md` focused by stage and ensure generated `north_star_digest.md` files remain compact (`< 150` lines).

---

## Fork & Pull Request Workflow

1. **Fork & Clone:**
   ```bash
   git clone https://github.com/<your-username>/brand-design-workflow-kit.git
   cd brand-design-workflow-kit
   ```
2. **Install the Only Dependency & Create a Branch:**
   ```bash
   python3 -m pip install Pillow
   git checkout -b feat/my-improvement   # or fix/my-bugfix
   ```
3. **Make Focused Changes & Add Tests:**
   - Update or add test cases in `tests/test_kit_engine.py` when changing script logic or gate behavior.
   - Follow the **README Sync Rule** in [`AGENTS.md`](./AGENTS.md): large changes update `README.md` in the same commit. Update the skill's `SKILL.md` if CLI flags or stage behavior change.
4. **Verify Locally Before Pushing:**
   ```bash
   python3 -m unittest discover -s tests -v
   git ls-files projects/   # Must output only: projects/.gitkeep
   ```
5. **Open a Pull Request:**
   - Push your branch to your fork and open a PR targeting `QuangLaam/brand-design-workflow-kit:main`.
   - Complete the PR template checklist so automated **Kit Engine CI** (`Python 3.10` & `3.12`) passes cleanly.
