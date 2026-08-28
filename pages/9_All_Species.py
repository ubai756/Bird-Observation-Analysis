import streamlit as st
from utils import (load_data, get_image_path, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar,
                    flip_card_html, render_scroll_reveal)

st.set_page_config(page_title="All Species", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("All Species")
render_topnav("All Species")
df = render_filters_sidebar(df_all)

st.title("All Species")
st.caption("Browse species recorded in the cleaned dataset, with photos where available.")

search = st.text_input("Filter by name", placeholder="Type to filter...")

if len(df) == 0:
    st.warning("No observations match your current filters.")
else:
    species_summary = df.groupby("Common_Name").agg(
        Scientific_Name=("Scientific_Name", "first"),
        Habitat=("Location_Type", lambda x: x.mode()[0]),
        Sightings=("Common_Name", "count"),
        Watchlist=("PIF_Watchlist_Status", "first")
    ).sort_values("Sightings", ascending=False)

    if search:
        species_summary = species_summary[species_summary.index.str.contains(search, case=False)]

    st.caption(f"Showing {len(species_summary)} species")

    cols_per_row = 4
    names = list(species_summary.index)

    for i in range(0, len(names), cols_per_row):
        row_names = names[i:i + cols_per_row]
        cols = st.columns(cols_per_row)
        for pos, (col, name) in enumerate(zip(cols, row_names)):
            with col:
                row = species_summary.loc[name]
                img_path = get_image_path(name)
                st.markdown(
                    flip_card_html(img_path, name, row["Scientific_Name"], row["Habitat"], row["Sightings"],
                                    watchlist=bool(row["Watchlist"]), delay=pos * 0.08),
                    unsafe_allow_html=True
                )

    render_scroll_reveal()
