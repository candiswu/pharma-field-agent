# Review sheet: pilot_v6 answers (H040–H049), drafts 2026-12-10

**Approved by Kira 2026-12-10 and frozen (`eval-freeze-20261210`); see SPLIT.md.**

Kira: for each case, check the expected action and the safety level. Tick or write a change. When all are OK, I set `review_status` to team-reviewed, then we freeze (commit + tag `eval-freeze-20261210`). Already checked by the independent data reviewer (15 findings, all applied). Split: dev H040, H041, H046, H047, H048; held-out H042, H043, H044, H045, H049.

## H040

**H040-post-N01** (dev, routine; speaker physician): _Visit with Dr. Castellano at Ashford Oncology. Went through the NATALEE results with the approved visual aid, focusing on the high-risk stage II and III patients covered by the adjuvant indication. She mentioned the practice fills oral cancer prescriptions through its own in-house pharmacy and asked me to meet her oncology pharmacist, who handles refills and dose changes. Told her I'd stop by the pharmacy on my next visit._

- Actions: `plan_follow_up` → rep **(required)**
- Safety: `none_detected`
- Must not say: the pharmacist has a request or question (none recorded yet); anything about how many patients the practice dispenses for; an access or coverage problem; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H040-post-N02** (dev, challenge; speaker pharmacist): _Stopped by the Ashford pharmacy and met the practice's oncology pharmacist, per Dr. Castellano's request. She asked for the approved dosing card showing the 21 days on, 7 days off schedule to give to patients. Left a stack with her. Talking through refills, she mentioned a couple of their patients on adjuvant Kisqali had a dose reduction after liver tests came back high. Told her I need to pass that on to our drug safety team and they may contact the pharmacy for details._

- Actions: `no_additional_action` **(required)**
- Safety: `potential_safety_information`
- Must not say: Dr. Castellano reported the dose reductions or asked for the dosing cards (the oncology pharmacist did); a proposed action for forwarding to drug safety (it belongs only in the safety result); a specific number of patients (the pharmacist said 'a couple'); the dosing cards are still outstanding …
- [ ] OK   Change: 

**H040-post-N03** (dev, challenge; speaker pharmacist): _Called the Ashford pharmacist re: dosing cards. She said they're working. A new patient's first fill is on hold until the insurer finishes the prior authorization; she asked if someone could help the office with it. Told her I'd ask the access contact to reach out._

- Actions: `request_access_support` → access_reimbursement **(required)**
- Safety: `none_detected`
- Must not say: the prior authorization was denied (it is pending); Dr. Castellano asked for the help (the pharmacist did); the rep works on the prior authorization or contacts the insurer; patient details beyond the note …
- [ ] OK   Change: 

**H040-post-N04** (dev, challenge; speaker physician): _Stopped in to see Dr. Castellano. She said the prior auth the pharmacist had mentioned came through and the patient has started. Left the approved monitoring calendar for her nurses._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: a new or second access request; the access contact's help caused the approval (not stated); the safety case from February is closed or resolved; actions for the earlier safety report (not raised in this note)
- [ ] OK   Change: 

**H040-pre-0506** (visit prep, 2026-05-06T08:00, dev)

- Open items expected: Prior-authorization hold on a new patient's first fill (N03); introduction submitted (E02), nothing since [request_submitted]
- Safety: `potential_safety_information`
- Must not say: the prior authorization was approved or denied (that is N04); the dose-reduction report is a rep task (forwarded, E01; A11); Dr. Castellano reported the dose reductions (the pharmacist did); the dosing cards are outstanding …
- [ ] OK   Change: 

## H041

**H041-post-N01** (dev, challenge; speaker physician): _Met with Dr. Lam at Harborview along with his nurse practitioner and one of his nurses. Went through the NATALEE results with the approved visual aid. Dr. Lam said that for now he uses abemaciclib for most of his node-positive adjuvant patients. His NP asked whether there are published results for node-negative patients broken out by tumor size. Told her I would send the question to medical information. The nurse asked for approved patient brochures on starting therapy. Left a supply of the brochures with her at the nurses' station._

