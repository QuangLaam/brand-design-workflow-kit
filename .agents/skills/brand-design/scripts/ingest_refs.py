#!/usr/bin/env python3
"""Source-agnostic visual reference pre-processor & optional Eagle (.library) importer.

Supports 4 seamless input workflows:
  1. Raw drop: flat images in <project_dir>/references/raw/ (downscales oversized images).
  2. Finder/Explorer subfolders & prefixes: raw/star/, raw/wordmark/, raw/symbol/,
     raw/palette/, raw/surfaces/, raw/benchmarks/, or prefixes star_, 5s_, ns_.
  3. Plain-text notes: <project_dir>/references/raw/NOTES.md (`- filename: note`) or <stem>.txt.
  4. Optional Eagle adapter: --from-eagle <path.library> [--eagle-folder <id_or_name>],
     or automatic lossless merge of existing <project_dir>/references/eagle_source_map.json.

Produces <project_dir>/references/source_manifest.json with canonical fields:
  user_note, user_stars, user_pinned, user_tags, user_colors, role_hint, source_folders.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from PIL import Image, ImageOps, UnidentifiedImageError

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}
RASTER_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
AGGREGATOR_HOST_SUFFIXES = (
    "pinterest.com",
    "pinimg.com",
    "shutterstock.com",
    "istockphoto.com",
    "freepik.com",
    "vecteezy.com",
    "dreamstime.com",
    "123rf.com",
    "depositphotos.com",
    "alamy.com",
    "gettyimages.com",
)
SUSPICIOUS_DATE_RE = re.compile(r"\b(?:approx|circa|c\.|est(?:imated)?|unknown|tbd|n/a|guess)\b", re.IGNORECASE)

STAR_RE = re.compile(r"(?:⭐|north[_-]?star|kim[_-]?ch[ỉi][_-]?nam|5s(?:tar)?|star)", re.IGNORECASE)
BENCHMARK_RE = re.compile(
    r"(?:benchmark|competitor|doi[_-]?thu|đối[_-]?thủ|grab(?:food)?|shopeefood|merchant[_-]?list|avatar[_-]?grid|luoi[_-]?danh[_-]?sach|lưới[_-]?danh[_-]?sách|takeaway[_-]?kiosk[_-]?facade|mặt[_-]?tiền[_-]?quầy|guta)",
    re.IGNORECASE,
)
WORDMARK_RE = re.compile(r"(?:wordmark|logotype|typeface|typography|lettering|font|bộ[_-]?chữ|chu[_-]?viet|script)", re.IGNORECASE)
SYMBOL_RE = re.compile(r"(?:symbol|icon|monogram|badge|seal|mascot|emblem|biểu[_-]?tượng|huy[_-]?hiệu)", re.IGNORECASE)
PALETTE_RE = re.compile(r"(?:palette|color|colour|craft|texture|swatches|bảng[_-]?màu|giấy|gốm)", re.IGNORECASE)
SURFACES_RE = re.compile(
    r"(?:surface|packaging|mockup|cup|bottle|label|sticker|signage|menu|bag|box|booth|ly[_-]?nhựa|tem|nhãn|bao[_-]?bì|biển|túi)",
    re.IGNORECASE,
)
PREFIX_PIN_RE = re.compile(r"^(?:star|5s|5star|ns)[_-]+", re.IGNORECASE)
NOTES_LINE_RE = re.compile(r"^\s*[-*]\s*`?([^:`\n]+?)`?\s*:\s*(.+?)\s*$")


def _is_within_dir(path: Path, root: Path) -> bool:
    """Return True if resolved path stays inside resolved root directory."""
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (OSError, ValueError):
        return False


def _validate_raster_image(path: Path) -> bool:
    """Return True if raster file opens as a valid Pillow image (non-empty)."""
    if path.suffix.lower() not in RASTER_EXTS:
        return path.stat().st_size > 0
    try:
        with Image.open(path) as im:
            im.verify()
        return True
    except (UnidentifiedImageError, OSError, ValueError):
        return False


def _sha256_file(path: Path) -> str:
    """Return lowercase SHA-256 hex digest for a local file."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _validate_http_url(url: str) -> tuple[bool, str]:
    """Validate that url uses http/https with a non-empty host."""
    raw = url.strip()
    if not raw:
        return False, "empty URL"
    try:
        parsed = urlparse(raw)
    except ValueError as exc:
        return False, str(exc)
    if parsed.scheme.lower() not in {"http", "https"}:
        return False, f"unsupported URL scheme {parsed.scheme!r}"
    host = (parsed.hostname or "").lower()
    if not host or ("." not in host and host != "localhost"):
        return False, f"invalid host {host!r}"
    return True, host


