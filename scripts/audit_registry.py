#!/usr/bin/env python3
"""Audit verifier for a judgment registry.

PASS means record consistency only: anchors exist, invalidation is bounded
by the recorded dependency graph, closures are approved, and the log has
not been silently edited. It says nothing about interpretive truth.
"""
import hashlib
import json
import re
import sys

SHA256 = re.compile(r"^[0-9a-f]{64}$")
PREMISE_KINDS = {"content", "attribution", "referent", "evidence_status", "method"}


def entry_hash(entry, prev_hash):
    payload = {k: v for k, v in entry.items() if k not in ("hash", "prev_hash")}
    blob = prev_hash + json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def expected_reopen(registry, event):
    """Judgments reachable from the changed premise through recorded edges."""
    judgments = {j["id"]: j for j in registry["judgments"]}
    reopened = set()
    changed = True
    while changed:
        changed = False
        for jid, j in judgments.items():
            if jid in reopened:
                continue
            for dep in j.get("depends_on", []):
                direct = (
                    dep["target"] == event["source"]
                    and dep["kind"] == event["premise_kind"]
                )
                chained = dep["target"] in reopened
                if direct or chained:
                    reopened.add(jid)
                    changed = True
                    break
    return reopened


def verify(registry):
    problems = []
    sources = {s["id"]: s for s in registry.get("sources", [])}
    judgments = {j["id"]: j for j in registry.get("judgments", [])}
    events = {e["id"]: e for e in registry.get("events", [])}
    approvals = registry.get("approvals", [])

    # 1. Referential integrity and anchor presence
    for s in sources.values():
        if not s.get("locator") or not SHA256.match(s.get("sha256", "")):
            problems.append(f"source {s['id']}: missing locator or sha256 anchor")
    for j in judgments.values():
        for dep in j.get("depends_on", []):
            if dep["target"] not in sources and dep["target"] not in judgments:
                problems.append(f"judgment {j['id']}: unknown dependency {dep['target']}")
            if dep.get("kind") not in PREMISE_KINDS:
                problems.append(f"judgment {j['id']}: unknown premise kind {dep.get('kind')}")
    for e in events.values():
        if e.get("source") not in sources:
            problems.append(f"event {e['id']}: unknown source {e.get('source')}")
        anchor = e.get("anchor", {})
        if not anchor.get("locator") or not SHA256.match(anchor.get("sha256", "")):
            problems.append(f"event {e['id']}: missing external anchor")

    # 2. Bounded invalidation per evidence event
    transitions = registry.get("transitions", [])
    for e in events.values():
        if e.get("type") != "evidence_change":
            continue
        expected = expected_reopen(registry, e)
        recorded = {
            t["judgment"]
            for t in transitions
            if t.get("event") == e["id"] and t.get("to") == "REQUIRES_RECHECK"
        }
        justified_extra = {
            t["judgment"]
            for t in transitions
            if t.get("event") == e["id"] and t.get("justification")
        }
        for jid in sorted(expected - recorded):
            problems.append(f"event {e['id']}: {jid} should be reopened but was not")
        for jid in sorted(recorded - expected - justified_extra):
            problems.append(f"event {e['id']}: {jid} reopened without dependency or justification")

    # 3. Closures require researcher approval
    approved = {(a.get("judgment"), a.get("event")) for a in approvals if a.get("by") == "researcher"}
    for t in transitions:
        if t.get("to") in ("VALID", "CLOSED") and (t["judgment"], t.get("event")) not in approved:
            problems.append(f"transition {t['judgment']}->{t['to']}: no researcher approval")

    # 4. Hash chain: no silent edits
    prev = "GENESIS"
    for t in transitions:
        if t.get("prev_hash") != prev:
            problems.append(f"transition {t['judgment']}: broken hash chain (prev_hash)")
            break
        if t.get("hash") != entry_hash(t, prev):
            problems.append(f"transition {t['judgment']}: hash mismatch (silent edit?)")
            break
        prev = t["hash"]

    # 5. Current status matches last transition
    last = {}
    for t in transitions:
        last[t["judgment"]] = t["to"]
    for j in judgments.values():
        if j["id"] in last and j.get("status") != last[j["id"]]:
            problems.append(
                f"judgment {j['id']}: status {j.get('status')} != last transition {last[j['id']]}"
            )

    return problems


def seal(registry):
    """Fill prev_hash/hash for transitions in order. Used to build fixtures."""
    prev = "GENESIS"
    for t in registry.get("transitions", []):
        t["prev_hash"] = prev
        t["hash"] = entry_hash(t, prev)
        prev = t["hash"]
    return registry


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        reg = json.load(f)
    issues = verify(reg)
    if issues:
        print("FAIL (record consistency)")
        for i in issues:
            print("-", i)
        sys.exit(1)
    print("PASS (record consistency only; not interpretive truth)")
