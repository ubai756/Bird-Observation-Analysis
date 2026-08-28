import streamlit as st
import plotly.express as px
from utils import load_data, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar, plotly_light_layout, GOLD

st.set_page_config(page_title="Distance & Behavior", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Distance & Behavior")
render_topnav("Distance & Behavior")
df = render_filters_sidebar(df_all)

st.title("Distance & Behavior")
st.caption("How far birds were observed from the recorder, and how they were identified.")

if len(df) == 0:
    st.warning("No observations match your current filters.")
else:
    distance_counts = df["Distance"].value_counts()
    id_method_counts = df["ID_Method"].value_counts()
    flyover_pct = df["Flyover_Observed"].sum() / len(df) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Most common distance band", distance_counts.idxmax())
    col2.metric("Recorded as flyovers", f"{flyover_pct:.1f}%")
    col3.metric("Most common ID method", id_method_counts.idxmax())

    st.divider()

    st.subheader("Sightings by distance band")
    st.caption("The dataset records distance in just two bands, not a fine-grained scale.")
    fig = px.bar(x=distance_counts.index, y=distance_counts.values, labels={"x": "Distance", "y": "Sightings"})
    fig.update_traces(marker_color=GOLD)
    fig = plotly_light_layout(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("How birds were identified")
    fig2 = px.bar(x=id_method_counts.values, y=id_method_counts.index, orientation="h", labels={"x": "Sightings", "y": ""})
    fig2.update_traces(marker_color="#8a6a45")
    fig2.update_layout(yaxis={"categoryorder": "total ascending"})
    fig2 = plotly_light_layout(fig2)
    st.plotly_chart(fig2, use_container_width=True)
