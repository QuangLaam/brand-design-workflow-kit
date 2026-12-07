#!/usr/bin/env python3
"""Scaffold an isolated brand project workspace under ./projects/<slug>/.

Usage:
    python3 scripts/new_project.py acme --name "Acme"
    python3 scripts/new_project.py uminu --name "UMINU" --force
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

def _find_workspace_root() -> Path:
    """Locate the nearest ancestor containing projects/ (fallback to cwd for standalone skill installs)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "projects").is_dir():
            return parent
    return Path.cwd().resolve()


SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = _find_workspace_root()
_BUNDLED_TEMPLATE = SKILL_ROOT / "templates" / "BRIEF.template.md"
TEMPLATE_PATH = _BUNDLED_TEMPLATE if _BUNDLED_TEMPLATE.exists() else (REPO_ROOT / "templates" / "BRIEF.template.md")
PROJECTS_DIR = REPO_ROOT / "projects"


def normalize_slug(raw: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower()).strip("-")
    if not slug:
        raise ValueError(f"Invalid project slug: {raw!r}")
    return slug


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a new isolated brand project under ./projects/<slug>/."
    )
    parser.add_argument("slug", help="Project directory slug (normalized to kebab-case)")
    parser.add_argument(
        "--name",
        default=None,
        help="Optional exact brand name to prefill into BRIEF.md",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing BRIEF.md if the project already exists",
    )
    args = parser.parse_args()

    if not TEMPLATE_PATH.exists():
        print(f"Error: Template not found at {TEMPLATE_PATH}", file=sys.stderr)
        return 1

    try:
        slug = normalize_slug(args.slug)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    project_dir = PROJECTS_DIR / slug
    try:
        project_dir.resolve().relative_to(PROJECTS_DIR.resolve())
    except (OSError, ValueError):
        print(f"Error: Project path escapes projects/ directory: {project_dir}", file=sys.stderr)
        return 1
    brief_path = project_dir / "BRIEF.md"

    if brief_path.exists() and not args.force:
        try:
            disp_brief = brief_path.relative_to(REPO_ROOT)
        except ValueError:
            disp_brief = brief_path
        print(
            f"Error: {disp_brief} already exists. Pass --force to overwrite BRIEF.md.",
            file=sys.stderr,
        )
        return 1

    dirs = [
        project_dir / "references" / "raw",
        project_dir / "concepts",
        project_dir / "deliverables" / "logo-svg",
        project_dir / "deliverables" / "fonts",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        gitkeep = d / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("", encoding="utf-8")

    content = TEMPLATE_PATH.read_text(encoding="utf-8")
    if args.name:
        clean_name = " ".join(args.name.replace("\r", " ").replace("\n", " ").replace("|", "/").replace("`", "").split())
        if clean_name:
            content = content.replace("<e.g., Kestrel / Lumina / Verve>", clean_name)
    brief_path.write_text(content, encoding="utf-8")

    try:
        rel_project = project_dir.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        rel_project = project_dir.as_posix()
    print(
        f"""[✓] Created brand project workspace: {rel_project}/

{rel_project}/
├── BRIEF.md
├── references/
│   └── raw/
├── concepts/
└── deliverables/
    ├── logo-svg/
    └── fonts/

Next steps (5-Gate Unified `brand-design` Workflow: Gate 1 -> Gate 2 -> Gate 3A -> Gate 3B -> Gate 4):
1. [Moodboard Mode] Drop 15–50 inspiration images into {rel_project}/references/raw/
   (Optional: organize into raw/star/, raw/wordmark/, raw/symbol/, raw/surfaces/ + raw/NOTES.md,
    or import from Eagle via python3 .agents/skills/brand-design/scripts/ingest_refs.py {rel_project} --from-eagle <path.library>)
   *(Zero-Moodboard Mode: leave references/raw/ empty and tell the agent to start at Stage 2 Discovery.)*
2. Fill in Section 1 of {rel_project}/BRIEF.md
3. Start in your AI agent (stops at Gate 1 for the Ref-Grounded Taste Interview before Stage 2):
   Read {rel_project}/BRIEF.md and use brand-design to run Stage 1 (ingest_refs.py, build_moodboard.py, and Gate 1 Taste Interview), then stop at Gate 1 before moving to Stage 2.
"""
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
