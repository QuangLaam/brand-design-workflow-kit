#!/usr/bin/env python3
"""Co-located smoke tests for self-contained skill scripts."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_SCRIPTS = Path(__file__).resolve().parents[1]
if str(SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS))

import gate_check  # noqa: E402
import new_project  # noqa: E402
import verify_svg_suite as vss  # noqa: E402


class TestSelfContainedSkillScripts(unittest.TestCase):
    def test_all_skill_scripts_expose_help(self) -> None:
        scripts = sorted(p for p in SKILL_SCRIPTS.glob("*.py"))
        self.assertGreaterEqual(len(scripts), 11)
        for script in scripts:
            proc = subprocess.run(
                [sys.executable, str(script), "--help"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"{script.name} --help failed: {proc.stderr}")

    def test_bundled_template_and_slug_validation(self) -> None:
        self.assertTrue(new_project.TEMPLATE_PATH.exists())
        self.assertEqual(new_project.normalize_slug("Kestrel Ops"), "kestrel-ops")

    def test_doctor_and_gate_check_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            errs = gate_check.check_stage(Path(tmp) / "missing", "2")
            self.assertTrue(errs)
        proc = subprocess.run(
            [sys.executable, str(SKILL_SCRIPTS / "verify_svg_suite.py"), "doctor", "--json"],
            capture_output=True,
            text=True,
        )
        self.assertIn(proc.returncode, (0, 1))
        self.assertIn('"rasterizers"', proc.stdout)
        self.assertIsNotNone(vss.audit_single_svg)


if __name__ == "__main__":
    unittest.main()
