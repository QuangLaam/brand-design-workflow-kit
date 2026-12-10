#!/usr/bin/env python3
"""Tests for Gate 1 Supplemental Research Discipline and Post-Stage 5 Read-Only Visual Studies."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_ROOT = REPO_ROOT / "scripts"
BRAND_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "brand-design" / "scripts"

for p in (str(SCRIPTS_ROOT), str(BRAND_SCRIPTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import gate_check  # noqa: E402
import verify_svg_suite as vss  # noqa: E402
import visual_study  # noqa: E402


def _make_color_png(path: Path, rgb: tuple[int, int, int], size: tuple[int, int] = (120, 120)) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", size, rgb)
    draw = ImageDraw.Draw(im)
    draw.rectangle([16, 16, size[0] - 16, size[1] - 16], outline=(255, 255, 255), width=3)
    im.save(path, format="PNG")
    return path


def _scaffold_delivered_project(root: Path, slug: str = "demo-brand") -> Path:
    proj = root / slug
    (proj / "references" / "00_north_star").mkdir(parents=True)
    (proj / "references" / "index.json").write_text("[]", encoding="utf-8")
    (proj / "concepts" / "_locked_3a").mkdir(parents=True)
    _make_color_png(proj / "concepts" / "_locked_3a" / "locked_wordmark.png", (40, 40, 44))
    _make_color_png(proj / "concepts" / "board_01.png", (235, 230, 220), (320, 180))
    _make_color_png(proj / "concepts" / "_gate4_concept_vs_master.png", (220, 220, 220), (320, 180))
    (proj / "concepts" / "_00_master_lockup.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40"><path d="M5 5 H95 V35 H5 Z" fill="#111111"/></svg>',
        encoding="utf-8",
    )
    (proj / "deliverables" / "logo-svg").mkdir(parents=True)
    (proj / "deliverables" / "logo-svg" / "demo-primary-lockup.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40"><path d="M5 5 H95 V35 H5 Z" fill="#E36323"/></svg>',
        encoding="utf-8",
    )
    (proj / "BRIEF.md").write_text(
        "# Brand Brief — Demo Brand\n\n"
        "## 0. Gate Sign-Off Ledger\n"
        "| Gate | Stage | Status | User Decision / Notes |\n"
        "| --- | --- | --- | --- |\n"
        "| **Gate 1** | S1 -> S2 | `APPROVED` | Confirmed taste contract |\n"
        "| **Gate 2** | S2 -> S3A | `APPROVED` | Confirmed surface roster |\n"
        "| **Gate 3A** | S3A -> S3B | `APPROVED` | Locked wordmark |\n"
        "| **Gate 3B** | S3B -> S4 | `APPROVED` | Selected Board 1 |\n"
        "| **Gate 4** | S4 -> S5 | `APPROVED` | Master SVG diff passed |\n\n"
        "## 1. Core Brand Brief\n"
        "- **Brand Name:** Demo Brand\n\n"
        "## 2. User Taste Contract & Production Locks\n"
        "- **Mark Architecture:** `wordmark_led`\n"
        "- **Selected Aesthetic Lane(s):** `swiss_monolith_precision`\n"
        "- **Abstraction & Form Tension:** Geometric grid with tactile warmth (#E36323, #111111, #F4F1EA)\n"
        "- **Signature Hook & Personal Anti-Taste:** Crisp diagonal notch; ban generic stock icons\n"
        "- **First Principle:** Unmistakable high-contrast legibility\n"
        "- **Surface-Mapped Deliverable Roster:** 1. Primary lockup\n"
        "- **Typography & Wordmark Mode:** ttf_derived (latin)\n"
        "- **Locked Stage 3A Drafts:** concepts/_locked_3a/locked_wordmark.png\n"
        "- **Approved Concept / Lockup Direction:** Board 1 editorial minimalism\n"
        "- **Reference Concept Image:** concepts/board_01.png\n"
        "- **Companion Brand Typography (Google Fonts):** Plus Jakarta Sans + Inter\n",
        encoding="utf-8",
    )
    return proj


class TestSupplementalResearchDiscipline(unittest.TestCase):
    def test_strict_supplemental_enforces_primary_sources_provenance_and_dedup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "supp_strict"
            ref_dir = proj / "references"
            raw_dir = ref_dir / "raw"
            supp_dir = ref_dir / "supplemental"
            raw_dir.mkdir(parents=True)
            supp_dir.mkdir(parents=True)

            # Existing user raw image
            _make_color_png(raw_dir / "01_user.png", (15, 25, 35))
            # Valid primary studio ref
            _make_color_png(supp_dir / "02_primary.png", (180, 90, 40))
            # Duplicate of 02_primary by normalized URL (www + trailing slash)
            _make_color_png(supp_dir / "03_dup_url.png", (90, 120, 150))
            # Byte-identical duplicate of 01_user.png (same SHA-256)
            _make_color_png(supp_dir / "04_dup_hash.png", (15, 25, 35))
            # Aggregator URL (Pinterest)
            _make_color_png(supp_dir / "05_pinterest.png", (120, 40, 90))
            # Missing image_inspected / design_principle
            _make_color_png(supp_dir / "06_incomplete.png", (60, 140, 80))
            # Unsafe URL scheme
            _make_color_png(supp_dir / "07_js_url.png", (200, 190, 30))
            # Estimated/fabricated source_date
            _make_color_png(supp_dir / "08_est_date.png", (70, 70, 200))

            (ref_dir / "supplemental_sources.json").write_text(
                json.dumps(
                    [
                        {
                            "filename": "supplemental/02_primary.png",
                            "english_title": "Monolith Ceramic Tin",
                            "brand_or_creator": "Studio Koto",
                            "source_url": "https://koto.studio/work/monolith-tin",
                            "source_date": "2024",
                            "design_principle": "Tight macro crop with raking side lighting across matte ceramic grain",
                            "image_inspected": True,
                            "approved": True,
                            "role_hint": "surfaces",
                            "user_stars": 5,
                        },
                        {
                            "filename": "supplemental/03_dup_url.png",
                            "english_title": "Duplicate URL Entry",
                            "brand_or_creator": "Studio Koto",
                            "source_url": "https://www.koto.studio/work/monolith-tin/",
                            "design_principle": "Same URL should be deduplicated",
                            "image_inspected": True,
                            "approved": True,
                        },
                        {
                            "filename": "supplemental/04_dup_hash.png",
                            "english_title": "Duplicate Image Hash",
                            "brand_or_creator": "Studio B",
                            "source_url": "https://studiob.design/case/hash-dup",
                            "design_principle": "High-contrast shadow crop",
                            "image_inspected": True,
                            "approved": True,
                        },
                        {
                            "filename": "supplemental/05_pinterest.png",
                            "english_title": "Pinterest Pin",
                            "brand_or_creator": "Unknown",
                            "source_url": "https://www.pinterest.com/pin/123456789/",
                            "design_principle": "Bold color blocking composition",
                            "image_inspected": True,
                            "approved": True,
                        },
                        {
                            "filename": "supplemental/06_incomplete.png",
                            "english_title": "Uninspected Ref",
                            "brand_or_creator": "Studio C",
                            "source_url": "https://studioc.design/work/item",
                            "design_principle": "",
                            "image_inspected": False,
                            "approved": True,
                        },
                        {
                            "filename": "supplemental/07_js_url.png",
                            "english_title": "Bad Scheme",
                            "brand_or_creator": "Evil",
                            "source_url": "javascript:alert(1)",
                            "design_principle": "Bold composition",
                            "image_inspected": True,
                            "approved": True,
                        },
                        {
                            "filename": "supplemental/08_est_date.png",
                            "english_title": "Estimated Date Ref",
                            "brand_or_creator": "Studio D",
                            "source_url": "https://studiod.design/work/approx",
                            "source_date": "approx 2023",
                            "design_principle": "Warm editorial framing and paper texture",
                            "image_inspected": True,
                            "approved": True,
                        },
                    ]
                ),
                encoding="utf-8",
            )

            proc = subprocess.run(
                [sys.executable, str(BRAND_SCRIPTS / "ingest_refs.py"), str(proj), "--strict-supplemental"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            manifest = json.loads((ref_dir / "source_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual([r["filename"] for r in manifest], ["01_user.png", "supplemental/02_primary.png"])
            supp = manifest[1]
            self.assertEqual(supp["brand_or_creator"], "Studio Koto")
            self.assertEqual(supp["source_type"], "primary_brand_or_studio")
            self.assertIn("raking side lighting", supp["design_principle"])
            self.assertTrue(supp["image_inspected"])

            # Verify build_moodboard carries provenance & renders Principle in north_star_digest.md (<150 lines)
            idx_path = ref_dir / "index.json"
            idx_path.write_text(
                json.dumps(
                    [
                        {
                            "filename": "01_user.png",
                            "slug_title": "User Anchor",
                            "category": "01_wordmark_typography",
                            "ai_stars": 5,
                            "colors": ["#111111"],
                        },
                        {
                            "filename": "supplemental/02_primary.png",
                            "slug_title": "Monolith Ceramic Tin",
                            "category": "03_packaging_surface",
                            "ai_stars": 5,
                            "colors": ["#B45A28", "#F4F1EA"],
                        },
                    ]
                ),
                encoding="utf-8",
            )
            bm_proc = subprocess.run(
                [sys.executable, str(BRAND_SCRIPTS / "build_moodboard.py"), str(idx_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bm_proc.returncode, 0, bm_proc.stderr)
            enriched = json.loads(idx_path.read_text(encoding="utf-8"))
            self.assertEqual(enriched[1]["brand_or_creator"], "Studio Koto")
            self.assertEqual(enriched[1]["source_url"], "https://koto.studio/work/monolith-tin")
            digest = (ref_dir / "north_star_digest.md").read_text(encoding="utf-8")
            self.assertLess(len(digest.splitlines()), 150)
            self.assertIn("**Principle:** Tight macro crop with raking side lighting", digest)


class TestPostStage5VisualStudy(unittest.TestCase):
    def test_gate_check_study_requires_delivered_production_svgs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = _scaffold_delivered_project(Path(tmp))
            # Passes when delivered SVG exists
            self.assertEqual(gate_check.check_stage(proj, "study"), [])
            self.assertEqual(gate_check.check_stage(proj, "6"), [])

            # Fails when deliverables/logo-svg/ has no non-master production SVGs
            (proj / "deliverables" / "logo-svg" / "demo-primary-lockup.svg").unlink()
            errs = gate_check.check_stage(proj, "study")
            self.assertTrue(any("delivered production SVGs" in e for e in errs))

        # Also passes on shipped public case study
        example_proj = REPO_ROOT / "examples" / "design-os-games"
        if example_proj.exists():
            self.assertEqual(gate_check.check_stage(example_proj, "study"), [])

    def test_validate_refs_enforces_budget_aggregators_dates_and_history_dedup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            hist_path = tp / "history.json"
            hist_path.write_text(
                json.dumps({"runs": [], "used_urls": ["https://studio-old.example/work/seen"], "used_brands": []}),
                encoding="utf-8",
            )
            bad_payload = {
                "category": "specialty coffee packaging",
                "search_passes": 3,
                "source_pages_opened": 6,
                "references": [
                    {
                        "panel": "A",
                        "english_title": "Agg Pin",
                        "brand_or_creator": "PinUser",
                        "source_url": "https://pinterest.com/pin/999",
                        "image_url": "https://example.com/a.jpg",
                        "design_principle": "Warm lighting",
                        "image_inspected": False,
                    },
                    {
                        "panel": "B",
                        "english_title": "Repeated Ref",
                        "brand_or_creator": "Old Studio",
                        "source_url": "https://www.studio-old.example/work/seen/",
                        "image_url": "https://example.com/b.jpg",
                        "source_date": "circa 2022",
                        "design_principle": "short",
                        "image_inspected": True,
                    },
                ],
            }
            errs, _, _ = visual_study.validate_study_references(bad_payload, history_path=hist_path)
            joined = "\n".join(errs)
            self.assertIn("search_passes must be 1..2", joined)
            self.assertIn("source_pages_opened must be 1..4", joined)
            self.assertIn("aggregator/stock-farm URL blocked", joined)
            self.assertIn("image_inspected", joined)
            self.assertIn("already used in a previous study run", joined)
            self.assertIn("looks estimated/fabricated", joined)
            self.assertIn("missing actionable 'design_principle'", joined)

    def test_end_to_end_visual_study_and_readonly_integrity_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = _scaffold_delivered_project(Path(tmp))
            study_dir = proj / "studies" / "20261210_coffee-editorial"

            # 1. Context snapshot + SHA-256 read-only seal
            p_ctx = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "context",
                    str(proj),
                    "--category",
                    "specialty coffee packaging & editorial",
                    "--slug",
                    "coffee-editorial",
                    "--out",
                    str(study_dir / "study_brief.json"),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_ctx.returncode, 0, p_ctx.stderr)
            snap = json.loads((study_dir / "study_brief.json").read_text(encoding="utf-8"))
            self.assertEqual(snap["brand_context"]["brand_name"], "Demo Brand")
            self.assertIn("BRIEF.md", snap["readonly_integrity_sha256"])
            self.assertIn("deliverables/logo-svg/demo-primary-lockup.svg", snap["readonly_integrity_sha256"])

            # 2. Write 3 verified primary-source references and validate
            refs_path = study_dir / "references.json"
            refs_payload = {
                "category": "specialty coffee packaging & editorial",
                "search_passes": 2,
                "source_pages_opened": 3,
                "references": [
                    {
                        "panel": "A",
                        "english_title": "Tactile Kraft Bag System",
                        "brand_or_creator": "Kurppa Hosk",
                        "source_url": "https://kurppahosk.com/work/tactile-kraft",
                        "image_url": "https://kurppahosk.com/media/tactile-kraft-01.jpg",
                        "design_principle": "Overhead flat-lay composition with stark diagonal cast shadow on raw kraft paper",
                        "image_inspected": True,
                    },
                    {
                        "panel": "B",
                        "english_title": "Monochrome Espresso Tin",
                        "brand_or_creator": "Base Design",
                        "source_url": "https://basedesign.com/work/monochrome-tin",
                        "source_date": "2025",
                        "image_url": "https://basedesign.com/media/tin-hero.jpg",
                        "design_principle": "Tight architectural crop highlighting matte anodized metal material treatment",
                        "image_inspected": True,
                    },
                    {
                        "panel": "C",
                        "english_title": "Editorial Pour Study",
                        "brand_or_creator": "Snøhetta Brand",
                        "source_url": "https://snohetta.com/projects/pour-editorial",
                        "image_url": "https://snohetta.com/media/pour-03.jpg",
                        "design_principle": "Backlit warm amber lighting isolating liquid silhouette against stone surface",
                        "image_inspected": True,
                    },
                ],
            }
            refs_path.write_text(json.dumps(refs_payload, indent=2), encoding="utf-8")
            p_val = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "validate-refs",
                    str(refs_path),
                    "--project",
                    str(proj),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_val.returncode, 0, p_val.stderr)

            # 3. Compose ONE A-C board from 3 panels (and verify single-board mode too)
            pa = _make_color_png(study_dir / "panel_a.png", (190, 150, 110), (400, 460))
            pb = _make_color_png(study_dir / "panel_b.png", (35, 35, 38), (400, 460))
            pc = _make_color_png(study_dir / "panel_c.png", (227, 99, 35), (400, 460))
            board_path = study_dir / "board_studies.png"
            p_cmp = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "compose-board",
                    "--panels",
                    str(pa),
                    str(pb),
                    str(pc),
                    "--refs",
                    str(refs_path),
                    "--brand",
                    "Demo Brand",
                    "--swatches",
                    "#E36323,#111111,#F4F1EA",
                    "--out",
                    str(board_path),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_cmp.returncode, 0, p_cmp.stderr)
            self.assertTrue(board_path.exists())
            with Image.open(board_path) as bim:
                bw, bh = bim.size
                self.assertGreater(bw, 1600)
                self.assertGreater(bh, 800)

            single_out = study_dir / "_single_check.png"
            sw, sh = visual_study.compose_study_board(
                out_path=single_out,
                single_board_path=board_path,
                brand_name="Demo Brand",
                swatches=["#E36323", "#111111"],
            )
            self.assertGreater(sw, 960)
            self.assertGreater(sh, 500)

            # 4. Finalize (read-only integrity passes, REPORT.md + history.json created)
            p_fin = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "finalize",
                    str(study_dir),
                    "--project",
                    str(proj),
                    "--recommend",
                    "B",
                    "--rationale",
                    "Matte tin crop reinforces our crisp Swiss precision without stock clichés.",
                    "--panel-note",
                    "A=Applied diagonal shadow over our #F4F1EA sleeve.",
                    "--panel-note",
                    "B=Mapped Demo Brand wordmark onto brushed matte tin.",
                    "--panel-note",
                    "C=Warm #E36323 rim light framing tactile glass.",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_fin.returncode, 0, p_fin.stderr)
            report_txt = (study_dir / "REPORT.md").read_text(encoding="utf-8")
            self.assertIn("Visual Studies for Creative Review", report_txt)
            self.assertIn(f"`{bw} × {bh} px`", report_txt)
            self.assertIn("**Panel B**", report_txt)
            self.assertIn("https://basedesign.com/work/monochrome-tin", report_txt)

            # History now blocks reusing Panel B's URL on a follow-up validation
            p_val_again = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "validate-refs",
                    str(refs_path),
                    "--project",
                    str(proj),
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(p_val_again.returncode, 0)
            self.assertIn("already used in a previous study run", p_val_again.stderr)

            # 5. Red-team read-only integrity guard: mutating deliverables/ MUST fail finalize
            (proj / "deliverables" / "logo-svg" / "demo-primary-lockup.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40"><path d="M0 0 H100 V40 H0 Z" fill="#000000"/></svg>',
                encoding="utf-8",
            )
            p_tampered = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "finalize",
                    str(study_dir),
                    "--project",
                    str(proj),
                    "--recommend",
                    "B",
                    "--rationale",
                    "Should fail because approved deliverable was mutated",
                    "--allow-repeat",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(p_tampered.returncode, 0)
            self.assertIn("Read-only violation", p_tampered.stderr)


class TestGeometricTracingAndBowedGuard(unittest.TestCase):
    def test_trace_organic_emits_straight_L_segments_on_polygonal_shapes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            poly_png = tp / "wedge.png"
            im = Image.new("RGB", (400, 400), (244, 245, 247))
            ImageDraw.Draw(im).polygon([(80, 320), (140, 80), (320, 120), (240, 320)], fill=(35, 39, 46))
            im.save(poly_png, format="PNG")

            out_svg = tp / "wedge.svg"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "trace_organic_svg.py"),
                    "--input",
                    str(poly_png),
                    "--mode",
                    "mono",
                    "--fill",
                    "#23272E",
                    "--smoothness",
                    "0.9",
                    "--corner-angle",
                    "25",
                    "--group-id",
                    "symbol",
                    "--out",
                    str(out_svg),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            svg_txt = out_svg.read_text(encoding="utf-8")
            self.assertIn(" L ", svg_txt)
            self.assertNotIn(" C ", svg_txt)

    def test_verify_svg_suite_geometric_warns_on_bowed_all_cubic_polygon(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            # Square whose straight edges are encoded as bowed Cubic 'C' curves (0 'L' segments)
            bowed_svg = tp / "bowed_square.svg"
            bowed_svg.write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">\n'
                '  <g id="symbol" fill="#23272E">\n'
                '    <path id="sq" d="M 80 80 C 160 76, 240 76, 320 80 C 324 160, 324 240, 320 320 '
                'C 240 324, 160 324, 80 320 C 76 240, 76 160, 80 80 Z"/>\n'
                "  </g>\n</svg>\n",
                encoding="utf-8",
            )
            errs_geo, warns_geo = vss.audit_single_svg(bowed_svg, style="geometric")
            self.assertEqual(errs_geo, [])
            self.assertTrue(any("[bowed-bezier]" in w for w in warns_geo), warns_geo)

            # Organic mode allows intentional bowed curves without warning
            errs_org, warns_org = vss.audit_single_svg(bowed_svg, style="organic")
            self.assertEqual(errs_org, [])
            self.assertFalse(any("[bowed-bezier]" in w for w in warns_org), warns_org)

            # True L-segment polygon passes geometric mode cleanly
            sharp_svg = tp / "sharp_square.svg"
            sharp_svg.write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">\n'
                '  <g id="symbol" fill="#23272E">\n'
                '    <path id="sq" d="M 80 80 L 320 80 L 320 320 L 80 320 Z"/>\n'
                "  </g>\n</svg>\n",
                encoding="utf-8",
            )
            errs_sharp, warns_sharp = vss.audit_single_svg(sharp_svg, style="geometric")
            self.assertEqual(errs_sharp, [])
            self.assertEqual(warns_sharp, [])


class TestVisualStudyTranslationKnowledgeGuards(unittest.TestCase):
    def test_validate_refs_blocks_trade_dress_cloning_and_warns_vague_levers(self) -> None:
        base_ref = {
            "panel": "A",
            "english_title": "Competitor Packaging Study",
            "brand_or_creator": "Example Studio",
            "source_url": "https://example.com/work/study",
            "image_url": "https://example.com/study.jpg",
            "image_inspected": True,
        }
        cloning_payload = {
            "category": "specialty beverage packaging",
            "search_passes": 1,
            "source_pages_opened": 1,
            "references": [{**base_ref, "design_principle": "Clone the exact bottle shape and signature packaging trade dress lighting"}],
        }
        errs_clone, _, _ = visual_study.validate_study_references(cloning_payload)
        self.assertTrue(any("protected trade dress" in e for e in errs_clone), errs_clone)

        safe_negative_payload = {
            "category": "specialty beverage packaging",
            "search_passes": 1,
            "source_pages_opened": 1,
            "references": [{**base_ref, "design_principle": "Raking side lighting across matte ceramic grain without copying bottle shape"}],
        }
        errs_safe, warns_safe, _ = visual_study.validate_study_references(safe_negative_payload)
        self.assertEqual(errs_safe, [])
        self.assertEqual(warns_safe, [])

        vague_payload = {
            "category": "specialty beverage packaging",
            "search_passes": 1,
            "source_pages_opened": 1,
            "references": [{**base_ref, "design_principle": "Warm lighting"}],
        }
        errs_vague, warns_vague, _ = visual_study.validate_study_references(vague_payload)
        self.assertEqual(errs_vague, [])
        self.assertTrue(any("too generic" in w for w in warns_vague), warns_vague)

    def test_finalize_enforces_optional_rubric_critic_verdict_and_knowledge_pack_links(self) -> None:
        pack_idx = REPO_ROOT / "knowledge" / "visual-study-translation" / "index.json"
        self.assertTrue(pack_idx.exists(), f"Missing knowledge pack index: {pack_idx}")
        idx_data = json.loads(pack_idx.read_text(encoding="utf-8"))
        doc_ids = {obj.get("id") for obj in idx_data}
        self.assertTrue(
            {"copyright-idea-vs-expression", "trade-dress-packaging-boundaries", "formal-art-direction-translation"} <= doc_ids,
            doc_ids,
        )

        with tempfile.TemporaryDirectory() as tmp:
            proj = _scaffold_delivered_project(Path(tmp))
            study_dir = proj / "studies" / "20261210_rubric-check"
            subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "context",
                    str(proj),
                    "--category",
                    "editorial packaging",
                    "--slug",
                    "rubric-check",
                    "--out",
                    str(study_dir / "study_brief.json"),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            refs_path = study_dir / "references.json"
            refs_path.write_text(
                json.dumps(
                    {
                        "category": "editorial packaging",
                        "search_passes": 1,
                        "source_pages_opened": 1,
                        "references": [
                            {
                                "panel": "A",
                                "english_title": "Raking Light Tin",
                                "brand_or_creator": "Studio Koto",
                                "source_url": "https://koto.studio/work/raking-tin",
                                "image_url": "https://koto.studio/media/tin.jpg",
                                "design_principle": "30-degree raking key light across brushed aluminum container surface",
                                "image_inspected": True,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            pa = _make_color_png(study_dir / "panel_a.png", (40, 42, 46), (400, 460))
            board_path = study_dir / "board_studies.png"
            subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "compose-board",
                    "--panels",
                    str(pa),
                    "--refs",
                    str(refs_path),
                    "--brand",
                    "Demo Brand",
                    "--out",
                    str(board_path),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            p_revise = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "finalize",
                    str(study_dir),
                    "--project",
                    str(proj),
                    "--recommend",
                    "A",
                    "--critic-verdict",
                    "REVISE",
                    "--rationale",
                    "Panel A mimics source trade dress proportions too closely.",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(p_revise.returncode, 0)
            self.assertIn("5-Dimension Quality Rubric verdict is REVISE", p_revise.stderr)
            self.assertFalse((study_dir / "REPORT.md").exists())
            self.assertFalse((proj / "studies" / "history.json").exists())

            p_pass = subprocess.run(
                [
                    sys.executable,
                    str(BRAND_SCRIPTS / "visual_study.py"),
                    "finalize",
                    str(study_dir),
                    "--project",
                    str(proj),
                    "--recommend",
                    "A",
                    "--critic-verdict",
                    "PASS",
                    "--rationale",
                    "Raking light elevates Demo Brand metal grain while staying distinct from source trade dress.",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_pass.returncode, 0, p_pass.stderr)
            report_txt = (study_dir / "REPORT.md").read_text(encoding="utf-8")
            self.assertIn("**5-Dimension Rubric Verdict:** `PASS`", report_txt)


if __name__ == "__main__":
    unittest.main()
