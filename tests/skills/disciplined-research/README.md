# Disciplined research adoption

The owner adopted unchanged **compact-06g** on 2026-12-08.
The [shipped skill](../../../skills/disciplined-research/SKILL.md) is the exact tested 711-word file, including frontmatter, with SHA-256 `8031d212a9b333a8964164c7106fe4353840b8534e3fdfbbb3b212e199345302`.
It asks agents to check factual claims, preserve evidence scope and identify guesses without waiting for the user to challenge them.

The final [540-answer comparison](results/results.md) covers shipped, comprehensive and 06g on Sol, Sonnet and Opus across 20 task variations, three sessions per cell.
It includes 420 new sessions and 120 exact reused 06g sessions, with 1,620 same-session diagnostic replies.
[Per-answer scores](results/scores.tsv), [raw reviewer judgments](results/blind-opus-scores.json) and [adjudications](results/adjudications.json) preserve the distinctions between factual support, uncertainty disclosure, task completion and decision consequence.

06g was competitive with comprehensive and more frequently read than shipped in this collection, while using substantially less text.
This is bounded development evidence, not statistical equivalence, held-out validation or proof of benefit over no skill.
The selected comparison has no no-skill arm.
Known weaknesses include exact dates inferred from notices, applying evidence beyond its established scope, and unsupported technical asides.
The owner accepted these limits after whole-answer review; no last-minute wording changes were made.

## Verify the final set offline

From the checkout root:

```sh
python3 tests/skills/disciplined-research/verify.py
```

This checks the adopted bytes, 180 replay configurations and their inputs, 540 results in 180 three-session cells, raw/adjudicated seals, and aggregate counts.
It does not call a model or certify the semantic judgments.
For authorized private evidence verification:

```sh
python3 tests/skills/disciplined-research/verify.py --private-store /path/to/skill-study-private
```

The [suite manifest](suite.json) identifies all model/candidate/variation configurations and the original source paths and hashes.
[Protocol and coverage](protocol.md) explains the tasks, scoring, execution boundaries and accepted limits.

## Replay a case

The frozen research collector supports public-web access and the three separate same-session diagnostics; the maintained runner on main at promotion base `09ecab50` does not.
This promotion intentionally leaves the shared runner unchanged: the earlier 06b promotion found accounting and capture issues that need their own implementation review.
Use the archived research environment for a historical replay, not the maintained runner with flags silently omitted.
Treat it as study tooling: count each paid turn, verify first-answer capture and preserve failures separately.
The [source archive](https://github.com/midris/disciplined-development-skills/tree/3eddebf441780319f70a3847c774e2b685371802) preserves the exact task files and current research collector, while individual bundles identify their observed invocation settings.
Historical collector byte identity was not frozen per execution; do not equate this archive with a fully reproducible provider runtime.

From the promotion checkout root, with Git, uv and authorized provider access:

```sh
promotion_root=$PWD
git fetch origin tag archive/dr-06g-promotion-sources
replay_root=$(mktemp -d)/source
git worktree add --detach "$replay_root" archive/dr-06g-promotion-sources
cd "$replay_root/skill-validation/runner"
uv sync --locked
# One first answer plus three same-session diagnostics: four paid turns.
uv run --locked skilltest run \
  "$promotion_root/tests/skills/disciplined-research/configs/sonnet/library-bounded/06g.json" \
  --discovery disciplined-research \
  --decision "$promotion_root/tests/skills/disciplined-research/diagnostics/decision.txt"
```

Use another manifest configuration to select the model, candidate or variation.
Configurations reuse the original first-repetition identifier; each invocation creates a distinct bundle.
Repeat in fresh sessions for additional repetitions; never count diagnostic replies as independent task answers.
These commands are for a separately authorized future replay; promotion added no subject calls.
Live Mac audio and Sass retrieval can change with time.

## Retrieve evidence

Resolve each [run-index](run-index.json) `bundle` relative to the authorized `skill-study-private` root.
The adjacent `<bundle>.inventory.json` hash is recorded; it inventories the raw first answer, technical trace, artifacts and separate diagnostics.
Four interrupted attempts are [excluded](excluded-attempts.json), not discarded or scored as complete observations.
The Opus evaluation archive has a separate [locator and SHA-256](results/archive-receipt.json); it contains the masked packets, raw reviewer transcripts and recovery records, including six excluded delivery attempts.
Ask the owner for access; raw private transcripts are not committed to main.
The original study checkout and source archive preserve earlier experiments, which are not pooled into this final set.
Retention is verified on the existing host; no independent backup coverage is asserted.

The [diagnostic findings supplement](diagnostic-studies/README.md) preserves prompt-development results separately from the final skill comparison, including optional probes, false criticisms and review/retention status.
