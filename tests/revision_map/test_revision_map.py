#!/usr/bin/env python3
"""Revision map MVP test: the jipgusi example from the product design."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from revision_map import build_map, render

claims = json.loads((ROOT / "examples/revision-map/jipgusi-claims.json").read_text(encoding="utf-8"))
change = json.loads((ROOT / "examples/revision-map/jipgusi-change.json").read_text(encoding="utf-8"))
reopen, keep, unknown = build_map(claims, change)
assert reopen == {"C1", "C2"}, reopen
assert keep == ["C3"], keep
assert unknown == {"C4"}, unknown
out = render(claims, change, reopen, keep, unknown)
assert "반영 완료" not in out.replace("'반영 완료'로 쓰지 않습니다", "")
assert "미반영" in out
print("OK revision map jipgusi example")
