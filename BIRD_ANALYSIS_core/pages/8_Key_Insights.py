import streamlit as st
import pandas as pd
from utils import load_data, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar

st.set_page_config(page_title="Key Insights", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Insights")
render_topnav("Insights")
df = render_filters_sidebar(df_all)

st.title("Key Business Insights")
st.caption("Findings from the observation data translated into practical takeaways for conservation, land management, "
           "eco-tourism, agriculture, and policy planning.")

if len(df) == 0:
    st.warning("No observations match your current filters.")
else:
    watchlist = df[df["PIF_Watchlist_Status"] == True]
    wl_habitat = watchlist["Location_Type"].value_counts()
    wl_habitat_pct = wl_habitat / wl_habitat.sum() * 100 if len(watchlist) else wl_habitat

    plot_counts = df["Plot_Name"].value_counts()
    top5_share = plot_counts.head(5).sum() / plot_counts.sum() * 100 if len(plot_counts) else 0

    temp_bins = pd.cut(df["Temperature"], bins=[0, 12, 16, 20, 24, 28, 100],
                        labels=["<12°C", "12-16°C", "16-20°C", "20-24°C", "24-28°C", ">28°C"])
    best_temp_band = temp_bins.value_counts().idxmax() if len(df) else "-"
    best_temp_pct = temp_bins.value_counts().max() / len(df) * 100 if len(df) else 0

    warblers = df[df["Common_Name"].str.contains("Warbler", case=False, na=False)]
    warbler_habitat = warblers["Location_Type"].value_counts()

    wl_by_species = watchlist.groupby("Common_Name")["Common_Name"].count().sort_values(ascending=False)

    forest_species = df[df["Location_Type"] == "Forest"]["Common_Name"].nunique()
    grass_species = df[df["Location_Type"] == "Grassland"]["Common_Name"].nunique()

    st.divider()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Use cases covered", "6")
    col2.metric("Species analyzed", f"{df['Common_Name'].nunique()}")
    col3.metric("Observations reviewed", f"{len(df):,}")
    col4.metric("Watchlist species", f"{len(wl_by_species)}")
    st.divider()

    if len(watchlist) > 0:
        with st.container(border=True):
            st.markdown("##### Wildlife Conservation")
            st.markdown(f"**Watchlist species are overwhelmingly concentrated in forest habitat, not grassland.**")
            st.write(f"Of {len(watchlist)} total watchlist-species sightings, {wl_habitat.get('Forest', 0)} "
                     f"({wl_habitat_pct.get('Forest', 0):.0f}%) occurred in forest plots versus just "
                     f"{wl_habitat.get('Grassland', 0)} in grassland.")
            st.info("**Recommendation:** Forest habitat protection should be the priority for the species this dataset flags.")

    with st.container(border=True):
        st.markdown("##### Land Management")
        st.markdown(f"**Sighting activity is remarkably evenly spread across plots.**")
        st.write(f"The top 5 of {df['Plot_Name'].nunique()} surveyed plots account for only {top5_share:.1f}% "
                 f"of all sightings combined — no single hotspot dominates.")
        st.info("**Recommendation:** Habitat management is better guided by park-level differences than by chasing individual plots.")

    with st.container(border=True):
        st.markdown("##### Eco-Tourism")
        st.markdown(f"**Sightings peak in the {best_temp_band} range.**")
        st.write(f"{best_temp_pct:.0f}% of all sightings occurred in this temperature band, more than any other.")
        st.info("**Recommendation:** Schedule birdwatching activities around forecast days in this range.")

    if len(warblers) > 0:
        with st.container(border=True):
            st.markdown("##### Sustainable Agriculture")
            st.markdown(f"**Warblers show a strong forest preference over grassland.**")
            st.write(f"Across {warblers['Common_Name'].nunique()} warbler species, {warbler_habitat.get('Forest',0)} sightings "
                     f"were in forest vs {warbler_habitat.get('Grassland',0)} in grassland.")
            st.info("**Recommendation:** Preserving forest edges near farmland is more directly supported by this data than grassland borders.")

    if len(wl_by_species) > 0:
        top_wl_species = wl_by_species.index[0]
        top_wl_count = wl_by_species.iloc[0]
        other_wl_count = wl_by_species.iloc[1:].sum()
        with st.container(border=True):
            st.markdown("##### Policy Support")
            st.markdown(f"**Only {top_wl_species} has enough data here to support a monitoring conclusion.**")
            st.write(f"{top_wl_species} accounts for {top_wl_count} of {len(watchlist)} total watchlist sightings. "
                     f"The other {len(wl_by_species)-1} watchlist species were seen a combined {other_wl_count} times.")
            st.info(f"**Recommendation:** More survey effort is needed for the other {len(wl_by_species)-1} species before drawing policy conclusions.")

    with st.container(border=True):
        st.markdown("##### Biodiversity Monitoring")
        st.markdown(f"**Forest and grassland show comparable species diversity.**")
        st.write(f"{forest_species} species recorded in forest vs {grass_species} in grassland.")
        st.info("**Recommendation:** Both habitat types deserve comparable monitoring investment.")
