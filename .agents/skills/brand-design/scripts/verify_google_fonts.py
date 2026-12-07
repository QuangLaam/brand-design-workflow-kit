#!/usr/bin/env python3
"""Deterministic Google Fonts subset & static TrueType (.ttf) verifier.

Verifies before Stage 3B Gate Sign-Off that every proposed Google Font:
  1. Exists on Google Fonts CSS2 and advertises all requested subsets (e.g. latin, vietnamese)
  2. Provides a static TrueType (.ttf with glyf/cmap tables)
  3. Actually contains non-zero glyph IDs in cmap for required characters
     (including Vietnamese stacked diacritics when 'vietnamese' is requested).

Usage:
    python3 .agents/skills/brand-design/scripts/verify_google_fonts.py \
      --subsets latin,latin-ext,vietnamese \
      --font "Fraunces:600,700" \
      --font "Be Vietnam Pro:400,500,600" \
      --font "Space Mono:400,700"
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from font_to_svg_path import TrueTypeFont, default_cache_dir, fetch_static_google_ttf  # noqa: E402

CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

SUBSET_TEST_CHARS: dict[str, str] = {
    "latin": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
    "latin-ext": "ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúý",
    "vietnamese": "ăâđêôơưĂÂĐÊÔƠƯắằẳẵặấầẩẫậếềểễệốồổỗộớờởỡợứừửữựỳỷỹỵ",
    "cyrillic": "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюя",
    "greek": "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρστυφχψω",
}


def _strip_template_placeholders(text: str) -> str:
    """Remove unfilled BRIEF.template.md example/pending markers before subset matching."""
    cleaned = re.sub(r"\*\(Pending\b[^)]*\)\*", "", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"<e\.g\.,[^>]*>", "", cleaned, flags=re.IGNORECASE)
    return cleaned


def infer_subsets_from_brief(brief_path: Path) -> list[str]:
    """Infer required Google Fonts subsets from Target Languages / Typography lines in BRIEF.md."""
    text = brief_path.read_text(encoding="utf-8")
    relevant_lines = [
        _strip_template_placeholders(line)
        for line in text.splitlines()
        if re.search(r"(Target Languages|Typography|Script Constraints|Wordmark Mode)", line, re.IGNORECASE)
    ]
    hay = "\n".join(relevant_lines) if relevant_lines else _strip_template_placeholders(text)
    hay_l = hay.lower()

    subsets = ["latin"]
    if "vietnamese" in hay_l or "tiếng việt" in hay_l:
        subsets.extend(["latin-ext", "vietnamese"])
    elif "latin-ext" in hay_l:
        subsets.append("latin-ext")
    for extra in ("cyrillic", "greek", "thai"):
        if extra in hay_l and extra not in subsets:
            subsets.append(extra)
    return list(dict.fromkeys(subsets))


def parse_font_spec(raw: str) -> tuple[str, list[str]]:
    val = raw.strip()
    if "=" in val:
        _, val = val.split("=", 1)
    if ":" in val:
        fam, weights_s = val.rsplit(":", 1)
        weights = [w.strip() for w in weights_s.split(",") if w.strip()]
    else:
        fam, weights = val, ["400"]
    return fam.strip(), weights


def check_css2_subsets(family: str, weights: list[str], required_subsets: list[str]) -> tuple[set[str], list[str]]:
    fam_q = urllib.parse.quote_plus(family)
    weights_q = ";".join(weights)
    css_url = f"https://fonts.googleapis.com/css2?family={fam_q}:wght@{weights_q}&display=swap"
    req = urllib.request.Request(css_url, headers={"User-Agent": CHROME_UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        css = resp.read().decode("utf-8")

    found = {m.strip().lower() for m in re.findall(r"/\*\s*([^*]+?)\s*\*/\s*@font-face", css)}
    missing = [s for s in required_subsets if s.lower() not in found]
    return found, missing


def verify_font(
    family: str,
    weights: list[str],
    required_subsets: list[str],
    cache_dir: Path,
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    try:
        found_css_subs, missing_css_subs = check_css2_subsets(family, weights, required_subsets)
    except Exception as exc:
        return False, [f"CSS2 fetch failed for {family!r}: {exc}"]

    if missing_css_subs:
        errors.append(
            f"Missing CSS2 subset(s): {', '.join(missing_css_subs)} "
            f"(available: {', '.join(sorted(found_css_subs)) or 'none'})"
        )

    test_chars = "".join(SUBSET_TEST_CHARS.get(s.lower(), "") for s in required_subsets)

    for w in weights:
        try:
            ttf_path = fetch_static_google_ttf(family, w, cache_dir)
            font = TrueTypeFont(ttf_path.read_bytes())
        except Exception as exc:
            errors.append(f"Weight {w}: static TrueType (.ttf glyf) verification failed: {exc}")
            continue

        missing_chars = [ch for ch in test_chars if font.cmap.get(ord(ch), 0) == 0]
        if missing_chars:
            sample = "".join(dict.fromkeys(missing_chars))[:16]
            errors.append(
                f"Weight {w}: cmap missing {len(missing_chars)} required glyph(s), e.g. {sample!r}"
            )

    return len(errors) == 0, errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify Google Fonts support requested subsets (e.g. vietnamese) and static TrueType glyf tables."
    )
    parser.add_argument(
        "--subsets",
        default=None,
        help="Comma-separated required subsets (defaults to 'latin' unless --brief infers more)",
    )
    parser.add_argument(
        "--brief",
        default=None,
        help="Optional path to <project_dir>/BRIEF.md to auto-infer required language subsets",
    )
    parser.add_argument(
        "--font",
        action="append",
        required=True,
        help="Font spec 'Family:400,600' or 'role=Family:400,600' (repeatable)",
    )
    parser.add_argument("--cache-dir", default=None, help="Optional TTF cache directory")
    args = parser.parse_args()

    if args.subsets:
        subsets = [s.strip() for s in args.subsets.split(",") if s.strip()]
    elif args.brief:
        subsets = infer_subsets_from_brief(Path(args.brief).resolve())
    else:
        subsets = ["latin"]
    cache_dir = Path(args.cache_dir) if args.cache_dir else default_cache_dir()

    all_ok = True
    for raw in args.font:
        family, weights = parse_font_spec(raw)
        ok, errs = verify_font(family, weights, subsets, cache_dir)
        if ok:
            print(f"[✓] PASS: {family} ({', '.join(weights)}) — verified subsets [{', '.join(subsets)}] + static TTF glyf")
        else:
            all_ok = False
            print(f"[✗] FAIL: {family} ({', '.join(weights)})", file=sys.stderr)
            for err in errs:
                print(f"    - {err}", file=sys.stderr)

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
