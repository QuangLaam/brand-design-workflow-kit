#!/usr/bin/env python3
"""Zero-dependency Google Fonts downloader & offline handoff packager.

Downloads:
  1. Desktop fonts (.ttf variable/static) + license (OFL.txt / LICENSE.txt) from google/fonts
     into <out>/desktop/<family-kebab>/ (with CSS2 TTF fallback if GitHub API is unavailable).
  2. Self-hosted web .woff2 subsets (filtered to --subsets) into <out>/web/
     and generates <out>/fonts.css with local url('./web/...') @font-face rules + CSS :root tokens.
  3. <out>/README.md and optional <out>/<brand>-google-fonts.zip archive.

Usage:
    python3 .agents/skills/brand-design/scripts/package_google_fonts.py \\
      --brand jang \\
      --out ./projects/jang/deliverables/fonts \\
      --subsets latin,latin-ext,vietnamese \\
      --font "display=Space Grotesk:500,600,700" \\
      --font "sans=Inter:400,500,600" \\
      --font "mono=JetBrains Mono:400,500,600" \\
      --zip
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
BASIC_UA = "Mozilla/5.0"
TTF_MAGICS = (b"\x00\x01\x00\x00", b"OTTO", b"ttcf", b"true")


@dataclass
class FontSpec:
    role: str
    family: str
    weights: list[str]

    @property
    def kebab(self) -> str:
        return re.sub(r"[^a-z0-9]+", "-", self.family.lower()).strip("-")

    @property
    def gh_slug(self) -> str:
        return re.sub(r"[^a-z0-9]", "", self.family.lower())


def parse_font_arg(raw: str) -> FontSpec:
    if "=" not in raw or ":" not in raw:
        raise ValueError(
            f"Invalid --font '{raw}'. Expected format: 'role=Family Name:400,500,600'"
        )
    role, rest = raw.split("=", 1)
    family, weights_raw = rest.rsplit(":", 1)
    weights = [w.strip() for w in weights_raw.split(",") if w.strip()]
    if not role.strip() or not family.strip() or not weights:
        raise ValueError(f"Invalid --font '{raw}'. Missing role, family, or weights.")
    return FontSpec(role=role.strip().lower(), family=family.strip(), weights=weights)


def http_get(url: str, user_agent: str = BASIC_UA, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def validate_magic(data: bytes, expected: tuple[bytes, ...], label: str) -> None:
    if not any(data.startswith(m) for m in expected):
        head = data[:16]
        raise ValueError(f"Invalid binary header for {label}: got {head!r}")


def download_desktop_from_github(
    spec: FontSpec, dest_dir: Path
) -> tuple[list[Path], str | None]:
    """Try downloading TTFs and license from google/fonts GitHub repo."""
    for lic_dir in ("ofl", "apache", "ufl"):
        api_url = f"https://api.github.com/repos/google/fonts/contents/{lic_dir}/{spec.gh_slug}"
        try:
            items = json.loads(http_get(api_url, user_agent=BASIC_UA).decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                continue
            raise
        if not isinstance(items, list):
            continue

        dest_dir.mkdir(parents=True, exist_ok=True)
        downloaded: list[Path] = []
        license_name: str | None = None

        ttf_items = [
            item
            for item in items
            if item.get("type") == "file"
            and item.get("name", "").lower().endswith((".ttf", ".otf"))
            and item.get("download_url")
        ]
        # If root only has a static/ folder and no root TTFs, check static/
        if not ttf_items:
            static_dir = next(
                (i for i in items if i.get("type") == "dir" and i.get("name") == "static"),
                None,
            )
            if static_dir:
                static_items = json.loads(
                    http_get(static_dir["url"], user_agent=BASIC_UA).decode("utf-8")
                )
                if isinstance(static_items, list):
                    ttf_items = [
                        item
                        for item in static_items
                        if isinstance(item, dict)
                        and item.get("type") == "file"
                        and item.get("name", "").lower().endswith((".ttf", ".otf"))
                        and item.get("download_url")
                    ]

        for item in ttf_items:
            raw_name = str(item.get("name") or "")
            if not raw_name or Path(raw_name).name != raw_name or "/" in raw_name or "\\" in raw_name or ".." in raw_name:
                raise ValueError(f"Unsafe font filename from upstream API: {raw_name!r}")
            raw = http_get(item["download_url"], user_agent=BASIC_UA)
            validate_magic(raw, TTF_MAGICS, raw_name)
            out_path = dest_dir / raw_name
            out_path.write_bytes(raw)
            downloaded.append(out_path)

        for lic_candidate in ("OFL.txt", "LICENSE.txt", "UFL.txt"):
            lic_item = next(
                (
                    i
                    for i in items
                    if i.get("name") == lic_candidate and i.get("download_url")
                ),
                None,
            )
            if lic_item:
                lic_bytes = http_get(lic_item["download_url"], user_agent=BASIC_UA)
                (dest_dir / lic_candidate).write_bytes(lic_bytes)
                license_name = lic_candidate
                break

        if downloaded:
            return downloaded, license_name

    return [], None


def download_desktop_fallback_css2(spec: FontSpec, dest_dir: Path) -> list[Path]:
    """Fallback: fetch static TTFs directly via Google Fonts CSS2 with basic UA."""
    fam_q = urllib.parse.quote_plus(spec.family)
    weights_q = ";".join(spec.weights)
    css_url = f"https://fonts.googleapis.com/css2?family={fam_q}:wght@{weights_q}&display=swap"
    css = http_get(css_url, user_agent=BASIC_UA).decode("utf-8")

    dest_dir.mkdir(parents=True, exist_ok=True)
    downloaded: list[Path] = []
    seen_urls: set[str] = set()

    for block in re.findall(r"@font-face\s*\{([^}]+)\}", css):
        w_m = re.search(r"font-weight:\s*(\d+)", block)
        s_m = re.search(r"font-style:\s*(\w+)", block)
        u_m = re.search(r"url\((https://[^)]+\.(?:ttf|otf))\)", block)
        if not u_m:
            continue
        url = u_m.group(1)
        if url in seen_urls:
            continue
        seen_urls.add(url)
        weight = w_m.group(1) if w_m else "400"
        style = s_m.group(1) if s_m else "normal"
        ext = ".otf" if url.lower().endswith(".otf") else ".ttf"
        suffix = f"-{style}" if style != "normal" else ""
        out_path = dest_dir / f"{spec.kebab}-{weight}{suffix}{ext}"
        raw = http_get(url, user_agent=BASIC_UA)
        validate_magic(raw, TTF_MAGICS, out_path.name)
        out_path.write_bytes(raw)
        downloaded.append(out_path)

    return downloaded


def fetch_web_woff2_and_css(
    spec: FontSpec,
    subsets: list[str],
    web_dir: Path,
) -> tuple[list[str], set[str], list[Path]]:
    """Fetch subsetted WOFF2 files and rewrite local @font-face CSS blocks."""
    fam_q = urllib.parse.quote_plus(spec.family)
    weights_q = ";".join(spec.weights)
    css_url = f"https://fonts.googleapis.com/css2?family={fam_q}:wght@{weights_q}&display=swap"
    css = http_get(css_url, user_agent=CHROME_UA).decode("utf-8")

    blocks = re.findall(r"/\*\s*([^*]+?)\s*\*/\s*(@font-face\s*\{[^}]+\})", css)
    subset_set = set(subsets)
    kept_raw: list[tuple[str, str]] = [
        (sub.strip(), blk) for sub, blk in blocks if sub.strip() in subset_set
    ]

    found_subsets = {sub for sub, _ in kept_raw}
    missing = [s for s in subsets if s not in found_subsets]
    if missing:
        print(
            f"[WARN] {spec.family}: missing requested subset(s): {', '.join(missing)}",
            file=sys.stderr,
        )

    # Group URLs per subset to detect if variable WOFF2 URL is identical across weights
    urls_by_subset: dict[str, set[str]] = {}
    for sub, blk in kept_raw:
        u_m = re.search(r"url\((https://[^)]+\.woff2)\)", blk)
        if u_m:
            urls_by_subset.setdefault(sub, set()).add(u_m.group(1))

    url_to_local: dict[str, Path] = {}
    css_blocks: list[str] = []
    downloaded_files: list[Path] = []
    web_dir.mkdir(parents=True, exist_ok=True)

    for sub, blk in kept_raw:
        u_m = re.search(r"url\((https://[^)]+\.woff2)\)", blk)
        if not u_m:
            continue
        url = u_m.group(1)
        if url not in url_to_local:
            w_m = re.search(r"font-weight:\s*(\d+)", blk)
            weight = w_m.group(1) if w_m else "400"
            if len(urls_by_subset.get(sub, set())) == 1:
                fname = f"{spec.kebab}-{sub}.woff2"
            else:
                fname = f"{spec.kebab}-{weight}-{sub}.woff2"
            out_path = web_dir / fname
            raw = http_get(url, user_agent=CHROME_UA)
            validate_magic(raw, (b"wOF2",), fname)
            out_path.write_bytes(raw)
            url_to_local[url] = out_path
            downloaded_files.append(out_path)

        local_name = url_to_local[url].name
        local_blk = blk.replace(url, f"./web/{local_name}")
        css_blocks.append(f"/* {spec.family} ({sub}) */\n{local_blk}")

    return css_blocks, found_subsets, downloaded_files


SERIF_FAMILIES = (
    "playfair",
    "merriweather",
    "lora",
    "cormorant",
    "newsreader",
    "fraunces",
    "crimson",
    "baskerville",
    "garamond",
    "spectral",
    "bitter",
    "bodoni",
    "cinzel",
    "prata",
    "vollkorn",
    "slab",
    "arvo",
    "cardo",
    "domine",
    "literata",
    "petrona",
)


def fallback_stack_for(spec: FontSpec) -> str:
    fam_l = spec.family.lower()
    role_l = spec.role.lower()
    if role_l == "mono" or "mono" in fam_l:
        return f"'{spec.family}', ui-monospace, SFMono-Regular, Menlo, monospace"
    if (
        ("serif" in role_l and "sans" not in role_l)
        or ("serif" in fam_l and "sans" not in fam_l)
        or any(root in fam_l for root in SERIF_FAMILIES)
    ):
        return f"'{spec.family}', Georgia, Cambria, 'Times New Roman', Times, serif"
    return f"'{spec.family}', system-ui, -apple-system, sans-serif"


def build_fonts_css(specs: list[FontSpec], all_blocks: list[str]) -> str:
    parts = [
        "/* Self-hosted Google Fonts bundle — zero external network requests */",
        "",
        *all_blocks,
        "",
        ":root {",
    ]
    for spec in specs:
        parts.append(f"  --font-{spec.role}: {fallback_stack_for(spec)};")
    parts.extend(
        [
            "}",
            "",
            ".tabular-nums {",
            "  font-variant-numeric: tabular-nums;",
            "}",
            "",
        ]
    )
    return "\n".join(parts)


def build_readme(
    brand: str,
    specs: list[FontSpec],
    subsets_by_family: dict[str, set[str]],
    desktop_files_by_family: dict[str, tuple[list[Path], str | None]],
    web_files_by_family: dict[str, list[Path]],
    out_dir: Path,
    zip_name: str | None,
) -> str:
    title = brand.replace("-", " ").title()
    lines = [
        f"# {title} — Packaged Google Fonts Suite",
        "",
        "Offline-ready font package for design tools (Figma, Illustrator, Affinity) and self-hosted web/UI apps (zero external CDN requests).",
        "",
        "## 1. Included Font Families & Licenses",
        "",
        "| Role | Family | Requested Weights | Verified Subsets | License |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for spec in specs:
        found = ", ".join(sorted(subsets_by_family.get(spec.family, set()))) or "none"
        _, lic_name = desktop_files_by_family.get(spec.family, ([], None))
        lic_cell = (
            f"[`{lic_name}`](./desktop/{spec.kebab}/{lic_name})"
            if lic_name
            else "SIL OFL / Google Fonts"
        )
        lines.append(
            f"| `{spec.role}` | **{spec.family}** | `{', '.join(spec.weights)}` | `{found}` | {lic_cell} |"
        )

    lines.extend(
        [
            "",
            "## 2. Desktop Installation (Figma / Illustrator / OS)",
            "",
            "Install the variable/static `.ttf` files under `./desktop/<family>/` via macOS Font Book, Windows Fonts, or your font manager:",
            "",
        ]
    )
    for spec in specs:
        files, _ = desktop_files_by_family.get(spec.family, ([], None))
        for f in files:
            kb = f.stat().st_size / 1024
            lines.append(f"- [`desktop/{spec.kebab}/{f.name}`](./desktop/{spec.kebab}/{f.name}) ({kb:.1f} KB)")

    lines.extend(
        [
            "",
            "## 3. Self-Hosted Web Integration (`fonts.css` + `.woff2`)",
            "",
            "Copy `./fonts.css` and `./web/` into your web/UI static assets directory and import locally:",
            "",
            "```html",
            '<link rel="stylesheet" href="./fonts/fonts.css">',
            "```",
            "",
            "Included subsetted `.woff2` files:",
            "",
        ]
    )
    for spec in specs:
        for f in web_files_by_family.get(spec.family, []):
            kb = f.stat().st_size / 1024
            lines.append(f"- [`web/{f.name}`](./web/{f.name}) ({kb:.1f} KB)")

    if zip_name:
        zip_kb = (out_dir / zip_name).stat().st_size / 1024
        lines.extend(
            [
                "",
                "## 4. Handoff Archive",
                "",
                f"- [`{zip_name}`](./{zip_name}) ({zip_kb:.1f} KB) — ready to send to designers, frontend engineers, or print vendors.",
            ]
        )

    lines.append("")
    return "\n".join(lines)


def create_zip_archive(out_dir: Path, zip_path: Path, root_folder: str) -> None:
    files_to_pack: list[Path] = []
    for sub in ("desktop", "web"):
        sub_dir = out_dir / sub
        if sub_dir.exists():
            files_to_pack.extend(sorted(p for p in sub_dir.rglob("*") if p.is_file()))
    for top_file in ("fonts.css", "README.md"):
        p = out_dir / top_file
        if p.exists():
            files_to_pack.append(p)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in files_to_pack:
            arcname = Path(root_folder) / file_path.relative_to(out_dir)
            zf.write(file_path, arcname.as_posix())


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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download & package Google Fonts (Desktop TTF + Self-hosted WOFF2 + CSS + ZIP)."
    )
    parser.add_argument("--brand", required=True, help="Brand slug (e.g. jang)")
    parser.add_argument("--out", default="./fonts", help="Output directory (default: ./fonts)")
    parser.add_argument(
        "--subsets",
        default=None,
        help="Comma-separated Google Fonts CSS2 subsets to retain (defaults to 'latin' unless --brief infers more)",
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
        help="Font spec in form 'role=Family Name:400,500,600' (repeatable)",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="Create <out>/<brand>-google-fonts.zip handoff archive",
    )
    args = parser.parse_args()

    brand_slug = re.sub(r"[^a-z0-9-]+", "-", args.brand.lower()).strip("-") or "brand"
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    web_dir = out_dir / "web"
    desktop_root = out_dir / "desktop"
    if args.subsets:
        subsets = [s.strip() for s in args.subsets.split(",") if s.strip()]
    elif args.brief:
        subsets = infer_subsets_from_brief(Path(args.brief).resolve())
    else:
        subsets = ["latin"]
    specs = [parse_font_arg(raw) for raw in args.font]

    all_css_blocks: list[str] = []
    subsets_by_family: dict[str, set[str]] = {}
    desktop_files_by_family: dict[str, tuple[list[Path], str | None]] = {}
    web_files_by_family: dict[str, list[Path]] = {}
    seen_families: set[str] = set()

    # Merge weights when multiple roles (e.g. display + sans) share the same family
    merged_weights: dict[str, list[str]] = {}
    for spec in specs:
        merged_weights.setdefault(spec.family, [])
        for w in spec.weights:
            if w not in merged_weights[spec.family]:
                merged_weights[spec.family].append(w)

    for spec in specs:
        if spec.family in seen_families:
            continue
        seen_families.add(spec.family)
        download_spec = FontSpec(
            role=spec.role,
            family=spec.family,
            weights=sorted(merged_weights[spec.family], key=lambda x: int(x) if x.isdigit() else 400),
        )
        print(f"[+] Packaging {download_spec.family} ({download_spec.role}: {', '.join(download_spec.weights)})...")
        fam_desktop_dir = desktop_root / download_spec.kebab
        try:
            d_files, lic_name = download_desktop_from_github(download_spec, fam_desktop_dir)
        except Exception as exc:
            print(f"[WARN] GitHub download failed for {download_spec.family}: {exc}", file=sys.stderr)
            d_files, lic_name = [], None

        if not d_files:
            print(f"    -> Falling back to CSS2 TTF download for {download_spec.family}")
            d_files = download_desktop_fallback_css2(download_spec, fam_desktop_dir)
        if not d_files:
            raise RuntimeError(f"No desktop font files downloaded for {download_spec.family}")
        desktop_files_by_family[download_spec.family] = (d_files, lic_name)

        css_blocks, found_subs, w_files = fetch_web_woff2_and_css(download_spec, subsets, web_dir)
        if not w_files:
            raise RuntimeError(f"No web .woff2 files downloaded for {download_spec.family}")
        all_css_blocks.extend(css_blocks)
        subsets_by_family[download_spec.family] = found_subs
        web_files_by_family[download_spec.family] = w_files

    fonts_css_path = out_dir / "fonts.css"
    fonts_css_path.write_text(build_fonts_css(specs, all_css_blocks), encoding="utf-8")

    zip_name = f"{brand_slug}-google-fonts.zip" if args.zip else None
    readme_path = out_dir / "README.md"
    # Write initial README, build zip if requested, then update README with final zip size and re-pack zip
    readme_path.write_text(
        build_readme(
            brand_slug,
            specs,
            subsets_by_family,
            desktop_files_by_family,
            web_files_by_family,
            out_dir,
            zip_name=None,
        ),
        encoding="utf-8",
    )

    if zip_name:
        zip_path = out_dir / zip_name
        create_zip_archive(out_dir, zip_path, f"{brand_slug}-google-fonts")
        readme_path.write_text(
            build_readme(
                brand_slug,
                specs,
                subsets_by_family,
                desktop_files_by_family,
                web_files_by_family,
                out_dir,
                zip_name=zip_name,
            ),
            encoding="utf-8",
        )
        create_zip_archive(out_dir, zip_path, f"{brand_slug}-google-fonts")

    print(f"[✓] Packaged Google Fonts suite in {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
