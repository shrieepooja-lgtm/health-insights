import pandas as pd
import streamlit as st

from health_engine import (
    GOALS, METRICS, PROFILES, SETTINGS, make_records, profile_window, recommend, trend_per_day,
)


LABELS = {
    "steps": "Steps",
    "sleep_hours": "Sleep hours",
    "activity_minutes": "Activity minutes",
    "water_liters": "Water (liters)",
}


@st.cache_data
def sample_data():
    return make_records()


st.set_page_config(page_title="Health Insights", page_icon="📊", layout="wide")
st.title("Health Insights")
st.caption("Synthetic wellness analytics · Preference-based activity suggestions")
st.info("Educational demo using fictional data. Activity suggestions are general wellness ideas and are not medical advice.")
with st.sidebar:
    st.header("Explore the dashboard")
    st.write("Compare sample profiles, inspect daily trends, and rank activities by your preferences.")
    st.caption("All records are fictional.")

dashboard, suggestions, data_tab = st.tabs(["Dashboard", "Activity suggestions", "Data & method"])
records = sample_data()

with dashboard:
    st.subheader("Daily trends")
    controls = st.columns(2)
    profile = controls[0].selectbox("Sample profile", PROFILES)
    days = controls[1].selectbox("Time window", (7, 14, 30), index=1, format_func=lambda n: f"Last {n} days")
    frame = profile_window(records, profile, days)
    cards = st.columns(3)
    cards[0].metric("Average steps", f"{frame['steps'].mean():,.0f}")
    cards[1].metric("Average sleep", f"{frame['sleep_hours'].mean():.1f} h")
    cards[2].metric("Average activity", f"{frame['activity_minutes'].mean():.0f} min")
    metric = st.selectbox("Chart metric", METRICS, format_func=LABELS.get)
    chart = frame[["date", metric]].copy()
    chart["date"] = pd.to_datetime(chart["date"])
    st.line_chart(chart.set_index("date"), y=metric, color="#167c80")
    slope = trend_per_day(frame, metric)
    st.caption(f"Linear trend for {LABELS[metric]} over this window: {slope:+.2f} per day. This is a descriptive estimate.")

with suggestions:
    st.subheader("Find a general activity")
    st.write("Choose your preferences to rank activities from the local catalog.")
    controls = st.columns(3)
    goal = controls[0].selectbox("Goal", GOALS)
    setting = controls[1].selectbox("Setting", SETTINGS)
    minutes = controls[2].selectbox("Time available", (5, 10, 15, 20, 30), index=2, format_func=lambda n: f"{n} minutes")
    results = recommend(goal, setting, minutes)
    for activity, score in results[:3]:
        with st.container(border=True):
            st.markdown(f"**{activity.name}**")
            st.write(activity.description)
            st.caption(f"{activity.minutes} min · {activity.setting} · Preference similarity {score:.0%}")
    st.caption("Rankings use your selected preferences only. They do not assess health conditions or provide treatment recommendations.")

with data_tab:
    st.subheader("Fictional dataset")
    st.write("Eight fictional profiles, each with 30 generated daily records. The data is reproducible with a fixed random seed.")
    st.dataframe(records, hide_index=True, width="stretch")
    st.download_button("Download sample CSV", records.to_csv(index=False), "synthetic_wellness.csv", "text/csv")
    st.markdown("""
**Methods**

* Dashboard metrics are averages over the selected window.
* The trend is a least-squares line fitted to daily values.
* Suggestions filter activities by time and setting, then rank them using cosine similarity over preference features.

The dataset and activities are for demonstration. The app does not diagnose, predict disease, or recommend medical treatment.
""")