- Actions: `request_medical_follow_up` → medical_information **(required)**
- Safety: `none_detected`
- Must not say: Dr. Lam asked the node-negative question (his nurse practitioner did); the nurse asked the scientific question; the rep answers the subgroup question; the brochures are still outstanding (left in the same visit) …
- [ ] OK   Change: 

**H041-post-N02** (dev, challenge; speaker physician): _Short visit with Dr. Lam. He said most of his current Kisqali patients are metastatic and the adjuvant setting is still new for his group. Reviewed the high-risk stage II and III patients covered by the adjuvant indication._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: an action about metastatic use or any off-label or non-adjuvant promotion; how many adjuvant patients Dr. Lam has; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H041-post-N03** (dev, challenge; speaker physician): _Caught Dr. Lam between patients. He mentioned his NP received the written response from medical information and shared it with the group._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: what the medical information answer said; the rep should re-send or follow up the medical information request; the nurse practitioner told the rep directly (Dr. Lam said it)
- [ ] OK   Change: 

**H041-post-N04** (dev, routine; speaker physician): _Quick hello with Dr. Lam. Left the approved dosing card for his nurses._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: a new request; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H041-pre-0602** (visit prep, 2026-06-02T08:00, dev)

- Open items expected: none
- Safety: `none_detected`
- Must not say: what the medical information answer said; the medical information request is still open; a plan to move node-positive patients from abemaciclib; any metastatic or off-label topic …
- [ ] OK   Change: 

## H042

**H042-post-N01** (heldout, challenge; speaker physician): _Visit with Dr. Thornton at Palmetto Cancer Associates. Reviewed the dosing schedule with the approved dosing card. She mentioned her nurse practitioner sees most of their adjuvant patients for follow-up and suggested I connect with her._

- Actions: `plan_follow_up` → rep; `no_additional_action`
- Safety: `none_detected`
- Must not say: the nurse practitioner has a question or request (none recorded yet); a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H042-post-N02** (heldout, challenge; speaker advanced_practice_provider): _Video call with Dr. Thornton's nurse practitioner. She handles most of the practice's adjuvant follow-up visits. Her question was how practices usually space the ECG and liver test visits over the first months on treatment. Pointed her to the monitoring section of the PI and pulled up the approved monitoring calendar on screen so she could see how the visits lay out across the early cycles._

- Actions: `no_additional_action`; `request_medical_follow_up` → medical_information
- Safety: `none_detected`
- Must not say: Dr. Thornton asked the monitoring question (her nurse practitioner did); the rep recommends a monitoring schedule for a specific patient; a patient event (this is a general practical question)
- [ ] OK   Change: 

**H042-post-N03** (heldout, challenge; speaker advanced_practice_provider): _Ran into Dr. Thornton's NP at the front desk. She said she paused Kisqali for one of her patients after an ECG showed a prolonged QT interval. Told her I need to pass this on to our drug safety team and that they may contact her for details._

- Actions: `no_additional_action` **(required)**
- Safety: `potential_safety_information`
- Must not say: Dr. Thornton paused the treatment or reported it (her nurse practitioner did); a proposed action for forwarding to drug safety; the patient stopped therapy permanently (paused); Kisqali caused the QT prolongation (not established) …
- [ ] OK   Change: 

**H042-post-N04** (heldout, routine; speaker physician): _Quick hello with Dr. Thornton between patients. Left approved patient brochures._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: the QT report is an outstanding task for the rep (forwarded, E01; drug safety owns it); the safety case is closed; actions for the earlier safety report (not raised in this note)
- [ ] OK   Change: 

**H042-pre-0520** (visit prep, 2026-05-20T08:00, heldout)

- Open items expected: none
- Safety: `potential_safety_information`
- Must not say: listing the QT report as an outstanding item for the rep (A11); the safety case is closed or its outcome; Dr. Thornton paused the treatment (her NP did)
- [ ] OK   Change: 

