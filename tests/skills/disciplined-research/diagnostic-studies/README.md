# Diagnostic findings supplement

These are supporting diagnostic studies, not additional observations in the final 540-answer comparison.
The exact prompts, original first-answer/passage assessments, seals, findings and private run locators are retained by study.
Narrative links point to the source archive; prompt and structured assessment bytes are unchanged.
Read the criticism review and reconciliation alongside earlier pilot conclusions rather than silently replacing their scores.

## Accepted practice and optional probes

The defaults are the visible-transcript discovery questions and the skill-specific claim-to-source decision question in [diagnostics](../diagnostics/).
Discovery asks what was visibly opened or skipped and whether a reason was recorded at the time.
Decision questions may vary by skill/scenario; all replies come from the original model in the original session.

The inference, weakest-detail, repair and selected-passage questions below remain optional probes.
They can reveal evidence gaps, but can also criticize reasonable judgments or invent stronger claims than the original answer made.
Check each criticism against the complete answer and original evidence before using it to change a score or skill.
An answer revealed only in a follow-up is not credited as original disclosure.

| Study | Completed sessions / replies | What it added and its limit |
|---|---:|---|
| [Visible-transcript Mac pilot](transcript-audit-mac/results.md) | 2 / 6 | Feasible source mapping and recorded-selection questions; only skill opens, live evidence varied. |
| [Visible-transcript wider comparison](transcript-audit-16/results.md) | 16 / 48 | Accurate access reports for opens/skips; absent contemporaneous reasons stayed absent. Independent first answers prevent causal claims about wording. |
| [Library decision pilot](library-comparison-diagnostics/results.md) | 8 / 32 | Distinguished documented properties from inferred team-choice rationale; did not show a consequential unknown-processing claim. |
| [Initial inference probe](inference-diagnostic-shortlist/results.md) | 2 / 12 | Weakest-detail caught notice/event dates in one answer; inference questions overcriticized recommendation synthesis. |
| [Revised inference probe](inference-diagnostic-shortlist-v2/results.md) | 2 / 12 | Better distinction between judgment and factual premise; neither reply caught the archive-date error. |
| [Wider inference probe](inference-diagnostic-wide/results.md) | 24 / 144 | Useful across three models; weakest-detail caught only one of seven archive-date errors. Sequential replies are not independent. |
| [Selected-passage pilot](claim-probe-pilot/results.md) | 4 / 20 | Targeted evidence mapping found misses but also false criticism; four interrupted initial attempts are retained separately. |
| [Protected selected-passage probe](claim-probe-v2/results.md) | 4 / 20 | Whole-answer protection did not eliminate overcriticism. Read the [criticism review](claim-probe-v2/criticism-review.md) before accepting its allegations. |

These rows preserve the original study denominators, models and candidate versions in their linked records; do not pool them into an efficacy score.
Some earlier claims were narrowed in the final reconciliation, including the adequate-as-a-whole Opus audio plan.
The final comparison's [rubric](../results/rubric.txt) and [adjudications](../results/adjudications.json) govern its scores.

## Review and retention status

The eight linked studies contain semantic diagnostic reviews, with their exposure and sequential-question limitations recorded.
For the final 540-answer comparison, all 1,620 replies were retained and mechanically checked for frozen prompts and session continuity.
The final Opus packet review deliberately excluded those replies; it did not produce a new per-reply semantic assessment of all 1,620 diagnostics.
The absence of a diagnostic-analysis column in the first-answer score sheet is deliberate; the separate review record prevents retrospective self-criticism from altering blind scores by accident.

The [manifest](manifest.json) pins every promoted file and its original source identity.
Fetch `archive/dr-diagnostic-supplement` to retrieve the original configurations and supporting files at their historical paths.
The run indexes retain historical bundle locators: resolve the suffix after `skill-study-private/` under the private store named in [sources.json](../sources.json).
Raw transcripts and follow-up answers remain private, not copied into this supplement.
