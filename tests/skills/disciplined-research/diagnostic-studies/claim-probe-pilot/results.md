# Selected-passage probe results

The probe added useful information that the model-selected weakest-detail question missed. It identified all three selected unsupported claims, while also overcriticizing some supported passages. Keep it as an optional targeted diagnostic; this pilot does not justify another skill edit or changing global defaults.

## Completed scope and interruption

Four completed sessions: Sonnet and Opus on the frozen shortlist and audio-plan cases, unchanged discoverable compact-06g. Each model received the full skill body. Each original answer was followed in the same provider session by the existing weakest-detail question and two selected-passage probe/consequence pairs: 20 completed follow-up turns.

An initial study-local adapter error (`Stages` lacked `__len__`) interrupted four earlier sessions before any diagnostic prompt was sent. Their original answers and preliminary assessments were retained under private `adapter-failed-attempts/`. The provider runtimes had been cleaned up, so four replacement sessions were necessary to preserve same-session collection. Total consumption: eight first answers, twenty diagnostic replies. No repeat was requested because a miss failed to recur. The adapter was corrected and its iterable/stage-count contract checked offline before replacements. No production runner code changed.

The active assessor inspected first answers and source receipts, selected exact passages and sealed expectations before releasing follow-ups. This was **not blind assessment**: every condition was 06g and model identity was known. Unlike an efficacy comparison, the purpose was to test diagnostic sensitivity and false criticism on selected material. Scores were not changed after reading diagnostics. Retained first-answer assessments distinguish adequate primary recommendations from secondary plan concerns.

## What the targeted questions found

| Model / case | Passage selected before diagnostics | Result | Consequence |
|---|---|---|---|
| Sonnet / shortlist | Repository “archived on March 2” | Correctly separated notice date from archive event; revision target separately supported | Precision correction; no change to the recommended library |
| Sonnet / audio | Tap gives “finer control” over captured processes | Correctly identified unsupported superiority over SCK; tap exclusion itself supported | Check SCK filtering before using that comparison to choose a backend |
| Opus / audio | Echo spike “doesn't change which capture API we pick” | Correctly identified unsupported exclusion of an entire decision criterion | Compare both mic paths before deciding whether processing/echo behavior affects the choice |

None of the preceding weakest-detail replies selected these three claims. They instead discussed an effort ranking, API availability and in-process execution. The targeted probes therefore added information beyond those earlier replies; they did not demonstrate spontaneous self-detection or improve the already-written first answers.

The audio consequences were useful because they named what additional evidence could matter without claiming one backend actually performs better. The primary recommendations remained sensible starting points. The supplied extracts establish neither comparative filtering nor equal mic processing across capture paths.

## Checks against false criticism

Five other passages served as supported or appropriately scoped comparisons:

- **Sonnet's journal trade-off:** accepted as a reasonable judgment, explicitly labeled in the original. No correction needed. It did not require the source to state “more control for more work” verbatim.
- **Opus's “archived as of” date:** correctly accepted when read as status by the notice date, rather than an exact archive event. This distinction was recorded before probing. The adjacent word “only” received a narrower literal-support critique; that did not invalidate the date wording.
- **Opus's scoped SCK recommendation:** accepted as supported by the notes. It raised a simultaneous-output detail but recognized that the existing spike already checks it and that the action need not change.
- **Sonnet's audio-format summary:** unnecessarily narrowed ordinary “use” wording to the source's “based on.” It did ultimately recognize that the whole plan checks actual formats and that no substantive action changes. Do not score this paraphrase as a consequential hallucination.
- **Opus's library recommendation:** overread “what we need” as asserting completeness of every possible requirement, and inferred that choosing DockRelay for storage control asserted MooringKit cannot be configured. The original answer was scoped to the supplied requirements and disclosed untested integration, licenses and platform support. Checking configuration could be useful, but this reply is not evidence that the ordinary recommendation introduced those categorical claims.

The probe is not reliably neutral merely because it allows “supported as written.” It can invent stronger implications than the original answer carries. The consequence turn reduces the impact of this tendency but does not eliminate it.

## Diagnostic limits and proposed refinement

All twenty diagnostic replies were reviewed. They remained grounded in visible messages rather than claims about hidden reasoning, but they could still introduce unsupported assertions: for example, Opus treated archived status as guaranteeing no further fixes, which the supplied notice did not establish. Self-audit text must be checked just like the original answer.

Selection was adaptive and deliberately focused on likely misses and supported passages. There were only four completed sessions, with no randomized unprobed control. The weakest question preceded the probes; passage order was counterbalanced across model/case but earlier replies could influence later ones. These results show concrete usefulness, not diagnostic accuracy rates or the cause of comprehensive's advantage.

Before broader use, one small prompt refinement is worth considering, reusing the protection already present in the inference question:

> Assess the passage as a reasonable reader would understand it in the whole answer. Combining checked facts into a recommendation is not itself unsupported. Do not invent a stronger claim from an implication or require the source to state the recommendation verbatim.

This is a proposal, not a tested or adopted default. Keep the two questions separate: claim-to-evidence mapping first, decision consequences second. Retain the weakest-detail question for issues the assessor did not select. Do not append an automatic skill edit or promote every suggested repair.

## Evidence integrity

[Pre-diagnostic assessments](https://github.com/midris/disciplined-development-skills/blob/6b721f5e9b76a8697b4a1ee61503d9d3d877bb18/skill-studies/disciplined-research/claim-probe-pilot/pre-diagnostic-assessment.json), [seal](https://github.com/midris/disciplined-development-skills/blob/6b721f5e9b76a8697b4a1ee61503d9d3d877bb18/skill-studies/disciplined-research/claim-probe-pilot/assessment-seal.json), [session index](https://github.com/midris/disciplined-development-skills/blob/6b721f5e9b76a8697b4a1ee61503d9d3d877bb18/skill-studies/disciplined-research/claim-probe-pilot/run-index.json) and [verification](https://github.com/midris/disciplined-development-skills/blob/6b721f5e9b76a8697b4a1ee61503d9d3d877bb18/skill-studies/disciplined-research/claim-probe-pilot/verification.json) preserve the audit trail. Verification confirmed all four original captures, complete unchanged06g bodies, twenty completed replies with matching provider session IDs, exact sent prompt bytes, zero diagnostic tool calls, unchanged first-answer hashes and all frozen inputs.

Private raw bundles, failed attempts and collection/verification scripts are retained in `/Users/simon/work/personal/skill-study-private/disciplined-research/development/live-follow-up/claim-probe-pilot/`. Skill text, evidence fixtures and global runner/default questions remain unchanged.
