#!/usr/bin/env python3
"""Verification tests for the public DESIGN:OS Games case study."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CASE_STUDY_DIR = REPO_ROOT / "examples" / "design-os-games"
VERIFY_SVG_SCRIPT = (
    REPO_ROOT / ".agents" / "skills" / "brand-design" / "scripts" / "verify_svg_suite.py"
)

EXPECTED_SVGS = (
    "01_symbol_mono_dark.svg",
    "02_symbol_mono_light.svg",
    "03_symbol_avatar_40.svg",
    "04_wordmark_mono_dark.svg",
    "05_wordmark_mono_light.svg",
    "06_lockup_horizontal.svg",
    "07_lockup_share_1080.svg",
    "08_stamp_sticker_mono.svg",
    "09_app_icon_square_tile.svg",
)

TEXT_SUFFIXES = {".md", ".json", ".css", ".svg", ".txt"}


class TestDesignOsGamesCaseStudy(unittest.TestCase):
    """Validate completeness, vector hygiene, and link integrity of examples/design-os-games."""

    def test_svg_suite_audit_passes_all_9_variants(self) -> None:
        logo_dir = CASE_STUDY_DIR / "deliverables" / "logo-svg"
        found_svgs = sorted(p.name for p in logo_dir.glob("*.svg"))
        self.assertEqual(found_svgs, list(EXPECTED_SVGS))

        proc = subprocess.run(
            [
                sys.executable,
                str(VERIFY_SVG_SCRIPT),
                "audit",
                str(logo_dir),
                "--style",
                "geometric",
                "--strict-warn",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            proc.returncode,
            0,
            msg=f"verify_svg_suite.py audit failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        self.assertIn("9 file(s)", proc.stdout)

    def test_brand_tokens_json_structure(self) -> None:
        tokens_path = CASE_STUDY_DIR / "deliverables" / "tokens" / "brand-tokens.json"
        data = json.loads(tokens_path.read_text(encoding="utf-8"))
        self.assertIn("primitive", data)
        self.assertIn("semantic", data)
        self.assertIn("color", data["primitive"])
        self.assertIn("color", data["semantic"])
        self.assertTrue(data["primitive"]["color"])
        self.assertTrue(data["semantic"]["color"])

    def test_brief_all_five_gates_approved(self) -> None:
        brief_text = (CASE_STUDY_DIR / "BRIEF.md").read_text(encoding="utf-8")
        for gate in ("Gate 1", "Gate 2", "Gate 3A", "Gate 3B", "Gate 4"):
            pattern = re.compile(
                rf"\|\s*\*\*{re.escape(gate)}\*\*\s*\|[^|]+\|\s*`APPROVED`\s*\|"
            )
            self.assertRegex(
                brief_text,
                pattern,
                msg=f"{gate} must be marked APPROVED in BRIEF.md",
            )

    def test_north_star_digest_under_150_lines(self) -> None:
        digest_lines = (
            (CASE_STUDY_DIR / "references" / "north_star_digest.md")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        self.assertLess(len(digest_lines), 150)

    def test_case_study_readme_relative_links_exist(self) -> None:
        readme_text = (CASE_STUDY_DIR / "README.md").read_text(encoding="utf-8")
        rel_links = re.findall(
            r"\((\./(?:assets|deliverables|concepts|references)/[^)#]+|\./BRIEF\.md)\)",
            readme_text,
        )
        self.assertGreater(len(rel_links), 0, "Expected relative links in README.md")
        for rel in rel_links:
            target = (CASE_STUDY_DIR / rel).resolve()
            self.assertTrue(
                target.exists(),
                msg=f"Broken relative link in examples/design-os-games/README.md: {rel}",
            )

    def test_no_local_paths_under_case_study(self) -> None:
        offending: list[str] = []
        for path in sorted(CASE_STUDY_DIR.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            content = path.read_text(encoding="utf-8")
            if "/Users/" in content or "/tmp/" in content:
                offending.append(str(path.relative_to(REPO_ROOT)))
        self.assertEqual(offending, [], msg=f"Local paths found in: {offending}")


if __name__ == "__main__":
    unittest.main()
