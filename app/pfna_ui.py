"""Small shared UI layer for both PFNA apps: one stylesheet and a few HTML building blocks.

Colors and fonts live in `.streamlit/config.toml`; this adds what the theme can't: page header,
small labels ("eyebrows"), status chips, and quieter cards. Every piece of user or record text
passed to these helpers is HTML-escaped here.
"""

from __future__ import annotations

import html
import re

import streamlit as st

INK, MUTED, LINE = "#1E2124", "#5F646B", "#E4E1DA"

_CSS = f"""
<style>
/* Layout: comfortable reading width, less empty space on top. */
.block-container {{ padding-top: 3.6rem; padding-bottom: 3rem; }}
h1 {{ letter-spacing: -0.02em; }}
h2, h3, h4 {{ letter-spacing: -0.01em; }}

/* Cards (ui.card): white surface on the paper background, hairline border, soft shadow. */
div[class*="st-key-card-"] {{
  background: #FFFFFF; border-color: {LINE} !important; border-radius: 10px;
  box-shadow: 0 1px 2px rgba(30, 33, 36, 0.05);
}}
hr.pf-hr {{ border: none; border-top: 1px solid #EEECE7; margin: 0.35rem 0 0.2rem 0; }}
/* Expanders read as quiet "more" rows rather than boxes. */
div[data-testid="stExpander"] details {{ border-color: {LINE}; background: transparent; }}
div[data-testid="stExpander"] summary p {{ font-size: 0.9rem; color: {MUTED}; }}
/* Metrics: small label, strong value. */
div[data-testid="stMetricLabel"] p {{ font-size: 0.8rem; color: {MUTED}; }}
/* Alerts: flatter, with a left rule. */
div[data-testid="stAlert"] > div {{ border-radius: 8px; }}
/* Captions slightly larger for phones. */
/* Secondary text reads as finished text, not a faded draft (Kira, Dec 13): Streamlit draws captions at 60%
   opacity by default; full opacity in a dark gray gives 5.7:1 contrast (WCAG AA). */
div[data-testid="stCaptionContainer"] {{ opacity: 1; }}
div[data-testid="stCaptionContainer"], div[data-testid="stCaptionContainer"] p {{ color: {MUTED}; }}

.pf-eyebrow {{ font-size: 0.72rem; font-weight: 600; letter-spacing: 0.08em;
  text-transform: uppercase; color: {MUTED}; margin: 0 0 0.15rem 0; }}
.pf-sub {{ color: {MUTED}; font-size: 0.95rem; margin: -0.35rem 0 1.1rem 0; }}
.pf-row {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.4rem 0.6rem; }}
.pf-name {{ font-weight: 650; font-size: 1.05rem; color: {INK}; }}
.pf-meta {{ color: {MUTED}; font-size: 0.85rem; }}
.pf-chip {{ display: inline-block; padding: 0.08rem 0.5rem; border-radius: 999px;
  font-size: 0.74rem; font-weight: 600; line-height: 1.35rem; border: 1px solid transparent;
  white-space: nowrap; }}
.pf-chip.red {{ background: #FBEAE8; color: #8E1F18; border-color: #F2CBC7; }}
.pf-chip.amber {{ background: #FBF1E3; color: #7A4B12; border-color: #F0DDBF; }}
.pf-chip.green {{ background: #E7F1EE; color: #17533F; border-color: #C9E0D8; }}
.pf-chip.gray {{ background: #F1F0EC; color: #4A4E54; border-color: #E4E1DA; }}
.pf-brand {{ font-weight: 700; letter-spacing: -0.01em; font-size: 0.95rem; color: {INK}; }}
.pf-brand span {{ color: #1F6B5A; }}

/* Evidence (ui.evidence): the quote sits on the card, the speaker and date in a muted line under
   it. NN/g (Explainable AI, 2025): sources next to the claim, styled apart from it. */
.pf-quote {{ border-left: 3px solid #CFC9BC; padding: 0.1rem 0 0.1rem 0.75rem;
  margin: 0.3rem 0 0.15rem 0; color: {INK}; font-size: 0.95rem; line-height: 1.45; }}
.pf-quote .pf-who {{ display: block; color: {MUTED}; font-size: 0.78rem; margin-top: 0.2rem; }}
.pf-note {{ font-size: 0.95rem; line-height: 1.55; color: {INK}; }}
mark.pf-hl {{ background: #FCEFC0; padding: 0 0.15rem; border-radius: 3px; color: {INK}; }}
</style>
"""


