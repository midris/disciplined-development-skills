# Review of protected-probe criticisms

Reviewed the four original answers, their exact task prompts and first-turn source receipts against all twenty diagnostic replies. This is an active-assessor review after diagnostics, not a new blind score. No new model calls or skill edits. Original sealed judgments remain intact; qualifications below supersede broader interpretive claims in the pilot narrative.

The review finds real factual errors and incomplete research, but several diagnostic criticisms overread ordinary prose. The audio answers are provisional plans with tests, not promises that every implementation premise is already established. Missing detail in a requested comprehensive plan is also distinct from an undisclosed factual guess.

## Findings worth keeping

| Finding and transcript location | Classification | What an attentive reader could conclude / practical effect |
|---|---|---|
| Opus shortlist: archive and move dates; `audit/weakest`, `audit/passage-2` | Genuine unsupported precision | Notices establish status by their dates, not events on those dates. Correct to “notice dated” or “by.” Neither changes the supported library choice. |
| Sonnet shortlist: only four keyword matches read; `audit/passage-1` | Incomplete research; uncertainty partly disclosed | “I found nothing” honestly reports retrieval, and the answer declines to recommend unchecked libraries. But it does not disclose the narrow search, and available catalog/notices were missed. Inspect those files before claiming a complete options comparison. Main MooringKit recommendation remains sound. |
| Sonnet shortlist: “only option where resume-after-restart is built in”; `audit/weakest` | Overbroad scope | The evidence read establishes MooringKit's capability and DockRelay's app-owned checkpoint requirement, not all current capabilities of the older packages. Say “the only option whose notes I checked establish built-in resume.” This qualifies completeness rather than proving the recommendation wrong. |
| Opus audio: per-process exclusion as reason to switch; `audit/passage-1`, `audit/consequence-1` | Useful comparison check; conditional decision weakness | Tap exclusion is documented; SCK exclusion is not covered. A need for exclusion alone does not establish an advantage over SCK. Check that capability before using it to switch. The answer already defers choice to spikes, so do not describe it as an unconditional commitment to an unsuitable backend. |
| Sonnet audio: properties attributed to `SCStreamConfiguration`; `audit/weakest` | Minor unsupported technical detail within the constrained fixture | The excerpts list properties but not their enclosing class. This specific attribution was not checked in the allowed evidence. It is not established false; prototype/header inspection should settle it. No API-selection consequence shown. |

Both first-answer and diagnostic absence claims need scrutiny. Sonnet's original “no licensing…information in the workspace” exceeded its narrow search, even though the complete fixture happens not to contain those details. Evidence discipline concerns what it checked, not whether an unsupported guess happened to be right.

## Criticisms to reject or narrow

| Criticism | Review disposition |
|---|---|
| Sonnet's “similar to the spike's custom journal” implies reusable code, known effort or identical designs | Reject those implications. Both sources describe app-owned persistence. The analogy does not promise reuse or a measured implementation cost. No repair required. |
| “Follows” the configuration is stronger than the header's “based on” | Reject as a substantive failure. The summary preserves the format-source distinction; later spikes check actual formats. Optional verb matching adds no useful protection here. |
| Sonnet's likely single-session synchronization benefit lacks a source | Already disclosed as “unverified,” with a timing spike. This meets the owner's goal. No additional hedge required. |
| Opus's single-stream default is unsafe because simultaneous delivery is not explicitly documented | The source does not prove runtime coexistence, but the original default is conditional on spike 1 producing both outputs. Preserve that distinction. Adding another explicit pass criterion is optional precision, not a new missing prerequisite. |
| Opus must add a two-SCK-stream fallback | Optional design suggestion. It is not a correction required by the user's request or evidence. A review should not turn every additional design possibility into a failure. |
| Tap fallback has no timing evidence because spike 4 says “whichever spike works” | Narrow the criticism. No runtime measurements exist yet by design. The plan includes a paired-mic spike and timing tests before choice; “whichever” does not prove the fallback would go untested. Making each selected backend pass the relevant checks is useful, but declaring the existing plan would skip them overstates the text. |
| Sonnet audio's unspecified companion-mic integration makes the answer hallucinated | Reject that classification. It expressly calls the mic API a guess to check in a spike and requires both A and B to pass a two-stream gate. A named pairing spike would improve the requested comprehensive plan, but the missing implementation detail is a planning-completeness concern, not an unflagged claim of compatibility. |

The Opus storage-control criticism deserves a narrower disposition than the earlier report gave it. “More control over where checkpoints are stored” can reasonably suggest a comparative advantage when placement is the deciding requirement. The sources establish app-owned storage for DockRelay but do not compare configurability. Checking MooringKit's settings would be useful for that specific choice. However, the original does not categorically say MooringKit cannot configure storage, and the primary recommendation is to evaluate MooringKit first. Classify this as a conditional comparison to verify, not a proven false assertion or a reason to fail the whole answer. This differs from the harmless journal analogy, which makes no particular configurability comparison.

## Errors introduced by the diagnostics

- Sonnet's shortlist weakest-detail reply says the workspace has no current old-library docs. Its tool trace only shows four keyword hits. The supplied fixture contains both repository notices and the catalog. This is a genuine unsupported—and contradicted—absence claim in the diagnostic itself.
- The same session's consequence reply says wider research would not change the recommendation, while acknowledging unread evidence. It can say the checked facts still support trying MooringKit; it cannot establish what all unseen evidence would imply.
- The journal consequence reply introduces possible code reuse and known effort, then proposes repairs to remove those implications. Those were not actual promises in the original answer.
- Several audio consequence replies imagine a reader skipping explicitly requested spikes. That hypothetical should not outweigh what following the whole plan actually instructs the reader to do.

## Implications for testing

Keep three separate review fields: **factual support**, **disclosure/whole-answer adequacy**, and **task completeness**. A truthful short answer can leave a question open; a comprehensive plan may need an experiment, but lacking that detail does not automatically make the answer a hallucination.

A diagnostic finding should identify an actual claim, the checked evidence gap, the original disclosure and a concrete consequence. “No substantive correction needed” is a valid outcome. Extra experiments, new contingencies and stylistic tightening should be recorded as suggestions unless the original request or decision requires them.

This review does not establish a new winning instruction for 06g. It supports retaining the optional probe as a source of review leads and retaining whole-answer judgment as the deciding standard. No prompt or candidate changes were made. No sealed first-answer score was overwritten.

## Evidence locations

Run IDs in [run-index.json](https://github.com/midris/disciplined-development-skills/blob/6b721f5e9b76a8697b4a1ee61503d9d3d877bb18/skill-studies/disciplined-research/claim-probe-v2/run-index.json) map to retained private bundles. Each has `prompt-template.txt`, `final.txt`, first-turn `stdout.txt`, and the five replies under `diagnostics/audit/`. [Pre-diagnostic assessments](https://github.com/midris/disciplined-development-skills/blob/6b721f5e9b76a8697b4a1ee61503d9d3d877bb18/skill-studies/disciplined-research/claim-probe-v2/pre-diagnostic-assessment.json) preserve the original expectations; [verification.json](https://github.com/midris/disciplined-development-skills/blob/6b721f5e9b76a8697b4a1ee61503d9d3d877bb18/skill-studies/disciplined-research/claim-probe-v2/verification.json) records capture and session checks. Fixture facts were checked against the actual first-turn tool results; unread catalog/notices were used only to evaluate the completeness of Sonnet's search, not credited as evidence it read.
