#!/usr/bin/env python3
"""Zero-dependency TrueType (.ttf) to pure-<path> SVG outline extractor.

Extracts exact quadratic Bezier outlines directly from static TrueType Google Fonts
(or local .ttf files) so wordmarks preserve authentic glyph anatomy (double-story 'a',
counters, terminal cuts, Vietnamese composite diacritics) without LLM guesswork.

Usage:
    python3 .agents/skills/brand-design/scripts/font_to_svg_path.py \
      --family "Space Grotesk" --weight 700 --text "Jang" \
      --size 96 --x 180 --baseline 116 --tracking -0.02 --fill "#F5F3EE"
"""

from __future__ import annotations

import argparse
import hashlib
import html
import re
import struct
import sys
import tempfile
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

BASIC_UA = "Mozilla/5.0"
TTF_MAGICS = (b"\x00\x01\x00\x00", b"true")
ON_CURVE = 0x01
X_SHORT = 0x02
Y_SHORT = 0x04
REPEAT_FLAG = 0x08
X_IS_SAME_OR_POS = 0x10
Y_IS_SAME_OR_POS = 0x20

# Composite glyph flags
ARG_1_AND_2_ARE_WORDS = 0x0001
ARGS_ARE_XY_VALUES = 0x0002
WE_HAVE_A_SCALE = 0x0008
MORE_COMPONENTS = 0x0020
WE_HAVE_AN_X_AND_Y_SCALE = 0x0040
WE_HAVE_A_TWO_BY_TWO = 0x0080


@dataclass
class Point:
    x: float
    y: float
    on_curve: bool


def default_cache_dir() -> Path:
    home_cache = Path.home() / ".cache" / "brand-design-workflow-kit" / "ttf"
    try:
        home_cache.mkdir(parents=True, exist_ok=True)
        return home_cache
    except OSError:
        tmp_cache = Path(tempfile.gettempdir()) / "brand_kit_ttf_cache"
        tmp_cache.mkdir(parents=True, exist_ok=True)
        return tmp_cache


