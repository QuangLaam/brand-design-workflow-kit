#!/usr/bin/env python3
"""Tests for static GitHub Pages demo, studio cover, 15s showreel, and README links."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "docs"

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F900-\U0001F9FF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]"
)


class TestDocsDemo(unittest.TestCase):
    def test_required_demo_deliverables_exist(self) -> None:
        required = [
            DOCS_DIR / ".nojekyll",
            DOCS_DIR / "index.html",
            DOCS_DIR / "demo" / "gallery.html",
            DOCS_DIR / "images" / "cover.png",
            DOCS_DIR / "favicon-16x16.png",
            DOCS_DIR / "favicon-32x32.png",
            DOCS_DIR / "apple-touch-icon.png",
            DOCS_DIR / "assets" / "theme.css",
            DOCS_DIR / "assets" / "site.css",
            DOCS_DIR / "assets" / "cases.json",
            DOCS_DIR / "assets" / "cases-data.js",
            DOCS_DIR / "assets" / "brand-design-promo.html",
            DOCS_DIR / "assets" / "brand-design-promo.mp4",
            DOCS_DIR / "assets" / "brand-design-promo.gif",
        ]
        for path in required:
            self.assertTrue(path.exists(), f"Missing deliverable: {path}")
            if path.name != ".nojekyll":
                self.assertGreater(path.stat().st_size, 0, f"Empty deliverable: {path}")

        with Image.open(DOCS_DIR / "images" / "cover.png") as cover:
            self.assertEqual(cover.size, (1600, 900))

    def test_showreel_virtual_clock_and_zero_emoji(self) -> None:
        promo_html = (DOCS_DIR / "assets" / "brand-design-promo.html").read_text(encoding="utf-8")
        self.assertIn("window.seek", promo_html)
        self.assertIn("window.__seekToTime", promo_html)
        self.assertIsNone(EMOJI_RE.search(promo_html), "Showreel HTML must contain zero raw emojis")

        for rel in ("index.html", "demo/gallery.html"):
            txt = (DOCS_DIR / rel).read_text(encoding="utf-8")
            self.assertIsNone(EMOJI_RE.search(txt), f"{rel} must contain zero raw emojis")

    def test_local_asset_links_and_cases_json_resolve(self) -> None:
        cases_payload = json.loads((DOCS_DIR / "assets" / "cases.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cases_payload["cases"]), 2)
        for case in cases_payload["cases"]:
            for st in case["stages"]:
                self.assertTrue((DOCS_DIR / st["image"]).exists(), f"Missing stage image: {st['image']}")
            for svg in case["svgs"]:
                self.assertTrue((DOCS_DIR / svg["path"]).exists(), f"Missing SVG asset: {svg['path']}")

        # Check docs/ links in README.md resolve
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        for m in re.finditer(r'(?:src|href)="(docs/[^"]+)"', readme):
            target = REPO_ROOT / m.group(1)
            self.assertTrue(target.exists(), f"README broken docs link: {m.group(1)}")

        # Check local src/href paths in docs/index.html & docs/demo/gallery.html
        for rel_html in ("index.html", "demo/gallery.html"):
            html_path = DOCS_DIR / rel_html
            html_txt = html_path.read_text(encoding="utf-8")
            for m in re.finditer(r'(?:src|href)="([^"#?]+)', html_txt):
                ref = m.group(1)
                if ref.startswith(("http://", "https://", "mailto:", "data:")):
                    continue
                resolved = (html_path.parent / ref).resolve()
                self.assertTrue(resolved.exists(), f"Broken local asset in {rel_html}: {ref}")


if __name__ == "__main__":
    unittest.main()
