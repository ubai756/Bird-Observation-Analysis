import streamlit as st
from utils import (load_data, get_image_path, inject_theme, render_topnav, render_sidebar_nav, render_filters_sidebar,
                    card_image_html, glass_card_open, glass_card_close)

st.set_page_config(page_title="Conservation Watchlist", page_icon=None, layout="wide")
inject_theme()

df_all = load_data()
render_sidebar_nav("Conservation")
render_topnav("Conservation")
df = render_filters_sidebar(df_all)

st.title("Conservation Watchlist")
st.caption("Species flagged under the Partners in Flight (PIF) Watchlist, tracked here for population trend and stewardship priority.")

watchlist = df[df["PIF_Watchlist_Status"] == True]

if len(watchlist) == 0:
    st.warning("No watchlist observations match your current filters.")
else:
    wl_species = watchlist.groupby("Common_Name").agg(
        Scientific_Name=("Scientific_Name", "first"),
        Sightings=("Common_Name", "count")
    ).sort_values("Sightings", ascending=False)

    col1, col2, col3 = st.columns(3)
    col1.metric("Watchlist species observed", f"{len(wl_species)}")
    col2.metric("Total watchlist sightings", f"{watchlist.shape[0]}")
    col3.metric("Of total observations", f"{watchlist.shape[0] / len(df) * 100:.1f}%" if len(df) else "0%")

    st.divider()

    st.subheader("Watchlist species")
    cols = st.columns(4)
    for i, (name, row) in enumerate(wl_species.iterrows()):
        with cols[i % 4]:
            img_path = get_image_path(name)
            card_html = (
                glass_card_open()
                + card_image_html(img_path, ratio="4/3")
                + f'''<div style="padding:14px 16px;">
                        <div style="font-weight:700; font-size:14px; color:#2a2118;">{name}</div>
                        <div style="font-style:italic; font-size:12px; color:#6b5c47; margin-top:2px;">{row['Scientific_Name']}</div>
                        <div style="font-size:12px; color:#8a7a63; margin-top:6px;">{row['Sightings']} sighting{'s' if row['Sightings'] != 1 else ''}</div>
                      </div>'''
                + glass_card_close()
            )
            st.markdown(card_html, unsafe_allow_html=True)

    if wl_species["Sightings"].max() > wl_species["Sightings"].iloc[1:].sum():
        top_name = wl_species.index[0]
        st.warning(f"**{top_name}** accounts for the large majority of watchlist sightings. "
                   f"The remaining species have too few observations in this dataset to draw reliable trend conclusions from.")
