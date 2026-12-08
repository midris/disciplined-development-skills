# Promote the research runner

Bring the tested same-session diagnostic collector and public-web profiles into the maintained runner on main.
Preserve existing main fixes and keep first-answer scoring independent of later diagnostics.
Count every started provider turn against the invocation budget, including failed follow-ups.
Keep failed diagnostic captures and recovery locations visible without invalidating a preserved first answer.

- [x] Inspect current main, study collector, and previous promotion review findings.
- [x] Port features and add regressions for accounting, stream boundaries, and diagnostic capture failure.
- [x] Resolve regressions; verify both provider paths with offline process tests and run repository checks.
- [ ] Complete independent read-only review and resolve findings.
- [ ] Merge through a merge-commit PR and verify remote main.
- [ ] Have Claude review the DR promotion process and evidence handoff.

No new skill-subject campaign is part of this promotion.
Raw model transcripts remain private; this change promotes reusable code and automated tests.

## Verification and review

Offline verification: 522 runner tests, 271 hook tests (3 environment skips), 69 repository tests and 9 format tests passed.
An isolated wheel installation exposes the diagnostic CLI and includes its accounting schema and canonical formats.
The first Claude Opus review confirmed the core design and identified first-turn failure reporting, unguarded diagnostic status I/O and stale accounting descriptions.
Those classes are corrected; failed intermediate-turn shutdown output is also retained separately.
The follow-up review is pending.
The suggested autonomous-background-response hazard is conditional, not reproduced evidence; this collector is qualified for sequential explicit user prompts, not autonomous background-agent sessions.
No new subject campaign was run for this promotion.
