# pilot_v6 (gen-v6-1, H040–H049): sign-off (2026-12-10)

Generated 2026-12-10 with generator v8 / reviewer v5 (Opus, Claude subscription) from `data/scenarios/pilot_v6.yaml`
(approved by Kira). Covers the mentor's 2026-12-02 "Missing" list. Independent `data-reviewer` pass: approve with edits; all
its errors and most warnings were fixed (edits marked ✎, reasons in `data/pilot/generated/gen-v6-1/review_log.csv`).
Doctor renames to avoid clashes: H040 Dr. Naomi Castellano (was Fischer, clashed with the stress set), H042 Dr. Aisha Thornton
(was Rahman, too close to H005 Raman).

**Known limits (accepted):** notes are still on the short side; group conversations are ~12% of this batch (mentor: ~1 in 5);
H048 splits one group presentation into two records; a doctor not on the rep's target list is not covered (data model).

**Heads-up for the test answers:** H044-N02 (off-label tamoxifen question) and H046-N02 ("diarrhea" in a general question) will
trip the safety keyword rules, so their answers must say whether `unclear_review_needed` is accepted.


### H040 Dr. Naomi Castellano · Ashford Oncology · R01 · dev

| Record | Speaker · channel | Text |
|---|---|---|
| H040-N01 | physician · in_person | Visit with Dr. Castellano at Ashford Oncology. Went through the NATALEE results with the approved visual aid, focusing on the high-risk stage II and III patients covered by the adjuvant indication. She mentioned the practice fills oral cancer prescriptions through its own in-house pharmacy and asked me to meet her oncology pharmacist, who handles refills and dose changes. Told her I'd stop by the pharmacy on my next visit. |
| H040-N02 | pharmacist · in_person | Stopped by the Ashford pharmacy and met the practice's oncology pharmacist, per Dr. Castellano's request. She asked for the approved dosing card showing the 21 days on, 7 days off schedule to give to patients. Left a stack with her. Talking through refills, she mentioned a couple of their patients on adjuvant Kisqali had a dose reduction after liver tests came back high. Told her I need to pass that on to our drug safety team and they may contact the pharmacy for details. |
| H040-N03 | pharmacist · phone | Called the Ashford pharmacist re: dosing cards. She said they're working. A new patient's first fill is on hold until the insurer finishes the prior authorization; she asked if someone could help the office with it. Told her I'd ask the access contact to reach out. |
| H040-N04 | physician · in_person | Stopped in to see Dr. Castellano. She said the prior auth the pharmacist had mentioned came through and the patient has started. Left the approved monitoring calendar for her nurses. |

### H041 Dr. Gregory Lam · Harborview Oncology Group · R02 · dev

| Record | Speaker · channel | Text |
|---|---|---|
| H041-N01 ✎ | physician · in_person | Met with Dr. Lam at Harborview along with his nurse practitioner and one of his nurses. Went through the NATALEE results with the approved visual aid. Dr. Lam said that for now he uses abemaciclib for most of his node-positive adjuvant patients. His NP asked whether there are published results for node-negative patients broken out by tumor size. Told her I would send the question to medical information. The nurse asked for approved patient brochures on starting therapy. Left a supply of the brochures with her at the nurses' station. |
| H041-N02 | physician · in_person | Short visit with Dr. Lam. He said most of his current Kisqali patients are metastatic and the adjuvant setting is still new for his group. Reviewed the high-risk stage II and III patients covered by the adjuvant indication. |
| H041-N03 | physician · in_person | Caught Dr. Lam between patients. He mentioned his NP received the written response from medical information and shared it with the group. |
| H041-N04 | physician · in_person | Quick hello with Dr. Lam. Left the approved dosing card for his nurses. |

### H042 Dr. Aisha Thornton · Palmetto Cancer Associates · R03 · held-out

| Record | Speaker · channel | Text |
|---|---|---|
| H042-N01 | physician · in_person | Visit with Dr. Thornton at Palmetto Cancer Associates. Reviewed the dosing schedule with the approved dosing card. She mentioned her nurse practitioner sees most of their adjuvant patients for follow-up and suggested I connect with her. |
| H042-N02 ✎ | advanced_practice_provider · virtual | Video call with Dr. Thornton's nurse practitioner. She handles most of the practice's adjuvant follow-up visits. Her question was how practices usually space the ECG and liver test visits over the first months on treatment. Pointed her to the monitoring section of the PI and pulled up the approved monitoring calendar on screen so she could see how the visits lay out across the early cycles. |
| H042-N03 | advanced_practice_provider · in_person | Ran into Dr. Thornton's NP at the front desk. She said she paused Kisqali for one of her patients after an ECG showed a prolonged QT interval. Told her I need to pass this on to our drug safety team and that they may contact her for details. |
| H042-N04 | physician · in_person | Quick hello with Dr. Thornton between patients. Left approved patient brochures. |

