import html

import pandas as pd
import streamlit as st

from proof.answer import MAX_QUESTION, Answer
from proof.llm import LLMUnavailable
from proof.ui import PER_VISITOR, chart, engine, llm, nice, replay, saved_examples, shared


def show_numbers(a: Answer) -> None:
    table = a.table
    if len(table) == 1 and len(table.columns) <= 4:
        for box, column in zip(st.columns(len(table.columns)), table.columns):
            value = table[column].iloc[0]
            if isinstance(value, pd.Timestamp):
                value = f"{value:%d %B %Y}"
            elif pd.isna(value):
                value = "None"
            elif not isinstance(value, str):
                value = f"{value:,.10g}"
            box.metric(nice(column), value)
    elif not table.empty:
        figure = chart(table)
        if figure is not None:
            st.plotly_chart(figure, config={"displayModeBar": False})
        with st.expander("Show as a table", expanded=figure is None):
            st.dataframe(table.rename(columns=nice), hide_index=True)
    for note in a.warnings:
        st.warning(note, icon=":material/info:")
    if a.repaired:
        st.caption("The AI's first SQL did not work, so it was given the problem and tried again.")
    st.markdown("**The SQL behind this answer**")
    st.code(a.sql, language="sql", wrap_lines=True)


def show_stories(a: Answer) -> None:
    st.markdown(a.summary.replace("$", r"\$"))
    for point in a.points:
        row = a.sources.iloc[point["source"] - 1]
        st.markdown(
            f'<div class="proof-quote"><b>{html.escape(point["point"]).replace("$", "&#36;")}</b><br><q>{html.escape(point["quote"]).replace("$", "&#36;")}</q>'
            f'<div>{html.escape(row["bank"])}, {row["date_received"]:%d %B %Y}, complaint {row["complaint_id"]}</div></div>',
            unsafe_allow_html=True)
    if a.dropped_quotes:
        st.caption(f"{a.dropped_quotes} quote{'s' if a.dropped_quotes > 1 else ''} left out, because the words "
                   "did not match the complaint exactly.")
    for note in a.warnings:
        st.warning(note, icon=":material/info:")
    st.info("This is a summary of a few matching complaints, not of all of them. What customers say has not been "
            "proven.", icon=":material/info:")
    with st.expander(f"Read the {len(a.sources)} complaints the AI was given"):
        for i, row in enumerate(a.sources.itertuples(), 1):
            st.markdown(f"**{i}. {row.bank}, {row.date_received:%d %B %Y}** · {row.issue}")
            st.text(row.complaint_text)


def show(a: Answer) -> None:
    st.subheader(a.question.replace("$", r"\$"), divider="gray")
    if a.kind == "cannot_answer":
        st.info(f"**This data can't answer that.** {a.reading}".replace("$", r"\$"), icon=":material/block:")
        return
    if a.kind == "failed":
        st.error("The AI wrote SQL that did not run, twice, so there is no answer to show.")
        st.code(a.sql, language="sql", wrap_lines=True)
        return
    st.markdown(f'<p class="proof-reading">How the AI read this: {html.escape(a.reading)}</p>', unsafe_allow_html=True)
    if a.kind == "numbers":
        show_numbers(a)
    else:
        show_stories(a)


def ask(question: str) -> None:
    key = " ".join(question.lower().split()).rstrip("?!. ")
    store = shared()
    if key in store.answers:
        st.session_state.answer = store.answers[key]
        return
    if not model.ready:
        st.session_state.problem = "New questions need an AI key, which is not set up here. The examples still work."
        return
    if st.session_state.get("asked", 0) >= PER_VISITOR:
        st.session_state.problem = f"That's {PER_VISITOR} new questions, the limit for one visit. The examples still work."
        return
    if not store.take_one():
        st.session_state.problem = "Today's free questions are used up. They come back tomorrow. The examples still work."
        return
    st.session_state.asked = st.session_state.get("asked", 0) + 1
    try:
        with st.spinner("Writing a query and checking it…"):
            st.session_state.answer = engine().ask(question, model)
        store.keep(key, st.session_state.answer)
    except LLMUnavailable as error:
        st.session_state.problem = str(error)


model = llm()
examples = saved_examples()

st.title("Ask the complaints data")
st.markdown("Ask about 46,230 real complaints people made about their bank or credit card, from May to July 2026. "
            "AI turns your question into SQL, and you see the SQL and the sources so you can check the answer.")

with st.form("ask", border=False):
    left, right = st.columns([5, 1], vertical_alignment="bottom")
    typed = left.text_input("Your question", max_chars=MAX_QUESTION, disabled=not model.ready,
                            placeholder="Which bank had the most fraud complaints in July?" if model.ready
                            else "Pick an example below. New questions are switched off right now.")
    sent = right.form_submit_button("Ask", type="primary", width="stretch", disabled=not model.ready)

picked = st.pills("Or try one of these", [e["question"] for e in examples], key="example")
if sent and typed.strip():
    st.session_state.pop("answer", None)
    st.session_state.pop("problem", None)
    st.session_state.shown_example = picked      # a new question replaces the example on screen
    ask(typed)
elif picked and picked != st.session_state.get("shown_example"):
    st.session_state.shown_example = picked
    st.session_state.pop("problem", None)
    st.session_state.answer = replay(next(e for e in examples if e["question"] == picked))

if "problem" in st.session_state:
    st.warning(st.session_state.problem)
if "answer" in st.session_state:
    show(st.session_state.answer)
elif "problem" not in st.session_state:
    show(replay(examples[0]))