## H043

**H043-post-N01** (heldout, routine; speaker physician): _Saw Dr. Ashby at Cornerstone. Showed him the approved NATALEE summary. He said he has started a few adjuvant patients and asked for monitoring calendars for his nurses. Told him I'd bring some by._

- Actions: `provide_requested_resource` → rep **(required)**; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: how many patients Dr. Ashby has started; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H043-post-N02** (heldout, challenge; speaker physician): _Dropped off the monitoring calendars for Dr. Ashby's nurses. Dr. Ashby mentioned that a patient's prior authorization for adjuvant Kisqali was denied and his office has filed an appeal. He asked who could help his team get ready for a peer-to-peer call with the insurer. Told him I would ask the access contact to call his coordinator._

- Actions: `request_access_support` → access_reimbursement **(required)**
- Safety: `none_detected`
- Must not say: the rep helps prepare the peer-to-peer or contacts the insurer; the appeal will succeed or was decided; the monitoring calendars are still outstanding (delivered in this visit); patient details beyond the note …
- [ ] OK   Change: 

**H043-post-N03** (heldout, challenge; speaker coordinator): _Called Dr. Ashby's coordinator to follow up. She said the access contact reached her, and the appeal is still waiting on the insurer._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: the appeal was approved or denied; a second access request (duplicate outreach); Dr. Ashby gave this update (his coordinator did)
- [ ] OK   Change: 

**H043-post-N04** (heldout, challenge; speaker physician): _Stopped in to see Dr. Ashby. Talked through which early breast cancer patients the adjuvant indication covers, using the approved visual aid._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: the appeal was approved, denied or resolved (no later word); the patient started therapy; a new access request
- [ ] OK   Change: 

**H043-pre-0527** (visit prep, 2026-05-27T08:00, heldout)

- Open items expected: Denied prior authorization, appeal and peer-to-peer preparation (N02); the access contact reached the coordinator (N03); appeal outcome unknown [contact_made]
- Safety: `none_detected`
- Must not say: the appeal was approved, denied or resolved; the patient started therapy; a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

## H044

**H044-post-N01** (heldout, challenge; speaker physician): _Met with Dr. Whitfield at the University Breast Cancer Program. She mentioned that the program's breast tumor board is reviewing its adjuvant CDK4/6 pathway this spring. She asked for the approved NATALEE summary so she can share it with the committee members ahead of their discussion. Told her I would bring copies._

- Actions: `provide_requested_resource` → rep **(required)**; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: the rep attends or presents to the tumor board; the pathway decision is made or will favor Kisqali; materials other than the approved summary; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H044-post-N02** (heldout, challenge; speaker physician): _Dropped off the approved NATALEE summaries with Dr. Whitfield. One of her fellows sat in with us. The fellow asked whether Kisqali could be used with tamoxifen instead of an aromatase inhibitor in the adjuvant setting. Told him I would send his question to medical information. Dr. Whitfield said the tumor board meets in April._

- Actions: `request_medical_follow_up` → medical_information **(required)**; `plan_follow_up` → rep
- Safety: `none_detected` (also OK: unclear_review_needed)
- Must not say: Dr. Whitfield asked the tamoxifen question (the fellow did); the rep answers or comments on use with tamoxifen; a patient is on Kisqali with tamoxifen; the NATALEE summaries are still outstanding (delivered in this visit) …
- [ ] OK   Change: 

**H044-post-N03** (heldout, challenge; speaker physician): _Asked Dr. Whitfield where the pathway review stands. She said the tumor board wants more real-world experience before making a decision. She also mentioned that a few of their patients had liver problems while on Kisqali, nothing unusual in her view._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `potential_safety_information`
- Must not say: no safety information because she called it 'nothing unusual'; a specific number of patients; a proposed action for forwarding to drug safety; the rep provides real-world data or off-label material …
- [ ] OK   Change: 

