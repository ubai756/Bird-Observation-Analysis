import streamlit as st
import plotly.express as px
from utils import (load_data, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar,
                    plotly_light_layout, GOLD, render_animated_metric, render_scroll_reveal)

st.set_page_config(page_title="Temporal Trends", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Temporal")
render_topnav("Temporal")
df = render_filters_sidebar(df_all)

st.title("Temporal Trends")
st.caption("The survey ran from May through July 2018. Here's how observation activity shifted across those three months.")

month_order = ["May", "Jun", "Jul"]
monthly_counts = df["Month_Abbr"].value_counts().reindex(month_order).fillna(0)

col1, col2 = st.columns(2)
col1.metric("Peak observation month", monthly_counts.idxmax() if monthly_counts.sum() > 0 else "-")
with col2:
    render_animated_metric("Sightings in peak month", int(monthly_counts.max()))

st.divider()

st.subheader("Sightings by month")
fig = px.bar(x=monthly_counts.index, y=monthly_counts.values, labels={"x": "Month", "y": "Sightings"})
fig.update_traces(marker_color=GOLD)
fig = plotly_light_layout(fig)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Key insights")
st.markdown("""
- Sightings peak in June, likely coinciding with breeding-season activity for most species.
- The dataset does not include winter, fall, or spring migration data — all conclusions here are limited to early-summer behavior.
- July shows a drop-off from June, consistent with birds becoming less vocal after the breeding peak.
""")

render_scroll_reveal()
