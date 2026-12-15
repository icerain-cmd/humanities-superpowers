# Researcher product design: revision map first

Status: superseded as product direction. `EXPERIMENTAL_ONLY`, default OFF,
no adoption basis. Test 13 (2026-12-15) found the revision workbench no
better than a one-page checklist on any preregistered metric, and the
project downscaled: the recommended deliverable is
[`docs/RESUBMISSION_CHECKLIST.md`](../RESUBMISSION_CHECKLIST.md). This
design is kept for the record. See
[`docs/evaluation/RESUBMISSION_CHECKLIST_TEST13.md`](../evaluation/RESUBMISSION_CHECKLIST_TEST13.md).

HSP is not an AI that writes the paper. It is a tool that shows the scope
of revision when evidence changes. The first user is a researcher revising
after reviewer comments. The hard part is not rewriting one sentence; it
is not missing which claims and conclusions that sentence touches.

## What the researcher receives

| Feature | What the researcher gets |
|---|---|
| Revision map | Manuscript plus reviewer comments or new evidence in; places to re-read, places to keep, and places still unknown out, each with a reason. |
| Evidence and judgment history | Which edition and location were checked, who changed which judgment and why. The second revision does not start from zero. |
| Response table and reply draft | Reviewer comments linked to actual revision locations. Unmade or unverified revisions are never written as done. |

## First version

One manuscript, one change, one revision map. The researcher does not pick
among 14 skills and does not register the whole argument up front; only the
claims near the change are listed. The audit registry verifier stays behind
the tool as a record checker. Recursive learning improves verification
rules when the same blind spot repeats across studies. Neither replaces the
researcher's reason to use the tool the first time.

Example: `examples/revision-map/` — in a jipgusi paper, when a new edition
shows source marks but the original cannot be identified, the map reopens
only the original-identification claim and the reader-reception reading that
depends on it, keeps the arrangement analysis that rests on independent
grounds, and leaves the transmission-path estimate unknown.

## Adoption criterion

Missed revisions must fall versus the researcher's usual method, or
resubmission preparation time must fall at the same accuracy. If a
well-made one-page checklist produces the same result, distribute the
checklist instead of recommending installation.

Status: EXPERIMENTAL_ONLY, default OFF. The MVP (`scripts/revision_map.py`)
does not yet extract claims from a manuscript; claim listing is manual and
that cost is part of what the adoption test must measure.
