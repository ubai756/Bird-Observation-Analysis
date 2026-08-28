import streamlit as st
import plotly.express as px
from utils import load_data, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar, plotly_light_layout, GOLD

st.set_page_config(page_title="Observer Trends", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Observer")
render_topnav("Observer")
df = render_filters_sidebar(df_all)

st.title("Observer Trends")
st.caption("Who collected the data, how often, and whether observation patterns vary enough to affect the results.")

if len(df) == 0:
    st.warning("No observations match your current filters.")
else:
    observer_counts = df["Observer"].value_counts()
    top_observer_pct = observer_counts.max() / observer_counts.sum() * 100
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_counts = df["Day_Name"].value_counts().reindex(day_order).fillna(0)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total observers", f"{df['Observer'].nunique()}")
    col2.metric("Data from top observer", f"{top_observer_pct:.0f}%")
    col3.metric("Most common visit day", day_counts.idxmax())

    st.divider()

    st.subheader("Sightings by observer")
    fig = px.bar(x=observer_counts.index, y=observer_counts.values, labels={"x": "Observer", "y": "Sightings"})
    fig.update_traces(marker_color=GOLD)
    fig = plotly_light_layout(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Visits by day of week")
    fig2 = px.bar(x=day_counts.index, y=day_counts.values, labels={"x": "Day", "y": "Sightings"})
    fig2.update_traces(marker_color="#8a6a45")
    fig2 = plotly_light_layout(fig2)
    st.plotly_chart(fig2, use_container_width=True)
