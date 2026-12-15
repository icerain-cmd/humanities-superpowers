# Revision workbench: reviewer comments to revised manuscript and response

Status: `EXPERIMENTAL_ONLY`, default OFF, no adoption basis. In the
preregistered test 13 (2026-12-15), the workbench was not better than a
one-page checklist on any metric, so the project downscaled: the
recommended deliverable is now
[`docs/RESUBMISSION_CHECKLIST.md`](../RESUBMISSION_CHECKLIST.md). This
document and the workbench code are kept for the record and further
testing, not recommended for use. See
[`docs/evaluation/RESUBMISSION_CHECKLIST_TEST13.md`](../evaluation/RESUBMISSION_CHECKLIST_TEST13.md).

HSP narrowed: not an AI that helps write papers, but an AI that connects
reviewer comments to manuscript revisions and the response letter. The
differentiator is not rewriting sentences; it is answering, from the revised
manuscript itself, where each comment was reflected and what remains.

Core screen: three columns — reviewer comment | submitted text | proposed
revision.

Two modes:

- Review mode: what the comment requires, where to revise, the proposal and
  its reason. Ambiguous comments and conflicts between reviewers are shown
  as choices, never silently resolved.
- Apply mode: researcher-selected proposals are written into a copy of the
  submitted manuscript with change marks. Only changes verified in the
  revised text are written as reflected in the response draft. Revisions
  that change the argument or its evidence are the researcher's decision
  and are never auto-applied.

First version scope: one submitted manuscript and one set of reviewer
comments -> parallel table, change-marked revision, per-comment response
draft. Recursive learning and the audit verifier are internal support, not
the researcher-facing reason. Introduced as the resubmission workbench used
when reviewer comments arrive.

MVP: `scripts/revision_workbench.py`, example in
`examples/revision-workbench/`. Comment-to-location matching and proposal
drafting are not automated yet; items are supplied as JSON. That manual
cost is part of the adoption test. Status: EXPERIMENTAL_ONLY, default OFF.
