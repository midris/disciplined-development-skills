# Baseline verification

The package verifies the adopted skill, 180 replay configurations, 540 judgments, score seals, diagnostic prompts, frozen baseline records and aggregate counts without model calls.
The retrospective check replays corrections for 360 judgments, matches the 06g subjects and recomputes the comparison table.
The private check verifies the 544 original attempt inventories, 180 control inventories and both evaluator archives.
Automated checks cover the real checkout, changed diagnostic inputs and baseline records, and portable evidence locators.
A separate test compares the output of `StudyDiagnostics(...).stages()` byte-for-byte with all three frozen prompts; unrelated collector edits do not invalidate the baseline.
CI runs these checks for baseline and runner changes.

The skill and sealed scores remain unchanged from the accepted evaluation.
The exact skill was also checked through the installer for both `.claude` and `.agents`.
Claude's release review passed after correcting exclusion descriptions, prompt verification, tooling disposition and replay preflight.
Raw review records remain in the private evidence store; they are not required to run the tests.

Verification commands:

```sh
python3 tests/skills/disciplined-research/verify.py
(
set -e
cd tests/runner
uv run --locked pytest -q ../test_dr_promotion.py
uv run --locked pytest -q
)
```

These checks establish integrity and runnable test infrastructure, not semantic correctness or guaranteed reproduction of model outputs.
