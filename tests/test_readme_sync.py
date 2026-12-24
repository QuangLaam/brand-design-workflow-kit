#!/usr/bin/env python3
"""README.md must match the repo: every tracked skill, script and knowledge pack is named, every relative link resolves."""

import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
README = (REPO_ROOT / "README.md").read_text(encoding="utf-8")


def tracked(*paths: str) -> list[str]:
    """Files git tracks or would add. Git-ignored local packs do not count."""
    cmd = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", *paths]
    out = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if (REPO_ROOT / f).exists()]


class TestReadmeSync(unittest.TestCase):
    def assert_named(self, kind: str, names: set[str]) -> None:
        self.assertTrue(names, f"found no {kind} to check")
        missing = sorted(n for n in names if n not in README)
        self.assertEqual(missing, [], f"README.md does not mention these {kind}: {missing}")

    def test_skills_are_named(self) -> None:
        self.assert_named("skills", {f"`.agents/skills/{f.split('/')[2]}/`" for f in tracked(".agents/skills") if f.endswith("/SKILL.md")})

    def test_scripts_are_named(self) -> None:
        self.assert_named("scripts", {Path(f).name for f in tracked("scripts", ".agents/skills") if f.endswith(".py") and "/tests/" not in f})

    def test_knowledge_packs_are_named(self) -> None:
        self.assert_named("knowledge packs", {"/".join(f.split("/")[:2]) + "/" for f in tracked("knowledge") if f.count("/") > 1})

    def test_relative_links_resolve(self) -> None:
        links = set(re.findall(r'(?:\]\(|href="|src=")([^)"#\s]+)', README))
        broken = sorted(l for l in links if not re.match(r"[a-z]+:", l) and not (REPO_ROOT / l).exists())
        self.assertEqual(broken, [], f"README.md has broken links: {broken}")


if __name__ == "__main__":
    unittest.main()