def fetch_static_google_ttf(family: str, weight: str, cache_dir: Path) -> Path:
    """Fetch and cache the exact static weight .ttf from Google Fonts CSS2."""
    clean_weight = str(weight).strip()
    if not re.fullmatch(r"\d{2,4}", clean_weight):
        raise ValueError(f"Invalid numeric font weight: {weight!r}")
    safe_fam = re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")
    cache_key = hashlib.sha256(f"{family}:{clean_weight}".encode("utf-8")).hexdigest()[:10]
    cached = cache_dir / f"{safe_fam}-{clean_weight}-{cache_key}.ttf"
    if cached.exists() and cached.stat().st_size > 0:
        head = cached.read_bytes()[:4]
        if any(head.startswith(m) for m in TTF_MAGICS):
            return cached

    fam_q = urllib.parse.quote_plus(family)
    css_url = f"https://fonts.googleapis.com/css2?family={fam_q}:wght@{clean_weight}&display=swap"
    req = urllib.request.Request(css_url, headers={"User-Agent": BASIC_UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        css = resp.read().decode("utf-8")

    match = re.search(r"url\((https://[^)]+\.ttf)\)", css)
    if not match:
        raise RuntimeError(
            f"Google Fonts CSS2 did not return a static .ttf URL for {family!r} weight {clean_weight}. "
            "Pass --ttf /path/to/static.ttf manually."
        )

    ttf_url = match.group(1)
    parsed_host = (urllib.parse.urlparse(ttf_url).hostname or "").lower()
    if not (parsed_host == "fonts.gstatic.com" or parsed_host.endswith(".gstatic.com")):
        raise ValueError(f"Unexpected font download host: {parsed_host!r}")
    ttf_req = urllib.request.Request(ttf_url, headers={"User-Agent": BASIC_UA})
    with urllib.request.urlopen(ttf_req, timeout=20) as resp:
        raw = resp.read()

    if not any(raw.startswith(m) for m in TTF_MAGICS):
        raise ValueError(f"Downloaded font for {family} is not a TrueType sfnt binary: {raw[:8]!r}")

    cache_dir.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(raw)
    return cached


class TrueTypeFont:
    """Minimal stdlib TrueType parser for cmap, hmtx, loca, glyf, and kern."""

    def __init__(self, data: bytes) -> None:
        self.data = data
        sfnt_ver, num_tables = struct.unpack_from(">4sH", data, 0)
        if sfnt_ver == b"OTTO":
            raise ValueError("OpenType CFF (.otf) fonts are not supported; supply a TrueType (.ttf) font.")
        if sfnt_ver not in TTF_MAGICS:
            raise ValueError(f"Unsupported sfnt header: {sfnt_ver!r}")

        self.tables: dict[str, tuple[int, int]] = {}
        for i in range(num_tables):
            tag_b, _csum, offset, length = struct.unpack_from(">4sIII", data, 12 + i * 16)
            self.tables[tag_b.decode("latin1")] = (offset, length)

        for req in ("head", "hhea", "maxp", "hmtx", "cmap", "loca", "glyf"):
            if req not in self.tables:
                raise ValueError(f"Missing required TrueType table: {req}")

        self.units_per_em, self.index_to_loc_format = self._parse_head()
        self.number_of_hmetrics = self._parse_hhea()
        self.num_glyphs = self._parse_maxp()
        self.hmtx = self._parse_hmtx()
        self.loca = self._parse_loca()
        self.cmap = self._parse_cmap()
        self.kern = self._parse_kern()
        self.gpos_kern_lookups = self._parse_gpos_kern()

    def _table_offset(self, name: str) -> int:
        return self.tables[name][0]

    def _parse_head(self) -> tuple[int, int]:
        off = self._table_offset("head")
        units_per_em = struct.unpack_from(">H", self.data, off + 18)[0]
        index_to_loc_format = struct.unpack_from(">h", self.data, off + 50)[0]
        return units_per_em, index_to_loc_format

    def _parse_hhea(self) -> int:
        off = self._table_offset("hhea")
        return struct.unpack_from(">H", self.data, off + 34)[0]

    def _parse_maxp(self) -> int:
        off = self._table_offset("maxp")
        return struct.unpack_from(">H", self.data, off + 4)[0]

    def _parse_hmtx(self) -> list[tuple[int, int]]:
        off = self._table_offset("hmtx")
        metrics: list[tuple[int, int]] = []
        last_adv = 0
        pos = off
        for _ in range(self.number_of_hmetrics):
            adv, lsb = struct.unpack_from(">Hh", self.data, pos)
            metrics.append((adv, lsb))
            last_adv = adv
            pos += 4
        remaining = max(0, self.num_glyphs - self.number_of_hmetrics)
        for _ in range(remaining):
            lsb = struct.unpack_from(">h", self.data, pos)[0]
            metrics.append((last_adv, lsb))
            pos += 2
        return metrics

    def _parse_loca(self) -> list[int]:
        off = self._table_offset("loca")
        offsets: list[int] = []
        if self.index_to_loc_format == 0:
            for i in range(self.num_glyphs + 1):
                val = struct.unpack_from(">H", self.data, off + i * 2)[0]
                offsets.append(val * 2)
        else:
            for i in range(self.num_glyphs + 1):
                val = struct.unpack_from(">I", self.data, off + i * 4)[0]
                offsets.append(val)
        return offsets

    def _parse_cmap(self) -> dict[int, int]:
        off = self._table_offset("cmap")
        _ver, num_subtables = struct.unpack_from(">HH", self.data, off)
        subtables: list[tuple[int, int, int]] = []
        for i in range(num_subtables):
            plat, enc, sub_off = struct.unpack_from(">HHI", self.data, off + 4 + i * 8)
            subtables.append((plat, enc, off + sub_off))

        # Prefer Format 12 (full Unicode), then Windows BMP Format 4 (3,1) or Unicode (0,*)
        selected_fmt12: int | None = None
        selected_fmt4: int | None = None
        for plat, enc, abs_off in subtables:
            fmt = struct.unpack_from(">H", self.data, abs_off)[0]
            if fmt == 12 and (plat, enc) in ((3, 10), (0, 4), (0, 3)):
                selected_fmt12 = abs_off
                break
            if fmt == 4 and (plat == 3 and enc in (1, 10) or plat == 0):
                if selected_fmt4 is None or (plat, enc) == (3, 1):
                    selected_fmt4 = abs_off

        if selected_fmt12 is not None:
            return self._parse_cmap_fmt12(selected_fmt12)
        if selected_fmt4 is not None:
            return self._parse_cmap_fmt4(selected_fmt4)
        raise ValueError("No supported Unicode cmap subtable (format 4 or 12) found in font.")

    def _parse_cmap_fmt12(self, abs_off: int) -> dict[int, int]:
        mapping: dict[int, int] = {}
        num_groups = struct.unpack_from(">I", self.data, abs_off + 12)[0]
        pos = abs_off + 16
        for _ in range(num_groups):
            start_cp, end_cp, start_gid = struct.unpack_from(">III", self.data, pos)
            for idx, cp in enumerate(range(start_cp, end_cp + 1)):
                mapping[cp] = start_gid + idx
            pos += 12
        return mapping

    def _parse_cmap_fmt4(self, abs_off: int) -> dict[int, int]:
        mapping: dict[int, int] = {}
        seg_count_x2 = struct.unpack_from(">H", self.data, abs_off + 6)[0]
        seg_count = seg_count_x2 // 2
        end_codes_off = abs_off + 14
        start_codes_off = end_codes_off + seg_count_x2 + 2
        id_delta_off = start_codes_off + seg_count_x2
        id_range_off = id_delta_off + seg_count_x2

        for i in range(seg_count):
            end_code = struct.unpack_from(">H", self.data, end_codes_off + i * 2)[0]
            start_code = struct.unpack_from(">H", self.data, start_codes_off + i * 2)[0]
            id_delta = struct.unpack_from(">h", self.data, id_delta_off + i * 2)[0]
            range_off_pos = id_range_off + i * 2
            range_off = struct.unpack_from(">H", self.data, range_off_pos)[0]
            if start_code == 0xFFFF:
                break
            for cp in range(start_code, end_code + 1):
                if range_off == 0:
                    gid = (cp + id_delta) & 0xFFFF
                else:
                    glyph_idx_off = range_off_pos + range_off + 2 * (cp - start_code)
                    gid = struct.unpack_from(">H", self.data, glyph_idx_off)[0]
                    if gid != 0:
                        gid = (gid + id_delta) & 0xFFFF
                if gid != 0:
                    mapping[cp] = gid
        return mapping

    def _parse_kern(self) -> dict[tuple[int, int], int]:
        if "kern" not in self.tables:
            return {}
        off, _ = self.tables["kern"]
        pairs: dict[tuple[int, int], int] = {}
        version, n_tables = struct.unpack_from(">HH", self.data, off)
        if version != 0:
            return {}
        pos = off + 4
        for _ in range(n_tables):
            _sub_ver, sub_len, coverage = struct.unpack_from(">HHH", self.data, pos)
            fmt = coverage >> 8
            is_horizontal = (coverage & 0x01) != 0
            is_minimum = (coverage & 0x02) != 0
            if fmt == 0 and is_horizontal and not is_minimum:
                n_pairs = struct.unpack_from(">H", self.data, pos + 6)[0]
                p_pos = pos + 14
                for _ in range(n_pairs):
                    left, right, val = struct.unpack_from(">HHh", self.data, p_pos)
                    pairs[(left, right)] = val
                    p_pos += 6
            pos += sub_len
        return pairs

    def _parse_gpos_coverage(self, abs_off: int) -> dict[int, int]:
        fmt, count = struct.unpack_from(">HH", self.data, abs_off)
        cov: dict[int, int] = {}
        if fmt == 1:
            gids = struct.unpack_from(f">{count}H", self.data, abs_off + 4)
            for idx, gid in enumerate(gids):
                cov[gid] = idx
        elif fmt == 2:
            pos = abs_off + 4
            for _ in range(count):
                start_gid, end_gid, start_cov = struct.unpack_from(">HHH", self.data, pos)
                pos += 6
                for gid in range(start_gid, end_gid + 1):
                    cov[gid] = start_cov + (gid - start_gid)
        return cov

    def _parse_gpos_classdef(self, abs_off: int) -> dict[int, int]:
        fmt = struct.unpack_from(">H", self.data, abs_off)[0]
        cdef: dict[int, int] = {}
        if fmt == 1:
            start_gid, count = struct.unpack_from(">HH", self.data, abs_off + 2)
            classes = struct.unpack_from(f">{count}H", self.data, abs_off + 6)
            for idx, cls in enumerate(classes):
                if cls:
                    cdef[start_gid + idx] = cls
        elif fmt == 2:
            range_count = struct.unpack_from(">H", self.data, abs_off + 2)[0]
            pos = abs_off + 4
            for _ in range(range_count):
                start_gid, end_gid, cls = struct.unpack_from(">HHH", self.data, pos)
                pos += 6
                if cls:
                    for gid in range(start_gid, end_gid + 1):
                        cdef[gid] = cls
        return cdef

    @staticmethod
    def _value_record_size(val_fmt: int) -> int:
        return bin(val_fmt & 0x00FF).count("1") * 2

    def _read_x_advance(self, pos: int, val_fmt: int) -> int:
        if not (val_fmt & 0x0004):
            return 0
        x_adv_off = bin(val_fmt & 0x0003).count("1") * 2
        return struct.unpack_from(">h", self.data, pos + x_adv_off)[0]

    def _parse_pairpos_subtable(self, abs_off: int) -> dict | None:
        pos_fmt = struct.unpack_from(">H", self.data, abs_off)[0]
        cov_off, vf1, vf2 = struct.unpack_from(">HHH", self.data, abs_off + 2)
        s1 = self._value_record_size(vf1)
        s2 = self._value_record_size(vf2)
        if not (vf1 & 0x0004):
            return None
        cov = self._parse_gpos_coverage(abs_off + cov_off)

        if pos_fmt == 1:
            pair_set_count = struct.unpack_from(">H", self.data, abs_off + 8)[0]
            pair_set_offsets = struct.unpack_from(f">{pair_set_count}H", self.data, abs_off + 10)
            pair_sets: list[dict[int, int]] = []
            rec_stride = 2 + s1 + s2
            for ps_rel in pair_set_offsets:
                ps_abs = abs_off + ps_rel
                pv_count = struct.unpack_from(">H", self.data, ps_abs)[0]
                p_pos = ps_abs + 2
                pairs: dict[int, int] = {}
                for _ in range(pv_count):
                    second_gid = struct.unpack_from(">H", self.data, p_pos)[0]
                    x_adv = self._read_x_advance(p_pos + 2, vf1)
                    pairs[second_gid] = x_adv
                    p_pos += rec_stride
                pair_sets.append(pairs)
            return {"fmt": 1, "cov": cov, "pair_sets": pair_sets}

        if pos_fmt == 2:
            cd1_off, cd2_off, c1_count, c2_count = struct.unpack_from(">HHHH", self.data, abs_off + 8)
            cd1 = self._parse_gpos_classdef(abs_off + cd1_off)
            cd2 = self._parse_gpos_classdef(abs_off + cd2_off)
            rec_stride = s1 + s2
            matrix_base = abs_off + 16
            x_adv_off = bin(vf1 & 0x0003).count("1") * 2
            return {
                "fmt": 2,
                "cov": cov,
                "cd1": cd1,
                "cd2": cd2,
                "c1_count": c1_count,
                "c2_count": c2_count,
                "rec_stride": rec_stride,
                "matrix_base": matrix_base,
                "x_adv_off": x_adv_off,
            }
        return None

    def _parse_gpos_kern(self) -> list[list[dict]]:
        """Parse OpenType GPOS 'kern' feature (LookupType 2 PairPos Format 1/2 + LookupType 9 ExtensionPos)."""
        if "GPOS" not in self.tables:
            return []
        try:
            gpos_off, _ = self.tables["GPOS"]
            _maj, _min, _s_off, f_off, l_off = struct.unpack_from(">HHHHH", self.data, gpos_off)
            feat_base = gpos_off + f_off
            feat_count = struct.unpack_from(">H", self.data, feat_base)[0]
            kern_lookup_indices: set[int] = set()
            for i in range(feat_count):
                tag = self.data[feat_base + 2 + i * 6 : feat_base + 6 + i * 6]
                rec_off = struct.unpack_from(">H", self.data, feat_base + 6 + i * 6)[0]
                if tag == b"kern":
                    ft = feat_base + rec_off
                    _params_off, l_idx_count = struct.unpack_from(">HH", self.data, ft)
                    if l_idx_count:
                        idxs = struct.unpack_from(f">{l_idx_count}H", self.data, ft + 4)
                        kern_lookup_indices.update(idxs)

            if not kern_lookup_indices:
                return []

            lookup_base = gpos_off + l_off
            lookup_count = struct.unpack_from(">H", self.data, lookup_base)[0]
            lookups: list[list[dict]] = []
            for li in sorted(kern_lookup_indices):
                if li >= lookup_count:
                    continue
                lo = lookup_base + struct.unpack_from(">H", self.data, lookup_base + 2 + li * 2)[0]
                l_type, _l_flag, sub_count = struct.unpack_from(">HHH", self.data, lo)
                sub_offsets = struct.unpack_from(f">{sub_count}H", self.data, lo + 6)
                parsed_subs: list[dict] = []
                for so_rel in sub_offsets:
                    so = lo + so_rel
                    actual_type = l_type
                    if l_type == 9:
                        ext_fmt, ext_type, ext_off = struct.unpack_from(">HHI", self.data, so)
                        if ext_fmt != 1:
                            continue
                        actual_type = ext_type
                        so = so + ext_off
                    if actual_type == 2:
                        sub = self._parse_pairpos_subtable(so)
                        if sub is not None:
                            parsed_subs.append(sub)
                if parsed_subs:
                    lookups.append(parsed_subs)
            return lookups
        except Exception:
            return []

    def get_kern(self, left_gid: int, right_gid: int) -> int:
        """Return horizontal kerning adjustment (design units) from GPOS 'kern' or legacy 'kern'."""
        if self.gpos_kern_lookups:
            total = 0
            for subtables in self.gpos_kern_lookups:
                for sub in subtables:
                    cov_idx = sub["cov"].get(left_gid)
                    if cov_idx is None:
                        continue
                    if sub["fmt"] == 1:
                        pair_sets = sub["pair_sets"]
                        if cov_idx < len(pair_sets):
                            adj = pair_sets[cov_idx].get(right_gid)
                            if adj is not None:
                                total += adj
                                break
                    elif sub["fmt"] == 2:
                        c1 = sub["cd1"].get(left_gid, 0)
                        c2 = sub["cd2"].get(right_gid, 0)
                        if c1 < sub["c1_count"] and c2 < sub["c2_count"]:
                            pos = (
                                sub["matrix_base"]
                                + (c1 * sub["c2_count"] + c2) * sub["rec_stride"]
                                + sub["x_adv_off"]
                            )
                            total += struct.unpack_from(">h", self.data, pos)[0]
                        break
            return total
        return self.kern.get((left_gid, right_gid), 0)

    def glyph_contours(self, gid: int) -> list[list[Point]]:
        """Extract transformed contours (in font design units) for a glyph ID."""
        if gid < 0 or gid >= self.num_glyphs:
            return []
        glyf_base = self._table_offset("glyf")
        g_start = self.loca[gid]
        g_end = self.loca[gid + 1]
        if g_start >= g_end:
            return []

        pos = glyf_base + g_start
        num_contours = struct.unpack_from(">h", self.data, pos)[0]
        pos += 10  # skip header (numContours + bbox)

        if num_contours > 0:
            return self._parse_simple_glyph(pos, num_contours)
        if num_contours < 0:
            return self._parse_composite_glyph(pos)
        return []

    def _parse_simple_glyph(self, pos: int, num_contours: int) -> list[list[Point]]:
        end_pts = list(struct.unpack_from(f">{num_contours}H", self.data, pos))
        pos += num_contours * 2
        instr_len = struct.unpack_from(">H", self.data, pos)[0]
        pos += 2 + instr_len

        num_points = end_pts[-1] + 1
        flags: list[int] = []
        while len(flags) < num_points:
            flag = self.data[pos]
            pos += 1
            flags.append(flag)
            if flag & REPEAT_FLAG:
                repeat_count = self.data[pos]
                pos += 1
                flags.extend([flag] * repeat_count)

        xs: list[int] = []
        cur_x = 0
        for flag in flags:
            if flag & X_SHORT:
                dx = self.data[pos]
                pos += 1
                cur_x += dx if (flag & X_IS_SAME_OR_POS) else -dx
            elif not (flag & X_IS_SAME_OR_POS):
                dx = struct.unpack_from(">h", self.data, pos)[0]
                pos += 2
                cur_x += dx
            xs.append(cur_x)

        ys: list[int] = []
        cur_y = 0
        for flag in flags:
            if flag & Y_SHORT:
                dy = self.data[pos]
                pos += 1
                cur_y += dy if (flag & Y_IS_SAME_OR_POS) else -dy
            elif not (flag & Y_IS_SAME_OR_POS):
                dy = struct.unpack_from(">h", self.data, pos)[0]
                pos += 2
                cur_y += dy
            ys.append(cur_y)

        contours: list[list[Point]] = []
        start_idx = 0
        for end_idx in end_pts:
            pts = [
                Point(float(xs[i]), float(ys[i]), bool(flags[i] & ON_CURVE))
                for i in range(start_idx, end_idx + 1)
            ]
            contours.append(pts)
            start_idx = end_idx + 1
        return contours

    def _parse_composite_glyph(self, pos: int) -> list[list[Point]]:
        all_contours: list[list[Point]] = []
        while True:
            flags, comp_gid = struct.unpack_from(">HH", self.data, pos)
            pos += 4

            if flags & ARG_1_AND_2_ARE_WORDS:
                fmt = ">hh" if (flags & ARGS_ARE_XY_VALUES) else ">HH"
                arg1, arg2 = struct.unpack_from(fmt, self.data, pos)
                pos += 4
            else:
                fmt = ">bb" if (flags & ARGS_ARE_XY_VALUES) else ">BB"
                arg1, arg2 = struct.unpack_from(fmt, self.data, pos)
                pos += 2

            dx = float(arg1) if (flags & ARGS_ARE_XY_VALUES) else 0.0
            dy = float(arg2) if (flags & ARGS_ARE_XY_VALUES) else 0.0

            xx, xy, yx, yy = 1.0, 0.0, 0.0, 1.0
            if flags & WE_HAVE_A_SCALE:
                s = struct.unpack_from(">h", self.data, pos)[0] / 16384.0
                pos += 2
                xx, yy = s, s
            elif flags & WE_HAVE_AN_X_AND_Y_SCALE:
                sx, sy = struct.unpack_from(">hh", self.data, pos)
                pos += 4
                xx, yy = sx / 16384.0, sy / 16384.0
            elif flags & WE_HAVE_A_TWO_BY_TWO:
                a, b, c, d = struct.unpack_from(">hhhh", self.data, pos)
                pos += 8
                xx, xy, yx, yy = a / 16384.0, b / 16384.0, c / 16384.0, d / 16384.0

            sub_contours = self.glyph_contours(comp_gid)
            for contour in sub_contours:
                transformed = [
                    Point(
                        xx * p.x + yx * p.y + dx,
                        xy * p.x + yy * p.y + dy,
                        p.on_curve,
                    )
                    for p in contour
                ]
                all_contours.append(transformed)

            if not (flags & MORE_COMPONENTS):
                break
        return all_contours


def contours_to_svg_d(
    contours: Iterable[list[Point]],
    offset_x: float,
    baseline_y: float,
    scale: float,
) -> tuple[str, list[tuple[float, float]]]:
    """Convert TrueType contours into an SVG path 'd' string and collect sample points for bbox."""
    cmds: list[str] = []
    sample_pts: list[tuple[float, float]] = []

    def tx(p: Point) -> tuple[float, float]:
        sx = offset_x + p.x * scale
        sy = baseline_y - p.y * scale
        return sx, sy

    def record_quad_extrema(
        p0: tuple[float, float], ctrl: tuple[float, float], p1: tuple[float, float]
    ) -> None:
        sample_pts.append(p1)
        for idx_c in (0, 1):
            denom = p0[idx_c] - 2.0 * ctrl[idx_c] + p1[idx_c]
            if abs(denom) > 1e-9:
                t = (p0[idx_c] - ctrl[idx_c]) / denom
                if 0.0 < t < 1.0:
                    mt = 1.0 - t
                    ex = mt * mt * p0[0] + 2.0 * mt * t * ctrl[0] + t * t * p1[0]
                    ey = mt * mt * p0[1] + 2.0 * mt * t * ctrl[1] + t * t * p1[1]
                    sample_pts.append((ex, ey))

    def fmt(v: float) -> str:
        s = f"{v:.3f}".rstrip("0").rstrip(".")
        return "0" if s == "-0" else s

    for contour in contours:
        n = len(contour)
        if n == 0:
            continue

        # Normalize starting point so contour always starts on-curve
        first = contour[0]
        last = contour[-1]
        if first.on_curve:
            start_pt = tx(first)
            seq = contour[1:] + [first]
        elif last.on_curve:
            start_pt = tx(last)
            seq = contour[:]
        else:
            mid = Point((last.x + first.x) / 2.0, (last.y + first.y) / 2.0, True)
            start_pt = tx(mid)
            seq = contour[:] + [mid]

        sample_pts.append(start_pt)
        cur_pt = start_pt
        cmds.append(f"M {fmt(start_pt[0])} {fmt(start_pt[1])}")

        i = 0
        m = len(seq)
        while i < m:
            cur = seq[i]
            if cur.on_curve:
                # Skip redundant final move-back if it matches start_pt exactly
                cx, cy = tx(cur)
                if not (i == m - 1 and abs(cx - start_pt[0]) < 1e-4 and abs(cy - start_pt[1]) < 1e-4):
                    cmds.append(f"L {fmt(cx)} {fmt(cy)}")
                    sample_pts.append((cx, cy))
                    cur_pt = (cx, cy)
                i += 1
            else:
                ctrl_x, ctrl_y = tx(cur)
                if i + 1 < m:
                    nxt = seq[i + 1]
                    if nxt.on_curve:
                        end_x, end_y = tx(nxt)
                        i += 2
                    else:
                        mid = Point((cur.x + nxt.x) / 2.0, (cur.y + nxt.y) / 2.0, True)
                        end_x, end_y = tx(mid)
                        i += 1
                else:
                    end_x, end_y = start_pt
                    i += 1
                cmds.append(f"Q {fmt(ctrl_x)} {fmt(ctrl_y)} {fmt(end_x)} {fmt(end_y)}")
                record_quad_extrema(cur_pt, (ctrl_x, ctrl_y), (end_x, end_y))
                cur_pt = (end_x, end_y)

        cmds.append("Z")

    return " ".join(cmds), sample_pts


def parse_kern_overrides(raw: str) -> dict[tuple[str, str], float]:
    """Parse --kern 'J:a=-15,n:g=-10' (in 1/1000 em units)."""
    overrides: dict[tuple[str, str], float] = {}
    if not raw.strip():
        return overrides
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        pair, val_str = item.split("=", 1)
        left, right = pair.split(":", 1)
        overrides[(left, right)] = float(val_str)
    return overrides


def safe_glyph_id(idx: int, ch: str) -> str:
    if ch.isalnum() and ch.isascii():
        return f"glyph_{idx}_{ch}"
    return f"glyph_{idx}_u{ord(ch):04x}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert text to pure-<path> SVG outlines using a static Google Font (.ttf)."
    )
    parser.add_argument("--family", default="Space Grotesk", help="Google Font family name")
    parser.add_argument("--weight", default="700", help="Static numeric weight (e.g. 500, 600, 700)")
    parser.add_argument("--ttf", default=None, help="Optional local static .ttf path (skips download)")
    parser.add_argument("--text", required=True, help="Exact text string to outline")
    parser.add_argument("--size", type=float, default=96.0, help="Font size in SVG user units")
    parser.add_argument("--x", type=float, default=0.0, help="Starting X coordinate")
    parser.add_argument("--baseline", type=float, default=96.0, help="Baseline Y coordinate")
    parser.add_argument("--tracking", type=float, default=0.0, help="Letter spacing in em units (e.g. -0.02)")
    parser.add_argument("--kern", default="", help="Pair kern overrides in 1/1000 em, e.g. 'J:a=-20,a:n=-5'")
    parser.add_argument("--fill", default="#141414", help="Fill color for the group")
    parser.add_argument("--group-id", default="wordmark", help="Wrapper <g id='...'> name")
    parser.add_argument("--combined-path", action="store_true", help="Emit one combined <path> instead of per-glyph <path>s")
    parser.add_argument("--standalone-svg", default=None, help="Optional output path to write a complete padded .svg")
    parser.add_argument("--padding", type=float, default=20.0, help="Padding around standalone SVG viewBox")
    parser.add_argument("--cache-dir", default=None, help="Optional TTF cache directory")
    args = parser.parse_args()

    cache_dir = Path(args.cache_dir) if args.cache_dir else default_cache_dir()
    ttf_path = Path(args.ttf) if args.ttf else fetch_static_google_ttf(args.family, args.weight, cache_dir)
    font = TrueTypeFont(ttf_path.read_bytes())
    if font.units_per_em <= 0:
        raise ValueError(f"Invalid font unitsPerEm: {font.units_per_em}")
    text_nfc = unicodedata.normalize("NFC", args.text)

    scale = args.size / float(font.units_per_em)
    tracking_px = args.tracking * args.size
    kern_overrides = parse_kern_overrides(args.kern)

    cursor_x = args.x
    prev_gid: int | None = None
    prev_ch: str | None = None
    glyph_paths: list[tuple[str, str]] = []
    all_points: list[tuple[float, float]] = []

    for idx, ch in enumerate(text_nfc):
        cp = ord(ch)
        gid = font.cmap.get(cp, 0)
        if gid == 0 and ch != " ":
            print(f"[WARN] Missing glyph in {args.family} for U+{cp:04X} ({ch!r})", file=sys.stderr)

        if prev_gid is not None and prev_ch is not None:
            kern_units = font.get_kern(prev_gid, gid)
            cursor_x += kern_units * scale + tracking_px
            override = kern_overrides.get((prev_ch, ch))
            if override is not None:
                cursor_x += (override / 1000.0) * args.size

        contours = font.glyph_contours(gid)
        if contours:
            d_str, pts = contours_to_svg_d(contours, cursor_x, args.baseline, scale)
            if d_str:
                glyph_paths.append((safe_glyph_id(idx, ch), d_str))
                all_points.extend(pts)

        adv_units, _lsb = font.hmtx[gid] if gid < len(font.hmtx) else (font.units_per_em // 2, 0)
        cursor_x += adv_units * scale
        prev_gid = gid
        prev_ch = ch

    safe_group_id = html.escape(args.group_id, quote=True)
    safe_fill = html.escape(args.fill, quote=True)

    if args.combined_path:
        joined = " ".join(d for _, d in glyph_paths)
        inner = f'  <path id="{safe_group_id}_paths" d="{joined}"/>'
    else:
        inner = "\n".join(f'  <path id="{gid}" d="{d}"/>' for gid, d in glyph_paths)

    group_xml = f'<g id="{safe_group_id}" fill="{safe_fill}">\n{inner}\n</g>'
    print(group_xml)

    if args.standalone_svg:
        if all_points:
            min_x = min(p[0] for p in all_points) - args.padding
            max_x = max(p[0] for p in all_points) + args.padding
            min_y = min(p[1] for p in all_points) - args.padding
            max_y = max(p[1] for p in all_points) + args.padding
        else:
            min_x, min_y, max_x, max_y = 0.0, 0.0, 100.0, 100.0

        # Shift coordinates into clean 0..W, 0..H viewBox when writing standalone
        w = max(1.0, round(max_x - min_x, 2))
        h = max(1.0, round(max_y - min_y, 2))
        shifted_paths: list[tuple[str, str]] = []
        cursor_x = args.x - min_x
        baseline_y = args.baseline - min_y
        prev_gid = None
        prev_ch = None
        for idx, ch in enumerate(text_nfc):
            gid = font.cmap.get(ord(ch), 0)
            if prev_gid is not None and prev_ch is not None:
                cursor_x += font.get_kern(prev_gid, gid) * scale + tracking_px
                override = kern_overrides.get((prev_ch, ch))
                if override is not None:
                    cursor_x += (override / 1000.0) * args.size
            contours = font.glyph_contours(gid)
            if contours:
                d_str, _ = contours_to_svg_d(contours, cursor_x, baseline_y, scale)
                if d_str:
                    shifted_paths.append((safe_glyph_id(idx, ch), d_str))
            adv_units, _ = font.hmtx[gid] if gid < len(font.hmtx) else (font.units_per_em // 2, 0)
            cursor_x += adv_units * scale
            prev_gid = gid
            prev_ch = ch

        if args.combined_path:
            s_inner = f'    <path id="{safe_group_id}_paths" d="{" ".join(d for _, d in shifted_paths)}"/>'
        else:
            s_inner = "\n".join(f'    <path id="{gid}" d="{d}"/>' for gid, d in shifted_paths)

        svg_doc = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}">\n'
            f'  <g id="{safe_group_id}" fill="{safe_fill}">\n'
            f"{s_inner}\n"
            "  </g>\n"
            "</svg>\n"
        )
        out_path = Path(args.standalone_svg)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(svg_doc, encoding="utf-8")
        print(f"[✓] Wrote standalone SVG ({w:g}x{h:g}) -> {out_path}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
