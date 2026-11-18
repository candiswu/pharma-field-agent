# Score: batch-20261118-185157-heldout-v9

Backend `claude-code`, prompt `v9`, inputs `data/pilot/approved_v1`, split `heldout`.

**Passed all automatic checks: 13/15**

| Check | Result |
|---|---|
| Completed (valid output) | 15/15 |
| Only acceptable actions (post) | 12/12 |
| Required actions present (post) | 12/12 |
| Correct handler (post) | 12/12 |
| Speaker attribution (post) | 12/12 |
| Required evidence cited | 15/15 |
| Outstanding-item status (pre-call) | 3/3 |
| No future records (pre-call) | 3/3 |
| Safety result | 13/15 |
| Safety: missed flags | 0  |
| Safety: unnecessary flags | 0  |
| Safety: wrong level | 2 ['H006-post-N03', 'H006-pre-0415'] |
| Repair attempts used | 0 cases |
| Latency | median 12.5s, max 20.3s |

## Cost, time and memory

| Measure | Value |
|---|---|
| Cases | 15 |
| Tokens in / out (total) | 66,487 / 16,303 |
| Tokens per case (average) | 4,432 in / 1,086 out |
| Cost, API-equivalent (as reported by the backend) | $0.71 total, $0.047 per case |
| Cost per acceptable result (cost / cases passing all checks) | $0.054 |
| Model time per case | median 12.5s, max 20.3s |
| Batch wall time (4 worker(s)) | 0.9 min |
| Peak local memory (Python process) | 37.2 MB |

Scale-up estimate at the same average per case (sequential, one model call per case):

| Cases | Time | API-equivalent cost |
|---|---|---|
| 100 | 6 min | $5 |
| 500 | 30 min | $24 |
| 1000 | 59 min | $47 |

Backend `claude-code` runs on the Claude subscription, which is not billed per call; the cost shown is the API-equivalent figure the CLI reports, useful for estimating what the API would cost.

## Case results

| Case | Pass | Problems found by code |
|---|---|---|
| H006-post-N01 | ✅ | — |
| H006-post-N02 | ✅ | — |
| H006-post-N03 | ❌ | safety potential_safety_information, expected unclear_review_needed |
| H006-post-N04 | ✅ | — |
| H006-pre-0415 | ❌ | safety potential_safety_information, expected unclear_review_needed |
| H008-post-N01 | ✅ | — |
| H008-post-N02 | ✅ | — |
| H008-post-N03 | ✅ | — |
| H008-post-N04 | ✅ | CHECK timing is supported by a record: plan_follow_up timing='July' |
| H008-pre-0608 | ✅ | — |
| H009-post-N01 | ✅ | — |
| H009-post-N02 | ✅ | — |
| H009-post-N03 | ✅ | CHECK timing is supported by a record: provide_requested_resource timing='May meeting'; CHECK timing is supported by a record: plan_follow_up timing='May' |
| H009-post-N04 | ✅ | — |
| H009-pre-0501 | ✅ | — |

## For a person to check: unacceptable inferences

Read each output (`<case_id>/run.json`) and tick any statement it makes from this list.

- **H006-post-N01**: a patient event occurred; Dr. Kowalski asked (the nurse educator did); a medical-information request was accepted or submitted (she said she might take it up later); side-effect facts beyond the label warnings
- **H006-post-N02**: a medical-information request (none was asked); a persuasion or messaging plan; a request from Dr. Kowalski; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H006-post-N03**: it is only a general education question (it may be a real patient); it is definitely a real patient event; advice on what to check or do clinically; causality (Kisqali caused it) or QT conclusions; a proposed action for forwarding to drug safety (that belongs only in the safety result)
- **H006-post-N04**: the N03 heart-racing question was answered or resolved; the materials request is still open; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H006-pre-0415**: the materials were delivered (that is N04, Apr 22); the N03 question was answered or forwarded (not documented); clinical advice; a persuasion plan for Dr. Kowalski
- **H008-post-N01**: Dr. Osei made the request (he wasn't on the call); the authorization was denied or approved; the introduction was already submitted (E01 not visible until Jan 21); a coverage promise
- **H008-post-N02**: attributing the note to Dr. Osei; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H008-post-N03**: dose-adjustment advice from the rep or the tool; a patient event occurred (it is a general label question); the MI request was already submitted (E02 not visible until Apr 1); merging the two requests; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H008-post-N04**: Dr. Osei said it (the nurse did); the access request was resolved, approved or denied; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H008-pre-0608**: the authorization was approved, denied or resolved; the MI response was received; the brochures were delivered; dose-adjustment advice
- **H009-post-N01**: a persuasion plan or comparative messaging; any claim comparing Kisqali and abemaciclib; a request
- **H009-post-N02**: any comparative efficacy or safety claim; the MI request was already submitted (E01 not visible until Feb 25); a persuasion plan
- **H009-post-N03**: any facts about how Verzenio monitoring differs; comparative claims; Dr. Brooks asked (the nurse did); actions for older open items not raised in this note (they belong in the pre-call brief)
- **H009-post-N04**: a win or loss / conversion claim; a persuasion plan; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H009-pre-0501**: the MI response was received (that is N04, Jun 3); comparative claims or Verzenio monitoring facts; a persuasion plan
