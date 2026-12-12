# Audit registry: adoption as an audit standard, not a prompt rule

Status: `EXPERIMENTAL_ONLY`. This document records why the dependency-bounded
invalidation rule is proposed as a record format with an external verifier,
rather than as an instruction added to a prompt.

## Negative result that motivates this

In December 2026, a sequence of controlled comparisons tested whether adding
a one-sentence invalidation rule ("reopen only the judgments whose premises
changed; keep the rest; reopen multi-dependency judgments if any premise
changed") to a fresh conversation changed its questions or judgments on
unseen cases. Conditions compared: no rule, rule v1, and a revised rule v2
that distinguished content, attribution, and referent premises.

Across a first A/B case, four generated external cases, four scenarios built
from a real manuscript's claims, two full-manuscript extraction tasks, four
new generated cases (three conditions), an 18-judgment research-note dossier,
and a three-round cumulative update task with an intervening distractor, the
no-rule condition was at or near ceiling throughout (for example 20/20,
18/18, 18/18 in the last three designs), and neither rule version produced a
decisive improvement. One v2 run scored below both other conditions by
reading a judgment narrowly as content-only and missing an evidence-status
change.

Interpretation: with a capable model, dependency tracking is already
performed without the rule sentence. The sentence changes the explicitness of
the language, not the judgments. This is not proof the rule is useless in
general; it is evidence against adopting it as a prompt-level performance
enhancer under these conditions. Remaining untested conditions include weaker
models, human researchers using it as a checklist, and multi-week,
multi-document state tracking.

## The audit claim

The claim that remains testable is different: adopting the rule as a record
format plus an independent verifier makes judgment changes auditable from
outside the agent. Adoption evidence is then violation-detection rate, audit
time, and inter-agent agreement, not judgment accuracy.

## Record objects

Schema: `schemas/audit-registry.schema.json`. Verifier:
`scripts/audit_registry.py`. Seeded-fault test:
`tests/audit/test_audit_registry.py`.

- **Source**: id, locator, sha256. No external anchor, no registration.
- **Judgment**: id, text, status (`VALID` / `REQUIRES_RECHECK` / `CLOSED`),
  dependency edges.
- **Dependency edge**: target (a source or another judgment) and premise kind
  (`content`, `attribution`, `referent`, `evidence_status`, `method`). The v2
  distinctions become record fields instead of prompt wording, extended with
  evidence status and method, the two kinds the experiments showed being
  missed.
- **Evidence event**: which source's which premise changed, with an external
  anchor (locator and hash of the report or record that establishes it).
- **Transition**: judgment, from/to status, causing event, optional
  justification. Transitions form a hash chain so later edits are detectable.
- **Approval**: recorded by the researcher only. Closing a judgment
  (`VALID` / `CLOSED`) without a matching approval is invalid.

## What PASS means

`PASS` means record consistency only. It does not mean the interpretation is
correct. The verifier checks:

1. Referential integrity of dependency targets and event sources.
2. Anchor presence on every source and evidence event.
3. Bounded invalidation: for each evidence event, the set of reopened
   judgments equals the set reachable from the changed premise through the
   recorded dependency graph. Missing reopens and unjustified extra reopens
   are both failures; extra reopens require a recorded justification.
4. No closure without researcher approval.
5. Hash-chain integrity of the transition log.
6. Current status matches the last transition.

The seeded-fault test injects six violation kinds into a small fictional
registry (missing reopen, unjustified reopen, unapproved closure, broken
anchor, silent log edit, status mismatch) and confirms all six are detected
while the clean registry passes.

## Adoption test (to be pre-registered before running)

- Materials: copies of real research registries, half with seeded violations
  at random positions, half clean.
- Comparison: verifier audit vs. unaided agent/researcher audit of the same
  records.
- Measures: detection rate, false-alarm rate, audit time, and recording cost
  (researcher minutes per judgment).
- Example thresholds, to be fixed before the run: detection at least 95%,
  false alarms at most 5%, audit time at most half of unaided audit, and no
  increase in researcher interventions from recording cost.
- Agreement measure: two agents independently applying the same evidence
  event to the registry should produce the same reopen set; compare against
  free-text answers without the registry.

## Limits

- The verifier cannot judge whether the dependency graph itself is right. If
  the agent writes the edges, PASS certifies consistency inside the agent's
  graph. External anchors and researcher approvals reduce this risk; they do
  not remove it.
- If recording cost disrupts real research flow, detection rate does not
  justify adoption. Cost is a first-class measure, not an afterthought.
- Exceptions are recorded through the justification field rather than banned.
  A high exception rate is evidence against the record format, not against
  the researcher.
