import streamlit as st
import plotly.express as px
import pandas as pd
from utils import load_data, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar, plotly_light_layout, GOLD

st.set_page_config(page_title="Environmental Conditions", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Environmental")
render_topnav("Environmental")
df = render_filters_sidebar(df_all)

st.title("Environmental Conditions")
st.caption("How temperature, wind, and humidity at the time of observation relate to how many birds were recorded.")
st.warning("Temperature in this dataset is recorded in **Celsius**, not Fahrenheit.")

if len(df) == 0:
    st.warning("No observations match your current filters.")
else:
    temp_bins = pd.cut(df["Temperature"], bins=[0, 12, 16, 20, 24, 28, 100],
                        labels=["<12°C", "12-16°C", "16-20°C", "20-24°C", "24-28°C", ">28°C"])
    temp_dist = temp_bins.value_counts().reindex(["<12°C", "12-16°C", "16-20°C", "20-24°C", "24-28°C", ">28°C"]).fillna(0)
    wind_counts = df["Wind"].value_counts()

    col1, col2, col3 = st.columns(3)
    col1.metric("Highest-activity temp range", temp_dist.idxmax())
    col2.metric("Most common wind condition", wind_counts.idxmax().split("(")[0].strip())
    col3.metric("Average recorded humidity", f"{df['Humidity'].mean():.1f}%")

    st.divider()

    st.subheader("Sightings by temperature range")
    fig = px.bar(x=temp_dist.index, y=temp_dist.values, labels={"x": "Temperature (Celsius)", "y": "Sightings"})
    fig.update_traces(marker_color=GOLD)
    fig = plotly_light_layout(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sightings by wind condition")
    fig2 = px.bar(x=wind_counts.values, y=wind_counts.index, orientation="h", labels={"x": "Sightings", "y": ""})
    fig2.update_traces(marker_color="#8a6a45")
    fig2.update_layout(yaxis={"categoryorder": "total ascending"})
    fig2 = plotly_light_layout(fig2)
    st.plotly_chart(fig2, use_container_width=True)
