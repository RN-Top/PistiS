"""Sophia Oracle: a reading by feeling,
grounded in the Pistis Sophia (Mead, 1921)."""
import json

import streamlit as st

import chart
import reading
import ui
from cycles import build_cycles, next_passages
from match import Matcher
from source import load_chapters
from tagger import ref_label, tag_passages

st.set_page_config(
    page_title="Sophia Oracle", page_icon="✦",
)
ui.css()

STAGES = [
    ("cry", "The cry"),
    ("echo", "The echo"),
    ("response", "The response"),
    ("next", "What comes next"),
]


@st.cache_resource(show_spinner="Gathering the book…")
def corpus():
    chs, src = load_chapters()
    ps = tag_passages(chs)
    cys = build_cycles(ps)
    return chs, src, ps, cys, Matcher(ps)


@st.cache_data(ttl=900, show_spinner=False)
def api_status(key, model):
    return reading.check(key, model)


def secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:  # noqa: BLE001
        return default


try:
    chapters, source, passages, cycles, matcher = (
        corpus()
    )
except Exception as e:  # noqa: BLE001
    st.error(f"Could not load the text: {e}")
    st.info(
        "Fix: download Mead's text from "
        "sacred-texts.com/chr/ps/ and upload it "
        "to your repo as data/mead.txt."
    )
    st.stop()

KEY = secret("ANTHROPIC_API_KEY")
MODEL = secret("ANTHROPIC_MODEL",
               reading.DEFAULT_MODEL)

with st.sidebar:
    st.markdown("### The text")
    st.write(f"Source: {source}")
    st.write(f"{len(chapters)} chapters, "
             f"{len(passages)} passages, "
             f"{len(cycles)} cycles")
    st.download_button(
        "Download text (chapters.json)",
        json.dumps(chapters),
        file_name="chapters.json",
        mime="application/json",
    )
    st.caption(
        "Upload this file to your repo as "
        "data/chapters.json so the app never "
        "needs to fetch the book again."
    )
    st.markdown("### Reading API")
    ok, msg = api_status(KEY, MODEL)
    ui.status(ok, msg)

st.title("✦ Sophia Oracle")
st.caption(
    "The Pistis Sophia, read by feeling. "
    "G.R.S. Mead's 1921 translation."
)

feeling = st.text_area(
    "How do you feel right now?",
    placeholder="In your own words, not a question…",
)
if st.button("Find where this feeling lives"):
    res = matcher.match(feeling or "")
    st.session_state.res = res
    st.session_state.step = 0
    st.session_state.reading = None
    st.session_state.feeling = feeling
    if res is None:
        st.warning(
            "Your words didn't touch the book yet. "
            "Try saying a little more."
        )

res = st.session_state.get("res")
cy = cycles[res["cycle"]] if res else None

if cy:
    st.subheader(f"You are near {cy['label']}")
    st.caption(f"Book {cy['book']}, "
               f"Ch. {cy['chapter']}")
    st.plotly_chart(chart.arc_figure(cycles, cy["id"]))

    groups = {
        "cry": cy["cry"],
        "echo": cy["echo"],
        "response": cy["response"],
        "next": next_passages(cycles, cy),
    }
    step = st.session_state.get("step", 0)
    for i, (key, title) in enumerate(STAGES):
        if step <= i:
            break
        st.markdown(f"### {title}")
        if not groups[key]:
            st.caption("The book has none here.")
        for pid in groups[key]:
            ui.card(passages[pid],
                    pid == res["passage"])
    if step < len(STAGES):
        label = STAGES[step][1]
        if st.button(f"Reveal: {label}"):
            st.session_state.step = step + 1
            st.rerun()
    else:
        st.markdown("### Your reading")
        parts = [
            (t, [passages[i] for i in groups[k]])
            for k, t in STAGES
        ]
        if st.button("Write my reading",
                     disabled=not ok):
            with st.spinner("Listening to the text…"):
                try:
                    st.session_state.reading = (
                        reading.write(
                            KEY, MODEL,
                            st.session_state.feeling,
                            cy["label"], parts,
                        )
                    )
                except Exception as e:  # noqa: BLE001
                    st.error(f"Reading failed: {e}")
        text = st.session_state.get("reading")
        if text:
            st.markdown(text)
            st.caption(
                "A reflection on a text, not a "
                "prophecy. Quotes are from Mead's "
                "English translation."
            )
            lines = [
                "# Sophia Oracle reading", "",
                "How I felt: "
                + st.session_state.feeling, "",
                f"Landed near: {cy['label']} "
                f"(Book {cy['book']}, "
                f"Ch. {cy['chapter']})", "",
            ]
            for t, ps in parts:
                lines.append(f"## {t}")
                for p in ps:
                    lines.append(
                        f"[{ref_label(p)} · "
                        f"{p['speaker']}]"
                    )
                    lines.append(p["text"])
                    lines.append("")
            lines += ["## Reading", text]
            st.download_button(
                "Save reading",
                "\n".join(lines),
                file_name="sophia_reading.md",
                mime="text/markdown",
            )

if st.toggle("See the pattern"):
    ui.pattern(res, passages, cycles)
