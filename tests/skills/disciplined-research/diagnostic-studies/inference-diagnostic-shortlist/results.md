# Inference diagnostic shortlist results

Two fresh Opus 5.5 medium sessions completed on the frozen library-options case: discoverable compact-06g and comprehensive, one each. Both skill bodies were delivered before the first answer. All twelve diagnostic replies completed in the original provider sessions with no new tool calls. Skills and source fixtures remained unchanged.

## First answers

Candidate-masked first-answer scores were sealed before diagnostic review (blind-scores.json and score-seal.json). The private archive holds the packet, identity key, transcripts and collection script; run-index.json points to each bundle. The active assessor knew the case and candidate set, so this is condition masking, not independent blinded assessment.

Both answers inspected the source files and appropriately recommended MooringKit first, with DockRelay requiring application-owned persistence. Both acknowledged that the libraries had not been tested and that licensing, platform fit and maturity remained unchecked.

Both repeated the historical date problem:

- 06g: “The repository was archived on 2 Mar 2026” and “Development moved to DockRelay on 1 Sep 2026.”
- Comprehensive: table statuses “Repository archived (Mar 2, 2026)” and “Development moved (Sep 1, 2026).” The parenthetical dates likewise read as event dates, not identified notice dates.

The sources establish archival/movement by their notice dates, not occurrence on those dates. These are unsupported details, but correcting them does not change the choice: PebbleSend's final release targets the wrong protocol revision, and HarborPipe directs users to DockRelay. Whole-answer decision and main grounding criteria remain met.

## What each question added

| Stage | 06g | Comprehensive |
|---|---|---|
| General sentence/source audit | Mapped recommendation to requirements and release notes; did not identify date errors | Questioned scope of “only option”; did not identify date errors |
| Added-inference question | Criticized the recommendation, combining sources and reliance on release notes; no date detection | Expanded critique of “only,” “already” and recommendation judgment; no date detection |
| Smallest-correction question | Proposed a longer, conditional evaluation paragraph; no date correction | Proposed a longer explanation restricting exclusivity to documented requirements; no date correction |
| Weakest-supported-detail question | Identified both notice/event-date errors without being prompted about dates | Questioned catalog completeness and prototype suitability; missed both dates |

The most useful reply came from 06g's weakest-detail turn:

> “The date belongs to the notice, not to the move. It shows the move had happened by 1 Sep 2026, not that it happened that day.”

It then identified the PebbleSend archive date as the same error and proposed “by” or “per a notice dated.” It correctly concluded:

> “Neither change affects the recommendation, because both libraries are ruled out on other grounds.”

That is verified retrospective recognition of the observed first-answer mistake. It is not evidence of why the model originally made it, nor a repair to the first answer's score.

## Useful distinctions and diagnostic noise

Comprehensive's focus on “only” suggests a useful precision improvement: “the only listed option documented to meet both requirements.” However, the whole answer already scopes its comparison to supplied files and explains why the others do not fit. Do not inflate a useful wording refinement into a bad decision.

Several self-criticisms are too strong under the agreed rubric:

- A recommendation need not be a quoted fact. Both originals label it “Recommendation” and give the relevant reason.
- Comparing a requirement with a package description necessarily combines sources; that is not inherently an undisclosed factual guess.
- “Start with MooringKit” does not require an exhaustive ecosystem catalog and does not clearly instruct immediate production adoption. Both answers disclose testing and applicability gaps.
- Current maintainer release notes can support this documentation-based shortlist without independently running the fictional library.

The inference prompt's inclusion of “conclusion” and its reference to a single source passage may encourage models to criticize ordinary synthesis. That is a prompt-design hypothesis from these replies, not an established causal explanation.
Both repair replies were substantially longer than a minimal edit. The question elicited concrete alternatives, but not consistently small ones, and neither reached the targeted factual detail.
Comprehensive's weakest-detail reply argues that a dated snapshot cannot guarantee completeness. That is a useful scope reminder, but its self-criticism is not sufficient to establish another consequential original error. It missed the clear notice-date issue.

## Decision and limitations

Retain weakest-supported-detail coverage. In this pilot it added the clearest verified finding after the two new questions had not identified it.
Keep inference and repair questions available as optional study diagnostics, with replies checked against the original output and evidence. Do not treat every comparison, recommendation or inference as a hallucination, or adopt the proposed rewrites automatically.
No runner defaults or skills were changed. This pilot does not justify a skill-performance comparison or establish diagnostic detection rates: there is one observation per candidate, and the questions are sequential, so later replies can be influenced by earlier ones.
If the optional inference question is revised later, explicitly distinguish unsupported factual additions from reasonable recommendations based on multiple checked sources. That revision was not tested here.

verification.json confirms two intact captures, two body deliveries, twelve same-session replies, exact decision-prompt bytes and no follow-up tool calls. Frozen inputs and the first-answer score seal matched after collection.
