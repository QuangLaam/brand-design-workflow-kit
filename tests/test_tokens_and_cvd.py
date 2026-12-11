#!/usr/bin/env python3
"""Tests for Stage 5 W3C DTCG / DESIGN.md token export, CMYK gamut audit, and CVD proof strip."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
BRAND_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "brand-design" / "scripts"
if str(BRAND_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(BRAND_SCRIPTS))

import export_brand_tokens as ebt  # noqa: E402
import verify_svg_suite as vss  # noqa: E402


class TestTokensCmykAndCvd(unittest.TestCase):
    def test_export_brand_tokens_emits_valid_dtcg_css_and_8_section_design_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            svg_dir = tp / "logo-svg"
            svg_dir.mkdir()
            (svg_dir / "01_primary.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<g id="symbol"><path d="M 10 10 H 90 V 90 H 10 Z" fill="#0F172A"/>'
                '<path d="M 35 35 H 65 V 65 H 35 Z" fill="#EA580C"/></g></svg>',
                encoding="utf-8",
            )
            brief = tp / "BRIEF.md"
            brief.write_text(
                "- **Brand Name (exact character spelling):** Kestrel\n"
                "- **Category & Core Offering:** Developer CLI & Observability\n"
                "- **First Principle:** Signal Precision First\n"
                "- **Signature Hook & Personal Anti-Taste:** Orange beacon core; ban generic shields\n",
                encoding="utf-8",
            )
            out_dir = tp / "deliverables"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "export_brand_tokens.py"),
                    "--brand",
                    "Kestrel",
                    "--brief",
                    str(brief),
                    "--svg-dir",
                    str(svg_dir),
                    "--font",
                    "display=Space Grotesk:600,700",
                    "--font",
                    "sans=Inter:400,500,600",
                    "--radius-style",
                    "sharp",
                    "--out",
                    str(out_dir),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)

            # 1. Verify W3C DTCG two-tier JSON structure & aliases
            dtcg = json.loads((out_dir / "tokens" / "brand-tokens.json").read_text(encoding="utf-8"))
            self.assertEqual(dtcg["primitive"]["color"]["primary"]["$value"], "#0f172a")
            self.assertEqual(dtcg["primitive"]["color"]["accent"]["$value"], "#ea580c")
            self.assertEqual(dtcg["semantic"]["color"]["brand-primary"]["$value"], "{primitive.color.primary}")
            self.assertEqual(dtcg["semantic"]["typography"]["display"]["$type"], "typography")
            self.assertGreater(dtcg["$extensions"]["brandkit"]["wcag_contrast"]["primary_on_light"], 10.0)

            # 2. Verify CSS custom properties & dark theme
            css = (out_dir / "tokens" / "tokens.css").read_text(encoding="utf-8")
            self.assertIn("--brand-primitive-primary: #0f172a;", css)
            self.assertIn('[data-theme="dark"]', css)

            # 3. Verify DESIGN.md frontmatter + exact 8 fixed sections in order
            design_md = (out_dir / "DESIGN.md").read_text(encoding="utf-8")
            self.assertTrue(design_md.startswith("---\n"))
            self.assertIn('version: "alpha"', design_md)
            self.assertIn('primary: "#0f172a"', design_md)
            headings = re.findall(r"^##\s+(.+)$", design_md, re.MULTILINE)
            self.assertEqual(
                headings,
                [
                    "Overview",
                    "Colors",
                    "Typography",
                    "Layout",
                    "Elevation & Depth",
                    "Shapes",
                    "Components",
                    "Do's and Don'ts",
                ],
            )

    def test_cmyk_gamut_audit_flags_neon_srgb_and_passes_print_safe_tones(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            neon_svg = tp / "neon.svg"
            neon_svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<g id="symbol"><path d="M 15 15 H 85 V 85 H 15 Z" fill="#00FF66"/></g></svg>',
                encoding="utf-8",
            )
            earth_svg = tp / "earth.svg"
            earth_svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<g id="symbol"><path d="M 15 15 H 85 V 85 H 15 Z" fill="#C64D2B"/></g></svg>',
                encoding="utf-8",
            )
            errs_n, warns_n = vss.audit_single_svg(neon_svg, style="geometric", check_cmyk=True)
            self.assertEqual(errs_n, [])
            self.assertTrue(any("cmyk-gamut" in w for w in warns_n))

            errs_e, warns_e = vss.audit_single_svg(earth_svg, style="geometric", check_cmyk=True)
            self.assertEqual(errs_e, [])
            self.assertFalse(any("cmyk-gamut" in w for w in warns_e))

            # Direct unit check of srgb_to_cmyk & gamut helper
            self.assertTrue(ebt.is_out_of_cmyk_gamut("#00ff66"))
            self.assertFalse(ebt.is_out_of_cmyk_gamut("#c64d2b"))
            self.assertEqual(ebt.srgb_to_cmyk("#000000"), (0, 0, 0, 100))

            # Prepress TAC <= 300%/280%, >= 7% tint floor, and 100% small-text plate guards
            tac_bad = ebt.evaluate_cmyk_print_safety((80, 80, 80, 90))
            self.assertTrue(tac_bad["tac_exceeded"])
            self.assertEqual(tac_bad["total_ink_pct"], 330)
            self.assertTrue(ebt.evaluate_cmyk_print_safety((70, 60, 60, 95), uncoated=True)["tac_exceeded"])

            self.assertTrue(ebt.evaluate_cmyk_print_safety(ebt.srgb_to_cmyk("#FAFBFD"))["faint_tint_risk"])
            self.assertFalse(ebt.evaluate_cmyk_print_safety(ebt.srgb_to_cmyk("#FFFFFF"))["faint_tint_risk"])
            self.assertFalse(ebt.evaluate_cmyk_print_safety(ebt.srgb_to_cmyk("#EDEEEE"))["faint_tint_risk"])

            self.assertTrue(
                ebt.evaluate_cmyk_print_safety(ebt.srgb_to_cmyk("#4A6B82"), is_small_text_ink=True)[
                    "halftone_text_risk"
                ]
            )
            self.assertFalse(
                ebt.evaluate_cmyk_print_safety(ebt.srgb_to_cmyk("#000000"), is_small_text_ink=True)[
                    "halftone_text_risk"
                ]
            )

            faint_svg = tp / "01_faint_badge.svg"
            faint_svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<g id="symbol"><path d="M 15 15 H 85 V 85 H 15 Z" fill="#F6FAFC"/></g></svg>',
                encoding="utf-8",
            )
            errs_f, warns_f = vss.audit_single_svg(faint_svg, style="geometric", check_cmyk=True)
            self.assertEqual(errs_f, [])
            self.assertTrue(any("cmyk-tint-floor" in w for w in warns_f))

            rev_svg = tp / "02_symbol_mono_white.svg"
            rev_svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<g id="symbol"><path d="M 15 15 H 85 V 85 H 15 Z" fill="#F8FAFC"/></g></svg>',
                encoding="utf-8",
            )
            errs_r, warns_r = vss.audit_single_svg(rev_svg, style="geometric", check_cmyk=True)
            self.assertEqual(errs_r, [])
            self.assertFalse(any("cmyk-tint-floor" in w for w in warns_r))

    def test_cvd_simulation_and_render_proof_cvd_strip(self) -> None:
        # Pure Pillow Machado (2009) simulation unit check (no rasterizer required)
        img = Image.new("RGB", (32, 32), (220, 40, 40))
        deut = vss.simulate_cvd_image(img, "deuteranopia")
        prot = vss.simulate_cvd_image(img, "protanopia")
        self.assertEqual(deut.size, (32, 32))
        self.assertEqual(prot.size, (32, 32))
        self.assertNotEqual(deut.getpixel((16, 16)), (220, 40, 40))
        self.assertNotEqual(prot.getpixel((16, 16)), (220, 40, 40))

        has_rasterizer = bool(
            shutil.which("rsvg-convert")
            or shutil.which("magick")
            or shutil.which("convert")
            or vss._find_chrome()
            or shutil.which("qlmanage")
        )
        if has_rasterizer:
            with tempfile.TemporaryDirectory() as tmp:
                tp = Path(tmp)
                svg_dir = tp / "svgs"
                svg_dir.mkdir()
                (svg_dir / "01_mark.svg").write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                    '<g id="symbol"><path d="M 15 15 H 85 V 85 H 15 Z" fill="#C64D2B"/></g></svg>',
                    encoding="utf-8",
                )
                plain_out = tp / "plain.png"
                cvd_out = tp / "cvd.png"
                rc1 = vss.cmd_render_proof(
                    types.SimpleNamespace(svg_dir=str(svg_dir), out=str(plain_out), light_bg="#F5EFE0", dark_bg="#1E1712", cvd_strip=False)
                )
                rc2 = vss.cmd_render_proof(
                    types.SimpleNamespace(svg_dir=str(svg_dir), out=str(cvd_out), light_bg="#F5EFE0", dark_bg="#1E1712", cvd_strip=True)
                )
                self.assertEqual(rc1, 0)
                self.assertEqual(rc2, 0)
                self.assertGreater(Image.open(cvd_out).height, Image.open(plain_out).height)


if __name__ == "__main__":
    unittest.main()