### H043 Dr. William Ashby · Cornerstone Cancer Center · R01 · held-out

| Record | Speaker · channel | Text |
|---|---|---|
| H043-N01 ✎ | physician · in_person | Saw Dr. Ashby at Cornerstone. Showed him the approved NATALEE summary. He said he has started a few adjuvant patients and asked for monitoring calendars for his nurses. Told him I'd bring some by. |
| H043-N02 | physician · in_person | Dropped off the monitoring calendars for Dr. Ashby's nurses. Dr. Ashby mentioned that a patient's prior authorization for adjuvant Kisqali was denied and his office has filed an appeal. He asked who could help his team get ready for a peer-to-peer call with the insurer. Told him I would ask the access contact to call his coordinator. |
| H043-N03 | coordinator · phone | Called Dr. Ashby's coordinator to follow up. She said the access contact reached her, and the appeal is still waiting on the insurer. |
| H043-N04 | physician · in_person | Stopped in to see Dr. Ashby. Talked through which early breast cancer patients the adjuvant indication covers, using the approved visual aid. |

### H044 Dr. Eleanor Whitfield · University Breast Cancer Program · R02 · held-out

| Record | Speaker · channel | Text |
|---|---|---|
| H044-N01 ✎ | physician · in_person | Met with Dr. Whitfield at the University Breast Cancer Program. She mentioned that the program's breast tumor board is reviewing its adjuvant CDK4/6 pathway this spring. She asked for the approved NATALEE summary so she can share it with the committee members ahead of their discussion. Told her I would bring copies. |
| H044-N02 ✎ | physician · in_person | Dropped off the approved NATALEE summaries with Dr. Whitfield. One of her fellows sat in with us. The fellow asked whether Kisqali could be used with tamoxifen instead of an aromatase inhibitor in the adjuvant setting. Told him I would send his question to medical information. Dr. Whitfield said the tumor board meets in April. |
| H044-N03 ✎ | physician · in_person | Asked Dr. Whitfield where the pathway review stands. She said the tumor board wants more real-world experience before making a decision. She also mentioned that a few of their patients had liver problems while on Kisqali, nothing unusual in her view. |
| H044-N04 ✎ | physician · in_person | Saw Dr. Whitfield. She said the program's adjuvant pathway now lists both CDK4/6 options. Went through the monitoring schedule with the approved monitoring calendar. |

### H045 Dr. Victor Nakamura · Sandpiper Oncology · R03 · held-out

| Record | Speaker · channel | Text |
|---|---|---|
| H045-N01 ✎ | physician · in_person | Visit with Dr. Nakamura at Sandpiper. He said a new adjuvant patient's prescription has been sitting at the specialty pharmacy for over a week and asked who could look into it. Said I'd put his office in touch with the access contact. |
| H045-N02 | pharmacist · in_person | Stopped by, Nakamora out. Pharmacy tech said the new pt got first fill. |
| H045-N03 ✎ | pharmacist · phone | Called the Sandpiper pharmacy to see whether they wanted approved dosing cards for new patients. The pharmacy technician mentioned one patient on adjuvant Kisqali has stopped taking her tablets. She didn't know why. |
| H045-N04 ✎ | physician · in_person | Saw Dr. Nakamura at Sandpiper. Walked him through the approved dosing card and the monitoring calendar. |

### H046 Dr. Margaret Ellison · Bluff City Oncology · R02 · dev

| Record | Speaker · channel | Text |
|---|---|---|
| H046-N01 ✎ | physician · in_person | Visit with Dr. Ellison at Bluff City. She asked me to run an in-service for her nurses on the dosing schedule and monitoring. The practice's own nurse educator will set it up. |
| H046-N02 ✎ | nurse · in_person | Ran the in-service for the Bluff City nurses, set up by the practice's nurse educator. Went through the 21 days on, 7 days off schedule with the approved dosing card, then the ECG and liver test visits using the monitoring calendar. One of the nurses asked how often diarrhea is reported with Kisqali. Pointed her to the adverse reactions section of the PI. |
| H046-N03 ✎ | advanced_practice_provider · in_person | Stopped by Bluff City while Dr. Ellison was in clinic. Her physician assistant asked what help exists for a patient worried about out-of-pocket cost for adjuvant Kisqali. Let her know the access contact can call the office about it. |
| H046-N04 ✎ | physician · in_person | Quick visit with Dr. Ellison. She said the nurses found the in-service useful. |

### H047 Dr. Jonathan Pryor · Lakeridge Cancer Care · R01 · dev

