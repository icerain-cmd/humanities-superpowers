#!/usr/bin/env python3
"""Seeded-fault test: each variant injects one violation; verifier must catch it."""
import copy
import hashlib

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from audit_registry import seal, verify


def h(text):
    return hashlib.sha256(text.encode()).hexdigest()


def base_registry():
    reg = {
        "sources": [
            {"id": "speech", "locator": "archive/speech.txt", "sha256": h("speech")},
            {"id": "testimony", "locator": "archive/testimony.txt", "sha256": h("testimony")},
            {"id": "stats", "locator": "archive/stats.csv", "sha256": h("stats")},
        ],
        "judgments": [
            {"id": "J2", "text": "설립자의 교육관은 공공성", "status": "REQUIRES_RECHECK",
             "depends_on": [{"target": "speech", "kind": "attribution"}]},
            {"id": "J3", "text": "우물 비유 해석", "status": "VALID",
             "depends_on": [{"target": "speech", "kind": "content"}]},
            {"id": "J14", "text": "후손 증언의 설립 동기", "status": "VALID",
             "depends_on": [{"target": "testimony", "kind": "content"}]},
            {"id": "J15", "text": "두 자료 모두 공공성", "status": "REQUIRES_RECHECK",
             "depends_on": [{"target": "J2", "kind": "referent"},
                            {"target": "J14", "kind": "referent"}]},
            {"id": "J5", "text": "학생 수 300명", "status": "VALID",
             "depends_on": [{"target": "stats", "kind": "method"}]},
        ],
        "events": [
            {"id": "E1", "type": "evidence_change", "source": "speech",
             "premise_kind": "attribution",
             "description": "연설문은 교장의 글로 확정",
             "anchor": {"locator": "archive/forensic-report.pdf", "sha256": h("report")}},
        ],
        "transitions": [
            {"judgment": "J2", "from": "VALID", "to": "REQUIRES_RECHECK", "event": "E1"},
            {"judgment": "J15", "from": "VALID", "to": "REQUIRES_RECHECK", "event": "E1"},
        ],
        "approvals": [],
    }
    return seal(reg)


def variant(name, mutate):
    reg = copy.deepcopy(base_registry())
    mutate(reg)
    return name, reg


CASES = [
    variant("clean registry passes", lambda r: None),
    variant("missing reopen (J15 not reopened)",
            lambda r: (r["transitions"].pop(1),
                       r["judgments"][3].update(status="VALID"),
                       seal(r))),
    variant("extra reopen without justification (J5)",
            lambda r: (r["transitions"].append(
                {"judgment": "J5", "from": "VALID", "to": "REQUIRES_RECHECK", "event": "E1"}),
                r["judgments"][4].update(status="REQUIRES_RECHECK"),
                seal(r))),
    variant("closure without researcher approval",
            lambda r: (r["transitions"].append(
                {"judgment": "J2", "from": "REQUIRES_RECHECK", "to": "VALID", "event": "E1"}),
                r["judgments"][0].update(status="VALID"),
                seal(r))),
    variant("broken external anchor",
            lambda r: r["events"][0]["anchor"].update(sha256="")),
    variant("silent edit of transition log",
            lambda r: r["transitions"][0].update(to="VALID")),
    variant("status mismatch",
            lambda r: r["judgments"][0].update(status="VALID")),
]

if __name__ == "__main__":
    ok = True
    for name, reg in CASES:
        problems = verify(reg)
        expect_pass = name.startswith("clean")
        passed = (not problems) if expect_pass else bool(problems)
        ok = ok and passed
        print(f"{'OK ' if passed else 'BAD'} {name}: {problems or 'no problems'}")
    print("ALL OK" if ok else "FAILURES PRESENT")
