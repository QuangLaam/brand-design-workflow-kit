#!/usr/bin/env python3
"""Tests for wordmark_led submark pipeline, Zero-Moodboard guards, and supplemental_sources.json."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_ROOT = REPO_ROOT / "scripts"
BRAND_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "brand-design" / "scripts"

for p in (str(SCRIPTS_ROOT), str(BRAND_SCRIPTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import gate_check  # noqa: E402
import stage_clean_refs as scr  # noqa: E402
import trace_organic_svg as tos  # noqa: E402
import verify_svg_suite as vss  # noqa: E402


class TestWordmarkSubmarkAndZeroMoodboard(unittest.TestCase):
    def test_stage_3b_wordmark_led_submark_keeps_hero_wordmark_only_and_renders_footer_badge(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            board = Image.new("RGB", (1280, 720), (243, 237, 224))
            db = ImageDraw.Draw(board)
            for x in range(590, 1280, 48):
                db.rectangle([x, 40, x + 28, 680], fill=(80, 110, 90))
            board_in = tp / "board.png"
            board.save(board_in)

            wm = Image.new("RGB", (520, 160), (243, 237, 224))
            ImageDraw.Draw(wm).rounded_rectangle([30, 35, 490, 125], radius=18, fill=(43, 29, 22))
            wm_p = tp / "locked_wordmark.png"
            wm.save(wm_p)

            sub = Image.new("RGB", (200, 200), (243, 237, 224))
            ImageDraw.Draw(sub).rounded_rectangle([35, 35, 165, 165], radius=24, fill=(43, 29, 22))
            sub_p = tp / "locked_avatar_submark.png"
            sub.save(sub_p)

            out = tp / "board_wl_submark.png"
            res = scr.compose_3b_specimen_panel(
                board_path=board_in,
                out_path=out,
                wordmark_path=wm_p,
                symbol_path=None,
                submark_path=sub_p,
                swatches=["#2B1D16", "#F3EDE0"],
            )
            self.assertTrue(out.exists())
            self.assertEqual(res["stage4_params"]["layout"], "wordmark_only")
            self.assertTrue(res["stage4_params"].get("submark_mode"))

            # Right 55% mockups remain pixel-identical
            split_x = int(round(1280 * 0.45)) + 2
            orig_r = board.crop((split_x, 0, 1280, 720))
            new_r = Image.open(out).convert("RGB").crop((split_x, 0, 1280, 720))
            self.assertIsNone(ImageChops.difference(orig_r, new_r).getbbox())

    def test_trace_compose_wordmark_led_emits_paired_submark_master_and_gate4_detects_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            wm_svg = tp / "wm.svg"
            wm_svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 100">'
                '<g id="wordmark" fill="#2B1B12"><path d="M 20 20 H 380 V 80 H 20 Z"/></g></svg>',
                encoding="utf-8",
            )
            sub_svg = tp / "sub.svg"
            sub_svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<g id="submark" fill="#2B1B12"><path d="M 15 15 H 85 V 85 H 15 Z"/></g></svg>',
                encoding="utf-8",
            )
            master_out = tp / "_00_master_lockup.svg"
            tos.compose_lockup_svg(
                symbol_svg=None,
                wordmark_svg=wm_svg,
                out_svg=master_out,
                layout="stacked",
                symbol_scale=0.5,
                gap_ratio=0.06,
                canvas_str="1000x360",
                submark_svg=sub_svg,
            )
            paired_sub = tp / "_00_master_submark.svg"
            self.assertTrue(master_out.exists())
            self.assertTrue(paired_sub.exists())
            errs_m, warns_m = vss.audit_single_svg(master_out, style="geometric")
            errs_s, warns_s = vss.audit_single_svg(paired_sub, style="geometric")
            self.assertEqual(errs_m, [])
            self.assertEqual(errs_s, [])
            self.assertEqual(warns_s, [])

            # Verify extract_symbol_square_svg isolates <g id="submark"> cleanly
            isolated = tp / "iso.svg"
            self.assertTrue(vss.extract_symbol_square_svg(paired_sub, isolated))

            has_rasterizer = bool(
                shutil.which("rsvg-convert")
                or shutil.which("magick")
                or shutil.which("convert")
                or vss._find_chrome()
                or shutil.which("qlmanage")
            )
            if has_rasterizer:
                concept = tp / "concept.png"
                im = Image.new("RGB", (600, 220), (245, 239, 224))
                ImageDraw.Draw(im).rectangle([30, 65, 570, 155], fill=(43, 27, 18))
                im.save(concept)
                rc = vss.cmd_gate4_diff(
                    types.SimpleNamespace(
                        concept=str(concept),
                        master_svg=str(master_out),
                        out=str(tp / "diff.png"),
                        ref_crop="0,0,1,1",
                        style="geometric",
                        micro_mode="avatar40",
                        light_bg="#F5EFE0",
                        dark_bg="#1E1712",
                        qa_strip=None,
                        submark_svg=None,  # auto-detects sibling _00_master_submark.svg
                        min_iou=85.0,
                        receipt=str(tp / "rec.json"),
                    )
                )
                self.assertEqual(rc, 0)

    def test_gate_check_blocks_accidental_skip_when_raw_images_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "zm"
            raw = proj / "references" / "raw"
            raw.mkdir(parents=True)
            Image.new("RGB", (40, 40), (10, 10, 10)).save(raw / "inspo.png")
            brief = proj / "BRIEF.md"
            brief.write_text(
                "## 0. Gate Sign-Off Ledger\n"
                "| Gate | Stage | Status | Notes |\n"
                "| --- | --- | --- | --- |\n"
                "| **Gate 1** | S1 -> S2 | `SKIPPED` | Skipped |\n",
                encoding="utf-8",
            )
            errs = gate_check.check_stage(proj, "2")
            self.assertTrue(any("references/raw/ contains 1 image" in e for e in errs))

            # Explicitly stating zero-moodboard in Gate 1 notes unlocks Stage 2
            brief.write_text(
                brief.read_text(encoding="utf-8").replace("| Skipped |", "| Confirmed zero-moodboard mode |"),
                encoding="utf-8",
            )
            self.assertEqual(gate_check.check_stage(proj, "2"), [])

    def test_ingest_refs_merges_only_approved_safe_supplemental_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            outside = tp / "outside.png"
            Image.new("RGB", (40, 40), (255, 0, 0)).save(outside)

            proj = tp / "supp_proj"
            ref_dir = proj / "references"
            raw_dir = ref_dir / "raw"
            supp_dir = ref_dir / "supplemental"
            raw_dir.mkdir(parents=True)
            supp_dir.mkdir(parents=True)
            Image.new("RGB", (50, 50), (30, 30, 30)).save(raw_dir / "01_user.png")
            Image.new("RGB", (50, 50), (120, 60, 40)).save(supp_dir / "02_approved.png")
            Image.new("RGB", (50, 50), (80, 90, 100)).save(supp_dir / "03_pending.png")

            (ref_dir / "supplemental_sources.json").write_text(
                json.dumps(
                    [
                        {
                            "filename": "supplemental/02_approved.png",
                            "source_url": "https://example.com/archive/2",
                            "approved": True,
                            "user_note": "Approved clay texture",
                            "role_hint": "palette_craft",
                            "user_stars": 5,
                        },
                        {
                            "filename": "supplemental/03_pending.png",
                            "approved": False,
                            "user_note": "Must not be ingested",
                        },
                        {
                            "filename": "../../outside.png",
                            "approved": True,
                            "user_note": "Traversal attempt",
                        },
                    ]
                ),
                encoding="utf-8",
            )

            proc = subprocess.run(
                [sys.executable, str(BRAND_SCRIPTS / "ingest_refs.py"), str(proj)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            manifest = json.loads((ref_dir / "source_manifest.json").read_text(encoding="utf-8"))
            names = [r["filename"] for r in manifest]
            self.assertEqual(names, ["01_user.png", "supplemental/02_approved.png"])
            self.assertEqual(manifest[1]["source"], "supplemental")
            self.assertTrue(manifest[1]["user_pinned"])


if __name__ == "__main__":
    unittest.main()