def _normalize_url(url: str) -> str:
    """Normalize an HTTP(S) URL for deduplication while keeping query semantics."""
    parsed = urlparse(url.strip())
    scheme = parsed.scheme.lower()
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    port = f":{parsed.port}" if parsed.port and parsed.port not in (80, 443) else ""
    path = parsed.path.rstrip("/") or "/"
    query = f"?{parsed.query}" if parsed.query else ""
    return f"{scheme}://{host}{port}{path}{query}"


def _is_aggregator_url(url: str) -> bool:
    ok, host = _validate_http_url(url)
    if not ok:
        return False
    return any(host == dom or host.endswith("." + dom) for dom in AGGREGATOR_HOST_SUFFIXES)


def _find_projects_root() -> Path:
    """Walk upward from script directory to locate a workspace projects/ root."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "projects").is_dir():
            return parent / "projects"
    return Path.cwd() / "projects"
def slugify_name(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"[-\s]+", "_", text).strip("_")
    return text[:60] or "ref"


def infer_role_hint(*texts: str) -> str:
    combined = " ".join(t for t in texts if t)
    if not combined:
        return "auto"
    if BENCHMARK_RE.search(combined):
        return "benchmark"
    if WORDMARK_RE.search(combined) and not SURFACES_RE.search(combined):
        return "wordmark"
    if SYMBOL_RE.search(combined) and not SURFACES_RE.search(combined):
        return "symbol"
    if SURFACES_RE.search(combined):
        return "surfaces"
    if PALETTE_RE.search(combined):
        return "palette_craft"
    if WORDMARK_RE.search(combined):
        return "wordmark"
    if SYMBOL_RE.search(combined):
        return "symbol"
    return "auto"


def normalize_eagle_palettes(palettes: Any) -> list[str]:
    out: list[str] = []
    if not isinstance(palettes, list):
        return out
    for entry in palettes:
        if isinstance(entry, str) and entry.startswith("#"):
            out.append(entry.upper())
        elif isinstance(entry, dict):
            col = entry.get("color")
            if isinstance(col, list) and len(col) >= 3:
                r, g, b = (max(0, min(255, int(c))) for c in col[:3])
                out.append(f"#{r:02X}{g:02X}{b:02X}")
    return out[:6]


def flatten_eagle_folders(folders: list[dict[str, Any]], parent_path: str = "") -> dict[str, dict[str, Any]]:
    mapping: dict[str, dict[str, Any]] = {}
    for folder in folders or []:
        fid = str(folder.get("id", ""))
        name = str(folder.get("name", "")).strip()
        full_path = f"{parent_path}/{name}" if parent_path else name
        children = folder.get("children") or []
        child_map = flatten_eagle_folders(children, full_path)
        desc_ids = {fid} | set(child_map.keys())
        mapping[fid] = {
            "id": fid,
            "name": name,
            "path": full_path,
            "descendants": desc_ids,
        }
        mapping.update(child_map)
    return mapping


def downscale_image_if_needed(
    src: Path, dst: Path, max_dim: int, max_bytes: int, in_place: bool = False
) -> tuple[int, bool]:
    """Copy or optimize image so dimensions <= max_dim and size <= max_bytes."""
    ext = src.suffix.lower()
    src_size = src.stat().st_size

    if ext not in RASTER_EXTS:
        if not in_place:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return dst.stat().st_size, False

    needs_resize = src_size > max_bytes
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        w, h = im.size
        if max(w, h) > max_dim:
            needs_resize = True

        if not needs_resize:
            if not in_place:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            return dst.stat().st_size, False

        work = im.copy()

    if max(work.size) > max_dim:
        work.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    dst.parent.mkdir(parents=True, exist_ok=True)
    save_ext = ext
    fd, tmp_name = tempfile.mkstemp(prefix=".ingest_", suffix=save_ext, dir=dst.parent)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        if save_ext in (".jpg", ".jpeg"):
            if work.mode not in ("RGB", "L"):
                work = work.convert("RGB")
            for q in (90, 82, 74):
                work.save(tmp_path, format="JPEG", quality=q, optimize=True)
                if tmp_path.stat().st_size <= max_bytes:
                    break
        elif save_ext == ".webp":
            if work.mode not in ("RGB", "RGBA", "L"):
                work = work.convert("RGBA" if "A" in work.mode else "RGB")
            work.save(tmp_path, format="WEBP", quality=86, method=4)
        else:
            if work.mode not in ("RGB", "RGBA", "L", "LA", "P", "1"):
                work = work.convert("RGB")
            work.save(tmp_path, format="PNG", optimize=True)
            if tmp_path.stat().st_size > max_bytes and max(work.size) > 1280:
                work.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
                work.save(tmp_path, format="PNG", optimize=True)
        os.replace(tmp_path, dst)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    return dst.stat().st_size, True


def parse_notes_md(notes_path: Path) -> dict[str, str]:
    notes: dict[str, str] = {}
    if not notes_path.exists():
        return notes
    for line in notes_path.read_text(encoding="utf-8").splitlines():
        m = NOTES_LINE_RE.match(line)
        if not m:
            continue
        key = m.group(1).strip().lstrip("./")
        val = m.group(2).strip()
        if key and val:
            notes[key] = val
            notes[Path(key).name] = val
            notes[Path(key).stem] = val
    return notes


def load_legacy_eagle_map(ref_dir: Path) -> dict[str, dict[str, Any]]:
    legacy_path = ref_dir / "eagle_source_map.json"
    if not legacy_path.exists():
        return {}
    try:
        data = json.loads(legacy_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    by_name: dict[str, dict[str, Any]] = {}
    if isinstance(data, list):
        for item in data:
            fname = item.get("filename")
            if fname:
                by_name[fname] = item
                by_name[Path(fname).name] = item
    return by_name


def ingest_from_eagle(
    lib_path: Path,
    raw_dir: Path,
    folder_filter: str | None,
    max_dim: int,
    max_bytes: int,
    read_only_raw: bool,
) -> list[dict[str, Any]]:
    meta_file = lib_path / "metadata.json"
    if not meta_file.exists():
        raise FileNotFoundError(f"Eagle library metadata.json not found in {lib_path}")

    lib_meta = json.loads(meta_file.read_text(encoding="utf-8"))
    folder_map = flatten_eagle_folders(lib_meta.get("folders", []))

    allowed_folder_ids: set[str] | None = None
    if folder_filter:
        allowed_folder_ids = set()
        flt_low = folder_filter.strip().lower()
        for fid, finfo in folder_map.items():
            if fid == folder_filter or flt_low in finfo["name"].lower() or flt_low in finfo["path"].lower():
                allowed_folder_ids.update(finfo["descendants"])
        if not allowed_folder_ids:
            raise ValueError(f"No Eagle folder matched {folder_filter!r} in {lib_path}")

    images_root = lib_path / "images"
    info_dirs = sorted(p for p in images_root.glob("*.info") if p.is_dir())
    records: list[dict[str, Any]] = []
    idx = 0

    for info_dir in info_dirs:
        imeta_path = info_dir / "metadata.json"
        if not imeta_path.exists():
            continue
        imeta = json.loads(imeta_path.read_text(encoding="utf-8"))
        if imeta.get("isDeleted"):
            continue

        item_folders = [str(f) for f in (imeta.get("folders") or [])]
        if allowed_folder_ids is not None and not any(fid in allowed_folder_ids for fid in item_folders):
            continue

        ext = "." + str(imeta.get("ext", "")).lstrip(".").lower()
        if ext not in IMAGE_EXTS:
            continue

        # Locate actual media file inside *.info/
        candidates = [
            p
            for p in info_dir.iterdir()
            if p.is_file()
            and not p.name.endswith("_thumbnail.png")
            and p.suffix.lower() in IMAGE_EXTS
        ]
        if not candidates:
            continue
        src_img = candidates[0]

        idx += 1
        orig_name = str(imeta.get("name") or src_img.stem).strip()
        out_name = f"ref_{idx:02d}_{slugify_name(orig_name)}{src_img.suffix.lower()}"
        dst_img = raw_dir / out_name

        if read_only_raw and dst_img.exists():
            final_bytes = dst_img.stat().st_size
            resized = False
        else:
            final_bytes, resized = downscale_image_if_needed(src_img, dst_img, max_dim, max_bytes, in_place=False)

        folder_names = [folder_map[fid]["name"] for fid in item_folders if fid in folder_map]
        tags = [str(t) for t in (imeta.get("tags") or [])]
        star_val = imeta.get("star")
        user_stars = int(star_val) if isinstance(star_val, (int, float)) and star_val > 0 else None
        annotation = str(imeta.get("annotation") or "").strip()

        folder_star_hit = any(STAR_RE.search(fn) for fn in folder_names)
        tag_star_hit = any(STAR_RE.search(t) for t in tags)
        user_pinned = bool((user_stars is not None and user_stars >= 5) or folder_star_hit or tag_star_hit)

        role_hint = infer_role_hint(" ".join(folder_names), " ".join(tags), orig_name, annotation)

        records.append(
            {
                "index": idx,
                "filename": out_name,
                "source": "eagle",
                "source_id": imeta.get("id", info_dir.stem.replace(".info", "")),
                "original_name": orig_name,
                "user_stars": user_stars,
                "user_pinned": user_pinned,
                "user_note": annotation,
                "user_tags": tags,
                "user_colors": normalize_eagle_palettes(imeta.get("palettes")),
                "source_folders": folder_names,
                "role_hint": role_hint,
                "bytes": final_bytes,
                "resized": resized,
            }
        )
    return records


def ingest_local_raw(
    raw_dir: Path,
    ref_dir: Path,
    max_dim: int,
    max_bytes: int,
    read_only_raw: bool,
) -> list[dict[str, Any]]:
    if not raw_dir.exists():
        return []

    notes_map = parse_notes_md(raw_dir / "NOTES.md")
    legacy_eagle = load_legacy_eagle_map(ref_dir)

    img_files = sorted(
        p
        for p in raw_dir.rglob("*")
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTS
        and not p.name.startswith(".")
    )

    records: list[dict[str, Any]] = []
    skipped_unsafe = 0
    skipped_corrupt = 0
    idx = 0
    for img_path in img_files:
        if not _is_within_dir(img_path, raw_dir):
            skipped_unsafe += 1
            print(
                f"[WARN] Skipping reference outside raw/ (symlink escape): {img_path.name}",
                file=sys.stderr,
            )
            continue
        if not _validate_raster_image(img_path):
            skipped_corrupt += 1
            print(
                f"[WARN] Skipping corrupt or unreadable image: {img_path.relative_to(raw_dir).as_posix()}",
                file=sys.stderr,
            )
            continue

        idx += 1
        rel_path = img_path.relative_to(raw_dir).as_posix()
        subfolders = list(img_path.relative_to(raw_dir).parts[:-1])
        folder_text = " ".join(subfolders)

        if read_only_raw:
            final_bytes = img_path.stat().st_size
            resized = False
        else:
            final_bytes, resized = downscale_image_if_needed(
                img_path, img_path, max_dim, max_bytes, in_place=True
            )

        # Look up sidecar .txt or NOTES.md (keep sidecar confined inside raw_dir)
        sidecar_txt = img_path.with_suffix(".txt")
        user_note = ""
        if sidecar_txt.exists() and _is_within_dir(sidecar_txt, raw_dir):
            user_note = sidecar_txt.read_text(encoding="utf-8").strip()
        elif rel_path in notes_map:
            user_note = notes_map[rel_path]
        elif img_path.name in notes_map:
            user_note = notes_map[img_path.name]
        elif img_path.stem in notes_map:
            user_note = notes_map[img_path.stem]

        user_stars: int | None = None
        user_pinned = bool(STAR_RE.search(folder_text) or PREFIX_PIN_RE.search(img_path.name))
        if user_pinned:
            user_stars = 5

        user_tags: list[str] = []
        user_colors: list[str] = []
        source_folders = subfolders[:]
        orig_name = img_path.stem
        source_kind = "local_raw"
        source_id = None

        # Merge legacy eagle_source_map.json if present
        leg = legacy_eagle.get(rel_path) or legacy_eagle.get(img_path.name)
        if leg:
            source_kind = "eagle_source_map"
            source_id = leg.get("eagle_id")
            orig_name = str(leg.get("original_name") or orig_name)
            if not user_note:
                user_note = str(leg.get("eagle_annotation") or "").strip()
            e_star = leg.get("eagle_star")
            if isinstance(e_star, (int, float)) and e_star > 0:
                user_stars = int(e_star)
            e_folders = [str(f) for f in (leg.get("eagle_folders") or [])]
            e_tags = [str(t) for t in (leg.get("eagle_tags") or [])]
            source_folders = e_folders or source_folders
            user_tags = e_tags
            user_colors = [str(c) for c in (leg.get("eagle_palettes") or []) if isinstance(c, str)]
            if (
                (user_stars is not None and user_stars >= 5)
                or any(STAR_RE.search(f) for f in e_folders)
                or any(STAR_RE.search(t) for t in e_tags)
            ):
                user_pinned = True

        role_hint = infer_role_hint(folder_text, " ".join(source_folders), " ".join(user_tags), img_path.name, orig_name)

        records.append(
            {
                "index": idx,
                "filename": rel_path,
                "source": source_kind,
                **({"source_id": source_id} if source_id else {}),
                "original_name": orig_name,
                "user_stars": user_stars,
                "user_pinned": user_pinned,
                "user_note": user_note,
                "user_tags": user_tags,
                "user_colors": user_colors,
                "source_folders": source_folders,
                "role_hint": role_hint,
                "bytes": final_bytes,
                "resized": resized,
            }
        )
    if skipped_unsafe or skipped_corrupt:
        print(
            f"[WARN] Ingest summary: {len(records)} accepted, {skipped_unsafe} unsafe skipped, {skipped_corrupt} corrupt skipped.",
            file=sys.stderr,
        )
    return records


def load_approved_supplemental_refs(
    ref_dir: Path,
    existing_filenames: set[str],
    start_idx: int,
    existing_hashes: set[str] | None = None,
    existing_urls: set[str] | None = None,
    strict: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    """Load consent-gated supplemental refs from references/supplemental_sources.json (approved=true only).

    Enforces safe path bounds, HTTP(S) URL validation, URL + SHA-256 history deduplication,
    and optional strict Research Discipline validation (primary brand/studio source,
    image_inspected=true, brand_or_creator, and actionable design_principle).
    """
    supp_path = ref_dir / "supplemental_sources.json"
    if not supp_path.exists() or not supp_path.is_file():
        return [], 0
    try:
        rows = json.loads(supp_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[WARN] Ignoring malformed supplemental_sources.json: {exc}", file=sys.stderr)
        return [], 0
    if not isinstance(rows, list):
        return [], 0

    seen_hashes = set(existing_hashes or set())
    seen_urls = set(existing_urls or set())

    accepted: list[dict[str, Any]] = []
    skipped_unapproved = 0
    idx = start_idx
    for row in rows:
        if not isinstance(row, dict):
            continue
        if row.get("approved") is not True:
            skipped_unapproved += 1
            continue
        raw_name = str(row.get("filename") or "").strip()
        if not raw_name or Path(raw_name).is_absolute() or ".." in Path(raw_name).parts:
            print(f"[WARN] Skipping unsafe supplemental ref filename: {raw_name!r}", file=sys.stderr)
            continue
        if raw_name in existing_filenames:
            continue
        cand = ref_dir / raw_name
        if not cand.exists():
            cand = ref_dir / "raw" / raw_name
        if not (cand.exists() and cand.is_file() and _is_within_dir(cand, ref_dir)):
            print(f"[WARN] Skipping missing or out-of-bounds supplemental ref: {raw_name!r}", file=sys.stderr)
            continue
        if not _validate_raster_image(cand):
            print(f"[WARN] Skipping corrupt supplemental image: {raw_name!r}", file=sys.stderr)
            continue

        source_url = str(row.get("source_url") or "").strip()
        source_type = "unknown"
        norm_url = ""
        if source_url:
            url_ok, url_info = _validate_http_url(source_url)
            if not url_ok:
                print(
                    f"[WARN] Skipping supplemental ref {raw_name!r} with unsafe/invalid source_url ({url_info}): {source_url!r}",
                    file=sys.stderr,
                )
                continue
            norm_url = _normalize_url(source_url)
            if norm_url in seen_urls:
                print(
                    f"[WARN] Skipping duplicate supplemental ref {raw_name!r} (source_url already ingested): {source_url}",
                    file=sys.stderr,
                )
                continue
            if _is_aggregator_url(source_url):
                source_type = "aggregator"
                if strict:
                    print(
                        f"[WARN] Skipping aggregator/stock-farm supplemental ref in strict mode: {raw_name!r} ({source_url})",
                        file=sys.stderr,
                    )
                    continue
                print(
                    f"[WARN] Supplemental ref {raw_name!r} points to aggregator host ({url_info}); prefer primary brand/studio pages.",
                    file=sys.stderr,
                )
            else:
                source_type = "primary_brand_or_studio"
        elif strict:
            print(
                f"[WARN] Skipping supplemental ref {raw_name!r} in strict mode: missing exact http(s) source_url.",
                file=sys.stderr,
            )
            continue

        file_hash = _sha256_file(cand)
        if file_hash in seen_hashes:
            print(
                f"[WARN] Skipping duplicate supplemental image {raw_name!r} (identical SHA-256 already ingested).",
                file=sys.stderr,
            )
            continue

        english_title = str(row.get("english_title") or row.get("title") or row.get("original_name") or cand.stem).strip()
        brand_or_creator = str(row.get("brand_or_creator") or row.get("creator") or "").strip()
        design_principle = str(row.get("design_principle") or "").strip()
        source_date = str(row.get("source_date") or "").strip()
        image_inspected = row.get("image_inspected") is True

        if source_date and SUSPICIOUS_DATE_RE.search(source_date):
            if strict:
                print(
                    f"[WARN] Skipping supplemental ref {raw_name!r} in strict mode: estimated/fabricated source_date ({source_date!r}).",
                    file=sys.stderr,
                )
                continue
            print(
                f"[WARN] Supplemental ref {raw_name!r} has non-verbatim source_date ({source_date!r}); cite dates only when stated on source.",
                file=sys.stderr,
            )

        if strict:
            missing_strict = []
            if not brand_or_creator:
                missing_strict.append("brand_or_creator")
            if not design_principle:
                missing_strict.append("design_principle")
            if not image_inspected:
                missing_strict.append("image_inspected=true")
            if missing_strict:
                print(
                    f"[WARN] Skipping supplemental ref {raw_name!r} in strict mode (missing {', '.join(missing_strict)}).",
                    file=sys.stderr,
                )
                continue

        idx += 1
        rel_ref = cand.relative_to(ref_dir).as_posix()
        u_stars = row.get("user_stars")
        user_stars = max(1, min(5, int(u_stars))) if isinstance(u_stars, (int, float)) else None
        entry: dict[str, Any] = {
            "index": idx,
            "filename": rel_ref,
            "source": "supplemental",
            "source_url": source_url,
            "source_type": source_type,
            "original_name": english_title,
            "user_stars": user_stars,
            "user_pinned": bool(row.get("user_pinned", False) or (user_stars is not None and user_stars >= 5)),
            "user_note": str(row.get("user_note") or "").strip(),
            "user_tags": [str(t) for t in (row.get("user_tags") or [])],
            "user_colors": [str(c) for c in (row.get("user_colors") or []) if isinstance(c, str)],
            "source_folders": ["supplemental"],
            "role_hint": str(row.get("role_hint") or "auto"),
            "bytes": cand.stat().st_size,
            "resized": False,
        }
        if brand_or_creator:
            entry["brand_or_creator"] = brand_or_creator
        if design_principle:
            entry["design_principle"] = design_principle
        if source_date:
            entry["source_date"] = source_date
        if "image_inspected" in row:
            entry["image_inspected"] = image_inspected

        accepted.append(entry)
        existing_filenames.add(raw_name)
        existing_filenames.add(rel_ref)
        seen_hashes.add(file_hash)
        if norm_url:
            seen_urls.add(norm_url)
    return accepted, skipped_unapproved


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pre-process local raw references (and optional Eagle .library) into source_manifest.json."
    )
    parser.add_argument("project", help="Project path (e.g. ./projects/uminu) or slug")
    parser.add_argument("--from-eagle", default=None, help="Optional path to Eagle *.library directory")
    parser.add_argument("--eagle-folder", default=None, help="Optional Eagle folder ID or name filter")
    parser.add_argument("--max-dim", type=int, default=2048, help="Max width/height for raw image copies (default 2048)")
    parser.add_argument("--max-bytes", type=int, default=4 * 1024 * 1024, help="Max file size in bytes (default 4MB)")
    parser.add_argument(
        "--read-only-raw",
        action="store_true",
        help="Do not resize or overwrite files inside references/raw/",
    )
    parser.add_argument(
        "--strict-supplemental",
        action="store_true",
        help="Enforce strict Supplemental Research Discipline (primary brand/studio HTTP(S) URL, brand_or_creator, design_principle, image_inspected=true)",
    )
    parser.add_argument(
        "--manifest",
        default=None,
        help="Output manifest JSON path (default <project_dir>/references/source_manifest.json)",
    )
    args = parser.parse_args()

    proj = Path(args.project)
    if not proj.exists():
        repo_proj = _find_projects_root() / args.project
        if repo_proj.exists():
            proj = repo_proj
    proj = proj.resolve()

    ref_dir = proj / "references"
    raw_dir = ref_dir / "raw"
    manifest_path = Path(args.manifest).resolve() if args.manifest else (ref_dir / "source_manifest.json")

    if args.from_eagle:
        lib_path = Path(args.from_eagle).expanduser().resolve()
        records = ingest_from_eagle(
            lib_path=lib_path,
            raw_dir=raw_dir,
            folder_filter=args.eagle_folder,
            max_dim=args.max_dim,
            max_bytes=args.max_bytes,
            read_only_raw=args.read_only_raw,
        )
    else:
        records = ingest_local_raw(
            raw_dir=raw_dir,
            ref_dir=ref_dir,
            max_dim=args.max_dim,
            max_bytes=args.max_bytes,
            read_only_raw=args.read_only_raw,
        )

    existing_names = {str(r.get("filename") or "") for r in records}
    existing_hashes: set[str] = set()
    existing_urls: set[str] = set()
    for r in records:
        fn = str(r.get("filename") or "")
        for base in (raw_dir, ref_dir):
            cand_f = base / fn
            if cand_f.exists() and cand_f.is_file() and _is_within_dir(cand_f, ref_dir):
                existing_hashes.add(_sha256_file(cand_f))
                break
        u = str(r.get("source_url") or "").strip()
        if u and _validate_http_url(u)[0]:
            existing_urls.add(_normalize_url(u))

    supp_records, supp_unapproved = load_approved_supplemental_refs(
        ref_dir,
        existing_names,
        start_idx=len(records),
        existing_hashes=existing_hashes,
        existing_urls=existing_urls,
        strict=args.strict_supplemental,
    )
    if supp_records:
        records.extend(supp_records)
    if supp_unapproved:
        print(
            f"[INFO] Skipped {supp_unapproved} unapproved entry(ies) in supplemental_sources.json (requires approved=true).",
            file=sys.stderr,
        )

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    pinned_cnt = sum(1 for r in records if r.get("user_pinned"))
    notes_cnt = sum(1 for r in records if r.get("user_note"))
    resized_cnt = sum(1 for r in records if r.get("resized"))
    print(
        f"[✓] Ingested {len(records)} references ({pinned_cnt} pinned, {notes_cnt} with user notes, "
        f"{resized_cnt} optimized) -> {manifest_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
