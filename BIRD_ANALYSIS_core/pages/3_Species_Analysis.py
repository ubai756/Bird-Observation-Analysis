import streamlit as st
import plotly.express as px
import numpy as np
from utils import load_data, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar, plotly_light_layout, GOLD

st.set_page_config(page_title="Species Analysis", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Species")
render_topnav("Species")
df = render_filters_sidebar(df_all)

st.title("Species Analysis")
st.caption("Diversity across the dataset — which species dominate the record, and how sex was recorded where noted.")

if len(df) == 0:
    st.warning("No observations match your current filters.")
else:
    species_counts = df["Common_Name"].value_counts()
    props = species_counts / species_counts.sum()
    shannon = -(props * np.log(props)).sum()
    low_count = (species_counts < 5).sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total species recorded", f"{df['Common_Name'].nunique()}")
    col2.metric("Shannon diversity index", f"{shannon:.2f}")
    col3.metric("Most observed species", species_counts.idxmax())
    col4.metric("Species with <5 sightings", f"{low_count}")

    st.divider()

    st.subheader("Most observed species")
    top10 = species_counts.head(10)
    fig = px.bar(x=top10.values, y=top10.index, orientation="h", labels={"x": "Sightings", "y": ""})
    fig.update_traces(marker_color=GOLD)
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    fig = plotly_light_layout(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sex ratio (where recorded)")
    sex_counts = df["Sex"].value_counts()
    fig2 = px.pie(values=sex_counts.values, names=sex_counts.index,
                  color_discrete_sequence=[GOLD, "#8a6a45", "#d9c8a8"])
    fig2 = plotly_light_layout(fig2)
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("Most observations did not record sex — visual confirmation isn't always possible during brief point-count surveys.")
