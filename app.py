import streamlit as st
import plotly.express as px
from utils import (load_data, get_image_path, inject_theme, render_topnav, render_sidebar_nav,
                    render_hero_open, render_hero_close, card_image_html, glass_card_open,
                    glass_card_close, plotly_light_layout, GOLD, HERO_ILLUSTRATION_PATH,
                    render_animated_metric, flip_card_html, render_scroll_reveal)

st.set_page_config(page_title="Bird Species Observation Analysis", page_icon=None, layout="wide")
inject_theme()

df = load_data()
render_sidebar_nav("Home")
render_topnav("Home")

# --- Single glass hero panel: headline/sub open, search embedded, pills close it ---
featured_species = df["Common_Name"].value_counts().index[0]
render_hero_open(
    featured_species,
    headline="Discover Birds.<br>Explore Science.",
    subhead="Bird species observation analysis across forest and grassland ecosystems.",
    bg_image_path=HERO_ILLUSTRATION_PATH
)

species_list = sorted(df["Common_Name"].unique())
selected = st.selectbox(
    "Search a species",
    options=[""] + species_list,
    format_func=lambda x: "Search a species..." if x == "" else x,
    label_visibility="collapsed"
)

render_hero_close(["Temporal", "Spatial", "Species", "Conservation", "All Species"])

# --- Top-line stats (animated count-up) ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    render_animated_metric("Species observed", df['Common_Name'].nunique())
with col2:
    render_animated_metric("Total sightings", len(df))
with col3:
    render_animated_metric("Parks surveyed", df['Admin_Unit_Code'].nunique())
with col4:
    render_animated_metric("Watchlist species", df[df['PIF_Watchlist_Status']==True]['Common_Name'].nunique())

st.divider()

if selected:
    sp_df = df[df["Common_Name"] == selected]
    sci_name = sp_df["Scientific_Name"].iloc[0]
    habitat = sp_df["Location_Type"].mode()[0]
    sightings = len(sp_df)
    is_watchlist = bool(sp_df["PIF_Watchlist_Status"].iloc[0])

    month_order = ["May", "Jun", "Jul"]
    monthly = sp_df["Month_Abbr"].value_counts().reindex(month_order, fill_value=0)
    peak_month = monthly.idxmax()

    detail_col1, detail_col2 = st.columns([1, 2])
    with detail_col1:
        img_path = get_image_path(selected)
        st.markdown(glass_card_open() + card_image_html(img_path, ratio="1/1") + glass_card_close(),
                    unsafe_allow_html=True)

    with detail_col2:
        st.markdown(f"### {selected}")
        st.markdown(f"*{sci_name}*")
        badge = "Watchlist species" if is_watchlist else "Common"
        st.markdown(f":{'orange' if is_watchlist else 'green'}[{badge}]")
        st.markdown(f"**Habitat:** {habitat} &nbsp;&nbsp; **Total sightings:** {sightings} &nbsp;&nbsp; **Peak month:** {peak_month}",
                    unsafe_allow_html=True)

        # Fixed chart: proper Plotly bar with correct May->Jun->Jul order (was broken st.bar_chart before)
        fig = px.bar(x=month_order, y=[monthly[m] for m in month_order], labels={"x": "Month", "y": "Sightings"})
        fig.update_traces(marker_color=GOLD)
        fig = plotly_light_layout(fig)
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

# --- Top observed species: uniform cropped photos, glass cards ---
st.subheader("Top observed species")
top3 = df["Common_Name"].value_counts().head(3)

cols = st.columns(3)
for i, (col, (name, count)) in enumerate(zip(cols, top3.items())):
    with col:
        img_path = get_image_path(name)
        sp_df = df[df["Common_Name"] == name]
        habitat = sp_df["Location_Type"].mode()[0]
        sci_name = sp_df["Scientific_Name"].iloc[0]
        is_watchlist = bool(sp_df["PIF_Watchlist_Status"].iloc[0])
        month_order = ["May", "Jun", "Jul"]
        monthly = sp_df["Month_Abbr"].value_counts().reindex(month_order, fill_value=0)
        peak_month = monthly.idxmax()
        st.markdown(
            flip_card_html(img_path, name, sci_name, habitat, count,
                            peak_month=peak_month, watchlist=is_watchlist, delay=i * 0.1),
            unsafe_allow_html=True
        )

st.divider()
if st.button("View all species", type="primary"):
    st.switch_page("pages/9_All_Species.py")

render_scroll_reveal()
