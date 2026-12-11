"""Lineage (ROADMAP_V2 C6): dataset -> rule -> cited source, with date and confidence.

Reads the rules files, research/source_register.csv and docs/ASSUMPTIONS.md (read only).
"""

import pandas as pd
import streamlit as st
from cc_common import footer, page_setup, require
from cc_data import (
    LINEAGE_FILES,
    ROOT,
    assumptions,
    citation_key_map,
    research_notes,
    rules_lineage,
    source_register,
)

page_setup(
    "Data lineage",
    "Anyone who must trust a number: which rule built the synthetic data behind it and which dated source it rests on.",
    section="Reference",
)
require("lineage")

st.markdown(
    "Every dataset in this prototype is synthetic and is built from a **rules file**. Each rule "
    "names a registered source (`S###`, also when the rules file cites it by its research-note key "
    "`RN…`, which the citation key map translates), an agreed "
    "assumption (`A#`), or is tagged **PROPOSED** (nobody has agreed it yet). Pick a dataset, then "
    "open a rule to see its text and the source rows behind it."
)

sources = source_register()
assum = assumptions()
SETTLED = ("confirmed", "revised", "closed", "decided")  # a status that starts otherwise is open
open_a = {k for k, v in assum.items()
          if not v["status"].lower().lstrip("* ").startswith(SETTLED)}  # fmt: skip
rn = research_notes()
keymap = citation_key_map()

labels = [label for label, _ in LINEAGE_FILES]
choice = st.selectbox("Dataset", labels)
path = dict(LINEAGE_FILES)[choice]
rows = rules_lineage(path, open_a, keymap)
st.caption(f"Rules file: `{path.relative_to(ROOT)}`")

counts = pd.Series([r["basis"] for r in rows]).value_counts()
cols = st.columns(4)
for col, key in zip(
    cols, ["sourced", "assumption", "open assumption", "PROPOSED (not agreed)"], strict=True
):
    col.metric(key, int(counts.get(key, 0)))

show_all = st.toggle("Also show rules that cite nothing (settings like seeds and dates)", False)
shown = [r for r in rows if show_all or r["basis"] != "no citation"]
st.dataframe(
    pd.DataFrame(
        [
            {
                "rule": r["rule"],
                "basis": r["basis"],
                "sources": ", ".join(r["all_sources"]),
                "cited as": ", ".join(
                    [*r["sources"], *(f"{k} → {', '.join(v)}" for k, v in r["resolved"].items())]
                ),
                "unregistered notes": ", ".join(r["unresolved_notes"]),
                "assumptions": ", ".join(r["assumptions"]),
                "proposed": ", ".join(r["proposed"]),
            }
            for r in shown
        ]
    ),
    hide_index=True,
    width="stretch",
)
st.caption(
    "Basis: **PROPOSED** = a tag with no source, waiting for the team or mentor; **open "
    "assumption** = cites an A# in docs/ASSUMPTIONS.md that is not confirmed yet; **sourced** = cites "
    "a registered source or research note; **assumption** = cites only confirmed assumptions."
)

st.subheader("Rules and their sources")
for r in shown:
    flag = " · :orange[PROPOSED]" if r["proposed"] else ""
    with st.expander(f"{r['rule']} · {r['basis']}{flag}"):
        st.code(r["text"].strip()[:3000], language="markdown" if path.suffix == ".md" else "yaml")
        via = {sid: k for k, v in r["resolved"].items() for sid in v}
        for sid in r["all_sources"]:
            s = sources.get(sid)
            if not s:
                st.warning(f"{sid}: cited but not found in the source register.")
                continue
            cited_as = ""
            if sid in via:
                caveat = keymap[via[sid]]["note"]
                cited_as = f" · cited as `{via[sid]}`" + (f" ({caveat})" if caveat else "")
            st.markdown(
                f"**{sid}: {s['title']}** ({s['publisher']}, {s['publication_or_version_date']}; "
                f"accessed {s['access_date']}){cited_as}"
            )
            st.caption(
                f"Evidence layer {s['evidence_layer']} · review status: {s['review_status']} · "
                f"supports: {s['supports']} · **limitations:** {s['limitations']}"
            )
            st.dataframe(pd.DataFrame([s]), hide_index=True, width="stretch")
        for key in r["unresolved_notes"]:
            st.markdown(f"**{key}** (raw research note, not yet in the source register)")
            st.caption(rn.get(key, "not found in research/notes"))
        for a in r["assumptions"]:
            info = assum.get(a)
            if info:
                st.markdown(f"**{a}** · status: {info['status']}")
                st.caption(info["text"][:600])
        for tag in r["proposed"]:
            st.markdown(f"**{tag}**: proposed, not agreed. See the rules file comment above.")
footer()
