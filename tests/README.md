# Testing a skill

Start with the [study workflow](methodology/README.md) and [governing framework](methodology/framework.md).
Read the shipped skill and agree on the behavior a future user needs before choosing cases or drafting a revision.
The [format contracts](methodology/formats/README.md) and [runner guide](runner/README.md) cover frozen inputs, collection, retention and assessment.

## Walk through a study offline

From a clean checkout on macOS with Git, uv and Python 3.11 or later, run the following commands in one shell.
The runner tests create disposable repositories and synthetic subjects.
The walkthrough leaves the example under a new temporary directory for inspection.

```sh
cd tests/runner
uv sync --locked
export TMPDIR="$(getconf DARWIN_USER_TEMP_DIR)"
study_tmp=$(mktemp -d)
uv run --locked --offline pytest -q tests/process_smoke/test_study_walkthrough.py \
  --basetemp "$study_tmp/walkthrough"
protocol=$(find "$study_tmp/walkthrough" -type f -name protocol.md | head -1)
uv run --locked --offline skilltest docs check "$protocol" --ready-for assessment --batch example
cat "$(dirname "$protocol")/example-assessment.md"
```

The walkthrough freezes a two-attempt study in Git, runs both slots through the installed CLI with a local stand-in for Codex, and checks the resulting bundles and judgments at collection and assessment readiness.
Inspect its protocol, manifest, attempt index and results beside the assessment.
The source assigns badge pickup to the west desk. One answer directs the visitor there and one sends them east. Expect two included attempts, one met and one not met, with both results cited.
To see the readiness check reject a mismatch, change the F1 count in the working example assessment from one met and one not met to two met and zero not met, then rerun the check. It compares that table to the revision-pinned result records.
Run the full offline suite with `uv run --locked --offline pytest -q` from the same directory.

## Trace a real decision

The [Concise Writing adoption record](skills/concise-writing/README.md) identifies the selected skill bytes and links the underlying comparisons.
The rewritten description improved Claude’s selection on comment edits and increased surplus Codex loading on numeric edits.
It missed the trial’s prespecified advancement criterion. The owner accepted the trade-off and kept the original body after the body comparisons showed no consistent consequential benefit.
The record also preserves the failed rollback instruction and identifies which skill combination was actually used for discovery.
Use the same chain from evidence to decision when promoting subsequent skills.

The [Sweeping Stale References adoption record](skills/sweeping-stale-references/README.md) follows a full eleven-scenario regression. It separates complete repairs from native selection and reporting quality.

The [Writing Explicit Rationale adoption record](skills/writing-explicit-rationale/README.md) distinguishes evidence on the adopted 604-word text from the broader comparison on its 599-word parent.

The [Disciplined Research adoption record](skills/disciplined-research/README.md) preserves the final 540-answer comparison of compact-06g, shipped and comprehensive, with uncertainty disclosure, factual support and whole-answer consequences scored separately.

## Promoting a skill

Before promotion, verify that the no-skill baseline and the exact candidate (body and description) cover the agreed comparison cases, models, effort settings and repetitions.
Score both sets of first answers under the same frozen criteria and record the rubric version.
Check the task inputs, diagnostic prompts, exclusions and scoring procedure for differences that affect comparison.
If the rubric changes during development, rescore both sets consistently from retained evidence or collect the missing evidence before promotion.
If a comparable baseline is missing or incomplete, pause promotion unless the owner explicitly accepts the gap.
Record any exception, affected cases and limits in the adoption record. Keep incompatible results separate.

Publish the latest complete comparison available at promotion, with no-skill and promoted results side by side. Leave out intermediate experiments.
Preserve that record when models or methods change later. Report later evaluations separately.

Use one PR per adopted skill. Put its protocol, runnable cases, assessment rules and adoption results under `tests/skills/<skill>/` and install the exact tested bytes under `skills/<skill>/`.
Use the existing manifest, attempt index and assessment to identify the candidate digest, case set, runner revision, provider settings, results and evidence inventories.
Include every attempt and the bounds of the comparison. Where the broader suite used a different text, identify that text.
Keep reserved inputs and raw private transcripts in the controlled evidence store. Record a durable locator, hash and retrieval instructions for authorized reviewers.
Verify the installed bytes, evidence references and offline checks in a clean checkout before merging.

### Preserve testing changes at promotion

Before assembling a release, compare the study branch with main for changes to the framework, protocol and assessment guidance, prompt defaults, runner behavior and evidence storage.
Carry accepted reusable rules into their authoritative methodology/template files.
For each tooling change, record whether it ships, already exists on main, or remains outside the release, with its reason, known limitations and the supported reproduction path.
The promoted package must support rerunning, scoring and comparing future changes with its documented runner, without requiring an experiment history or source archive.

Preserve the exact diagnostic questions and their order, applicability, same-model/session requirements and per-turn accounting.
Keep skill-specific decision questions separate from standard discovery questions.
Version optional probes and label their adoption status; do not promote every experimental question to a default.

The result package must distinguish first-answer scores from diagnostic analysis.
Retain score seals, raw reviewer judgments, adjudications, prompt/version identities, diagnostic completion and continuity records, and hashed private evidence locators.
Record diagnostic findings needed to explain the current test design, scoring choices or baseline limitations.
Put reusable lessons in the fixtures, prompts, runner and process docs rather than requiring the pilot history.
State whether each set of replies was only retained, mechanically verified, or semantically reviewed.
A later admission never repairs the original answer’s score.

The maintained runner lives under `tests/runner/`. Use this path for commands that older studies spell `skill-validation/runner/`.
Read historical scores with the criteria and runner revision recorded at collection. The [legacy validation records](legacy-validation/README.md) retain those identities.

The [replay harness](research/replay_codex.py) exercises historical review strategies. Run its provider-free smoke test from the repository root with `python3 -m pytest -q tests/research`.