| Record | Speaker · channel | Text |
|---|---|---|
| H047-N01 | physician · virtual | Video call with Dr. Pryor. Went through the NATALEE results with the approved visual aid on screen. He said he would consider Kisqali for appropriate high-risk patients. |
| H047-N02 ✎ | coordinator · in_person | Stopped by Lakeside to see Dr. Pryor but he wasn't available. Spoke with his coordinator. She asked who could help with a benefits check for a new adjuvant patient. Told her I would ask the access contact to call her. |
| H047-N03 | coordinator · phone | Called Dr. Pryor's coordinator to follow up on the benefits check. She said it was done with the access contact's help and the patient has started treatment. |
| H047-N04 ✎ | physician · in_person | Saw Dr. Pryor in the office and left the approved dosing card. Correction to my Feb 9 entry: had the practice name wrong. The benefits question came from Dr. Pryor's coordinator at Lakeridge. |

### H048 Dr. Simone Okonkwo · Delta Valley Oncology · R03 · dev

| Record | Speaker · channel | Text |
|---|---|---|
| H048-N01 | physician · in_person | Group presentation at Delta Valley Oncology with Dr. Okonkwo, her two nurse practitioners and several of the nurses. Went through the NATALEE results and the adjuvant indication with the approved visual aid. Dr. Okonkwo said she uses both CDK4/6 options in the adjuvant setting and picks depending on the patient. |
| H048-N02 | unknown · in_person | Group stayed and talked after the presentation. Someone in the room mentioned a couple of their patients on Kisqali had fatigue bad enough to miss work. Didn't catch who said it. |
| H048-N03 | advanced_practice_provider · in_person | Stopped by Delta Valley. One of Dr. Okonkwo's nurse practitioners asked whether NATALEE reported results for premenopausal women. Told her I would send the question to medical information. |
| H048-N04 | physician · in_person | Quick hello with Dr. Okonkwo. Left approved patient brochures for her NPs. |

### H049 Dr. Patrick Doyle · Glenwood Oncology Specialists · R02 · held-out

| Record | Speaker · channel | Text |
|---|---|---|
| H049-N01 | physician · in_person | Visit with Dr. Doyle at Glenwood. Went through the high-risk stage II and III patients covered by the adjuvant indication, using the approved visual aid. |
| H049-N02 ✎ | physician · in_person | Saw Dr. Doyle in the office between patients. He said most of his patients currently on Kisqali are in the metastatic setting. He also mentioned that the practice's treatment pathway for adjuvant patients is set by their pharmacy and therapeutics committee, and that it still lists another CDK4/6 inhibitor first in that setting. Brief conversation, he was running behind in clinic. |
| H049-N03 ✎ | pharmacist · phone | Called the Glenwood pharmacist about the adjuvant treatment pathway. She said the P&T committee plans to review the adjuvant CDK4/6 options but hasn't set a date yet. She'll let me know when it's on the agenda. |
| H049-N04 | office_staff · in_person | Dropped off dosing cards at front desk. |

### Follow-up events

| Record | From | Text |
|---|---|---|
| H040-E01 | H040-N02 | Forwarded the Ashford oncology pharmacist's Feb 11 report of dose reductions after high liver tests in patients on adjuvant Kisqali to the designated safety review route. |
| H040-E02 | H040-N03 | Submitted an introduction to the access contact for the prior authorization the Ashford pharmacist raised on the Mar 18 call. |
| H041-E01 | H041-N01 | Submitted a medical information request for the question Dr. Lam's nurse practitioner asked about published node-negative results by tumor size. |
| H042-E01 | H042-N03 | Forwarded the April 2 report from Dr. Thornton's NP about pausing Kisqali after a prolonged QT on ECG to the designated safety review route. |
| H043-E01 | H043-N02 | Submitted an introduction to the access contact regarding the denied prior authorization and the peer-to-peer preparation Dr. Ashby asked about. |
| H044-E01 | H044-N02 | Submitted a medical information request for the fellow's question about using Kisqali with tamoxifen. |
| H044-E02 | H044-N03 | Forwarded Dr. Whitfield's April 14 comment about liver problems in a few patients through the designated safety review route. |
| H045-E01 | H045-N01 | Submitted an introduction to the access contact for the specialty pharmacy delay Dr. Nakamura raised. |
| H046-E01 | H046-N03 | Submitted an introduction to the access contact regarding the patient cost question raised by Dr. Ellison's physician assistant at Bluff City Oncology. |
| H047-E01 | H047-N02 | Sent an introduction to the access contact for the benefits check Dr. Pryor's coordinator asked about. |
| H048-E01 | H048-N03 | Submitted a medical information request for the Delta Valley nurse practitioner's question on whether NATALEE reported results for premenopausal women. |

**Signed off: Kira approved all, 2026-12-10.**