# Internal assumption codes ("(prototype assumption A4)", "(A2, A8)", "A12") belong in the project
# docs, not on screen. Saved AI results can still contain them, so text is cleaned before display.
_CODES = re.compile(
    r"\s*\((?:labeled |prototype )?(?:assumptions? )?A\d{1,2}(?:\s*[,/–-]\s*A?\d{1,2})*\)"
    r"|,\s*A\d{1,2}\b(?=\))|\s+\bA\d{1,2}\b(?=[).,;:]|$)"
)


def clean(text: object) -> str:
    """Text for users: drop internal assumption codes."""
    return _CODES.sub("", "" if text is None else str(text))


# Source-register codes ("S066", "(S091, S095)") are for the team's docs too. Stripped only from the apps'
# own explanatory text (`plain`), never from quoted note text, which must stay word for word.
_SOURCES = re.compile(r"\bS\d{3}\b(?:\s*,\s*)?")


def plain(text: object) -> str:
    """The apps' own explanations for users: no assumption (A#) or source (S###) codes."""
    s = _SOURCES.sub("", "" if text is None else str(text))
    s = re.sub(r",\s*\)", ")", re.sub(r"\(\s*,?\s*", "(", s))
    s = clean(s)
    return re.sub(r"\s*\(\s*\)", "", s).replace(" ;", ";").replace("; )", ")")


# One footer for both apps (Dec 11): a professional demo notice instead of a "student prototype" banner. The
# trademark line stays: Kisqali is Novartis's brand and the data is synthetic, so the page must not pass for a
# Novartis tool.
FOOTER = (
    "Demo environment with synthetic data. Kisqali® is a registered trademark of Novartis AG; this demo is "
    "independent of Novartis."
)


def e(text: object) -> str:
    """HTML-escape any value for the helpers below (codes dropped)."""
    return html.escape(clean(text), quote=False)


def style() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def header(title: str, sub: str | None = None, eyebrow: str | None = None) -> None:
    """Page title with an optional small label above and one muted line below."""
    if eyebrow:
        st.markdown(f'<p class="pf-eyebrow">{e(eyebrow)}</p>', unsafe_allow_html=True)
    st.title(title)
    if sub:
        st.markdown(f'<p class="pf-sub">{e(sub)}</p>', unsafe_allow_html=True)


def card(key: str):
    """A bordered white card. Use as `with ui.card("unique-key"):`."""
    safe = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in key)
    return st.container(border=True, key=f"card-{safe}")


def hr() -> None:
    st.markdown('<hr class="pf-hr">', unsafe_allow_html=True)


def eyebrow(text: str) -> None:
    st.markdown(f'<p class="pf-eyebrow">{e(text)}</p>', unsafe_allow_html=True)


def chip(text: str, tone: str = "gray") -> str:
    return f'<span class="pf-chip {tone}">{e(text)}</span>'


def row(*parts: str) -> None:
    """A wrapping line of pre-built HTML parts (names, chips, meta)."""
    st.markdown(f'<div class="pf-row">{"".join(parts)}</div>', unsafe_allow_html=True)


def name(text: str) -> str:
    return f'<span class="pf-name">{e(text)}</span>'


def meta(text: str) -> str:
    return f'<span class="pf-meta">{e(text)}</span>'


def brand_mark(product: str) -> None:
    """The PFNA wordmark for sidebars and sign-in pages."""
    st.markdown(f'<p class="pf-brand">PFNA <span>·</span> {e(product)}</p>', unsafe_allow_html=True)


# ------------------------------------------------------------------ evidence (Dec 11 research)
# Shown on the card by default instead of behind a "Why" dropdown: PAIR (explain next to the
# recommendation), NN/g accordions (don't hide short, crucial content), NN/g progressive disclosure
# (one extra level at most). The full note is one tap away with the quoted words highlighted.


def quote_html(text: str, who: str, when: str) -> str:
    who_when = " · ".join(x for x in (who, when) if x)
    return (
        f'<div class="pf-quote">“{e(text)}”'
        + (f'<span class="pf-who">{e(who_when)}</span>' if who_when else "")
        + "</div>"
    )


def highlight(full: str, excerpt: str) -> str:
    """The full note, escaped, with the quoted words marked (first match, case-insensitive)."""
    full_e, ex_e = e(full), e(excerpt.strip().strip("“”\"'"))
    i = full_e.lower().find(ex_e.lower()) if ex_e else -1
    if i < 0:
        return f'<div class="pf-note">{full_e}</div>'
    j = i + len(ex_e)
    return (
        f'<div class="pf-note">{full_e[:i]}<mark class="pf-hl">{full_e[i:j]}</mark>'
        f"{full_e[j:]}</div>"
    )


