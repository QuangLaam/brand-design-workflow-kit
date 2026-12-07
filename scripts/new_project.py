#!/usr/bin/env python3
"""Backward-compatible root wrapper for the self-contained skill project scaffolder.

Canonical implementation lives at `.agents/skills/brand-design/scripts/new_project.py`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_IMPL_PATH = Path(__file__).resolve().parents[1] / ".agents" / "skills" / "brand-design" / "scripts" / "new_project.py"
_SPEC = importlib.util.spec_from_file_location("_brand_design_new_project", _IMPL_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError(f"Unable to load canonical new_project module from {_IMPL_PATH}")
_IMPL = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_IMPL)

for _name in dir(_IMPL):
    if not _name.startswith("__"):
        globals()[_name] = getattr(_IMPL, _name)

if __name__ == "__main__":
    raise SystemExit(_IMPL.main())
