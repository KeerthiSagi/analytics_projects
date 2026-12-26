import json

import pandas as pd
import streamlit as st

from proof.ui import ROOT

results = json.loads((ROOT / "evals" / "report.json").read_text(encoding="utf-8"))
rows = pd.DataFrame(results["questions"])
right, total = int(rows["right"].sum()), len(rows)
silent = rows[~rows["right"] & rows["kind"].eq("numbers")]

st.title("How often is it right?")
st.markdown(f"The app was asked {total} test questions. The correct answers were worked out with separate SQL before the AI "
            "saw any of them, and a number passes only if it matches.")

boxes = st.columns(3)
boxes[0].metric("Right overall", f"{right} of {total}")
for box, kind, label in ((boxes[1], "numbers", "Questions about numbers"),
                         (boxes[2], "cannot_answer", "Saying “I can't answer that”")):
    part = rows[rows["expected_kind"] == kind]
    box.metric(label, f"{int(part['right'].sum())} of {len(part)}")

st.subheader("Where the AI got it wrong")
st.markdown(f"**{len(silent)} of the {total - right} wrong answers came with a number, not an error.** That is why the "
            "app always shows the SQL and how the AI read the question.")
for item in results["mistakes"]:
    with st.container(border=True):
        st.markdown(f"**{item['question']}**")
        st.markdown(item["what_happened"])
        st.markdown(f"*Lesson:* {item['lesson']}")

if results.get("stories"):
    st.subheader("Summaries of what people wrote")
    st.markdown(results["stories"])

st.subheader("Every question")
kinds = {"numbers": "Numbers", "stories": "Stories", "cannot_answer": "Can't answer"}
st.dataframe(pd.DataFrame({
    "Question": rows["question"], "Type": rows["expected_kind"].map(kinds),
    "Right": rows["right"].map({True: "Yes", False: "No"})}), hide_index=True, height=420)
st.caption(results["note"])
