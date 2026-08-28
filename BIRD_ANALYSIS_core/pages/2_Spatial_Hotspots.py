import streamlit as st
import plotly.express as px
from utils import load_data, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar, plotly_light_layout, GOLD

st.set_page_config(page_title="Spatial Hotspots", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Spatial")
render_topnav("Spatial")
df = render_filters_sidebar(df_all)

st.title("Spatial Hotspots")
st.caption("Where observation activity concentrates across the surveyed National Park sites.")

if len(df) == 0:
    st.warning("No observations match your current filters.")
else:
    park_counts = df["Admin_Unit_Code"].value_counts()
    top_plots_share = df["Plot_Name"].value_counts().head(5).sum() / len(df) * 100
    habitat_split = df["Location_Type"].value_counts(normalize=True) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Total plots surveyed", f"{df['Plot_Name'].nunique()}")
    col2.metric("Highest-activity park", park_counts.idxmax())
    col3.metric("Forest / Grassland split", f"{habitat_split.get('Forest', 0):.0f}% / {habitat_split.get('Grassland', 0):.0f}%")

    st.divider()

    st.subheader("Sightings by park")
    fig = px.bar(x=park_counts.index, y=park_counts.values, labels={"x": "Park", "y": "Sightings"},
                 color=park_counts.values, color_continuous_scale=["#e8d9bd", GOLD])
    fig.update_layout(coloraxis_showscale=False)
    fig = plotly_light_layout(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Habitat distribution")
    fig2 = px.pie(values=habitat_split.values, names=habitat_split.index,
                  color_discrete_sequence=[GOLD, "#8a6a45"])
    fig2 = plotly_light_layout(fig2)
    st.plotly_chart(fig2, use_container_width=True)

    st.info(f"The top 5 of {df['Plot_Name'].nunique()} surveyed plots account for only **{top_plots_share:.1f}%** "
            f"of all sightings — activity is spread broadly rather than concentrated in a few hotspots.")