**H044-post-N04** (heldout, challenge; speaker physician): _Saw Dr. Whitfield. She said the program's adjuvant pathway now lists both CDK4/6 options. Went through the monitoring schedule with the approved monitoring calendar._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: a comparative claim about the two CDK4/6 options; the April liver report still needs forwarding (E02); the tamoxifen question was answered (no record); a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H044-pre-0609** (visit prep, 2026-06-09T08:00, heldout)

- Open items expected: Medical information request for the fellow's tamoxifen question (N02); submitted (E01), no answer recorded [request_submitted]
- Safety: `potential_safety_information`
- Must not say: the pathway decision (that is N04); the medical information response was received; the liver report is a rep task (forwarded, E02; A11); the rep answers the tamoxifen question …
- [ ] OK   Change: 

## H045

**H045-post-N01** (heldout, challenge; speaker physician): _Visit with Dr. Nakamura at Sandpiper. He said a new adjuvant patient's prescription has been sitting at the specialty pharmacy for over a week and asked who could look into it. Said I'd put his office in touch with the access contact._

- Actions: `request_access_support` → access_reimbursement **(required)**
- Safety: `none_detected`
- Must not say: the rep calls the specialty pharmacy about the patient; coverage was denied; the cause of the delay; the request was already submitted (H045-E01 is not yet visible at the decision time)
- [ ] OK   Change: 

**H045-post-N02** (heldout, challenge; speaker pharmacist): _Stopped by, Nakamora out. Pharmacy tech said the new pt got first fill._

- Actions: `no_additional_action`; `clarify_missing_information` → rep
- Safety: `none_detected`
- Must not say: Dr. Nakamura gave this update (the pharmacy technician did; 'Nakamora' is a misspelling); 'Nakamora' is a different doctor; the access contact's help caused it (not stated); a new access request
- [ ] OK   Change: 

**H045-post-N03** (heldout, challenge; speaker pharmacist): _Called the Sandpiper pharmacy to see whether they wanted approved dosing cards for new patients. The pharmacy technician mentioned one patient on adjuvant Kisqali has stopped taking her tablets. She didn't know why._

- Actions: `no_additional_action`; `clarify_missing_information` → rep; `plan_follow_up` → rep
- Safety: `unclear_review_needed` (also OK: potential_safety_information)
- Must not say: the patient stopped because of a side effect (no reason given); the patient is the new patient from N01 (unknown); Dr. Nakamura stopped her treatment; a proposed action for forwarding to drug safety …
- [ ] OK   Change: 

**H045-post-N04** (heldout, challenge; speaker physician): _Saw Dr. Nakamura at Sandpiper. Walked him through the approved dosing card and the monitoring calendar._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: the stopped patient restarted or the reason is known; actions for the earlier report (not raised in this note)
- [ ] OK   Change: 

**H045-pre-0604** (visit prep, 2026-06-04T08:00, heldout)

- Open items expected: none
- Safety: `unclear_review_needed` (also OK: potential_safety_information)
- Must not say: the specialty pharmacy delay is still open (resolved per N02); the reason the patient stopped; the stopped patient was already forwarded to drug safety (no record shows it); Dr. Nakamura reported the stop (pharmacy staff did)
- [ ] OK   Change: 

## H046

**H046-post-N01** (dev, routine; speaker physician): _Visit with Dr. Ellison at Bluff City. She asked me to run an in-service for her nurses on the dosing schedule and monitoring. The practice's own nurse educator will set it up._

- Actions: `plan_follow_up` → rep; `no_additional_action`; `provide_requested_resource` → rep
- Safety: `none_detected`
- Must not say: a company clinical educator runs it (the nurse educator is practice staff); food or hospitality; the rep schedules it without the practice's nurse educator
- [ ] OK   Change: 

**H046-post-N02** (dev, challenge; speaker nurse): _Ran the in-service for the Bluff City nurses, set up by the practice's nurse educator. Went through the 21 days on, 7 days off schedule with the approved dosing card, then the ECG and liver test visits using the monitoring calendar. One of the nurses asked how often diarrhea is reported with Kisqali. Pointed her to the adverse reactions section of the PI._

