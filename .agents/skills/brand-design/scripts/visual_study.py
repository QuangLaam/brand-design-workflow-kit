#!/usr/bin/env python3
"""Post-Stage 5 Applied Visual Study & Daily Moodboard Engine (Strictly Read-Only Brand Kit).

Translates up to 3 verified real-world category references (primary brand/studio pages)
into ONE labelled A-C board of original visual studies for an already-approved brand,
without mutating BRIEF.md or deliverables/.

Subcommands:
  1. context        Snapshot read-only brand context + SHA-256 integrity seal + history.
  2. validate-refs  Enforce search budget (<=2 passes, <=4 pages), primary-source URLs,
                    1 actionable design_principle per ref, and cross-run history dedup.
  3. compose-board  Build ONE 3-panel (A-C) studio visual study board with review banner
                    and approved palette chips, reporting exact pixel dimensions.
  4. finalize       Verify read-only integrity of BRIEF.md + deliverables/, validate refs
                    and board dimensions, write REPORT.md, and update studies/history.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[3] if len(SCRIPT_DIR.parents) > 3 else SCRIPT_DIR.parent
SCRIPTS_ROOT = REPO_ROOT / "scripts"
for _p in (str(SCRIPT_DIR), str(SCRIPTS_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import gate_check  # noqa: E402
import ingest_refs  # noqa: E402

MAX_REFERENCES = 3
MAX_SEARCH_PASSES = 2
MAX_SOURCE_PAGES = 4
PANEL_LABELS = ("A", "B", "C")
HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b")
PRINCIPLE_LEVER_RE = re.compile(
    r"\b(?:composition|lighting|crop|cropping|material|texture|framing|scale|contrast|shadow|"
    r"color|colour|palette|typography|grid|rhythm|packaging|silhouette|negative[- ]?space|"
    r"layout|depth|layering|motion|perspective|editorial|tactile|surface|print|foil|emboss|paper)\b",
    re.IGNORECASE,
)
TRADE_DRESS_IMITATION_RE = re.compile(
    r"(?<!\bwithout\s)(?<!\bnever\s)(?<!\bnot\s)(?<!\bavoid\s)(?<!\bno\s)"
    r"\b(?:copy|clone|replicate|duplicate|imitate|steal|mimic|reproduce|trace)\b"
    r"(?:\s+(?:the|an?|exact|literal|original|competitor|reference|distinctive|signature|same)){0,4}"
    r"\s+(?:[a-z0-9-]+\s+){0,3}"
    r"(?:trade[- ]?dress|logo|brand\s+mark|trademark|mascot|illustration|artwork|bottle\s+shape|"
    r"bottle\s+silhouette|box\s+shape|container\s+shape|packaging\s+design|packaging\s+silhouette|die[- ]?cut)\b",
    re.IGNORECASE,
)
_NEGATED_IMITATION_PREFIX_RE = re.compile(
    r"\b(?:without|never|not|avoid|zero|no)\s+(?:[a-z0-9-]+\s+){0,2}"
    r"(?:copy|copying|clone|cloning|replicate|replicating|duplicate|duplicating|imitate|imitating|mimic|mimicking)\b",
    re.IGNORECASE,
)


def _find_trade_dress_cloning_match(principle: str) -> str | None:
    """Return offending cloning phrase unless it sits inside an explicit negative disclaimer."""
    m = TRADE_DRESS_IMITATION_RE.search(principle)
    if not m:
        return None
    prefix_window = principle[max(0, m.start() - 32) : m.end()]
    if _NEGATED_IMITATION_PREFIX_RE.search(prefix_window):
        return None
    return m.group(0)


def _slugify(raw: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    return slug[:48] or "visual-study"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp_path, path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def compute_readonly_integrity(project_dir: Path) -> dict[str, str]:
    """Compute SHA-256 fingerprint map for BRIEF.md and every file inside deliverables/."""
    project_dir = project_dir.resolve()
    digests: dict[str, str] = {}
    brief_path = project_dir / "BRIEF.md"
    if brief_path.exists() and brief_path.is_file():
        digests["BRIEF.md"] = _sha256_file(brief_path)

    deliv_dir = project_dir / "deliverables"
    if deliv_dir.exists() and deliv_dir.is_dir():
        for p in sorted(deliv_dir.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                rel = p.relative_to(project_dir).as_posix()
                digests[rel] = _sha256_file(p)
    return digests


def verify_readonly_integrity(expected: dict[str, str], project_dir: Path) -> list[str]:
    """Return violations if BRIEF.md or any file in deliverables/ was added, removed, or modified."""
    current = compute_readonly_integrity(project_dir)
    issues: list[str] = []
    for rel, old_hash in sorted(expected.items()):
        if rel not in current:
            issues.append(f"Read-only violation: approved brand file was deleted -> {rel}")
        elif current[rel] != old_hash:
            issues.append(f"Read-only violation: approved brand file was modified -> {rel}")
    for rel in sorted(current):
        if rel not in expected:
            issues.append(f"Read-only violation: unexpected new file written inside deliverables/ -> {rel}")
    return issues


def load_history(history_path: Path) -> dict[str, Any]:
    if not history_path.exists() or not history_path.is_file():
        return {"runs": [], "used_urls": [], "used_brands": []}
    try:
        data = json.loads(history_path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {
                "runs": list(data.get("runs") or []),
                "used_urls": list(data.get("used_urls") or []),
                "used_brands": list(data.get("used_brands") or []),
            }
    except (OSError, json.JSONDecodeError):
        pass
    return {"runs": [], "used_urls": [], "used_brands": []}


def extract_brand_context(project_dir: Path) -> dict[str, Any]:
    """Read approved brand identity facts without mutating any canonical project files."""
    brief_path = project_dir / "BRIEF.md"
    brief_text = brief_path.read_text(encoding="utf-8")

    def _field(*labels: str) -> str:
        _, val = gate_check.first_non_pending(brief_text, labels)
        return val

    brand_name = _field("Brand Name", "Exact Brand Name")
    if not brand_name:
        m = re.search(r"^\*\*Brand Name:\*\*\s*(.+)$", brief_text, re.MULTILINE)
        if m:
            brand_name = m.group(1).strip()
    if not brand_name:
        brand_name = project_dir.name

    palette_hexes: list[str] = []
    tokens_path = project_dir / "deliverables" / "tokens" / "brand-tokens.json"
    if tokens_path.exists() and tokens_path.is_file():
        try:
            tok_raw = tokens_path.read_text(encoding="utf-8")
            for hx in HEX_RE.findall(tok_raw):
                up = hx.upper()
                if up not in palette_hexes:
                    palette_hexes.append(up)
        except OSError:
            pass
    for hx in HEX_RE.findall(brief_text):
        up = hx.upper()
        if up not in palette_hexes:
            palette_hexes.append(up)

    svg_dir = project_dir / "deliverables" / "logo-svg"
    delivered_svgs = (
        sorted(
            p.relative_to(project_dir).as_posix()
            for p in svg_dir.glob("*.svg")
            if p.is_file() and not p.name.startswith("_00_") and p.stat().st_size > 0
        )
        if svg_dir.exists()
        else []
    )
    design_md = project_dir / "deliverables" / "DESIGN.md"

    return {
        "brand_name": brand_name,
        "mark_architecture": _field("Mark Architecture"),
        "selected_aesthetic_lanes": _field("Selected Aesthetic Lane(s)", "Selected Aesthetic Lane(s) & Form Grammar"),
        "abstraction_and_form_tension": _field("Abstraction & Form Tension"),
        "signature_hook_and_anti_taste": _field("Signature Hook & Personal Anti-Taste"),
        "first_principle": _field("First Principle"),
        "approved_direction": _field("Approved Concept / Lockup Direction", "Approved Concept / Hybrid Direction"),
        "companion_fonts": _field("Companion Brand Typography (Google Fonts)", "Approved Brand Typography System (Google Fonts)"),
        "palette_hexes": palette_hexes[:8],
        "delivered_svgs": delivered_svgs,
        "design_md": design_md.relative_to(project_dir).as_posix() if design_md.exists() else None,
    }


def validate_study_references(
    payload: dict[str, Any] | list[dict[str, Any]],
    project_dir: Path | None = None,
    history_path: Path | None = None,
    allow_repeat: bool = False,
) -> tuple[list[str], list[str], dict[str, Any]]:
    """Validate study references against research budget, primary-source URLs, principles, and history dedup."""
    errors: list[str] = []
    warnings: list[str] = []

    if isinstance(payload, list):
        meta: dict[str, Any] = {}
        refs = payload
    elif isinstance(payload, dict):
        meta = payload
        refs = payload.get("references")
    else:
        return ["references.json must be a JSON object with a 'references' list."], [], {}

    if not isinstance(refs, list):
        return ["references.json must contain a 'references' list."], [], {}

    if not (1 <= len(refs) <= MAX_REFERENCES):
        errors.append(f"Expected 1..{MAX_REFERENCES} references per run (got {len(refs)}).")

    search_passes = meta.get("search_passes")
    source_pages = meta.get("source_pages_opened")
    if search_passes is not None:
        if not isinstance(search_passes, int) or search_passes < 1 or search_passes > MAX_SEARCH_PASSES:
            errors.append(
                f"Research budget violated: search_passes must be 1..{MAX_SEARCH_PASSES} (got {search_passes!r})."
            )
    else:
        warnings.append("Missing 'search_passes' metadata (budget cap is <= 2 search passes).")

    if source_pages is not None:
        if not isinstance(source_pages, int) or source_pages < 1 or source_pages > MAX_SOURCE_PAGES:
            errors.append(
                f"Research budget violated: source_pages_opened must be 1..{MAX_SOURCE_PAGES} (got {source_pages!r})."
            )
    else:
        warnings.append("Missing 'source_pages_opened' metadata (budget cap is <= 4 source pages).")

    prior_urls: set[str] = set()
    if history_path is not None and not allow_repeat:
        hist = load_history(history_path)
        for u in hist.get("used_urls") or []:
            if isinstance(u, str) and ingest_refs._validate_http_url(u)[0]:
                prior_urls.add(ingest_refs._normalize_url(u))

    seen_run_urls: set[str] = set()
    seen_panels: set[str] = set()
    normalized_refs: list[dict[str, Any]] = []
    expected_panels = list(PANEL_LABELS[: min(len(refs), MAX_REFERENCES)])

    for idx, raw_ref in enumerate(refs):
        if not isinstance(raw_ref, dict):
            errors.append(f"Reference #{idx + 1} must be a JSON object.")
            continue
        panel = str(raw_ref.get("panel") or (PANEL_LABELS[idx] if idx < len(PANEL_LABELS) else "")).strip().upper()
        if panel not in PANEL_LABELS:
            errors.append(f"Reference #{idx + 1} has invalid panel label {panel!r} (expected A, B, or C).")
        elif panel in seen_panels:
            errors.append(f"Duplicate panel label {panel!r} in references.json.")
        seen_panels.add(panel)

        title = str(raw_ref.get("english_title") or "").strip()
        brand = str(raw_ref.get("brand_or_creator") or "").strip()
        url = str(raw_ref.get("source_url") or "").strip()
        principle = str(raw_ref.get("design_principle") or "").strip()
        source_date = str(raw_ref.get("source_date") or "").strip()
        img_ref = str(raw_ref.get("image_url") or raw_ref.get("image_path") or "").strip()
        inspected = raw_ref.get("image_inspected") is True

        if not title:
            errors.append(f"Panel {panel or idx + 1}: missing 'english_title'.")
        if not brand:
            errors.append(f"Panel {panel or idx + 1}: missing 'brand_or_creator'.")
        if not inspected:
            errors.append(
                f"Panel {panel or idx + 1}: 'image_inspected' must be true (open the source page and inspect actual images first)."
            )

        url_ok, url_info = ingest_refs._validate_http_url(url)
        if not url_ok:
            errors.append(f"Panel {panel or idx + 1}: invalid 'source_url' ({url_info}): {url!r}")
        else:
            if ingest_refs._is_aggregator_url(url):
                errors.append(
                    f"Panel {panel or idx + 1}: aggregator/stock-farm URL blocked ({url_info}); use original brand or studio pages."
                )
            norm_u = ingest_refs._normalize_url(url)
            if norm_u in seen_run_urls:
                errors.append(f"Panel {panel or idx + 1}: duplicate source_url within the same run ({url}).")
            seen_run_urls.add(norm_u)
            if norm_u in prior_urls:
                errors.append(
                    f"Panel {panel or idx + 1}: source_url was already used in a previous study run ({url}). Pass --allow-repeat to override."
                )

        if not principle or len(principle) < 8:
            errors.append(
                f"Panel {panel or idx + 1}: missing actionable 'design_principle' (describe one concrete composition, lighting, crop, or material lever)."
            )
        else:
            cloning_phrase = _find_trade_dress_cloning_match(principle)
            if cloning_phrase:
                errors.append(
                    f"Panel {panel or idx + 1}: design_principle instructs imitating protected trade dress or concrete expression ({cloning_phrase!r}); translate formal levers (composition, lighting, crop, material) only."
                )
            elif not PRINCIPLE_LEVER_RE.search(principle):
                warnings.append(
                    f"Panel {panel or idx + 1}: design_principle ({principle!r}) does not name an explicit formal lever "
                    "(e.g. composition, lighting, crop, material, framing, texture)."
                )
            elif len(principle.split()) < 4:
                warnings.append(
                    f"Panel {panel or idx + 1}: design_principle ({principle!r}) is too generic (< 4 words); "
                    "specify concrete angle, framing, lighting, or material details."
                )

        if source_date and ingest_refs.SUSPICIOUS_DATE_RE.search(source_date):
            errors.append(
                f"Panel {panel or idx + 1}: 'source_date' looks estimated/fabricated ({source_date!r}); include dates only when stated on the source."
            )

        if not img_ref:
            errors.append(
                f"Panel {panel or idx + 1}: missing 'image_url' or local 'image_path' for reference traceability."
            )
        else:
            parsed_img = urlparse(img_ref)
            if parsed_img.scheme:
                img_ok, img_info = ingest_refs._validate_http_url(img_ref)
                if not img_ok:
                    errors.append(f"Panel {panel or idx + 1}: invalid 'image_url' ({img_info}): {img_ref!r}")
            elif project_dir is not None:
                cand = Path(img_ref)
                if cand.is_absolute() or ".." in cand.parts:
                    errors.append(f"Panel {panel or idx + 1}: unsafe local 'image_path': {img_ref!r}")
                else:
                    resolved = (project_dir / cand).resolve()
                    if not ingest_refs._is_within_dir(resolved, project_dir) or not resolved.is_file():
                        errors.append(f"Panel {panel or idx + 1}: local 'image_path' not found inside project: {img_ref!r}")

        normalized_refs.append(
            {
                "panel": panel,
                "english_title": title,
                "brand_or_creator": brand,
                "source_url": url,
                "design_principle": principle,
                "source_date": source_date,
                "image_ref": img_ref,
                "image_inspected": inspected,
            }
        )

    if len(refs) <= MAX_REFERENCES and seen_panels and sorted(seen_panels) != expected_panels:
        warnings.append(f"Panel labels {sorted(seen_panels)} do not match sequential {expected_panels}.")

    return errors, warnings, {
        "category": str(meta.get("category") or "").strip(),
        "search_passes": search_passes,
        "source_pages_opened": source_pages,
        "references": normalized_refs,
    }


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _parse_hex_rgb(hx: str, fallback: tuple[int, int, int] = (24, 24, 27)) -> tuple[int, int, int]:
    cleaned = hx.strip().lstrip("#")
    if len(cleaned) == 6 and all(c in "0123456789abcdefABCDEF" for c in cleaned):
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    return fallback


def _fit_cover(im: Image.Image, width: int, height: int) -> Image.Image:
    im_rgb = ImageOps.exif_transpose(im).convert("RGB")
    return ImageOps.fit(im_rgb, (width, height), method=Image.Resampling.LANCZOS)


def compose_study_board(
    out_path: Path,
    panel_paths: list[Path] | None = None,
    single_board_path: Path | None = None,
    refs: list[dict[str, Any]] | None = None,
    brand_name: str = "Brand",
    category: str = "",
    swatches: list[str] | None = None,
) -> tuple[int, int]:
    """Compose ONE clean A-C visual study board with review banner and approved swatches."""
    if bool(panel_paths) == bool(single_board_path):
        raise ValueError("Provide either panel_paths (1..3 images) OR single_board_path, not both.")

    bg = (18, 18, 20)
    card_bg = (28, 28, 32)
    border = (56, 56, 62)
    fg = (244, 244, 246)
    muted = (164, 164, 174)
    accent = _parse_hex_rgb((swatches or ["#E36323"])[0], fallback=(227, 99, 35))

    f_title = _load_font(26, bold=True)
    f_sub = _load_font(15, bold=False)
    f_badge = _load_font(18, bold=True)
    f_meta = _load_font(14, bold=False)
    f_footer = _load_font(13, bold=True)

    header_h = 84
    footer_h = 52
    pad = 28
    gap = 20

    if single_board_path is not None:
        with Image.open(single_board_path) as raw_b:
            src_board = ImageOps.exif_transpose(raw_b).convert("RGB")
        inner_w = max(960, min(1800, src_board.width))
        inner_h = int(round(src_board.height * (inner_w / src_board.width)))
        resized_board = src_board.resize((inner_w, inner_h), Image.Resampling.LANCZOS)
        board_w = inner_w + pad * 2
        board_h = header_h + inner_h + footer_h + pad
        canvas = Image.new("RGB", (board_w, board_h), bg)
        draw = ImageDraw.Draw(canvas)
        canvas.paste(resized_board, (pad, header_h))
        draw.rectangle([pad - 1, header_h - 1, pad + inner_w, header_h + inner_h], outline=border, width=1)
    else:
        assert panel_paths is not None
        if not (1 <= len(panel_paths) <= MAX_REFERENCES):
            raise ValueError(f"Expected 1..{MAX_REFERENCES} panel images (got {len(panel_paths)}).")
        count = len(panel_paths)
        panel_w = 560
        img_h = 620
        cap_h = 96
        card_h = img_h + cap_h
        board_w = pad * 2 + count * panel_w + (count - 1) * gap
        board_h = header_h + card_h + footer_h + pad
        canvas = Image.new("RGB", (board_w, board_h), bg)
        draw = ImageDraw.Draw(canvas)

        ref_map = {str(r.get("panel", "")).upper(): r for r in (refs or [])}
        for i, p_path in enumerate(panel_paths):
            label = PANEL_LABELS[i]
            x0 = pad + i * (panel_w + gap)
            y0 = header_h
            draw.rounded_rectangle([x0, y0, x0 + panel_w, y0 + card_h], radius=12, fill=card_bg, outline=border, width=1)
            with Image.open(p_path) as pim:
                fitted = _fit_cover(pim, panel_w - 2, img_h)
            canvas.paste(fitted, (x0 + 1, y0 + 1))

            # Panel badge A/B/C
            draw.rounded_rectangle([x0 + 14, y0 + 14, x0 + 54, y0 + 50], radius=8, fill=accent)
            draw.text((x0 + 27, y0 + 22), label, fill=(255, 255, 255), font=f_badge)

            ref_info = ref_map.get(label, {})
            r_title = str(ref_info.get("english_title") or f"Study {label}")[:54]
            r_brand = str(ref_info.get("brand_or_creator") or "")[:40]
            r_princ = str(ref_info.get("design_principle") or "")[:74]
            ty = y0 + img_h + 14
            draw.text((x0 + 16, ty), f"Panel {label} — {r_title}", fill=fg, font=f_sub)
            if r_brand:
                draw.text((x0 + 16, ty + 24), f"Ref: {r_brand}", fill=muted, font=f_meta)
            if r_princ:
                draw.text((x0 + 16, ty + 46), f"Principle: {r_princ}", fill=muted, font=f_meta)

    # Header text + approved brand swatches
    title_txt = f"{brand_name} — Applied Visual Studies (A–{PANEL_LABELS[max(0, (len(panel_paths or refs or [1]) - 1))]})"
    draw.text((pad, 20), title_txt, fill=fg, font=f_title)
    sub_txt = f"Category: {category}" if category else "Original visual studies derived from verified primary references"
    draw.text((pad, 52), sub_txt[:110], fill=muted, font=f_sub)

    sw_list = [s for s in (swatches or []) if HEX_RE.fullmatch(s.strip())][:6]
    if sw_list:
        sw_size = 24
        sw_gap = 8
        total_sw_w = len(sw_list) * sw_size + (len(sw_list) - 1) * sw_gap
        sx = board_w - pad - total_sw_w
        sy = 28
        for hx in sw_list:
            draw.rounded_rectangle([sx, sy, sx + sw_size, sy + sw_size], radius=5, fill=_parse_hex_rgb(hx), outline=border, width=1)
            sx += sw_size + sw_gap

    # Mandatory read-only review footer
    fy = board_h - footer_h + 16
    draw.line([(pad, board_h - footer_h + 4), (board_w - pad, board_h - footer_h + 4)], fill=border, width=1)
    draw.text(
        (pad, fy),
        "VISUAL STUDIES FOR CREATIVE REVIEW — NOT FINAL BRAND ASSETS  |  ORIGINAL BRAND KIT KEPT INTACT",
        fill=muted,
        font=f_footer,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")
    return canvas.width, canvas.height


def cmd_context(args: argparse.Namespace) -> int:
    project_dir = gate_check.resolve_project_dir(args.project)
    errors = gate_check.check_stage(project_dir, "study")
    if errors:
        print(f"[✗] BLOCKED: Project '{project_dir.name}' is not ready for Post-Stage 5 Visual Studies:", file=sys.stderr)
        for e in errors:
            print(f"    - {e}", file=sys.stderr)
        return 1

    brand_ctx = extract_brand_context(project_dir)
    integrity = compute_readonly_integrity(project_dir)
    history_path = project_dir / "studies" / "history.json"
    history = load_history(history_path)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    study_slug = f"{stamp}_{_slugify(args.slug or args.category)}"
    study_dir = project_dir / "studies" / study_slug
    out_path = Path(args.out).resolve() if args.out else (study_dir / "study_brief.json")

    snapshot = {
        "study_id": study_slug,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "category": args.category.strip(),
        "research_budget": {
            "max_references": MAX_REFERENCES,
            "max_search_passes": MAX_SEARCH_PASSES,
            "max_source_pages": MAX_SOURCE_PAGES,
        },
        "brand_context": brand_ctx,
        "readonly_integrity_sha256": integrity,
        "history_avoid_urls": history.get("used_urls", []),
        "history_avoid_brands": history.get("used_brands", []),
    }
    _atomic_write_text(out_path, json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n")
    print(
        f"[✓] Visual Study context ready ({brand_ctx['brand_name']} | {len(brand_ctx['delivered_svgs'])} SVGs sealed read-only | "
        f"{len(history.get('used_urls', []))} prior URLs tracked) -> {out_path}"
    )
    return 0


def cmd_validate_refs(args: argparse.Namespace) -> int:
    refs_path = Path(args.refs_json).resolve()
    if not refs_path.exists():
        print(f"[✗] Missing references file: {refs_path}", file=sys.stderr)
        return 1
    try:
        payload = json.loads(refs_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[✗] Invalid JSON in {refs_path}: {exc}", file=sys.stderr)
        return 1

    project_dir = gate_check.resolve_project_dir(args.project) if args.project else None
    history_path = Path(args.history).resolve() if args.history else (project_dir / "studies" / "history.json" if project_dir else None)
    errors, warnings, norm = validate_study_references(
        payload, project_dir=project_dir, history_path=history_path, allow_repeat=args.allow_repeat
    )
    for w in warnings:
        print(f"[WARN] {w}", file=sys.stderr)
    if errors:
        print(f"[✗] Reference validation FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for e in errors:
            print(f"    - {e}", file=sys.stderr)
        return 1
    print(f"[✓] Validated {len(norm['references'])} primary-source study reference(s) ({refs_path})")
    return 0


def cmd_compose_board(args: argparse.Namespace) -> int:
    refs_list: list[dict[str, Any]] = []
    category = args.category or ""
    if args.refs:
        refs_payload = json.loads(Path(args.refs).read_text(encoding="utf-8"))
        if isinstance(refs_payload, dict):
            refs_list = list(refs_payload.get("references") or [])
            if not category:
                category = str(refs_payload.get("category") or "")
        elif isinstance(refs_payload, list):
            refs_list = refs_payload

    swatches = [s.strip() for s in (args.swatches or "").split(",") if s.strip()]
    panel_paths = [Path(p).resolve() for p in args.panels] if args.panels else None
    single_path = Path(args.single_board).resolve() if args.single_board else None
    out_path = Path(args.out).resolve()

    w, h = compose_study_board(
        out_path=out_path,
        panel_paths=panel_paths,
        single_board_path=single_path,
        refs=refs_list,
        brand_name=args.brand or "Brand",
        category=category,
        swatches=swatches,
    )
    print(f"[✓] Composed Visual Study Board ({w}x{h}) -> {out_path}")
    return 0


def cmd_finalize(args: argparse.Namespace) -> int:
    project_dir = gate_check.resolve_project_dir(args.project)
    study_dir = Path(args.study_dir).resolve()
    if not ingest_refs._is_within_dir(study_dir, project_dir / "studies"):
        print(f"[✗] study_dir must reside inside {project_dir / 'studies'}: {study_dir}", file=sys.stderr)
        return 1

    brief_json_path = study_dir / "study_brief.json"
    if not brief_json_path.exists():
        print(f"[✗] Missing study_brief.json in {study_dir}. Run 'visual_study.py context' first.", file=sys.stderr)
        return 1
    brief_snap = json.loads(brief_json_path.read_text(encoding="utf-8"))

    # 1. Mathematical read-only integrity check on BRIEF.md and deliverables/
    integrity_errors = verify_readonly_integrity(brief_snap.get("readonly_integrity_sha256") or {}, project_dir)
    if integrity_errors:
        print("[✗] BLOCKED: Read-only brand integrity check FAILED:", file=sys.stderr)
        for e in integrity_errors:
            print(f"    - {e}", file=sys.stderr)
        return 1

    # 2. Validate references.json against budget, primary sources, principles, and history
    refs_path = Path(args.refs).resolve() if args.refs else (study_dir / "references.json")
    if not refs_path.exists():
        print(f"[✗] Missing references.json at {refs_path}", file=sys.stderr)
        return 1
    refs_payload = json.loads(refs_path.read_text(encoding="utf-8"))
    history_path = project_dir / "studies" / "history.json"
    ref_errors, ref_warnings, norm = validate_study_references(
        refs_payload, project_dir=project_dir, history_path=history_path, allow_repeat=args.allow_repeat
    )
    for w in ref_warnings:
        print(f"[WARN] {w}", file=sys.stderr)
    if ref_errors:
        print("[✗] BLOCKED: Study references failed validation:", file=sys.stderr)
        for e in ref_errors:
            print(f"    - {e}", file=sys.stderr)
        return 1

    # 3. Verify board image exists and measure exact pixel dimensions
    board_path = Path(args.board).resolve() if args.board else (study_dir / "board_studies.png")
    if not board_path.exists() or not board_path.is_file() or not ingest_refs._is_within_dir(board_path, study_dir):
        print(f"[✗] Board image must exist inside {study_dir}: {board_path}", file=sys.stderr)
        return 1
    try:
        with Image.open(board_path) as bim:
            board_w, board_h = bim.size
    except (UnidentifiedImageError, OSError) as exc:
        print(f"[✗] Invalid board image {board_path}: {exc}", file=sys.stderr)
        return 1

    critic_verdict = getattr(args, "critic_verdict", None)
    if critic_verdict in {"REVISE", "REFUSE"}:
        print(
            f"[✗] BLOCKED: Visual Study 5-Dimension Quality Rubric verdict is {critic_verdict}; revise panels before finalizing.",
            file=sys.stderr,
        )
        return 1

    valid_panels = {r["panel"] for r in norm["references"]}
    rec_panel = args.recommend.strip().upper()
    if rec_panel not in valid_panels:
        print(f"[✗] --recommend {rec_panel!r} not in study panels {sorted(valid_panels)}.", file=sys.stderr)
        return 1

    panel_notes: dict[str, str] = {}
    for raw_note in args.panel_note or []:
        if "=" in raw_note:
            k, v = raw_note.split("=", 1)
            panel_notes[k.strip().upper()] = v.strip()

    brand_name = (brief_snap.get("brand_context") or {}).get("brand_name") or project_dir.name
    category = norm.get("category") or brief_snap.get("category") or ""
    rel_board = board_path.relative_to(study_dir).as_posix()

    lines = [
        f"# Visual Studies for Creative Review — {brand_name}",
        "",
        "> **Status:** Exploratory visual studies for creative review only — **NOT** final brand assets.",
        "> **Read-Only Brand Integrity:** Verified `PASS` (`BRIEF.md` and `deliverables/` untouched). "
        "Publishing, `BRIEF.md`/Memory updates, and schedule changes remain strictly with the user.",
        "",
        f"- **Study ID:** `{brief_snap.get('study_id', study_dir.name)}`",
        f"- **Category:** `{category}`",
        f"- **Board File:** [`{rel_board}`](./{rel_board})",
        f"- **Actual Dimensions:** `{board_w} × {board_h} px`",
        f"- **Research Budget Used:** `{norm.get('search_passes', 'n/a')}` search pass(es) / `{norm.get('source_pages_opened', 'n/a')}` source page(s)",
        *( [f"- **5-Dimension Rubric Verdict:** `{critic_verdict}`"] if critic_verdict else [] ),
        "",
        "## Panel-to-Reference Traceability (A–C)",
        "",
    ]
    for r in norm["references"]:
        p = r["panel"]
        lines.append(f"### Panel {p} — {r['english_title']}")
        lines.append(f"- **Brand / Creator:** {r['brand_or_creator']}")
        lines.append(f"- **Source URL:** {r['source_url']}")
        if r.get("source_date"):
            lines.append(f"- **Stated Source Date:** {r['source_date']}")
        lines.append(f"- **Reference Image:** {r['image_ref']}")
        lines.append(f"- **Design Principle Explored:** {r['design_principle']}")
        if p in panel_notes:
            lines.append(f"- **Brand Translation Note:** {panel_notes[p]}")
        lines.append("")

    lines.extend(
        [
            "## Recommended Direction to Develop",
            "",
            f"- **Recommended Panel:** **Panel {rec_panel}**",
            f"- **Rationale:** {args.rationale.strip()}",
            "",
        ]
    )
    report_path = study_dir / "REPORT.md"
    _atomic_write_text(report_path, "\n".join(lines))

    # 4. Update studies/history.json atomically for cross-run variety
    hist = load_history(history_path)
    used_urls = list(hist.get("used_urls") or [])
    used_brands = list(hist.get("used_brands") or [])
    for r in norm["references"]:
        if r["source_url"] and r["source_url"] not in used_urls:
            used_urls.append(r["source_url"])
        if r["brand_or_creator"] and r["brand_or_creator"] not in used_brands:
            used_brands.append(r["brand_or_creator"])
    runs = list(hist.get("runs") or [])
    runs.append(
        {
            "study_id": brief_snap.get("study_id", study_dir.name),
            "completed_utc": datetime.now(timezone.utc).isoformat(),
            "category": category,
            "board": board_path.relative_to(project_dir).as_posix(),
            "dimensions": f"{board_w}x{board_h}",
            "recommended_panel": rec_panel,
            "source_urls": [r["source_url"] for r in norm["references"]],
        }
    )
    _atomic_write_text(
        history_path,
        json.dumps({"runs": runs, "used_urls": used_urls, "used_brands": used_brands}, ensure_ascii=False, indent=2) + "\n",
    )
    print(f"[✓] Finalized Visual Study ({board_w}x{board_h}, recommend Panel {rec_panel}, read-only brand integrity PASS) -> {report_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Post-Stage 5 Read-Only Applied Visual Study & Daily Moodboard Engine."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ctx = sub.add_parser("context", help="Snapshot read-only brand context + SHA-256 integrity seal + history.")
    p_ctx.add_argument("project", help="Project slug or path (must have completed Stage 5 deliverables)")
    p_ctx.add_argument("--category", required=True, help="Research category (e.g. 'specialty coffee packaging & editorial')")
    p_ctx.add_argument("--slug", default=None, help="Optional study folder slug suffix")
    p_ctx.add_argument("--out", default=None, help="Optional output path for study_brief.json")

    p_val = sub.add_parser("validate-refs", help="Validate references.json budget, primary URLs, principles, and history.")
    p_val.add_argument("refs_json", help="Path to references.json")
    p_val.add_argument("--project", default=None, help="Optional project path/slug for local image_path & history lookup")
    p_val.add_argument("--history", default=None, help="Optional explicit path to studies/history.json")
    p_val.add_argument("--allow-repeat", action="store_true", help="Allow reusing a source_url from history.json")

    p_cmp = sub.add_parser("compose-board", help="Compose ONE A-C visual study board with creative-review banner.")
    p_cmp.add_argument("--panels", nargs="+", default=None, help="1..3 generated study panel image paths (A, B, C)")
    p_cmp.add_argument("--single-board", default=None, help="Alternative single pre-composed A-C board image to frame")
    p_cmp.add_argument("--refs", default=None, help="Optional references.json to render A-C captions")
    p_cmp.add_argument("--brand", default="Brand", help="Brand display name")
    p_cmp.add_argument("--category", default="", help="Category label")
    p_cmp.add_argument("--swatches", default="", help="Comma-separated approved brand hex colors")
    p_cmp.add_argument("--out", required=True, help="Output PNG path for the single board")

    p_fin = sub.add_parser("finalize", help="Verify read-only integrity, measure dimensions, write REPORT.md, update history.")
    p_fin.add_argument("study_dir", help="Path to <project_dir>/studies/<study_id>/")
    p_fin.add_argument("--project", required=True, help="Project slug or path")
    p_fin.add_argument("--refs", default=None, help="Optional explicit path to references.json")
    p_fin.add_argument("--board", default=None, help="Optional explicit path to board_studies.png")
    p_fin.add_argument("--recommend", required=True, help="Single recommended panel (A, B, or C)")
    p_fin.add_argument("--rationale", required=True, help="Concise explanation of why this panel should be developed")
    p_fin.add_argument("--panel-note", action="append", default=[], help="Optional per-panel note formatted as 'A=...'")
    p_fin.add_argument(
        "--critic-verdict",
        choices=["PASS", "REVISE", "REFUSE"],
        default=None,
        help="Optional 5-Dimension Visual Study Quality Rubric verdict (blocks REVISE/REFUSE)",
    )
    p_fin.add_argument("--allow-repeat", action="store_true", help="Allow reusing a source_url from history.json")

    args = parser.parse_args()
    if args.command == "context":
        return cmd_context(args)
    if args.command == "validate-refs":
        return cmd_validate_refs(args)
    if args.command == "compose-board":
        return cmd_compose_board(args)
    if args.command == "finalize":
        return cmd_finalize(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