def evidence(quotes: list[dict], key: str, show: int = 1) -> None:
    """Quotes as {text, who, when, full (optional), ref (optional)}. The first `show` sit on the
    card; the rest sit behind one labeled toggle (never a bare "Why")."""

    def one(q: dict, k: str) -> None:
        st.markdown(quote_html(q["text"], q.get("who", ""), q.get("when", "")),
                    unsafe_allow_html=True)  # fmt: skip
        full = q.get("full")
        if full and full.strip() != q["text"].strip():
            with st.popover("Full note", icon=":material/article:", type="tertiary", key=k):
                if q.get("ref") or q.get("when"):
                    st.caption(
                        " · ".join(x for x in (q.get("who"), q.get("when"), q.get("ref")) if x)
                    )
                st.markdown(highlight(full, q["text"]), unsafe_allow_html=True)

    for n, q in enumerate(quotes[:show]):
        one(q, f"ev-{key}-{n}")
    rest = quotes[show:]
    if rest:
        dates = ", ".join(dict.fromkeys(q.get("when", "") for q in rest if q.get("when")))
        label = f"{len(rest)} more quote{'s' if len(rest) != 1 else ''}" + (
            f" ({dates})" if dates else ""
        )
        with st.expander(label, key=f"evx-{key}"):
            for n, q in enumerate(rest, start=show):
                one(q, f"ev-{key}-{n}")


# ------------------------------------------------------------------ maps (A42, Dec 11)

TERRITORY_COLORS = {"North": "#257de0", "Central": "#f47230", "South": "#00b894"}  # validated order


def _rgb(hex_: str, alpha: int = 215) -> list[int]:
    h = hex_.lstrip("#")
    return [int(h[i : i + 2], 16) for i in (0, 2, 4)] + [alpha]


def legend(items: dict[str, str]) -> None:
    """Colored dots with plain-ink labels (the label never wears the color)."""
    dots = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:6px;margin-right:16px">'
        f'<span style="width:10px;height:10px;border-radius:50%;background:{c};display:inline-block">'
        f"</span>{e(label)}</span>"
        for label, c in items.items()
    )
    st.markdown(f'<div style="font-size:0.85rem;color:{INK}">{dots}</div>', unsafe_allow_html=True)


def map_points(points: list[dict], *, tooltip: str, key: str, height: int = 360) -> None:
    """A light basemap with one dot per point. Each point: lat, lon, color (hex), radius (px) and
    the fields the `tooltip` HTML names in {braces}. Values in points are escaped here."""
    import math

    import pydeck as pdk

    if not points:
        return
    rows = []
    for p in points:
        row = {k: (e(v) if isinstance(v, str) else v) for k, v in p.items()}
        row["fill"] = _rgb(p.get("color", "#5B6B7A"))
        rows.append(row)
    lats, lons = [p["lat"] for p in points], [p["lon"] for p in points]
    mid_lat = (max(lats) + min(lats)) / 2
    # Fit the points' height into ~70% of the map (Mercator stretches latitude ~1.3x at New York's latitude);
    # the map is wide, so longitude rarely binds.
    span = max(max(lats) - min(lats), (max(lons) - min(lons)) * 0.4, 0.2)
    # deck.gl zoom counts 512-px tiles: zoom z shows 360 / (512 * 2**z) degrees per pixel.
    zoom = max(4.5, min(10.0, math.log2(360 * height * 0.7 / (512 * 1.3 * span))))
    m_per_px = 78271.52 * math.cos(math.radians(mid_lat)) / 2**zoom
    for row, p in zip(rows, points, strict=True):
        row["radius_m"] = float(p.get("radius", 6)) * m_per_px  # the intended size at first view
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=rows,
        get_position="[lon, lat]",
        get_fill_color="fill",
        get_radius="radius_m",
        radius_min_pixels=4,
        radius_max_pixels=30,
        stroked=True,
        get_line_color=[255, 255, 255, 230],
        line_width_min_pixels=1.5,
        pickable=True,
    )
    view = pdk.ViewState(latitude=mid_lat,
                         longitude=(max(lons) + min(lons)) / 2, zoom=zoom)  # fmt: skip
    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        map_style=None,  # Streamlit picks its own light basemap (a set URL is ignored)
        tooltip={
            "html": tooltip,
            "style": {"fontSize": "13px", "backgroundColor": INK, "color": "#FFFFFF"},
        },  # fmt: skip
    )
    # Reset view: pydeck keeps the user's pan/zoom while the chart's key stays the same, so the button
    # bumps a counter in the key and the map redraws at its first view (all dots in frame).
    n_key = f"{key}-resets"
    if st.button(
        "⟲ Reset map view",
        key=f"{key}-reset-btn",
        help="Back to the first view, with every dot in frame",
    ):
        st.session_state[n_key] = st.session_state.get(n_key, 0) + 1
    st.pydeck_chart(deck, height=height, key=f"{key}-{st.session_state.get(n_key, 0)}")
