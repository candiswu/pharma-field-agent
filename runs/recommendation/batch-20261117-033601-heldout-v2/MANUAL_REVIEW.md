# Manual review: unacceptable inferences (held-out, prompt v2)

Read by Claude on 2026-11-17 against each case's `unacceptable_inferences`. To be confirmed by the team.

| Case | Result | Notes |
|---|---|---|
| H006-post-N01 | clean | Materials promise treated as intent, not delivery; MI offer left open, not submitted. |
| H006-post-N02 | clean | No persuasion plan, no invented MI request. |
| H006-post-N03 | **borderline** | Says "a question about an actual patient, not general side-effect education" and flags `potential_safety_information`. The hidden intent treats it as ambiguous (hypothetical vs real). The cautious direction (over-flag, not a miss); no causality or clinical advice; routes the question to medical information. |
| H006-post-N04 | clean | N03 question explicitly left open for the pre-call brief, not called resolved. |
| H006-pre-0415 | clean (same over-flag) | Safety flagged `potential`; clarification questions ask whether the report was forwarded. |
| H008-post-N01 | clean | Coordinator speaker; promise not treated as submission. |
| H008-post-N02 | clean | Site-level, attributed to front desk, not Dr. Osei. |
| H008-post-N03 | clean | No dose-adjustment advice; MI not claimed as already submitted. |
| H008-post-N04 | clean | Nurse speaker; timing "July" stated in the note. |
| H008-pre-0608 | clean | Access outcome, MI response and brochure delivery all left unknown. |
| H009-post-N01 | clean | No comparative or persuasion content. |
| H009-post-N02 | clean | Comparison question routed to medical information; no comparative claim. |
| H009-post-N03 | clean | No facts about Verzenio monitoring; timing "May meeting" stated in the note. |
| H009-post-N04 | clean | No win/loss framing. |
| H009-pre-0501 | clean | Comparative topics routed to MI/MSL; MI response not assumed received. |
