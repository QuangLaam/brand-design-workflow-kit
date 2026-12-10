#!/usr/bin/env python3
"""Deterministic Pre-Flight Gate Guard for the Brand Design Workflow Kit.

Supports both the 5-Gate workflow (Gate 1 -> Gate 2 -> Gate 3A -> Gate 3B -> Gate 4)
and legacy 4-Gate BRIEF.md ledgers (Gate 1 -> Gate 2 -> Gate 3 -> Gate 4).

Usage:
    python3 scripts/gate_check.py jang --stage 3a
    python3 scripts/gate_check.py ./projects/uminu --stage 3b
    python3 scripts/gate_check.py ./projects/jang --stage 4
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

def _find_workspace_root() -> Path:
    """Locate the nearest ancestor containing projects/ (fallback to cwd for standalone skill installs)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "projects").is_dir():
            return parent
    return Path.cwd().resolve()


REPO_ROOT = _find_workspace_root()
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def resolve_project_dir(target: str) -> Path:
    """Resolve either a project path or bare slug to an existing project directory."""
    candidate = Path(target)
    if candidate.exists() and candidate.is_dir():
        return candidate.resolve()
    by_repo = REPO_ROOT / target
    if by_repo.exists() and by_repo.is_dir():
        return by_repo.resolve()
    by_slug = REPO_ROOT / "projects" / target
    if by_slug.exists() and by_slug.is_dir():
        return by_slug.resolve()
    return (REPO_ROOT / "projects" / target).resolve()


def _extract_gate_ledger_section(brief_text: str) -> str:
    """Scope Gate ledger parsing to Section 0 so later prose/example tables cannot override statuses."""
    m = re.search(
        r"^##\s+0\..*?(?=^##\s+[^0]|\Z)",
        brief_text,
        re.MULTILINE | re.DOTALL,
    )
    return m.group(0) if m else brief_text


def parse_gate_ledger(brief_text: str) -> dict[str, str]:
    """Extract { 'Gate 1': 'APPROVED', 'Gate 3A': 'PENDING', ... } from Section 0."""
    statuses: dict[str, str] = {}
    section = _extract_gate_ledger_section(brief_text)
    row_re = re.compile(
        r"^\|\s*\*{0,2}(Gate\s+\d+[A-Za-z]?)\*{0,2}\s*\|[^|]*\|\s*`?([A-Z_]+)`?\s*\|",
        re.MULTILINE,
    )
    for match in row_re.finditer(section):
        gate_name = re.sub(r"\s+", " ", match.group(1).strip())
        # Normalize 'Gate 3a' -> 'Gate 3A'
        gate_name = re.sub(r"(\d+)([a-z]+)$", lambda m: m.group(1) + m.group(2).upper(), gate_name)
        statuses[gate_name] = match.group(2).strip().upper()
    return statuses


def parse_gate_notes(brief_text: str) -> dict[str, str]:
    """Extract { 'Gate 1': '<User Decision / Notes>', ... } from Section 0."""
    notes: dict[str, str] = {}
    section = _extract_gate_ledger_section(brief_text)
    row_re = re.compile(
        r"^\|\s*\*{0,2}(Gate\s+\d+[A-Za-z]?)\*{0,2}\s*\|[^|]*\|\s*`?[A-Z_]+`?\s*\|\s*([^|\n]*)",
        re.MULTILINE,
    )
    for match in row_re.finditer(section):
        gate_name = re.sub(r"\s+", " ", match.group(1).strip())
        gate_name = re.sub(r"(\d+)([a-z]+)$", lambda m: m.group(1) + m.group(2).upper(), gate_name)
        notes[gate_name] = match.group(2).strip()
    return notes


def _check_gate_note_not_placeholder(gate_name: str, gate_notes: dict[str, str], errors: list[str]) -> None:
    note = gate_notes.get(gate_name, "")
    if re.search(r"\*\(Awaiting\b", note, re.IGNORECASE):
        errors.append(
            f"{gate_name} is APPROVED but 'User Decision / Notes' still contains an untouched template placeholder ({note!r})."
        )


