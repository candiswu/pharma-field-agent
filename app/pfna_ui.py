"""Small shared UI layer for both PFNA apps: one stylesheet and a few HTML building blocks.

Colors and fonts live in `.streamlit/config.toml`; this adds what the theme can't: page header,
small labels ("eyebrows"), status chips, and quieter cards. Every piece of user or record text
passed to these helpers is HTML-escaped here.
"""

from __future__ import annotations

import html
import re

import streamlit as st

INK, MUTED, LINE = "#1E2124", "#6B6F76", "#E4E1DA"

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
div[data-testid="stCaptionContainer"] {{ color: {MUTED}; }}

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
