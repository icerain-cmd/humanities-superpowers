#!/usr/bin/env python3
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from revision_workbench import apply_revisions, response_draft, review_table

manuscript = (ROOT / "examples/revision-workbench/manuscript.md").read_text(encoding="utf-8")
items = json.loads((ROOT / "examples/revision-workbench/items.json").read_text(encoding="utf-8"))
table = review_table(items)
assert "심사 의견 | 투고 원문 | 수정 제안" in table
assert "선택지: 강화 / 약화" in table
revised, results = apply_revisions(manuscript, items)
assert results[0]["applied"] and not results[1]["applied"]
assert "【수정:" in revised
draft = response_draft(results)
assert draft.count("반영했습니다") == 1
assert "아직 반영하지 않았습니다" in draft
print("OK revision workbench example")
