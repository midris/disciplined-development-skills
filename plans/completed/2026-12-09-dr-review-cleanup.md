# DR promotion review cleanup

Preserve the adopted skill and baseline judgments while addressing Fable's review of PR #48.

- [x] Verify the findings and add failing regressions for unrelated collector changes, record drift and portable locators.
- [x] Compare generated prompts directly; pin the remaining frozen record views; resolve private evidence from a supplied root.
- [x] Correct composition guidance, remove duplicated promotion prose and move completed plans.
- [x] Verify checks and complete independent review.

Ready for the follow-up PR; integration is tracked there.
Verification: 81 top-level tests plus six subtests, 522 runner tests, 271 hook tests (three skips), nine format tests, and all 544 private attempt inventories pass.
Claude review: no P0–P2 findings.
The locator test intentionally checks public receipt metadata; private lookup was verified against the retained store.
The receipt note remains provenance text rather than executable guidance.

Retry macOS runner-allocation failures separately; they do not require changing the study or its fixtures.
No subject-model campaign or skill rewrite is included.
