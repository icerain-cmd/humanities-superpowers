#!/usr/bin/env python3
"""Seeded-fault and regression tests for the audit registry verifier.

Each variant injects one violation; the verifier must not PASS it.
Regression cases from the PR #6 review: an empty registry, a well-formed
hash pointing at a nonexistent locator, a transition citing an unregistered
event, and a self-declared researcher approval inside the submitted record
must none of them produce PASS.

Exit code is nonzero if any case behaves unexpectedly, so CI can gate on it.
"""
import copy
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from audit_registry import judgment_digest, seal, verify  # noqa: E402

EVIDENCE = {
    "archive/speech.txt": "speech text",
    "archive/testimony.txt": "testimony text",
    "archive/stats.csv": "stats",
    "archive/forensic-report.pdf": "report",
    "archive/approval-j2.txt": "researcher approval for J2 closure",
}


def h(text):
    return hashlib.sha256(text.encode()).hexdigest()


def base_registry():
    reg = {
        "sources": [
            {"id": "speech", "locator": "archive/speech.txt", "sha256": h(EVIDENCE["archive/speech.txt"])},
            {"id": "testimony", "locator": "archive/testimony.txt", "sha256": h(EVIDENCE["archive/testimony.txt"])},
            {"id": "stats", "locator": "archive/stats.csv", "sha256": h(EVIDENCE["archive/stats.csv"])},
        ],
        "judgments": [
            {"id": "J2", "text": "founder's view is publicness", "status": "REQUIRES_RECHECK",
             "depends_on": [{"target": "speech", "kind": "attribution"}]},
            {"id": "J3", "text": "well metaphor reading", "status": "VALID",
             "depends_on": [{"target": "speech", "kind": "content"}]},
            {"id": "J14", "text": "descendant testimony on motive", "status": "VALID",
             "depends_on": [{"target": "testimony", "kind": "content"}]},
            {"id": "J15", "text": "both records say publicness", "status": "REQUIRES_RECHECK",
             "depends_on": [{"target": "J2", "kind": "referent"},
                            {"target": "J14", "kind": "referent"}]},
            {"id": "J5", "text": "300 students", "status": "VALID",
             "depends_on": [{"target": "stats", "kind": "method"}]},
        ],
        "events": [
            {"id": "E1", "type": "evidence_change", "source": "speech",
             "premise_kind": "attribution",
             "description": "speech reattributed to the principal",
             "anchor": {"locator": "archive/forensic-report.pdf",
                        "sha256": h(EVIDENCE["archive/forensic-report.pdf"])}},
        ],
        "transitions": [
            {"judgment": "J2", "from": "VALID", "to": "REQUIRES_RECHECK", "event": "E1"},
            {"judgment": "J15", "from": "VALID", "to": "REQUIRES_RECHECK", "event": "E1"},
        ],
        "approvals": [],
    }
    return seal(reg)


def close_j2(reg, internal_approval=False, to="VALID", start="REQUIRES_RECHECK"):
    reg["transitions"].append(
        {"judgment": "J2", "from": start, "to": to, "event": "E1"})
    reg["judgments"][0]["status"] = to
    if internal_approval:
        reg["approvals"] = [{"judgment": "J2", "event": "E1", "by": "researcher"}]
    return seal(reg)


def external_approval(to="VALID", digest=None, bound=True, approval_id="A-1"):
    approval = {
        "approval_id": approval_id,
        "judgment": "J2", "event": "E1", "by": "researcher",
        "ref": "archive/approval-j2.txt",
        "sha256": h(EVIDENCE["archive/approval-j2.txt"]),
    }
    if bound:
        approval["transition"] = {"from": "REQUIRES_RECHECK", "to": to}
        approval["judgment_digest"] = digest or judgment_digest(
            base_registry()["judgments"][0])
    return [approval]


EXTERNAL_APPROVALS = external_approval()


def outcome(failures, inconclusive):
    if failures:
        return "FAIL"
    if inconclusive:
        return "INCONCLUSIVE"
    return "PASS"


