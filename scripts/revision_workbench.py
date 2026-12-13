#!/usr/bin/env python3
"""Revision workbench: reviewer comments to parallel table, marked revision,
and a response draft verified against the revised manuscript.

Review mode shows what each comment requires, where in the manuscript, and
the proposed revision. Ambiguous or conflicting comments are surfaced as
choices, never silently resolved. Apply mode writes researcher-selected
proposals into a copy of the submitted manuscript, marks each change, and
drafts the response letter. Only changes verified in the revised text are
written as reflected. Items flagged needs_decision are never auto-applied.

Status: EXPERIMENTAL_ONLY, default OFF.
"""
import argparse
import json
import sys
from pathlib import Path


def review_table(items):
    lines = ["| 심사 의견 | 투고 원문 | 수정 제안 |", "|---|---|---|"]
    for it in items:
        proposal = it["proposal"]
        if it.get("options"):
            proposal += " 선택지: " + " / ".join(it["options"])
        if it.get("needs_decision"):
            proposal += " (논지·근거 결정 필요 — 연구자 선택)"
        lines.append(f"| {it['comment']} | {it['original']} | {proposal} |")
    return "\n".join(lines) + "\n"


def apply_revisions(manuscript, items):
    revised = manuscript
    results = []
    for it in items:
        applied = False
        if it.get("selected") and not it.get("needs_decision"):
            if it["original"] in revised:
                marked = f"【수정: {it['proposal']}】"
                revised = revised.replace(it["original"], marked, 1)
                applied = it["proposal"] in revised
        results.append({**it, "applied": applied})
    return revised, results


def response_draft(results):
    lines = ["# 심사 답변서 초안", ""]
    for it in results:
        lines.append(f"## 의견: {it['comment']}")
        if it["applied"]:
            lines.append(f"- 반영했습니다. 위치: {it.get('location', '위치 미기록')}. "
                         f"수정 내용: {it['proposal']}")
        elif it.get("needs_decision"):
            lines.append("- 아직 반영하지 않았습니다. 논지·근거 결정이 필요합니다.")
        elif it.get("options"):
            lines.append("- 아직 반영하지 않았습니다. 선택지 중 연구자 결정이 필요합니다: "
                         + " / ".join(it["options"]))
        else:
            lines.append("- 아직 반영하지 않았습니다.")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manuscript", help="submitted manuscript text file")
    parser.add_argument("items", help="JSON list of comment/original/proposal items")
    parser.add_argument("--apply", action="store_true",
                        help="apply selected proposals to a copy and draft responses")
    parser.add_argument("--out-dir", default=".",
                        help="where revised manuscript and response draft go")
    args = parser.parse_args()
    manuscript = Path(args.manuscript).read_text(encoding="utf-8")
    items = json.loads(Path(args.items).read_text(encoding="utf-8"))
    print(review_table(items), end="")
    if args.apply:
        revised, results = apply_revisions(manuscript, items)
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "revised-manuscript.md").write_text(revised, encoding="utf-8")
        (out / "response-draft.md").write_text(response_draft(results), encoding="utf-8")
        applied = sum(1 for r in results if r["applied"])
        print(f"\n반영 확인 {applied}/{len(results)}건. "
              "나머지는 답변서에 미반영으로 남겼습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
