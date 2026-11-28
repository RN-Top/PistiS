"""Display pieces: styles, passage cards, pattern."""
import html

import pandas as pd
import streamlit as st

import arc
from tagger import ref_label

CSS = """
<style>
.stApp {
  background: radial-gradient(circle at 50% 0%,
    #2a1850 0%, #0B0814 60%);
}
h1, h2, h3 { color: #E8C36A !important; }
.card {
  border-left: 3px solid #9B7BFF;
  background: rgba(155,123,255,0.08);
  padding: 0.8rem 1rem; margin: 0.6rem 0;
  border-radius: 6px; line-height: 1.6;
}
.card.match { border-left-color: #E8C36A;
  box-shadow: 0 0 18px rgba(232,195,106,0.25); }
.ref { color: #E8C36A; font-size: 0.85rem;
  margin-bottom: 0.4rem; }
.ok { color: #7CE38B; } .bad { color: #FF7B7B; }
</style>
"""


def css():
    st.markdown(CSS, unsafe_allow_html=True)


def card(p, is_match=False):
    ref = ref_label(p)
    who = html.escape(p["speaker"])
    extra = ""
    if p["ref"]:
        extra = " · quotes " + html.escape(p["ref"])
    cls = "card match" if is_match else "card"
    body = html.escape(p["text"])
    st.markdown(
        f'<div class="{cls}"><div class="ref">'
        f"{ref} · {who}{extra}</div>{body}</div>",
        unsafe_allow_html=True,
    )


def status(ok, msg):
    cls = "ok" if ok else "bad"
    dot = "●"
    st.markdown(
        f'<span class="{cls}">{dot} '
        f"{html.escape(msg)}</span>",
        unsafe_allow_html=True,
    )


def pattern(res, passages, cycles):
    st.markdown("#### Word lists (from the book)")
    st.write("**Darkness:**", ", ".join(arc.DARK))
    st.write("**Longing:**", ", ".join(arc.LONGING))
    st.write("**Light:**", ", ".join(arc.LIGHT))
    st.caption(
        "arc = (light - dark) / (dark + longing + "
        "light). 'O Light' and 'Light of lights' "
        "are not counted."
    )
    if res:
        st.markdown("#### Your words")
        st.write(res["user_counts"],
                 "arc:", res["user_arc"])
        if res["bridge"]:
            st.write("Everyday words matched to the "
                     "book's words:")
            st.table(pd.DataFrame(
                res["bridge"],
                columns=["your word", "book words"],
            ))
        st.markdown("#### Closest passages")
        rows = []
        for r in res["top"]:
            p = passages[r["id"]]
            rows.append({
                "ref": ref_label(p),
                "role": p["role"],
                "cosine": r["cosine"],
                "arc_close": r["arc_close"],
                "total": r["total"],
            })
        st.dataframe(pd.DataFrame(rows),
                     hide_index=True)
    st.markdown("#### The arc, cycle by cycle")
    cols = ["label", "book", "chapter", "dark",
            "longing", "light", "arc"]
    st.dataframe(
        pd.DataFrame([{k: c[k] for k in cols}
                      for c in cycles]),
        hide_index=True,
    )
    checks(passages)


def checks(passages):
    st.markdown("#### Checks against the book")
    found = sorted({
        p["rep"] for p in passages if p["rep"]
    })
    missing = [n for n in range(1, 14)
               if n not in found]
    st.write(f"Repentances found: {found}")
    if missing:
        st.warning(
            f"Not found: {missing}. The tagger may "
            "have missed Mead's heading for these."
        )
    else:
        st.success("All 13 repentances found.")
    roles = pd.Series([p["role"] for p in passages])
    st.write(roles.value_counts().to_dict())
    refs = [p["ref"] for p in passages if p["ref"]]
    st.write(f"Echoes with a Psalm/Ode: {len(refs)}")
    st.caption(
        "This is Mead's English translation of a "
        "Coptic text, so word patterns partly "
        "reflect Mead's wording."
    )
