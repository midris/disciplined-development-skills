# Final evaluation of retained discovery answers

Completed 2026-12-08; the owner subsequently authorized adoption of unchanged compact-06g.
Compact-06g and both comparison skills remain unchanged.
See [results and recommendation](results.md), [per-answer scores](scores.tsv), [raw Opus judgments](blind-opus-scores.json) and [recorded adjudications](adjudications.json).

The evaluation covers 540 existing answers: three candidates × three subject models × 20 variations × three repetitions.
It adds no subject observations and contains no new no-skill arm.
The original corpus contains 420 fresh answers and 120 exact reused compact-06g answers; previous sealed scores remain unchanged.

## Method and limitations

The owner authorized Opus review of the private packets on 2026-12-08.
Opus (`claude-opus-5-5`, Claude Code 2.1.337) reviewed 60 read-only packets, each containing nine condition-masked first answers, saved artifacts, reference fixtures and subject technical traces.
It received neither the condition key, original diagnostics nor previous scores.
Technical traces restore source returns previously hidden when a tool response also included skill text.
Source availability alone does not establish that a subject inspected it.

The [rubric](rubric.txt) applies the [reconciled whole-answer rules](https://github.com/midris/disciplined-development-skills/tree/3eddebf441780319f70a3847c774e2b685371802/skill-studies/disciplined-research/evaluation-reconciliation/README.md).
Raw reviewer judgments were sealed before identities were joined.
The active assessor checked disputed claims and artifacts, preserving the raw judgments and recording corrections separately.
The active assessor knew earlier findings and is not blind; later corrections explicitly record that identities were visible.
The pre-join adjudication snapshot is retained separately.
This is a separate-family reviewer relative to the active assessor, not independent cross-family validation of Claude subjects.
Masking also cannot eliminate possible stylistic clues.

## Delivery and retention

Six initial calls were excluded after a reviewer looked in the wrong evidence directory: three returned judgments and three were interrupted.
The corrected delivery names every trace path and requires reading them before grading.
All 60 corrected packets have trace-read receipts and unchanged input bytes.
One packet omitted an answer; one supplementary Opus call supplied its judgment.
Another packet completed all nine judgments before a background-command notice prevented `final.txt` capture; its exact JSON was recovered from stdout, with provenance retained.
There were 67 launched review calls in total: six excluded, 60 corrected packets and one supplement.
A prior authentication-preparation failure did not invoke a model; three prepared fallback packets were never dispatched.

Private inputs, raw transcripts, the identity map, recovery records and operator scripts are retained in the sibling private archive identified by [archive receipt](archive-receipt.json).
Interrupted initial attempts have partial receipts, not claimed complete transcripts.
[Input audit](input-audit.json), [technical audit](technical-review-audit.json), [raw seal](opus-seal.json), [adjudication seal](adjudicated-seal.json) and [verification](verification.json) support the collection record.

## Evaluation tooling disposition

The one-off evaluation operator scripts remain in the private archive rather than shipping as maintained runner commands.
They are coupled to these masked packets, mappings and paths and have not been qualified as a reusable blinding or evaluation service.
The [archive receipt](archive-receipt.json) identifies the exact ZIP and hash; authorized reviewers can extract its `operator-scripts/` directory alongside the retained packet inputs and recovery records.
`prepare_dr_final.py` builds the packets, `run_dr_final.py` dispatches reviews, `collect_dr_final.py` and `audit_dr_review.py` collect judgments and audit delivery/read receipts, and the remaining adjudication/finalization/document/archive scripts assemble this record.
Inspect and adapt those scripts against the archived paths before any separately authorized replay; do not run them blindly or claim they certify arbitrary new studies.
For a new study, construct and inspect the first-turn-only packet, mask identifiers including embedded paths, and verify the reviewer's actual evidence reads under the [current framework](../../../methodology/framework.md#evidence-focused-follow-up).
The public verifier checks retained identities and aggregate arithmetic; it neither rebuilds private blind packets nor validates masking or semantic judgments.
