import streamlit as st

from proof.ui import engine

con = engine().con
rows, companies, first, last, texts = con.cursor().execute(
    "SELECT count(*), count(DISTINCT bank), min(date_received), max(date_received), count(complaint_text) "
    "FROM complaints").fetchall()[0]

st.title("About the data")
st.markdown("These are real complaints that people sent to the Consumer Financial Protection Bureau (CFPB), a US "
            "government agency. They cover credit cards, checking accounts and savings accounts.")
for box, (name, value) in zip(st.columns(4), [
        ("Complaints", f"{rows:,}"), ("Companies", f"{companies:,}"),
        ("Dates", f"{first:%d %b} to {last:%d %b %Y}"), ("With the customer's words", f"{100 * texts / rows:.0f}%")]):
    box.metric(name, value)

st.subheader("What to keep in mind")
st.markdown("""
- **A complaint is one person's side.** The CFPB does not check that it is true.
- **Counts favor big banks.** The data doesn't say how many customers a bank has, so more complaints does not mean a worse bank.
- **Only some complaints have text.** Customers choose whether to share it, and July has less than May and June.
- **Private details are removed.** The CFPB replaces names, dates and some company names with XXXX, so a search for a name such as Zelle misses many complaints.
- **There is no fraud label.** For fraud, the app counts four categories customers picked: unauthorized transactions, card charges they didn't make, and accounts or cards opened without their consent.
- **The data stops in July 2026.** The CFPB stopped publishing the text of complaints in August 2026.
""")

st.subheader("How it works")
st.markdown("""
1. **The AI picks a plan.** It decides whether SQL can answer, whether the complaints need to be read, or whether the data can't answer at all.
2. **For numbers,** it writes SQL. The app only runs a single read-only query, checks bank and category names against the data, and lets the AI fix a mistake once.
3. **For "why" questions,** a search finds the best matching complaints and the AI summarizes them. A quote is shown only if its words match the complaint.
4. **Cautions are not written by AI.** The app adds notes about size, missing text and empty results using fixed rules.
""")
st.caption("Source: CFPB Consumer Complaint Database, public data. Your question is sent to the AI service, so don't type "
           "anything private.")