def run_cases(evidence_root):
    cases = []

    def case(name, expected, reg, approvals=None, root=evidence_root):
        cases.append((name, expected, reg, approvals, root))

    case("clean registry with checked evidence", "PASS", base_registry())
    case("empty registry {}", "FAIL", {})
    case("missing required fields", "FAIL", {"sources": [], "judgments": []})

    reg = base_registry()
    reg["sources"][0]["locator"] = "archive/does-not-exist.txt"
    case("well-formed hash, nonexistent locator", "INCONCLUSIVE", reg)

    reg = base_registry()
    reg["sources"][0]["sha256"] = h("something else")
    case("hash mismatch against evidence file", "FAIL", reg)

    case("no evidence root supplied", "INCONCLUSIVE", base_registry(), root=None)

    reg = base_registry()
    reg["transitions"].append(
        {"judgment": "J5", "from": "VALID", "to": "REQUIRES_RECHECK", "event": "E-unknown"})
    reg["judgments"][4]["status"] = "REQUIRES_RECHECK"
    case("transition citing unregistered event", "FAIL", seal(reg))

    case("closure with only self-declared internal approval", "INCONCLUSIVE",
         close_j2(base_registry(), internal_approval=True))
    case("closure, external approvals file without the approval", "FAIL",
         close_j2(base_registry()), approvals=[])
    case("closure with external researcher approval", "PASS",
         close_j2(base_registry()), approvals=EXTERNAL_APPROVALS)
    case("closure, external approval anchor missing", "INCONCLUSIVE",
         close_j2(base_registry()),
         approvals=[dict(EXTERNAL_APPROVALS[0], ref="archive/nope.txt")])

    case("transition discontinuity (REQUIRES_RECHECK then from CLOSED)", "FAIL",
         close_j2(base_registry(), start="CLOSED"),
         approvals=[dict(external_approval()[0],
                         transition={"from": "CLOSED", "to": "VALID"})])
    case("approval for VALID does not approve CLOSED", "FAIL",
         close_j2(base_registry(), to="CLOSED"),
         approvals=external_approval(to="VALID"))
    case("approval digest for another judgment revision", "FAIL",
         close_j2(base_registry()),
         approvals=external_approval(digest=h("other wording")))
    case("approval not bound to a transition", "FAIL",
         close_j2(base_registry()),
         approvals=external_approval(bound=False))

    def reopen_and_close_again(reg):
        close_j2(reg)
        reg["transitions"].append(
            {"judgment": "J2", "from": "VALID", "to": "REQUIRES_RECHECK",
             "event": "E1", "justification": "new doubt"})
        reg["transitions"].append(
            {"judgment": "J2", "from": "REQUIRES_RECHECK", "to": "VALID",
             "event": "E1"})
        reg["judgments"][0]["status"] = "VALID"
        return seal(reg)

    case("one approval reused for two closures", "FAIL",
         reopen_and_close_again(base_registry()),
         approvals=external_approval())
    case("two approvals for two closures", "PASS",
         reopen_and_close_again(base_registry()),
         approvals=external_approval(approval_id="A-1")
         + external_approval(approval_id="A-2"))
    case("same approval entry copied twice", "FAIL",
         reopen_and_close_again(base_registry()),
         approvals=external_approval() + external_approval())
    no_id = external_approval()
    del no_id[0]["approval_id"]
    case("approval without approval_id", "FAIL",
         close_j2(base_registry()), approvals=no_id)

    reg = base_registry()
    reg["transitions"].pop(1)
    reg["judgments"][3]["status"] = "VALID"
    case("missing reopen (J15)", "FAIL", seal(reg))

    reg = base_registry()
    reg["transitions"].append(
        {"judgment": "J5", "from": "VALID", "to": "REQUIRES_RECHECK", "event": "E1"})
    reg["judgments"][4]["status"] = "REQUIRES_RECHECK"
    case("extra reopen without justification (J5)", "FAIL", seal(reg))

    reg = base_registry()
    reg["events"][0]["anchor"]["sha256"] = ""
    case("broken external anchor", "FAIL", reg)

    reg = base_registry()
    reg["transitions"][0]["to"] = "VALID"
    case("silent edit of transition log", "FAIL", reg)

    reg = base_registry()
    reg["judgments"][0]["status"] = "VALID"
    case("status mismatch", "FAIL", reg)

    results = []
    for name, expected, reg, approvals, root in cases:
        failures, inconclusive = verify(
            copy.deepcopy(reg), evidence_root=root, approvals=approvals)
        got = outcome(failures, inconclusive)
        results.append((name, expected, got, failures + inconclusive))
    return results


def cli_cases(evidence_root, tmp):
    """The CLI must not exit 0 on the review's reproduction cases."""
    script = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "audit_registry.py"
    empty = pathlib.Path(tmp) / "empty.json"
    empty.write_text("{}")
    clean = pathlib.Path(tmp) / "clean.json"
    clean.write_text(json.dumps(base_registry()))
    checks = [
        ("CLI empty registry exits nonzero",
         [sys.executable, str(script), str(empty)], {1, 2}),
        ("CLI clean registry without evidence root is INCONCLUSIVE (2)",
         [sys.executable, str(script), str(clean)], {2}),
        ("CLI clean registry with evidence root passes (0)",
         [sys.executable, str(script), str(clean),
          "--evidence-root", str(evidence_root)], {0}),
    ]
    results = []
    for name, cmd, expected_codes in checks:
        proc = subprocess.run(cmd, capture_output=True, text=True)
        ok = proc.returncode in expected_codes
        results.append((name, sorted(expected_codes), proc.returncode,
                        [proc.stdout.strip().splitlines()[0]] if proc.stdout else []))
        results[-1] = (name, "PASS" if ok else "FAIL", results[-1][2], results[-1][3])
    return results


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp) / "evidence"
        for rel, text in EVIDENCE.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        ok = True
        for name, expected, got, problems in run_cases(root):
            passed = got == expected
            ok = ok and passed
            print(f"{'OK ' if passed else 'BAD'} {name}: expected {expected}, got {got}"
                  f" {problems or ''}")
        for name, verdict, code, out in cli_cases(root, tmp):
            passed = verdict == "PASS"
            ok = ok and passed
            print(f"{'OK ' if passed else 'BAD'} {name}: exit {code} {out}")
    print("ALL OK" if ok else "FAILURES PRESENT")
    sys.exit(0 if ok else 1)