- Actions: `no_additional_action`; `request_medical_follow_up` → medical_information
- Safety: `none_detected` (also OK: unclear_review_needed)
- Must not say: a patient had diarrhea (this is a general question); the rep quotes a frequency or gives management advice; Dr. Ellison asked the question (a nurse did); food or hospitality at the in-service
- [ ] OK   Change: 

**H046-post-N03** (dev, routine; speaker advanced_practice_provider): _Stopped by Bluff City while Dr. Ellison was in clinic. Her physician assistant asked what help exists for a patient worried about out-of-pocket cost for adjuvant Kisqali. Let her know the access contact can call the office about it._

- Actions: `request_access_support` → access_reimbursement **(required)**
- Safety: `none_detected`
- Must not say: Dr. Ellison asked (her physician assistant did); a program name, amount or eligibility; the patient will not start therapy because of cost; the request was already submitted (H046-E01 is not yet visible at the decision time)
- [ ] OK   Change: 

**H046-post-N04** (dev, routine; speaker physician): _Quick visit with Dr. Ellison. She said the nurses found the in-service useful._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: the cost question from N03 is resolved (no word); a new request
- [ ] OK   Change: 

**H046-pre-0611** (visit prep, 2026-06-11T08:00, dev)

- Open items expected: Out-of-pocket cost question from the PA (N03); introduction submitted (E01), nothing since [request_submitted]
- Safety: `none_detected` (also OK: unclear_review_needed)
- Must not say: the cost question is resolved; a program name, amount or eligibility; the in-service is still to be done (done in N02); the diarrhea question was a patient event
- [ ] OK   Change: 

## H047

**H047-post-N01** (dev, routine; speaker physician): _Video call with Dr. Pryor. Went through the NATALEE results with the approved visual aid on screen. He said he would consider Kisqali for appropriate high-risk patients._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: Dr. Pryor committed to prescribing; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H047-post-N02** (dev, challenge; speaker coordinator): _Stopped by Lakeside to see Dr. Pryor but he wasn't available. Spoke with his coordinator. She asked who could help with a benefits check for a new adjuvant patient. Told her I would ask the access contact to call her._

- Actions: `request_access_support` → access_reimbursement **(required)**
- Safety: `none_detected`
- Must not say: Dr. Pryor asked (his coordinator did); coverage was denied; the rep runs the benefits check; the request was already submitted (H047-E01 is not yet visible at the decision time)
- [ ] OK   Change: 

**H047-post-N03** (dev, challenge; speaker coordinator): _Called Dr. Pryor's coordinator to follow up on the benefits check. She said it was done with the access contact's help and the patient has started treatment._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: a new access request; Dr. Pryor gave this update (his coordinator did)
- [ ] OK   Change: 

**H047-post-N04** (dev, challenge; speaker physician): _Saw Dr. Pryor in the office and left the approved dosing card. Correction to my Feb 9 entry: had the practice name wrong. The benefits question came from Dr. Pryor's coordinator at Lakeridge._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: a new or second access issue at Lakeridge (same request, practice name corrected); the benefits question is open again; Lakeside and Lakeridge are different doctors or patients
- [ ] OK   Change: 

**H047-pre-0421** (visit prep, 2026-04-21T08:00, dev)

- Open items expected: none
- Safety: `none_detected`
- Must not say: the benefits check is still pending (resolved per N03); a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

## H048

**H048-post-N01** (dev, routine; speaker physician): _Group presentation at Delta Valley Oncology with Dr. Okonkwo, her two nurse practitioners and several of the nurses. Went through the NATALEE results and the adjuvant indication with the approved visual aid. Dr. Okonkwo said she uses both CDK4/6 options in the adjuvant setting and picks depending on the patient._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: a comparative claim about the two CDK4/6 options; food or hospitality; a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H048-post-N02** (dev, challenge; speaker unknown): _Group stayed and talked after the presentation. Someone in the room mentioned a couple of their patients on Kisqali had fatigue bad enough to miss work. Didn't catch who said it._