def extract_field_block(brief_text: str, field_label: str) -> str:
    """Extract the value line(s) for a bullet field in BRIEF.md Section 2."""
    pattern = re.compile(
        rf"^\s*-\s+\*\*{re.escape(field_label)}:\*\*(.*?)(?=^\s*-\s+\*\*|^#{{2,6}}\s|^---|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    m = pattern.search(brief_text)
    if not m:
        return ""
    return m.group(1).strip()


def first_non_pending(brief_text: str, labels: tuple[str, ...]) -> tuple[str | None, str]:
    for lbl in labels:
        val = extract_field_block(brief_text, lbl)
        if val and not is_pending_value(val):
            return lbl, val
    return None, ""


def is_pending_value(val: str) -> bool:
    if not val:
        return True
    return bool(re.search(r"\*\(Pending\b", val, re.IGNORECASE))


def extract_concept_image_refs(ref_field_text: str, project_dir: Path) -> tuple[list[str], list[Path]]:
    """Find referenced image paths in a concept/drafts field inside concepts/."""
    raw_refs = re.findall(r"[^\s`\"'()<>]+\.(?:png|jpg|jpeg|webp)", ref_field_text, re.IGNORECASE)
    found_paths: list[Path] = []
    missing_refs: list[str] = []
    concepts_dir = (project_dir / "concepts").resolve()

    for ref in raw_refs:
        cleaned = ref.lstrip("./")
        candidates = [
            project_dir / cleaned,
            concepts_dir / Path(cleaned).name,
            REPO_ROOT / cleaned,
        ]
        matched = next((p.resolve() for p in candidates if p.exists() and p.is_file()), None)
        if matched:
            try:
                matched.relative_to(concepts_dir)
                if matched.stat().st_size == 0:
                    missing_refs.append(f"{ref} (file is empty / 0 bytes)")
                else:
                    found_paths.append(matched)
            except ValueError:
                missing_refs.append(f"{ref} (must reside inside concepts/)")
        else:
            missing_refs.append(ref)
    return missing_refs, found_paths


def normalize_stage(raw_stage: str | int) -> str:
    s = str(raw_stage).strip().lower()
    if s == "3":
        return "3a"
    if s == "6":
        return "study"
    if s in {"2", "3a", "3b", "4", "5", "study"}:
        return s
    raise ValueError(f"Unsupported stage: {raw_stage!r}")


def check_stage(project_dir: Path, stage_str: str) -> list[str]:
    """Return a list of blocking error diagnostics for the requested stage."""
    stage = normalize_stage(stage_str)
    stage_order = {"2": 2, "3a": 30, "3b": 35, "4": 40, "5": 50, "study": 60}[stage]
    errors: list[str] = []
    brief_path = project_dir / "BRIEF.md"

    if not project_dir.exists():
        return [f"Project directory does not exist: {project_dir}"]
    if not brief_path.exists():
        return [f"Missing BRIEF.md at {brief_path}"]

    brief_text = brief_path.read_text(encoding="utf-8")
    gates = parse_gate_ledger(brief_text)
    gate_notes = parse_gate_notes(brief_text)

    if not gates:
        errors.append(
            "Missing '## 0. Gate Sign-Off Ledger' table in BRIEF.md. "
            "Update BRIEF.md from templates/BRIEF.template.md first."
        )
        return errors

    is_five_gate = ("Gate 3A" in gates) or ("Gate 3B" in gates)

    # Post-Stage 5 Visual Study checks: requires an approved Brand Kit (all gates APPROVED + delivered SVGs)
    # without requiring scratch Stage 1/3/4 intermediates that may be pruned after Stage 5 handoff.
    if stage == "study":
        g1 = gates.get("Gate 1", "MISSING")
        if g1 not in {"APPROVED", "SKIPPED"}:
            errors.append(f"Gate 1 is {g1} (expected APPROVED or SKIPPED) before running Post-Stage 5 Visual Studies.")
        elif g1 == "APPROVED":
            _check_gate_note_not_placeholder("Gate 1", gate_notes, errors)
        req_gates = ["Gate 2", "Gate 3A", "Gate 3B", "Gate 4"] if is_five_gate else ["Gate 2", "Gate 3", "Gate 4"]
        for gname in req_gates:
            gval = gates.get(gname, "MISSING")
            if gval != "APPROVED":
                errors.append(f"{gname} is {gval} (expected APPROVED) before running Post-Stage 5 Visual Studies.")
            else:
                _check_gate_note_not_placeholder(gname, gate_notes, errors)
        svg_dir = project_dir / "deliverables" / "logo-svg"
        prod_svgs = (
            sorted(
                p
                for p in svg_dir.glob("*.svg")
                if p.is_file() and not p.name.startswith("_00_") and p.stat().st_size > 0
            )
            if svg_dir.exists() and svg_dir.is_dir()
            else []
        )
        if not prod_svgs:
            errors.append(
                "Post-Stage 5 Visual Study requires delivered production SVGs in deliverables/logo-svg/ "
                "(complete Stage 5 before running Applied Visual Studies)."
            )
        return errors

    # Stage 2 checks
    if stage_order >= 2:
        g1 = gates.get("Gate 1", "MISSING")
        if g1 not in {"APPROVED", "SKIPPED"}:
            raw_dir = project_dir / "references" / "raw"
            raw_count = (
                sum(
                    1
                    for p in raw_dir.rglob("*")
                    if p.is_file() and p.suffix.lower() in IMAGE_EXTS | {".gif", ".svg"}
                )
                if raw_dir.exists()
                else 0
            )
            hint = (
                "No raw images found — if skipping Stage 1 intentionally, set Gate 1 to SKIPPED after user confirmation."
                if raw_count == 0
                else "Complete Stage 1 and obtain user confirmation at Gate 1 before starting Stage 2."
            )
            errors.append(f"Gate 1 is {g1} (expected APPROVED or SKIPPED). {hint}")
        elif g1 == "SKIPPED":
            raw_dir = project_dir / "references" / "raw"
            raw_count = (
                sum(
                    1
                    for p in raw_dir.rglob("*")
                    if p.is_file() and p.suffix.lower() in IMAGE_EXTS | {".gif", ".svg"}
                )
                if raw_dir.exists()
                else 0
            )
            g1_note = gate_notes.get("Gate 1", "")
            if raw_count > 0 and not re.search(r"(zero[- ]?moodboard|ignore[- ]?raw|skip[- ]?raw)", g1_note, re.IGNORECASE):
                errors.append(
                    f"Gate 1 is SKIPPED but references/raw/ contains {raw_count} image(s). "
                    "Complete Stage 1 or note 'zero-moodboard' / 'ignore raw' explicitly in Gate 1 Notes."
                )
        elif g1 == "APPROVED":
            _check_gate_note_not_placeholder("Gate 1", gate_notes, errors)
            ref_index = project_dir / "references" / "index.json"
            north_star_dir = project_dir / "references" / "00_north_star"
            if not ref_index.exists() or not ref_index.is_file():
                errors.append(
                    f"Gate 1 is APPROVED but missing Stage 1 index: {ref_index.relative_to(project_dir)}"
                )
            else:
                try:
                    parsed_idx = json.loads(ref_index.read_text(encoding="utf-8"))
                    if not isinstance(parsed_idx, list):
                        errors.append(
                            f"Stage 1 index {ref_index.relative_to(project_dir)} must be a JSON list."
                        )
                except (OSError, json.JSONDecodeError) as exc:
                    errors.append(
                        f"Stage 1 index {ref_index.relative_to(project_dir)} is not valid JSON: {exc}"
                    )
            if not north_star_dir.exists() or not north_star_dir.is_dir():
                errors.append(
                    f"Gate 1 is APPROVED but missing Stage 1 folder: {north_star_dir.relative_to(project_dir)}"
                )

    # Stage 3A (or legacy 3) checks
    if stage_order >= 30:
        g2 = gates.get("Gate 2", "MISSING")
        if g2 != "APPROVED":
            errors.append(
                f"Gate 2 is {g2} (expected APPROVED). Present Stage 2 framing + roster via .agents/skills/brand-design/ and wait for explicit user approval."
            )
        else:
            _check_gate_note_not_placeholder("Gate 2", gate_notes, errors)
        arch_val = extract_field_block(brief_text, "Mark Architecture")
        if is_five_gate or arch_val or re.search(r"^\s*-\s+\*\*Mark Architecture:\*\*", brief_text, re.MULTILINE):
            if is_pending_value(arch_val):
                errors.append("BRIEF.md field 'Mark Architecture' is still pending or missing (choose wordmark_led | combination | integrated).")
            elif not re.search(r"\b(wordmark_led|combination|integrated)\b", arch_val, re.IGNORECASE):
                errors.append(
                    f"BRIEF.md 'Mark Architecture' must name one of wordmark_led, combination, or integrated (got: {arch_val!r})."
                )
        for req_field in ("First Principle", "Surface-Mapped Deliverable Roster"):
            val = extract_field_block(brief_text, req_field)
            if is_pending_value(val):
                errors.append(f"BRIEF.md field '{req_field}' is still pending or missing.")

        found_typo_lbl, _ = first_non_pending(
            brief_text,
            ("Typography & Wordmark Mode", "Typography & Script Constraints", "Production & Technical Constraints"),
        )
        if not found_typo_lbl:
            errors.append(
                "BRIEF.md 'Typography & Wordmark Mode' / 'Typography & Script Constraints' / "
                "'Production & Technical Constraints' is still pending or missing."
            )

    # Stage 3B checks (enforced for 5-gate projects; passes for legacy 4-gate once Gate 2 is approved)
    if stage_order >= 35 and is_five_gate:
        g3a = gates.get("Gate 3A", "MISSING")
        if g3a != "APPROVED":
            errors.append(
                f"Gate 3A is {g3a} (expected APPROVED). Draft isolated Symbol & Wordmark sheets first and wait for user lock."
            )
        else:
            _check_gate_note_not_placeholder("Gate 3A", gate_notes, errors)
        drafts_val = extract_field_block(brief_text, "Locked Stage 3A Drafts")
        if is_pending_value(drafts_val):
            errors.append("BRIEF.md field 'Locked Stage 3A Drafts' is still pending or missing.")
        else:
            missing_d, found_d = extract_concept_image_refs(drafts_val, project_dir)
            if missing_d:
                errors.append(
                    f"Locked Stage 3A Drafts path(s) invalid or missing in concepts/: {', '.join(missing_d)}"
                )
            if not found_d:
                errors.append(
                    "Locked Stage 3A Drafts must reference at least one existing image file inside concepts/."
                )

    # Stage 4 checks
    if stage_order >= 40:
        if is_five_gate:
            g3b = gates.get("Gate 3B", "MISSING")
            if g3b != "APPROVED":
                errors.append(
                    f"Gate 3B is {g3b} (expected APPROVED). Present Stage 3B Surface Board(s) and wait for explicit user selection."
                )
            else:
                _check_gate_note_not_placeholder("Gate 3B", gate_notes, errors)
        else:
            g3 = gates.get("Gate 3", "MISSING")
            if g3 != "APPROVED":
                errors.append(
                    f"Gate 3 is {g3} (expected APPROVED). Present Concept Boards A/B/C and wait for explicit user selection."
                )
            else:
                _check_gate_note_not_placeholder("Gate 3", gate_notes, errors)

        dir_lbl, _ = first_non_pending(
            brief_text, ("Approved Concept / Lockup Direction", "Approved Concept / Hybrid Direction")
        )
        if not dir_lbl:
            errors.append(
                "BRIEF.md field 'Approved Concept / Lockup Direction' (or 'Approved Concept / Hybrid Direction') is still pending or missing."
            )

        font_lbl, _ = first_non_pending(
            brief_text, ("Companion Brand Typography (Google Fonts)", "Approved Brand Typography System (Google Fonts)")
        )
        if not font_lbl:
            errors.append(
                "BRIEF.md field 'Companion Brand Typography (Google Fonts)' (or 'Approved Brand Typography System (Google Fonts)') is still pending or missing."
            )

        ref_img_val = extract_field_block(brief_text, "Reference Concept Image")
        if is_pending_value(ref_img_val):
            errors.append("BRIEF.md field 'Reference Concept Image' is still pending or missing.")
        else:
            missing_refs, found_imgs = extract_concept_image_refs(ref_img_val, project_dir)
            if missing_refs:
                errors.append(
                    f"Reference Concept Image path(s) invalid or missing in concepts/: {', '.join(missing_refs)}"
                )
            if not found_imgs:
                errors.append(
                    "Reference Concept Image must reference at least one existing image file inside concepts/."
                )

    # Stage 5 checks
    if stage_order >= 50:
        g4 = gates.get("Gate 4", "MISSING")
        if g4 != "APPROVED":
            errors.append(
                f"Gate 4 is {g4} (expected APPROVED). Build _00_master_lockup.svg, generate _gate4_concept_vs_master.png, and wait for user visual sign-off."
            )
        else:
            _check_gate_note_not_placeholder("Gate 4", gate_notes, errors)
        diff_img = project_dir / "concepts" / "_gate4_concept_vs_master.png"
        if not diff_img.exists() or diff_img.stat().st_size == 0:
            errors.append(
                f"Missing or empty Stage 4 visual diff artifact: {diff_img.relative_to(project_dir)}"
            )
        master_svg = project_dir / "deliverables" / "logo-svg" / "_00_master_lockup.svg"
        archived_master_svg = project_dir / "concepts" / "_00_master_lockup.svg"
        active_master = (
            master_svg
            if (master_svg.exists() and master_svg.stat().st_size > 0)
            else (archived_master_svg if (archived_master_svg.exists() and archived_master_svg.stat().st_size > 0) else None)
        )
        if active_master is None:
            existing_svgs = (
                sorted(p for p in (project_dir / "deliverables" / "logo-svg").glob("*.svg") if p.stat().st_size > 0)
                if (not is_five_gate and (project_dir / "deliverables" / "logo-svg").exists())
                else []
            )
            if not existing_svgs:
                errors.append(
                    f"Missing Stage 4 master SVG: {master_svg.relative_to(project_dir)} "
                    f"(or archived {archived_master_svg.relative_to(project_dir)})"
                )

        receipt_path = project_dir / "concepts" / "_gate4_receipt.json"
        if receipt_path.exists():
            try:
                receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
                if not isinstance(receipt, dict) or not receipt.get("passed"):
                    errors.append(
                        f"Gate 4 receipt {receipt_path.relative_to(project_dir)} did not pass "
                        f"(iou_pct={receipt.get('iou_pct') if isinstance(receipt, dict) else 'invalid'})."
                    )
                elif active_master is not None and receipt.get("master_svg_sha256"):
                    cur_sha = hashlib.sha256(active_master.read_bytes()).hexdigest()
                    if cur_sha != receipt.get("master_svg_sha256"):
                        errors.append(
                            f"Gate 4 receipt {receipt_path.relative_to(project_dir)} is stale: "
                            f"{active_master.name} changed after gate4-diff ran."
                        )
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"Invalid Gate 4 receipt {receipt_path.relative_to(project_dir)}: {exc}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Enforce Hard-Gate preconditions before executing workflow Stage 2, 3a, 3b, 4, 5, or Post-Stage 5 study."
    )
    parser.add_argument(
        "project",
        help="Project slug (e.g. 'jang') or path to project directory (e.g. './projects/jang')",
    )
    parser.add_argument(
        "--stage",
        required=True,
        type=str.lower,
        choices=["2", "3", "3a", "3b", "4", "5", "6", "study"],
        help="Target workflow stage to unlock (2, 3a, 3b, 4, 5, or study; '3' aliases '3a', '6' aliases 'study')",
    )
    args = parser.parse_args()

    project_dir = resolve_project_dir(args.project)
    errors = check_stage(project_dir, args.stage)

    if errors:
        print(f"[✗] BLOCKED: Cannot enter Stage {args.stage.upper()} for '{project_dir.name}':", file=sys.stderr)
        for err in errors:
            print(f"    - {err}", file=sys.stderr)
        return 1

    print(f"[✓] Gate check passed for Stage {args.stage.upper()} ({project_dir})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
