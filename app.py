"""Dashboard: python -m streamlit run app.py"""
import os
import pandas as pd
import streamlit as st
from config import EXTRACTED_CSV, ACCURACY_CSV, FIELDS
from load_calls import load_transcripts

st.set_page_config(page_title="Samiksha", layout="wide")
st.title("Samiksha: post-call analytics for voice agents")

if not os.path.exists(EXTRACTED_CSV):
    st.error("No output/extracted.csv yet. Run extract.py first.")
    st.stop()


@st.cache_data  # reruns on every click otherwise; cache keeps it fast
def load_data():
    return pd.read_csv(EXTRACTED_CSV, dtype=str).fillna("unknown"), load_transcripts()


df, transcripts = load_data()

# Filters: each one narrows the table that every chart below uses
shown = df
for field in ["intent", "failure_mode", "language", "sentiment"]:
    options = sorted(df[field].unique())
    chosen = st.sidebar.multiselect(field, options, default=options)
    shown = shown[shown[field].isin(chosen)]

if shown.empty:
    st.warning("No calls match these filters.")
    st.stop()

# Top 4 numbers
failures = shown.failure_mode[~shown.failure_mode.isin(["none", "unknown"])]
top_failure = failures.value_counts().idxmax() if not failures.empty else "none"
c1, c2, c3, c4 = st.columns(4)
c1.metric("Calls", len(shown))
c2.metric("Success %", f"{(shown.call_successful == 'yes').mean() * 100:.0f}%")
c3.metric("Negative %", f"{(shown.sentiment == 'negative').mean() * 100:.0f}%")
c4.metric("Top failure", top_failure)

# Distribution charts
for col, field in zip(st.columns(3), ["intent", "failure_mode", "language"]):
    col.subheader(field)
    col.bar_chart(shown[field].value_counts())

# One call: transcript on the left, extracted fields on the right
st.subheader("Inspect a call")
call_id = st.selectbox("Call", shown.call_id)
left, right = st.columns(2)
left.text(transcripts.get(call_id, "Transcript not found"))
row = shown[shown.call_id == call_id].iloc[0]
right.dataframe(pd.DataFrame({"field": FIELDS, "value": [row[f] for f in FIELDS]}),
                hide_index=True, use_container_width=True)

# Accuracy comes from evaluate.py, so it may not exist yet
st.subheader("Accuracy per field (vs my labels)")
if os.path.exists(ACCURACY_CSV):
    st.bar_chart(pd.read_csv(ACCURACY_CSV).set_index("field")["accuracy"])
else:
    st.info("Run evaluate.py to see accuracy.")
