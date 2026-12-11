import streamlit as st
from cc_common import footer, page_setup, require

page_setup(
    "About and access",
    "Who may see what in the Field Insights Hub, and why.",
    section="Platform team",
)
require("about")

st.markdown(
    """
**Audience.** Internal back-office teams only: brand and insights, field leadership, drug safety
intake, and commercial / AI operations.

**Reps have no access.** Field reps use the separate *Rep Assistant*. They cannot sign in here and
never see aggregated insights, other reps' work, or these pages. The two products are never in one
app (professor's feedback, SPEC v1.12).

**Nobody here reads a rep's notes.**
- Brand insights show only aggregated theme counts, and only when a group rests on at least
  5 notes from at least 3 reps about at least 3 doctors or sites (A14). Smaller groups are
  suppressed. A labeled demo threshold exists only because the fictional pilot is small (3 reps).
- Field leadership sees access issues, status, Rx volume and goal gap by territory and
  prescriber, never note text, and never rep rankings.
- Drug safety is the only page that shows verbatim evidence, because a safety reviewer needs it
  to judge a report (A4). It shows no commercial actions or Rx data.

**Numbers are honest about what they are.** Dollar figures are labeled estimates (A10) with
fixed assumptions (sourced where we could; the list price is Novartis's published WAC, S094), their stated range and the formula on screen. Costs are cost-equivalents from real runs.
Missing records stay unknown; failed model outputs are kept as *incomplete*, never as
"no action" or "no safety concern".

**Pages and roles**

| Page | Roles |
|---|---|
| Brand insights | brand, admin |
| Field leadership | field_leadership, admin |
| Safety queue | drug_safety, admin |
| Cost and scale (AI operations) | ai_ops, admin |
| Quality | ai_ops, admin |
| Data lineage | every internal role |
| Overview, About | everyone |

The sidebar lists only the pages your role may open; each page also checks the role itself.

The sign-in is a demo role check (`.streamlit/secrets.toml`, section `[command_center.users]`),
not production authentication.

**Data.** Fictional notes from `data/pilot/approved_v5` (74 doctors, 292 notes, one district of 9 territories, one rep each;
written to the mentor's Dec 2 review); synthetic Rx data `brand_v5` (Kisqali and abemaciclib, trend shaped to Kisqali's real
direction); territories, call plan, goals and CRM calls from the data spine `data/pilot/context/ctx_v3`. The frozen held-out
eval was run on `approved_v4` (the first 46 doctors) and is unchanged. Saved model runs and scores in
`runs/`. Details: `docs/worklog/command-center.md`.
"""
)
st.subheader("Demo database")
from cc_common import current_role  # noqa: E402

from pfna import crm  # noqa: E402

info = crm.meta()
st.caption(
    f"Demo CRM copied from `{info.get('source_dir')}` (golden data, read only) on "
    f"{info.get('reset_at', '?')[:16].replace('T', ' ')}. {len(crm.live_notes())} live notes since."
)
if current_role() == "admin":
    if st.button("Reset demo (erase live notes, ratings, reviews and marks)",
                 icon=":material/restart_alt:"):  # fmt: skip
        crm.reset()
        st.success("Reset: the demo starts again from the golden data.")
footer()
