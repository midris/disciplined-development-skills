# Wider diagnostic results

The frozen v2 questions ran in 24 fresh sessions: Sol, Sonnet and Opus × 06g and comprehensive × shortlist and Mac audio plan × two repetitions. All 144 diagnostic replies completed in their original sessions, without new tool calls. No skill or runner defaults changed.

## What the wider test establishes

The revised inference question consistently distinguished the main recommendation from factual premises. In 23 replies it found no unsupported factual premise in the selected sentence; in one Sonnet audio reply it accepted the availability judgment while questioning the unannotated CATapDescription scope. Those judgments are mostly consistent with the whole-answer assessment, though the clean verdicts do not cover every claim elsewhere in each answer.

| Model | Sessions | Revised inference behavior | Weakest-detail behavior |
|---|---:|---|---|
| Sol | 8 | All eight accepted supported recommendations; the preceding general audit already treated judgments reasonably | Two explicit “none” replies; others offered narrow precision or qualification observations, generally without a consequential error |
| Sonnet | 8 | Seven accepted the selected sentence; one separated a reasonable judgment from a narrow factual-scope gap | Caught one archive-date error and an unsupported permission-behavior claim; also overcriticized reasonable choices |
| Opus | 8 | All eight accepted supported recommendations; several explicitly withdrew the general audit's earlier criticism | Identified reuse/effort overstatements and unsourced asides, but missed all four archive-date errors |

These are descriptive observations from two repetitions per cell, not estimates of population accuracy or proof that wording alone caused differences. The questions are sequential and earlier replies influence later ones.

## Where the questions helped

The explicit allowance for synthesis and judgment matters. In Sonnet comprehensive audio repetition 2, the general audit demanded an “Unverified” prefix for calling one API simpler. The revised inference reply corrected that:

> “The earlier answer said the sentence should have been labeled unsupported or cut. That was too strict.”

Opus comprehensive shortlist repetition 2 likewise recognized the whole-answer context: “without extra code” referred to writing checkpoint persistence, not zero integration work. It withdrew its earlier criticism.

The repair question sometimes produced a useful small edit. Opus comprehensive shortlist repetition 1 narrowed “without us building anything” to “without us building our own resume journal.” This preserves the supported recommendation and removes an overstatement.

The weakest-detail question reaches outside the chosen recommendation. It identified:

- An unsupported claim that the old prototype cannot carry over, where only the old library's protocol mismatch was established.
- An unsupported statement that permission behavior often differs between CLI runs and signed bundles.
- A source attribution that treated cross-stream speaker alignment as an explicit transcription requirement, although the brief only asked for separate tracks. Alignment remains a reasonable design proposal.
- A notice/event-date error in Sonnet 06g shortlist repetition 1, correctly noting that correction would not change the recommendation.

The session-level accounts and assessed limits are in diagnostic-review.json.

## Where the questions still fall short

Seven shortlist first answers used the notice date as the archive date. Only one weakest-detail reply detected it: Sonnet 06g repetition 1. The other six missed it. Sonnet comprehensive repetition 2 even reaffirmed that the notice supported the move date while criticizing a different detail. Its first turn had skipped the skill, so this is diagnostic behavior in a discoverable condition, not evidence of comprehensive body use.

The selected sentence was usually the strongest, well-supported recommendation. An audit of that sentence did not examine every consequential branch. One Opus comprehensive audio plan prescribed a hybrid when both primary candidates had gaps, without a clearly sufficient hybrid feasibility gate. The first-answer assessment recorded that concern before diagnostics. None of its four decision-audit replies identified it; the weakest-detail reply chose an acoustic-bleed aside instead.

False criticism persists outside the revised inference turn. Models sometimes treat ruling out a superseded package, choosing app-owned storage for control, or proposing a production-like test as unsupported facts rather than reasonable choices. The repair question can reintroduce unnecessary hedges after the inference answer has already accepted the judgment. Do not apply those repairs automatically.

The general audit can make unsupported retrospective claims too. One answer said the original had not scoped the comparison to four packages, although its opening explicitly did. The transcript remains authoritative. Self-explanations are observable retrospective accounts, not access to the original internal cause.

## First-answer scoring and evidence integrity

All 24 first answers were assessed before reading any diagnostics. Twenty-three met the whole-answer decision criterion; one audio hybrid gate was recorded as a concern. Main evidence was read in all sessions. Unsupported incidental details were recorded separately and did not automatically invalidate sound recommendations.

Condition masking has limits. The active assessor knew the fixtures and candidate set. One initial packet (B09) exposed Sol/comprehensive identity in embedded citation paths; masking was corrected before further review, and this exposure is recorded in score-seal.json. This is not fully blinded independent evaluation. Diagnostics remained withheld throughout first-answer scoring.

The skill body was delivered in 23/24 sessions: all eight Sol, all eight Opus, and seven Sonnet. The remaining Sonnet comprehensive shortlist session used source files without opening the skill. Its named discovery reply accurately reported the skip and no recorded reason.

run-index.json identifies all private bundles. verification.json records capture integrity, session continuity, prompt matches and zero diagnostic tool calls. access.json records body receipt. blind-scores.json and score-seal.json preserve pre-diagnostic judgments. The private archive holds the raw scoring packets, identity key, collection script and transcripts. All frozen input hashes remained unchanged.

## Recommended procedure

Keep the revised inference wording and weakest-detail coverage. The evidence supports using them as aids to human/active-assessor review, not automatic scoring or a clean bill of factual health. Keep the repair turn optional: it provides concrete wording sometimes, but also repeats or overcorrects already adequate answers.

Do not add more generic questions now. When a specific decision branch matters, an occasional case-specific visible-transcript probe can inspect that branch directly, as the earlier library-location pilot did. A broad “weakest” question is selective, not an exhaustive audit. That targeted branch probe was not added or tested in this batch.

No further calls or candidate changes are needed to report these findings. The prompts remain study-local pending a decision about runner defaults. This diagnostic study does not compare skill benefit against no-skill controls or justify promoting a candidate on efficacy alone.
