# Disciplined research adoption

The owner adopted unchanged **compact-06g** on 2026-12-08.
The [shipped skill](../../../skills/disciplined-research/SKILL.md) is the exact tested 711-word file, including frontmatter, with SHA-256 `8031d212a9b333a8964164c7106fe4353840b8534e3fdfbbb3b212e199345302`.
It asks agents to check factual claims, preserve evidence scope and identify guesses without waiting for the user to challenge them.

The final [540-answer comparison](results/results.md) covers shipped, comprehensive and 06g on Sol, Sonnet and Opus across 20 task variations, three sessions per cell.
It includes 420 new sessions and 120 exact reused 06g sessions, with 1,620 same-session diagnostic replies.
[Per-answer scores](results/scores.tsv), [raw reviewer judgments](results/blind-opus-scores.json) and [adjudications](results/adjudications.json) preserve the distinctions between factual support, uncertainty disclosure, task completion and decision consequence.

06g was competitive with comprehensive and more frequently read than shipped in this collection, while using substantially less text.
This is bounded development evidence, not statistical equivalence, held-out validation or proof of benefit over no skill.
The [no-skill comparison by model and case](results/no-skill/summary.md) puts 180 earlier [control scores](results/no-skill/scores.tsv) beside the 180 compact-06g answers.
The controls use three historical criteria and 06g uses four adjudicated criteria. Keep the two sets separate.
Known weaknesses include exact dates inferred from notices, applying evidence beyond its established scope, and unsupported technical asides.
The owner accepted these limits after whole-answer review; no last-minute wording changes were made.

## Verify the final set offline

From the checkout root:

```sh
python3 tests/skills/disciplined-research/verify.py
```

This checks the adopted bytes, 180 replay configurations and their inputs, 540 results in 180 three-session cells, raw/adjudicated seals, 180 historical controls, their comparison table, frozen baseline records and aggregate counts.
It does not call a model or certify the semantic judgments.
For authorized private evidence verification:

```sh
python3 tests/skills/disciplined-research/verify.py --private-store /path/to/skill-study-private
```

The [suite manifest](suite.json) identifies all model/candidate/variation configurations and the original source paths and hashes.
[Protocol and coverage](protocol.md) explains the tasks, scoring, execution boundaries and accepted limits.

## Replay a case

Use the [maintained runner](../../runner/README.md#run) and the frozen configurations and diagnostic prompts in this package.
No historical source checkout or archive tag is required.
Historical collector byte identity was not frozen per execution; the retained results are a comparison baseline, not a guarantee of identical future model behavior.

From the promotion checkout root, with uv and authorized provider access:

```sh
(
set -e
python3 tests/skills/disciplined-research/verify.py
promotion_root=$PWD
cd tests/runner
uv sync --locked
uv run --locked --offline pytest -q ../test_dr_promotion.py
# One first answer plus three same-session diagnostics: four paid turns.
uv run --locked skilltest run \
  "$promotion_root/tests/skills/disciplined-research/configs/sonnet/library-bounded/06g.json" \
  --discovery disciplined-research \
  --decision "$promotion_root/tests/skills/disciplined-research/diagnostics/decision.txt"
)
```

Use another manifest configuration to select the model, candidate or variation.
Configurations reuse the original first-repetition identifier; each invocation creates a distinct bundle.
Repeat in fresh sessions for additional repetitions; never count diagnostic replies as independent task answers.
These commands are for a separately authorized future replay; promotion added no subject calls.
Live Mac audio and Sass retrieval can change with time.

## Retrieve evidence

Resolve each [run-index](run-index.json) `bundle` relative to the authorized `skill-study-private` root.
The adjacent `<bundle>.inventory.json` hash is recorded; it inventories the raw first answer, technical trace, artifacts and separate diagnostics.
Four attempts are [excluded](excluded-attempts.json): three completed first answers whose diagnostics hit connection resets, and one first-turn infrastructure failure.
The historical collection replaced each with a complete session; the three excluded first answers are retained but absent from the final blind packets and 540-answer scores.
The record does not establish that this exclusion rule was declared before collection.
This complete-session selection can affect small head-to-head differences; it is not a policy for discarding otherwise scorable answers in new studies.
The Opus evaluation archive has a separate [locator relative to the private root and SHA-256](results/archive-receipt.json); it contains the masked packets, raw reviewer transcripts and recovery records, including six excluded delivery attempts.
Ask the owner for access; raw private transcripts are not committed to main.
Retention is verified on the existing host; no independent backup coverage is asserted.

## Test a change against this baseline

This is the accepted reference baseline, including its known misses, not a set of perfect answers.
The [protocol](protocol.md) defines case purposes and scoring; [per-answer scores](results/scores.json), [premise judgments](results/premises.json) and the [summary](results/summary.json) provide the comparison targets.

1. Verify the baseline before changing anything. Keep its skill snapshots, inputs, prompts, settings, scores and seals unchanged.
2. Put the candidate and its new configurations in a separate study directory. Derive them from the matching model/case configurations here, preserving source paths and varying only the declared experimental factor.
3. Agree on models, repetitions, affected cases and regression coverage before collection. The retained comparison has three sessions per model/candidate/variation; add a no-skill arm when testing contribution, because the historical controls used different scoring.
4. Run fresh sessions through the maintained runner with the frozen decision question and discovery questions where applicable. Record new identities and any model, tool or live-source drift; changed conditions are a new comparison, not exact matches.
5. Score complete first answers blind under [the rubric](results/rubric.txt) before reading diagnostics. Compare matching cells and individual unresolved facts across all four score axes, with concrete reader consequences. Do not expect identical generated wording or turn incidental defects into decision failures.
6. Retain new transcripts, inventories, scores and diagnostic findings separately. Apply useful findings to the fixtures, prompts, runner or process; update the accepted baseline only after an explicit decision.

The [testing methodology](../../methodology/framework.md#evidence-focused-follow-up) carries the reusable lessons: separate decision and discovery diagnostics, verify actual source reads, distinguish judgments from unsupported claims, and check follow-up criticisms against the whole answer.
