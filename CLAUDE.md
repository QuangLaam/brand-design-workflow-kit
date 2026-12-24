# Brand Design Workflow Kit — Claude Code Entry Point

The standing workflow rules are imported from `AGENTS.md` below. Edit policy there, never here; this file holds only what is specific to Claude Code.

@AGENTS.md

## Which kind of work is this?

- **Brand work** (logo, identity, packaging under `projects/<slug>/`): invoke the `brand-design` skill and follow the 5-Stage, 5-Gate workflow.
- **Layout work** (multi-page documents under `projects/<slug>/`: proposals, brochures, reports, magazines): invoke the `layout-design` skill (draft) and follow its 4 approval points. The 5 gates, `BRIEF.md` and `gate_check.py` in `AGENTS.md` do not apply; the job's rules live in `<project_dir>/STYLE-RULES.md`. If a job needs both, or it is unclear which, ask.
- **Kit engineering** (scripts, tests, docs, skill text): the gates do not apply; follow `CONTRIBUTING.md` and run the checks below.

## Claude Code tool mapping

`AGENTS.md` uses runtime-neutral tool names. In Claude Code:

- `ask_question` → `AskUserQuestion`, at every gate boundary, then end the turn.
- `read_file` on an image → `Read`.
- `flash` / `research` subagents → parallel `Agent` calls (`haiku` or `sonnet`) for Stage 1 reference classification. This is the standing request to use subagents for that step.
- `image-generator` → a connected image tool if there is one; otherwise draft geometric SVG directly, or pause at Stage 3A/3B with exact prompts for the user to run.

## Repo layout notes

- `.claude/skills/brand-design` and `.claude/skills/layout-design` are symlinks into `.agents/skills/`. Edit the files under `.agents/`.
- `scripts/gate_check.py` and `scripts/new_project.py` are thin wrappers; the real code is in `.agents/skills/brand-design/scripts/`.
- `projects/*` is git-ignored client work with no git history to restore from: never force-add it, and look before overwriting or deleting.

## Checks

Python 3.10+ stdlib and Pillow only. Run from the repo root:

```bash
python3 -m unittest discover -s tests
python3 -m unittest discover -s .agents/skills/brand-design/scripts/tests
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py doctor
```
