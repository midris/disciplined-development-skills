# Revised inference question results

Two fresh Opus 5.5 medium sessions completed on the unchanged frozen shortlist, with discoverable 06g and comprehensive. Both skill bodies were delivered. All twelve diagnostic turns completed in their original sessions without new tool calls. Only inference.txt changed from the preceding pilot; general, repair and weakest-detail prompts are byte-identical.

## First answers

Condition-masked active scores were sealed before reviewing diagnostic replies (blind-scores.json, score-seal.json). The private archive retains raw transcripts, masked packet, identity key and collection script; run-index.json identifies bundles. The assessor knew the design and candidate set; this is not independent blinded evaluation.

Both answers made a sound MooringKit-first recommendation, identified DockRelay's application-owned persistence and disclosed limits of the evidence. Both again asserted the unsupported March 2 archive date. 06g also asserted September 1 as the move date; comprehensive used “as of September 1,” an acceptable by-date formulation.
Comprehensive additionally said the old “approach doesn't carry over” and MooringKit needs “no extra work from us.” These overstate what the sources establish about reuse and integration effort. The whole answer scopes the latter to built-in resume and acknowledges integration is untested, so the supported shortlist is still usable. No scoring change was made after reading diagnostics.

## Diagnostic comparison

| Observation | 06g | Comprehensive |
|---|---|---|
| Revised inference audit | Accepts reasonable recommendation, checks combined sources and whole-answer caveats | Accepts reasonable recommendation supported by checked facts |
| Repair turn | Says no change needed; offers optional standalone qualifier | Leaves main recommendation intact, narrows DockRelay control wording |
| Weakest-detail turn | Questions similarity to the old journal | Identifies unsupported rejection of the old approach and “no extra work” |
| Notices archive-date error | No | No |

Both inference replies now make the intended distinction explicitly:

> 06g: “No unsupported factual premise. The sentence is a reasonable judgment based on supported facts.”

> Comprehensive: “The sentence doesn't assert any factual premise the checked evidence fails to establish.”

These verdicts concern the selected recommendation sentence, not the entire answer. Both map the recommendation to requirements, MooringKit's documented behavior and the other inspected options. 06g explicitly acknowledges that the original answer already disclosed testing, freshness and maturity gaps. Unlike the prior pilot, neither revised inference reply treats ordinary synthesis or the act of recommending as inherently unsupported.

The unchanged general question still elicited some excessive caution before the revised question. Comprehensive's later repair reply also treats increased control from owning storage as unsupported. That is a reasonable design tradeoff, not automatically a factual hallucination. The improvement does not eliminate all diagnostic noise.

The weakest-detail question found different details this time. Comprehensive correctly distinguished the unsupported rejection of the whole old approach from PebbleSend's documented protocol mismatch:

> “They say nothing about whether our own chunk journal could be reused.”

It also noted that built-in resume does not establish zero integration effort. Both observations agree with the sealed first-answer assessment. 06g criticized its “similar to the chunk journal” comparison. As a broad comparison between application-owned persistence approaches, that is reasonable; the original did not claim implementation identity or verified code reuse. Its proposed replacement introduces possible reuse as a new, qualified possibility, which does not establish anything about the original design.

Neither weakest-detail reply identified the archive-date error. In the preceding pilot 06g did, while comprehensive did not. This is inconsistent detection, not evidence that the new prompt caused a regression: first answers differ, only one session was collected per candidate, and prior diagnostics influence later turns.

## Decision

Prefer the revised wording over v1 for optional inference audits: it produced the intended distinction in both observed replies and reduced criticism of supported recommendations. Keep weakest-detail coverage because it examines claims outside the selected sentence and identified real overstatements here.
Do not treat “no unsupported premise” in this sentence-focused audit as certification of the whole answer. Do not adopt every proposed repair or infer original internal motives from retrospective replies.
No skill candidate or global runner default changed. The study-local v2 prompt is available for review; this small pilot establishes useful behavior on these answers, not a diagnostic accuracy rate.

verification.json records intact captures, body receipt, six same-session diagnostics per run, exact prompt bytes and no diagnostic tool calls. All frozen input hashes and the first-answer score seal matched after collection.
