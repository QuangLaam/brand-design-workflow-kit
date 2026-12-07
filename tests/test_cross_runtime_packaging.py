#!/usr/bin/env python3
"""Tests for self-contained cross-runtime skill packaging, manifests, doctor, and demo fixture."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = REPO_ROOT / ".agents" / "skills" / "brand-design"
SKILL_SCRIPTS = SKILL_ROOT / "scripts"


class TestCrossRuntimePackaging(unittest.TestCase):
    def test_cross_runtime_manifests_and_claude_shim_valid(self) -> None:
        self.assertTrue((REPO_ROOT / "CLAUDE.md").exists())
        self.assertIn("AGENTS.md", (REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / "pyproject.toml").exists())

        for rel in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            p = REPO_ROOT / rel
            self.assertTrue(p.exists(), f"Missing {rel}")
            data = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual(data["name"], "brand-design-workflow-kit")
            self.assertEqual(data["license"], "MIT")
            self.assertTrue((REPO_ROOT / data["skills"].removeprefix("./")).is_dir())

    def test_skill_template_and_root_template_stay_in_sync(self) -> None:
        root_tpl = (REPO_ROOT / "templates" / "BRIEF.template.md").read_text(encoding="utf-8")
        skill_tpl = (SKILL_ROOT / "templates" / "BRIEF.template.md").read_text(encoding="utf-8")
        self.assertEqual(root_tpl, skill_tpl)

    def test_standalone_copied_skill_runs_gate_check_and_new_project_without_repo_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            copied_skill = tp / "installed_skills" / "brand-design"
            shutil.copytree(SKILL_ROOT, copied_skill, ignore=shutil.ignore_patterns("__pycache__"))
            workspace = tp / "clean_workspace"
            workspace.mkdir()

            proc_new = subprocess.run(
                [sys.executable, str(copied_skill / "scripts" / "new_project.py"), "alpha", "--name", "Alpha"],
                cwd=str(workspace),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc_new.returncode, 0, proc_new.stderr)
            self.assertTrue((workspace / "projects" / "alpha" / "BRIEF.md").exists())

            proc_gate = subprocess.run(
                [sys.executable, str(copied_skill / "scripts" / "gate_check.py"), "alpha", "--stage", "2"],
                cwd=str(workspace),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc_gate.returncode, 1)
            self.assertIn("Gate 1 is PENDING", proc_gate.stderr)

    def test_doctor_preflight_json_and_demo_fixture_pass(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SKILL_SCRIPTS / "verify_svg_suite.py"), "doctor", "--json"],
            capture_output=True,
            text=True,
        )
        data = json.loads(proc.stdout)
        self.assertIn("rasterizers", data)
        self.assertIn("ok", data)

        demo = REPO_ROOT / "examples" / "kestrel-demo"
        proc_g5 = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "gate_check.py"), str(demo), "--stage", "5"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc_g5.returncode, 0, proc_g5.stderr)

        proc_aud = subprocess.run(
            [
                sys.executable,
                str(SKILL_SCRIPTS / "verify_svg_suite.py"),
                "audit",
                str(demo / "deliverables" / "logo-svg"),
                "--style",
                "geometric",
                "--strict-warn",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc_aud.returncode, 0, proc_aud.stderr + proc_aud.stdout)


if __name__ == "__main__":
    unittest.main()
