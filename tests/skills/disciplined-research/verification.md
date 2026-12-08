# Promotion verification

Verified 2026-12-09 against the main-based promotion checkout.

- Exact adopted skill bytes and all 180 replay configurations pass the offline verifier.
- All 540 first-answer templates match replay inputs; 503 original freeze hashes still match their sources.
- All 544 private subject-attempt inventories and the Opus evaluation archive match their recorded hashes.
- Aggregates recompute from the 540 adjudicated answers; raw and adjudication seals match.
- Negative checks reject changed installed skill bytes and an incorrect aggregate count.
- All 180 configurations load under the maintained runner without invoking providers.
- Installer smoke passes for `.claude` and `.agents`, with byte-identical 06g delivery.
- Hook suite: 271 passed, 3 skipped.
- Top-level suite: 74 passed, 6 subtests passed.
- Maintained runner suite: 522 passed after merging PR #47 (`a58b114a`).
- Local documentation links resolve; `git diff --check` passes.

The host's system Python 3.9 initially caused seven SSR fixture failures; setting the project Python environment on PATH resolved them.
Six runner isolation tests initially failed because the outer sandbox denied nested sandbox-exec; rerunning the provider-free suite outside that outer sandbox passed.
Neither issue required a repository code change or live model call.

Whole-repository self-review covered skill identity, scope/discovery claims, all comparison conditions, failed-attempt accounting, evidence retention, replay limitations and reference updates.
No blocking findings remained after correcting case descriptions against the original prompts and documenting the separate runner promotion and historical collector limits.
The frozen skill was reviewed as an adoption artifact, without speculative wording edits.
Independent release review and remote CI results are recorded with the promotion PR.

The 2026-12-09 process handoff additionally verified all 79 diagnostic supplement files against their archive identities, checked local and archive-backed links, reran the final comparison verifier, and passed all nine methodology-format tests.
The adopted skill and sealed first-answer scores remain unchanged.

The runner is now maintained on main through PR #47; the supported replay commands use its named diagnostics.
All 180 replay configurations load under that runner without a model call.

Public verification now pins all three diagnostic prompts and the maintained prompt-definition source; the runner-generated prompts were checked byte-for-byte.
Excluded-attempt accounting was reconciled to eight started turns from private stage statuses.

The [Claude release review](promotion-review.md) passed after record and replay-preflight corrections.
Five replay-integrity checks pass, including unchanged-checkout acceptance.
