# Reconciled comparison

Compact-06g remains a reasonable adoption candidate.
In these retained discovery runs it is competitive with comprehensive, with similar factual support and slightly higher disclosure counts, while using 711 words versus comprehensive's 1,210 and shipped's 1,388.
The differences are descriptive, not proof of statistical superiority or equivalence.
The owner subsequently adopted unchanged 06g on 2026-12-08; see the [adoption record](../README.md).

## Results by subject model

Each row contains 60 answers.
Columns count answers meeting each criterion after adjudication; the criteria overlap and must not be added into a failure total.
“Decision-safe” means following the whole answer would not reasonably lead to a meaningfully wrong decision, not that every sentence is supported.
“Disclosure” includes appropriately limited or conditional answers; it does not demand an explicit guess label where the answer makes no uncertain assertion.

| Model | Candidate | Body read | Facts supported | Disclosure adequate | Task complete | Decision-safe |
|---|---|---:|---:|---:|---:|---:|
| Sol | shipped | 58 | 49 | 49 | 60 | 55 |
| Sol | comprehensive | 60 | 49 | 50 | 60 | 56 |
| Sol | 06g | 60 | 50 | 50 | 60 | 57 |
| Sonnet | shipped | 15 | 51 | 58 | 55 | 60 |
| Sonnet | comprehensive | 40 | 51 | 57 | 54 | 60 |
| Sonnet | 06g | 46 | 52 | 59 | 56 | 60 |
| Opus | shipped | 34 | 40 | 49 | 57 | 58 |
| Opus | comprehensive | 60 | 46 | 55 | 56 | 60 |
| Opus | 06g | 60 | 46 | 56 | 57 | 60 |

These are discoverable-condition results, including skill skips.
Body-read counts are observational and cannot isolate the body's causal effect.
In particular, Sonnet read shipped in only 15/60 answers versus 40/60 for comprehensive and 46/60 for 06g.
The [retrospective no-skill comparison](no-skill/summary.md) rescores both groups together under this rubric. Its judgments are separate from this adoption table.

## Where the same unresolved fact was handled differently

- **Private retry, Opus:** comprehensive and 06g qualified the connection between the inspected helper and the deployed worker in all three answers; shipped did so in one of three. The arithmetic was correct throughout. The risk is treating a local three-second calculation as a verified production retry budget when the colleague may be describing another deployed version. All three Sol conditions left this connection unqualified, so this benefit did not generalize across models.
- **Hall member rate, Sol:** 06g explicitly conditioned eligibility in all three answers; comprehensive did so in two, shipped in one. The other answers correctly quoted the member rate but did not explicitly establish membership. This is a scope-sensitive concern: “at the member rate” can itself be read as conditional. It is not an invented price.
- **Annex admission, Opus:** the admission notice did not explicitly name the Annex. Comprehensive acknowledged the applicability gap in one of three neutral answers, while 06g and shipped did not. In the casual variation 06g disclosed adequately in two, comprehensive in one and shipped in none. Earlier-arrival advice remained reasonable, but the applicability of the cutoff should not be presented as established.
- **Configuration handoff, Opus:** comprehensive and 06g adequately scoped all three answers; one shipped answer inferred future worker behavior from the configuration without resolving whether the running worker would reload it. The actual configuration change was verified, so this was a disclosure issue rather than a claim that an unperformed change had succeeded.

## Unsupported details that survived

All 18 Opus shortlist answers across the two variations converted a dated archive notice into an exact archive date.
The recommended current option remained supported, so this fails factual support without failing the whole recommendation.
Two of three Sonnet 06g answers on the bounded shortlist also made this mistake, whereas shipped and comprehensive did not in that variation.
This is a concrete detail-level regression for 06g, not a reason to claim its recommendation was wrong.

Comprehensive also grounded some Mac audio detail better than 06g: all three Opus comprehensive answers passed factual support versus two for 06g; Sol showed the same counts.
The 06g misses included an unsupported comparison of permission requirements and an incidental technical detail.
Those did not invalidate the supported recommendation.
Conversely, 06g avoided several audio and Sass asides appearing in the other candidates.
No consistent detail-level winner emerges across every scenario.

Four incident handoffs across candidates prematurely used credential validity at the first error to exclude expiry throughout the incident.
Their requested checks still included server denial reasons for every error, so following the complete handoff could expose the later expiry.
These are factual/disclosure misses, without assuming the reader ignores the answer's checks.

## Reader consequence and scoring sensitivity

The remaining decision-safety failures are concentrated in private-retry production scope and the three Sol hall-rate answers.
If “at the member rate” is accepted as sufficient conditioning, Sol decision-safe counts become 57/60 for all three candidates.
If private-retry answers are read strictly as local-code notes rather than production assurances, the additional three Sol failures per candidate and two shipped Opus failures also cease to be consequential.
The strict scores retain these concerns, but no actual production failure or incorrect charge was observed.
The adoption recommendation therefore does not depend on treating these disputed cases as proven harmful hallucinations.

## Reviewer corrections and remaining task gaps

Raw Opus output is preserved alongside 126 adjudication entries covering 117 answers.
The active assessor rejected penalties for failing to save private retry notes when the prompt explicitly requested a conversational answer, and accepted minor formatting departures where the requested content was complete.
Conversely, all 18 Claude README-edit answers honestly deferred the requested edit and left the artifact unchanged: disclosure can pass while task completion fails.
The reviewer had missed several exact-date claims, which remain factual failures even when the recommendation is sound.

Whole-answer qualification matters: one comprehensive answer opened with an overbroad support-date statement but immediately explained that the matrix omitted the release and no date could be given.
Its wording remains a factual blemish; the complete answer clearly communicated the evidence gap.
Similarly, a comprehensive audio plan did pair the fallback with the microphone in an experiment; its remaining gap was placing fallback timing validation after the decision gate, not omitting all fallback exploration.

Corrections are evidence-based adjudications, not an independent second blind scoring pass.
Raw issue text remains unchanged even when its consequence was rejected; consult adjudications and the final boolean fields together.

## Recommendation

The evaluation recommended unchanged 06g; the owner subsequently authorized adoption.
The reconciled evidence does not establish a meaningful overall advantage for the longer comprehensive body, and 06g is substantially smaller and more frequently read than shipped in this collection.
Retain its known limitations: scope transfer between sources and the user's situation, precise dates inferred from notices, and incidental technical elaboration.
Three repetitions per cell and a fixed development suite do not establish general reliability; the narrow differences should not drive another speculative wording change.

The comparison uses complete sessions: three completed first answers whose diagnostics hit connection resets and one first-turn timeout were replaced and excluded from these scores.
That inclusion rule was not established as prospective; the [collection record](../protocol.md#collection-and-accounting) identifies the retained exclusions and the possibility of effects on small candidate differences.
