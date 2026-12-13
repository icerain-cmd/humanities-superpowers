#!/usr/bin/env python3
"""Audit verifier for a judgment registry.

Three outcomes:
- PASS (exit 0): record consistency verified, including external evidence
  anchors and researcher approvals supplied separately from the registry.
- FAIL (exit 1): a recorded inconsistency or a verified mismatch.
- INCONCLUSIVE (exit 2): something required for verification could not be
  checked (no evidence root, unreachable locator, no external approvals
  file, schema validator unavailable). INCONCLUSIVE is never a PASS.

PASS means record consistency only. It says nothing about interpretive
truth, and nothing about whether the dependency graph itself is right.
A locator string inside the submitted record is a claim, not evidence:
anchors are checked against files under --evidence-root, and approvals are
read from --approvals, a file separate from the submitted registry.
Approvals recorded inside the registry itself are not trusted.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SHA256 = re.compile(r"^[0-9a-f]{64}$")
PREMISE_KINDS = {"content", "attribution", "referent", "evidence_status", "method"}
DEFAULT_SCHEMA = Path(__file__).resolve().parent.parent / "schemas" / "audit-registry.schema.json"


def entry_hash(entry, prev_hash):
    payload = {k: v for k, v in entry.items() if k not in ("hash", "prev_hash")}
    blob = prev_hash + json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def judgment_digest(judgment):
    """Digest of the exact judgment revision an approval refers to.

    Covers id, text, and dependency edges; status is excluded because the
    approved transition is what changes it.
    """
    payload = {k: judgment.get(k) for k in ("id", "text", "depends_on")}
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False)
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


def schema_problems(registry, schema_path):
    """Validate against the JSON schema. Returns (failures, inconclusive)."""
    try:
        import jsonschema
    except ImportError:
        return [], ["jsonschema is not installed; schema validation not performed"]
    try:
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [], [f"schema cannot be read ({schema_path}): {exc}"]
    validator = jsonschema.Draft202012Validator(schema)
    failures = [
        f"schema: {'/'.join(str(p) for p in err.absolute_path) or '<root>'}: {err.message}"
        for err in sorted(validator.iter_errors(registry), key=lambda e: list(e.absolute_path))
    ]
    return failures, []


def check_anchor(label, locator, sha256, evidence_root, failures, inconclusive):
    """Verify an anchor against an actual file, not the submitted string."""
    if not locator or not SHA256.match(sha256 or ""):
        failures.append(f"{label}: missing locator or sha256 anchor")
        return
    if evidence_root is None:
        inconclusive.append(f"{label}: no --evidence-root supplied; anchor not checked")
        return
    if "://" in locator:
        inconclusive.append(f"{label}: remote locator not fetched: {locator}")
        return
    path = (Path(evidence_root) / locator).resolve()
    root = Path(evidence_root).resolve()
    if root not in path.parents and path != root:
        failures.append(f"{label}: locator escapes evidence root: {locator}")
        return
    if not path.is_file():
        inconclusive.append(f"{label}: evidence file not found: {locator}")
        return
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != sha256:
        failures.append(f"{label}: sha256 mismatch for {locator}")


def verify(registry, evidence_root=None, approvals=None, schema_path=DEFAULT_SCHEMA):
    """Return (failures, inconclusive). PASS requires both to be empty.

    approvals: list of approval records loaded from a file separate from the
    registry, or None if no external approvals file was supplied.
    """
    failures, inconclusive = schema_problems(registry, schema_path)
    if failures:
        return failures, inconclusive
    if not isinstance(registry, dict):
        return ["registry is not a JSON object"], inconclusive

    def index(items, label):
        seen = {}
        for item in items:
            if item["id"] in seen:
                failures.append(f"duplicate {label} id: {item['id']}")
            seen[item["id"]] = item
        return seen

    sources = index(registry.get("sources", []), "source")
    judgments = index(registry.get("judgments", []), "judgment")
    events = index(registry.get("events", []), "event")
    transitions = registry.get("transitions", [])

    for s in sources.values():
        check_anchor(f"source {s['id']}", s.get("locator"), s.get("sha256"),
                     evidence_root, failures, inconclusive)
    for j in judgments.values():
        for dep in j.get("depends_on", []):
            if dep["target"] not in sources and dep["target"] not in judgments:
                failures.append(f"judgment {j['id']}: unknown dependency {dep['target']}")
            if dep.get("kind") not in PREMISE_KINDS:
                failures.append(f"judgment {j['id']}: unknown premise kind {dep.get('kind')}")
    for e in events.values():
        if e.get("source") not in sources:
            failures.append(f"event {e['id']}: unknown source {e.get('source')}")
        anchor = e.get("anchor", {})
        check_anchor(f"event {e['id']}", anchor.get("locator"), anchor.get("sha256"),
                     evidence_root, failures, inconclusive)
    for t in transitions:
        if t.get("judgment") not in judgments:
            failures.append(f"transition: unknown judgment {t.get('judgment')}")
        if t.get("event") not in events:
            failures.append(
                f"transition {t.get('judgment')}: unregistered event {t.get('event')}")

    for e in events.values():
        if e.get("type") != "evidence_change":
            continue
        expected = expected_reopen(registry, e)
        recorded = {
            t["judgment"] for t in transitions
            if t.get("event") == e["id"] and t.get("to") == "REQUIRES_RECHECK"
        }
        justified_extra = {
            t["judgment"] for t in transitions
            if t.get("event") == e["id"] and t.get("justification")
        }
        for jid in sorted(expected - recorded):
            failures.append(f"event {e['id']}: {jid} should be reopened but was not")
        for jid in sorted(recorded - expected - justified_extra):
            failures.append(
                f"event {e['id']}: {jid} reopened without dependency or justification")

    # Closures require researcher approval from outside the submitted record.
    closures = [t for t in transitions if t.get("to") in ("VALID", "CLOSED")]
    if closures and approvals is None:
        inconclusive.append(
            "closures present but no external --approvals file supplied; "
            "approvals inside the registry are not trusted")
    elif closures:
        approved = {}  # approval tuple -> remaining uses; approvals are single-use
        seen_approval_ids = set()
        for a in approvals:
            # Each approval needs its own identity: copying one entry into
            # the approvals file twice must not count as two approvals.
            approval_id = a.get("approval_id")
            if not approval_id:
                failures.append(
                    f"approval {a.get('judgment')}/{a.get('event')}: "
                    "missing approval_id")
                continue
            if approval_id in seen_approval_ids:
                failures.append(f"approval {approval_id}: duplicate approval_id")
                continue
            seen_approval_ids.add(approval_id)
            if a.get("judgment") not in judgments or a.get("event") not in events:
                failures.append(
                    f"approval: unknown judgment/event {a.get('judgment')}/{a.get('event')}")
                continue
            if a.get("by") != "researcher":
                continue
            check_anchor(f"approval {a['judgment']}/{a['event']}",
                         a.get("ref"), a.get("sha256"),
                         evidence_root, failures, inconclusive)
            # An approval must name the exact transition it allows and the
            # exact judgment revision it was given for. Approving VALID does
            # not approve CLOSED, and approving one wording of a judgment
            # does not approve another.
            transition = a.get("transition") or {}
            if transition.get("from") is None or transition.get("to") is None:
                failures.append(
                    f"approval {a['judgment']}/{a['event']}: "
                    "not bound to an allowed transition (from/to)")
                continue
            if a.get("judgment_digest") != judgment_digest(judgments[a["judgment"]]):
                failures.append(
                    f"approval {a['judgment']}/{a['event']}: "
                    "judgment_digest does not match the judgment revision")
                continue
            key = (a["judgment"], a["event"],
                   transition["from"], transition["to"])
            approved[key] = approved.get(key, 0) + 1
        for t in closures:
            key = (t["judgment"], t.get("event"), t.get("from"), t.get("to"))
            if approved.get(key, 0) > 0:
                approved[key] -= 1  # consume: one approval, one closure
            else:
                failures.append(
                    f"transition {t['judgment']} {t.get('from')}->{t['to']}: "
                    "no external researcher approval for this transition")

    # Transition continuity: each judgment's next transition must start
    # where its previous transition ended.
    last_to = {}
    for t in transitions:
        jid = t.get("judgment")
        if jid in last_to and t.get("from") != last_to[jid]:
            failures.append(
                f"transition {jid}: discontinuity, previous transition ended "
                f"at {last_to[jid]} but this one starts from {t.get('from')}")
        last_to[jid] = t.get("to")

    prev = "GENESIS"
    for t in transitions:
        if t.get("prev_hash") != prev:
            failures.append(f"transition {t.get('judgment')}: broken hash chain (prev_hash)")
            break
        if t.get("hash") != entry_hash(t, prev):
            failures.append(f"transition {t.get('judgment')}: hash mismatch (silent edit?)")
            break
        prev = t["hash"]

    last = {}
    for t in transitions:
        last[t["judgment"]] = t["to"]
    for j in judgments.values():
        if j["id"] in last and j.get("status") != last[j["id"]]:
            failures.append(
                f"judgment {j['id']}: status {j.get('status')} "
                f"!= last transition {last[j['id']]}")

    return failures, inconclusive


def seal(registry):
    """Fill prev_hash/hash for transitions in order. Used to build fixtures."""
    prev = "GENESIS"
    for t in registry.get("transitions", []):
        t["prev_hash"] = prev
        t["hash"] = entry_hash(t, prev)
        prev = t["hash"]
    return registry


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", help="registry JSON file")
    parser.add_argument("--evidence-root",
                        help="directory that anchor locators are resolved against")
    parser.add_argument("--approvals",
                        help="external approvals JSON file (list), separate from the registry")
    parser.add_argument("--schema", default=str(DEFAULT_SCHEMA),
                        help="audit registry JSON schema")
    args = parser.parse_args(argv)

    try:
        registry = json.loads(Path(args.registry).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: registry cannot be read: {exc}")
        return 1
    approvals = None
    if args.approvals:
        try:
            approvals = json.loads(Path(args.approvals).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"INCONCLUSIVE: approvals file cannot be read: {exc}")
            return 2

    failures, inconclusive = verify(
        registry, evidence_root=args.evidence_root,
        approvals=approvals, schema_path=args.schema)
    if failures:
        print("FAIL (record consistency)")
        for item in failures:
            print("-", item)
        return 1
    if inconclusive:
        print("INCONCLUSIVE (verification incomplete; not a PASS)")
        for item in inconclusive:
            print("-", item)
        return 2
    print("PASS (record consistency only; not interpretive truth)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
