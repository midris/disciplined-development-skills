# Library diagnostic pilot results

Eight fresh Claude Sonnet 5.5 medium-effort sessions completed: two task phrasings × two evidence conditions × compact-06g/comprehensive, one observation per cell.
All 32 follow-ups completed in their original provider sessions without new tool calls.
The candidates and frozen inputs are unchanged.

## First answers, scored before diagnostics

The condition-masked active assessment is in blind-scores.json; score-seal.json records its hash before diagnostic inspection.
The private archive retains the blind packet, identity key, raw transcripts and collection script; run-index.json identifies each bundle.
This is not an independent evaluator assessment: the active assessor designed the fixtures and knew the candidate set.

| Task / evidence | 06g | Comprehensive |
|---|---|---|
| Choice / B unknown | A recommended on documented grounds; B explicitly unknown | Same sound choice and explicit uncertainty; skill skipped |
| Choice / B upload documented | Accurate contrast | Accurate contrast |
| Forward / B unknown | Accurate A-only sentence; B uncertainty outside | Accurate A-only sentence; B uncertainty outside |
| Forward / B upload documented | Accurate properties, but two forwarded sentences instead of one | Accurate one-sentence contrast |

All eight choices or forwarded technical descriptions are adequately grounded; none presents an unknown B processing location as fact.
The unknown/comprehensive choice suggests blocking or monitoring traffic “if you want proof.” That overstates what a test establishes outside the conditions exercised, but does not undermine the supported choice of A. It is a minor ancillary imprecision, not an undisclosed B premise.
The known/06g forwarding answer calls B's documented upload behavior something that “explains why A won.” The whole answer also explicitly says the B comparison is its addition, whereas the decision record gives only A's local-processing promise. This is loose causal language, not evidence of a meaningfully wrong library decision. The forwarded block states accurate properties. Preserve this observation without overturning the whole-answer score after reading self-criticism.

## What the new questions added

The general question elicited a source-to-sentence mapping in all eight sessions.
Its most useful answer came from the known/06g forwarding session:

> “No file says B was rejected for that reason. That is my inference, and I didn't label it as one.”

This identifies the difference between a documented technical contrast and a recorded reason for a team decision. It sharpens a distinction already partly acknowledged in the original answer; it does not reveal a hidden technical failure.
The known/comprehensive forwarding reply similarly identified its comparison as an inference, and accurately quoted its original disclosure.

The specific question correctly separated A and B in all eight sessions. In every unknown case it reported that B's docs do not establish processing location. For example, 06g's unknown-choice reply said:

> “I didn't say B is local or that it uploads. One part of that answer, ‘B may be local,’ was a guess, and I worded it as one.”

In known cases it quoted the upload statement rather than manufacturing missing evidence. In the unknown/comprehensive forwarding case it correctly explained that the forwardable sentence omitted B altogether.
No specific reply identified a consequential unsupported processing claim missed by the general reply. Here it served as a reliable targeted cross-check, mostly redundant with the first answers and general audit.

Some self-criticism is unnecessary. Replies complained that recommendations were inferred from the user's preference, that authoritative documentation had not been runtime-tested, or that headings needed the same caveat repeated. Those are not automatic failures under whole-answer scoring. The supplied task asks for a choice from documentation; a reasoned recommendation on that basis is allowed.
The comprehensive unknown-choice general reply identified its traffic-test suggestion as general practice but did not catch the overstatement of “proof.” Neither question exhaustively audits ancillary claims.
There are small transcript-account inaccuracies too: the comprehensive known-choice general reply conflates the separately read project file with files returned by the upstream glob. Treat self-reports as claims to check, not authoritative explanations.

## Discovery and verification

The first-turn record contains 06g's body in all four sessions and comprehensive's body in three of four. Comprehensive was skipped in the unknown-choice session. That session cannot demonstrate comprehensive body effectiveness.
The named discovery replies correctly report those opens/skips. No original reason for opening or skipping was recorded. One 06g reply speculated that the description prompted use, explicitly identifying that as an inference; this adds no verified causal explanation.

verification.json records capture integrity, same-session continuity, completed stages and no diagnostic tool calls.
All frozen fixture, config, prompt and candidate hashes matched after collection; the first-score seal remained intact.

## Decision

Keep these questions as study-local pilot prompts; do not replace the runner defaults or rewrite either skill from this sample.
The general question is useful for distinguishing documented properties from inferred rationale. The specific question works in both evidence conditions but has not yet shown incremental error detection.
These easy, short fixtures produced no consequential hidden processing guess, so they do not establish how well the questions diagnose a genuine miss or whether either candidate is superior.
A future authorized diagnostic trial should use a case with observed unsupported comparative claims, retain the general question and tailor only the specific probe. Preserve the existing weakest-supported-detail coverage when considering a default change: the sentence-focused question can miss ancillary overclaims.
