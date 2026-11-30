#!/usr/bin/env python3
"""Zero-dependency visual reference organizer and interactive HTML moodboard builder.

Usage:
    python3 .agents/skills/visual-ref-curator/scripts/build_moodboard.py ./references/index.json
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

VALID_CATEGORIES = {
    "01_wordmark_typography": "01 • Wordmark & Typography",
    "02_symbol_icon": "02 • Symbol, Monogram & Badge",
    "03_packaging_surface": "03 • Packaging & Real Surfaces",
    "04_color_system": "04 • Color & Graphic System",
}


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"[-\s]+", "_", text).strip("_")
    return text[:48] or "item"


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: build_moodboard.py <path/to/references/index.json>", file=sys.stderr)
        return 1

    index_path = Path(sys.argv[1]).resolve()
    if not index_path.exists():
        print(f"Error: {index_path} not found.", file=sys.stderr)
        return 1

    ref_dir = index_path.parent
    raw_dir = ref_dir / "raw"
    north_star_dir = ref_dir / "00_north_star"
    north_star_dir.mkdir(parents=True, exist_ok=True)
    for cat in VALID_CATEGORIES:
        (ref_dir / cat).mkdir(parents=True, exist_ok=True)

    items = json.loads(index_path.read_text(encoding="utf-8"))
    enriched = []

    for idx, item in enumerate(items, 1):
        filename = item.get("filename", "")
        src = raw_dir / filename
        if not src.exists():
            alt = ref_dir / filename
            src = alt if alt.exists() else src

        cat = item.get("category", "04_color_system")
        if cat not in VALID_CATEGORIES:
            cat = "04_color_system"

        stars = max(1, min(5, int(item.get("stars", 3))))
        title = item.get("slug_title") or Path(filename).stem
        ext = src.suffix if src.suffix else Path(filename).suffix or ".jpg"
        organized_name = f"{idx:02d}_{slugify(title)}{ext}"

        rel_img = f"raw/{filename}"
        if src.exists():
            dst_cat = ref_dir / cat / organized_name
            shutil.copy2(src, dst_cat)
            rel_img = f"{cat}/{organized_name}"
            if stars >= 5:
                shutil.copy2(src, north_star_dir / organized_name)

        enriched.append(
            {
                "index": idx,
                "filename": filename,
                "organized_path": rel_img,
                "slug_title": title,
                "category": cat,
                "category_label": VALID_CATEGORIES[cat],
                "stars": stars,
                "tags": item.get("tags", []),
                "colors": item.get("colors", []),
                "note": item.get("note", ""),
            }
        )

    index_path.write_text(json.dumps(enriched, ensure_ascii=False, indent=2), encoding="utf-8")

    html_out = ref_dir / "moodboard.html"
    data_json = json.dumps(enriched, ensure_ascii=False).replace("</", "<\\/")
    project_name = html.escape(ref_dir.parent.name)

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Visual Reference Moodboard — {project_name}</title>
  <style>
    :root {{
      --bg: #161514;
      --panel: #22201e;
      --border: #33302d;
      --text: #f3efe8;
      --muted: #a59d93;
      --accent: #e06d3b;
      --gold: #f5b942;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 24px;
      line-height: 1.45;
    }}
    header {{
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 20px;
    }}
    h1 {{ font-size: 20px; font-weight: 700; }}
    .stats {{ color: var(--muted); font-size: 13px; margin-top: 4px; }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 20px;
      align-items: center;
    }}
    input[type="search"] {{
      background: var(--panel);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 8px 12px;
      border-radius: 8px;
      min-width: 240px;
      font-size: 13px;
    }}
    button.chip {{
      background: var(--panel);
      border: 1px solid var(--border);
      color: var(--muted);
      padding: 7px 12px;
      border-radius: 999px;
      font-size: 12px;
      cursor: pointer;
      transition: 0.15s;
    }}
    button.chip.active, button.chip:hover {{
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 16px;
    }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }}
    .thumb-wrap {{
      background: #100f0e;
      aspect-ratio: 4 / 3;
      overflow: hidden;
      cursor: zoom-in;
      position: relative;
    }}
    .thumb-wrap img {{
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: block;
    }}
    .badge-star {{
      position: absolute;
      top: 8px;
      right: 8px;
      background: rgba(22, 21, 20, 0.85);
      color: var(--gold);
      padding: 3px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 600;
    }}
    .body {{ padding: 12px 14px 14px; display: flex; flex-direction: column; gap: 8px; flex: 1; }}
    .title {{ font-size: 14px; font-weight: 600; }}
    .cat {{ font-size: 11px; color: var(--accent); font-weight: 600; }}
    .note {{ font-size: 12.5px; color: var(--muted); }}
    .tags {{ display: flex; flex-wrap: wrap; gap: 5px; margin-top: auto; padding-top: 4px; }}
    .tag {{
      font-size: 11px;
      background: #2c2926;
      color: #d6cfc5;
      padding: 2px 7px;
      border-radius: 5px;
    }}
    .swatches {{ display: flex; gap: 5px; align-items: center; }}
    .swatch {{
      width: 16px;
      height: 16px;
      border-radius: 4px;
      border: 1px solid rgba(255,255,255,0.2);
    }}
    dialog {{
      border: 1px solid var(--border);
      border-radius: 14px;
      background: var(--panel);
      color: var(--text);
      max-width: 90vw;
      max-height: 90vh;
      margin: auto;
      padding: 16px;
    }}
    dialog::backdrop {{ background: rgba(0,0,0,0.8); }}
    dialog img {{ max-width: 82vw; max-height: 75vh; object-fit: contain; display: block; margin: 0 auto 10px; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Visual Reference Moodboard — {project_name}</h1>
      <div class="stats" id="stats"></div>
    </div>
    <input type="search" id="q" placeholder="Search by title, tag, or note..." />
  </header>
  <div class="controls" id="filters"></div>
  <div class="grid" id="grid"></div>
  <dialog id="lightbox" onclick="this.close()">
    <img id="lb-img" src="" alt="" />
    <div id="lb-cap" style="font-size:13px;color:var(--muted);text-align:center;"></div>
  </dialog>
  <script>
    const ITEMS = {data_json};
    let activeFilter = "ALL";
    let activeTag = null;

    const filtersEl = document.getElementById("filters");
    const gridEl = document.getElementById("grid");
    const statsEl = document.getElementById("stats");
    const qEl = document.getElementById("q");

    const baseFilters = [
      ["ALL", "All (" + ITEMS.length + ")"],
      ["NORTH_STAR", "★ North Star 5★ (" + ITEMS.filter(i => i.stars >= 5).length + ")"],
      ["01_wordmark_typography", "01 • Wordmark"],
      ["02_symbol_icon", "02 • Symbol & Badge"],
      ["03_packaging_surface", "03 • Packaging & Surfaces"],
      ["04_color_system", "04 • Color & System"]
    ];

    function renderFilters() {{
      filtersEl.innerHTML = "";
      baseFilters.forEach(([key, label]) => {{
        const btn = document.createElement("button");
        btn.className = "chip" + (activeFilter === key && !activeTag ? " active" : "");
        btn.textContent = label;
        btn.onclick = () => {{ activeFilter = key; activeTag = null; render(); }};
        filtersEl.appendChild(btn);
      }});
      if (activeTag) {{
        const tagBtn = document.createElement("button");
        tagBtn.className = "chip active";
        tagBtn.textContent = "Tag: #" + activeTag + " ✕";
        tagBtn.onclick = () => {{ activeTag = null; render(); }};
        filtersEl.appendChild(tagBtn);
      }}
    }}

    function openLightbox(src, caption) {{
      document.getElementById("lb-img").src = src;
      document.getElementById("lb-cap").textContent = caption;
      document.getElementById("lightbox").showModal();
    }}

    function render() {{
      renderFilters();
      const q = qEl.value.trim().toLowerCase();
      const shown = ITEMS.filter(it => {{
        if (activeFilter === "NORTH_STAR" && it.stars < 5) return false;
        if (activeFilter !== "ALL" && activeFilter !== "NORTH_STAR" && it.category !== activeFilter) return false;
        if (activeTag && !(it.tags || []).includes(activeTag)) return false;
        if (q) {{
          const hay = [it.slug_title, it.note, ...(it.tags || [])].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});

      statsEl.textContent = `Showing ${{shown.length}} of ${{ITEMS.length}} references (Click image to enlarge)`;
      gridEl.innerHTML = "";

      shown.forEach(it => {{
        const card = document.createElement("div");
        card.className = "card";
        const swatches = (it.colors || []).map(c => `<span class="swatch" title="${{c}}" style="background:${{c}}"></span>`).join("");
        const tags = (it.tags || []).map(t => `<span class="tag" style="cursor:pointer" data-tag="${{t}}">#${{t}}</span>`).join("");
        card.innerHTML = `
          <div class="thumb-wrap">
            <img src="${{encodeURI(it.organized_path)}}" loading="lazy" alt="" />
            <span class="badge-star">${{"★".repeat(it.stars)}}</span>
          </div>
          <div class="body">
            <div class="cat">${{it.category_label}}</div>
            <div class="title">#${{String(it.index).padStart(2, "0")}} — ${{it.slug_title}}</div>
            <div class="swatches">${{swatches}}</div>
            <div class="note">${{it.note || ""}}</div>
            <div class="tags">${{tags}}</div>
          </div>
        `;
        card.querySelector(".thumb-wrap").onclick = () => openLightbox(encodeURI(it.organized_path), `#${{it.index}} ${{it.slug_title}} — ${{it.note}}`);
        card.querySelectorAll(".tag").forEach(el => {{
          el.onclick = () => {{ activeTag = el.dataset.tag; render(); }};
        }});
        gridEl.appendChild(card);
      }});
    }}

    qEl.addEventListener("input", render);
    render();
  </script>
</body>
</html>
"""
    html_out.write_text(page, encoding="utf-8")
    north_count = sum(1 for x in enriched if x["stars"] >= 5)
    print(f"Organized {len(enriched)} items ({north_count} North Star 5★) -> {html_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
