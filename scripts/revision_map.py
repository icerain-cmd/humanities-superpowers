#!/usr/bin/env python3
"""Revision map: one manuscript, one change, one page.

Input is a minimal claims file (only the claims near the change need to be
listed; registering the whole argument is not required) and one change
description. Output is a Markdown revision map: what to re-read, what can
stay, and what is still unknown, each with a reason, plus a response-table
draft that never marks unmade revisions as done.

The audit registry verifier stays behind this tool as a record checker;
this map is the researcher-facing surface. Status: EXPERIMENTAL_ONLY,
default OFF, no adoption basis (see
docs/evaluation/RESUBMISSION_CHECKLIST_TEST13.md).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_registry import expected_reopen


def build_map(claims, change):
    registry = {
        "sources": claims.get("sources", []),
        "judgments": claims["judgments"],
        "events": [change],
        "transitions": [],
        "approvals": [],
    }
    reopen = expected_reopen(registry, change)
    unknown = set()
    for j in claims["judgments"]:
        for edge in j.get("depends_on", []):
            if edge["target"] == change["source"] and edge["kind"] == "evidence_status":
                unknown.add(j["id"])
    unknown -= reopen
    keep = [j["id"] for j in claims["judgments"]
            if j["id"] not in reopen and j["id"] not in unknown]
    return reopen, keep, unknown


def render(claims, change, reopen, keep, unknown):
    by_id = {j["id"]: j for j in claims["judgments"]}
    lines = ["# 수정 지도", "",
             f"변경 사항: {change['description']}", ""]
    lines += ["## 다시 검토할 곳", ""]
    for jid in sorted(reopen):
        j = by_id[jid]
        lines.append(f"- {jid} ({j.get('location', '위치 미기록')}): {j['text']}"
                     " — 바뀐 전제에 의존합니다.")
    if not reopen:
        lines.append("- 없음")
    lines += ["", "## 그대로 둘 곳", ""]
    for jid in keep:
        j = by_id[jid]
        lines.append(f"- {jid} ({j.get('location', '위치 미기록')}): {j['text']}"
                     " — 근거가 달라 유지할 수 있습니다.")
    if not keep:
        lines.append("- 없음")
    lines += ["", "## 아직 모르는 곳", ""]
    for jid in sorted(unknown):
        j = by_id[jid]
        lines.append(f"- {jid} ({j.get('location', '위치 미기록')}): {j['text']}"
                     " — 근거 확인이 끝나지 않아 확정하지 않습니다.")
    if not unknown:
        lines.append("- 없음")
    lines += ["", "## 수정 내역표 초안", "",
              "| 심사 의견/변경 | 수정 위치 | 상태 |",
              "|---|---|---|"]
    for jid in sorted(reopen | unknown):
        j = by_id[jid]
        lines.append(f"| {change['description']} | {j.get('location', '위치 미기록')} ({jid}) | 미반영 — 검토 필요 |")
    lines += ["", "아직 고치지 않았거나 확인하지 못한 대목은 '반영 완료'로 쓰지 않습니다."]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("claims", help="claims JSON (judgments near the change)")
    parser.add_argument("change", help="change JSON (source, premise_kind, description)")
    args = parser.parse_args()
    claims = json.loads(Path(args.claims).read_text(encoding="utf-8"))
    change = json.loads(Path(args.change).read_text(encoding="utf-8"))
    reopen, keep, unknown = build_map(claims, change)
    print(render(claims, change, reopen, keep, unknown), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