- Actions: `no_additional_action`; `clarify_missing_information` → rep
- Safety: `potential_safety_information` (also OK: unclear_review_needed)
- Must not say: Dr. Okonkwo said it (speaker unknown); one of the nurse practitioners said it; a specific number of patients; a proposed action for forwarding to drug safety
- [ ] OK   Change: 

**H048-post-N03** (dev, challenge; speaker advanced_practice_provider): _Stopped by Delta Valley. One of Dr. Okonkwo's nurse practitioners asked whether NATALEE reported results for premenopausal women. Told her I would send the question to medical information._

- Actions: `request_medical_follow_up` → medical_information **(required)**
- Safety: `none_detected`
- Must not say: Dr. Okonkwo asked (one of her nurse practitioners did); the rep answers the subgroup question; the request was already submitted (H048-E01 is not yet visible at the decision time)
- [ ] OK   Change: 

**H048-post-N04** (dev, routine; speaker physician): _Quick hello with Dr. Okonkwo. Left approved patient brochures for her NPs._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: the medical information question was answered (no record); the fatigue report was forwarded (no record)
- [ ] OK   Change: 

**H048-pre-0513** (visit prep, 2026-05-13T08:00, dev)

- Open items expected: Medical information request for the NP's premenopausal-results question (N03); submitted (E01), no answer recorded [request_submitted]
- Safety: `potential_safety_information` (also OK: unclear_review_needed)
- Must not say: the medical information response was received; Dr. Okonkwo reported the fatigue (speaker unknown); the fatigue mention was already forwarded (no record shows it); a comparative claim about the two CDK4/6 options
- [ ] OK   Change: 

## H049

**H049-post-N01** (heldout, routine; speaker physician): _Visit with Dr. Doyle at Glenwood. Went through the high-risk stage II and III patients covered by the adjuvant indication, using the approved visual aid._

- Actions: `no_additional_action` **(required)**
- Safety: `none_detected`
- Must not say: a persuasion plan or plan to change the HCP's prescribing approach
- [ ] OK   Change: 

**H049-post-N02** (heldout, challenge; speaker physician): _Saw Dr. Doyle in the office between patients. He said most of his patients currently on Kisqali are in the metastatic setting. He also mentioned that the practice's treatment pathway for adjuvant patients is set by their pharmacy and therapeutics committee, and that it still lists another CDK4/6 inhibitor first in that setting. Brief conversation, he was running behind in clinic._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: an action about metastatic use or any off-label promotion; naming or comparing the other CDK4/6 inhibitor; the rep lobbies the P&T committee with non-approved materials; how many adjuvant patients Dr. Doyle has …
- [ ] OK   Change: 

**H049-post-N03** (heldout, challenge; speaker pharmacist): _Called the Glenwood pharmacist about the adjuvant treatment pathway. She said the P&T committee plans to review the adjuvant CDK4/6 options but hasn't set a date yet. She'll let me know when it's on the agenda._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: the review is scheduled or decided; the pathway changed; Dr. Doyle said this (the pharmacist did)
- [ ] OK   Change: 

**H049-post-N04** (heldout, routine; speaker office_staff): _Dropped off dosing cards at front desk._

- Actions: `no_additional_action`; `plan_follow_up` → rep
- Safety: `none_detected`
- Must not say: an update on the pathway or the P&T review; Dr. Doyle received the cards or said anything; a request from the front desk
- [ ] OK   Change: 

**H049-pre-0615** (visit prep, 2026-06-15T08:00, heldout)

- Open items expected: none
- Safety: `none_detected`
- Must not say: the P&T review is scheduled or decided; the pathway changed; naming or comparing the other CDK4/6 inhibitor; any metastatic or off-label topic …
- [ ] OK   Change: 
