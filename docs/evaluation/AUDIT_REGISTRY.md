# Audit registry: adoption as an audit standard, not a prompt rule

Status: `EXPERIMENTAL_ONLY`, default OFF, no adoption basis. The project
downscaled to a one-page checklist as its recommended deliverable after
test 13 (2026-12-15) found the revision workbench no better than the
checklist on any preregistered metric; this registry is kept for the
record, not recommended for use. See
[`RESUBMISSION_CHECKLIST_TEST13.md`](RESUBMISSION_CHECKLIST_TEST13.md).
This document records why the dependency-bounded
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

Three outcomes: `PASS` (exit 0), `FAIL` (exit 1), and `INCONCLUSIVE`
(exit 2). `PASS` means record consistency only. It does not mean the
interpretation is correct. Anything that cannot be checked is
`INCONCLUSIVE`, never a `PASS`.

A locator string inside the submitted record is a claim, not evidence.
Anchors are verified against actual files under `--evidence-root`
(`sha256` recomputed and compared); a missing file or a remote locator is
`INCONCLUSIVE`, a hash mismatch is `FAIL`. Researcher approvals are read
from `--approvals`, a file separate from the submitted registry, and each
approval carries its own anchored reference, the exact transition it allows
(`from`/`to`), and a `judgment_digest` of the judgment revision it was given
for (id, text, and dependency edges). Approving `VALID` does not approve
`CLOSED`, and approving one wording of a judgment does not approve another;
an approval without this binding is a failure. Approvals are
single-use: one approval covers one closure occurrence, so closing,
reopening, and closing again requires a second approval. Each
approval carries a unique `approval_id`; a missing or duplicated id is
a failure, so copying one entry cannot masquerade as two approvals. Approvals recorded inside the
registry are self-declared and are not trusted; closures without an external
approvals file are `INCONCLUSIVE`, and closures absent from a supplied
external approvals file are `FAIL`. The CLI validates the registry against
`schemas/audit-registry.schema.json` before any other check, so an empty or
incomplete record fails instead of passing vacuously.

The verifier checks:

1. Schema validity of the submitted registry.
2. Referential integrity of dependency targets, event sources, and every
   transition's judgment and event (unregistered events are failures).
3. External anchors on every source, evidence event, and approval,
   recomputed from the evidence files.
4. Bounded invalidation: for each evidence event, the set of reopened
   judgments equals the set reachable from the changed premise through the
   recorded dependency graph. Missing reopens and unjustified extra reopens
   are both failures; extra reopens require a recorded justification.
5. No closure without external researcher approval bound to that exact
   transition and judgment revision.
6. Transition continuity: each judgment's next transition starts where its
   previous transition ended (`to` -> `from`).
7. Hash-chain integrity of the transition log.
8. Current status matches the last transition.

The seeded-fault test (`tests/audit/test_audit_registry.py`, run by the integrated test runner in CI)
injects violations into a small fictional registry and confirms none of
them passes: missing reopen, unjustified reopen, unapproved closure, broken
anchor, silent log edit, status mismatch, an empty registry, a well-formed
hash pointing at a nonexistent locator, a transition citing an unregistered
event, a self-declared internal approval, a discontinuous transition
sequence, and an approval given for a different transition or judgment
revision than the one recorded. The test exits nonzero on any
unexpected outcome.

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
