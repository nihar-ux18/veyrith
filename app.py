"""VEYRITH dashboard. Run: streamlit run app.py"""
import joblib
import pandas as pd
import streamlit as st
from explain import score

st.set_page_config(page_title="VEYRITH", layout="wide")


@st.cache_data
def load():
    bundle = joblib.load("demo/model.joblib")
    df = pd.read_parquet("demo/sample.parquet")
    results = pd.DataFrame(score(df, bundle), index=df.index)
    return df.join(results)


df = load()
st.title("VEYRITH: Fraud Risk Intelligence")
st.caption("Simulated data. This demo sample contains more fraud than normal (5%).")

a, b, c = st.columns(3)
a.metric("Transactions", f"{len(df):,}")
b.metric("High risk", int((df["level"] == "High").sum()))
c.metric("Medium risk", int((df["level"] == "Medium").sum()))

level = st.selectbox("Risk level", ["High", "Medium", "Low"])
shown = df[df["level"] == level].sort_values("score", ascending=False)

if shown.empty:
    st.info("No transactions at this level.")
else:
        st.dataframe(
            shown[["trans_date_trans_time", "amt", "category", "score", "action"]],
            hide_index=True,
            column_config={
                "trans_date_trans_time": "Time",
                "amt": st.column_config.NumberColumn("Amount", format="$%.2f"),
                "category": "Category",
                "score": st.column_config.NumberColumn("Score", format="%.3f"),
                "action": "Action",
            },
        )
        case = st.selectbox(
            "Open a case", shown.index,
            format_func=lambda i: f"#{i} | ${df.at[i, 'amt']:,.2f} | score {df.at[i, 'score']:.3f}")
        row = df.loc[case]
        st.subheader(f"{row['level']} risk: {row['action']}")
        st.write(f"Model score: {row['score']:.3f}")
        st.write("**What pushed the score up:**")
        for line in row["reasons"]:
            st.text("• " + line)

st.subheader("High-risk alerts by category")
st.bar_chart(df[df["level"] == "High"]["category"].value_counts())