"""
Shared utilities for the Bird Species Observation Analysis Streamlit app.
Imported by app.py and every page in pages/.
"""

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import re
import os
import base64

# ===== Final theme: Warm Amber Glass =====
DARK_BG = "#1c140e"        # page / hero backdrop
PANEL_BROWN = "rgba(45,32,20,0.55)"   # glass panel fill — darker/more opaque so cream text stays crisp
PANEL_BORDER = "rgba(210,180,150,0.28)"
CREAM = "#f5efe4"
CREAM_DIM = "rgba(245,239,228,0.85)"   # bumped from 0.72 — text must stay clearly readable on glass
GOLD = "#c99a5c"
BEIGE_BG = "#f3efe6"
CARD_GLASS = "rgba(255,255,255,0.62)"   # bumped from 0.55 — more opaque so text never washes out
SIDEBAR_GLASS = "rgba(20,14,9,0.86)"    # dark glass, opaque enough to keep cream sidebar text crisp

PLOTLY_COLORWAY = [GOLD, "#8a6a45", "#a8875c", "#6b8a6a", "#a67c7c", "#7c8aa6"]

PAGES = [
    ("app.py", "Home", ""),
    ("pages/1_Temporal_Trends.py", "Temporal", "Temporal_Trends"),
    ("pages/2_Spatial_Hotspots.py", "Spatial", "Spatial_Hotspots"),
    ("pages/3_Species_Analysis.py", "Species", "Species_Analysis"),
    ("pages/4_Environmental.py", "Environmental", "Environmental"),
    ("pages/5_Distance_Behavior.py", "Distance & Behavior", "Distance_Behavior"),
    ("pages/6_Observer_Trends.py", "Observer", "Observer_Trends"),
    ("pages/7_Conservation_Watchlist.py", "Conservation", "Conservation_Watchlist"),
    ("pages/8_Key_Insights.py", "Insights", "Key_Insights"),
    ("pages/9_All_Species.py", "All Species", "All_Species"),
]


@st.cache_data
def load_data():
    df = pd.read_csv("data/bird_data_cleaned.csv.gz")
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month_Abbr"] = df["Date"].dt.strftime("%b")
    df["Day_Name"] = df["Date"].dt.day_name()
    return df


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def get_image_path(common_name: str):
    slug = slugify(common_name)
    path = os.path.join("images", f"{slug}.jpg")
    if os.path.exists(path):
        return path
    return None


def image_to_base64(path: str):
    if not path or not os.path.exists(path):
        return None
    ext = os.path.splitext(path)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    return f"data:{mime};base64,{encoded}"


# Custom hero illustration (used on the Home page background instead of a species photo)
HERO_ILLUSTRATION_PATH = os.path.join("assets", "hero-birds.png")


def inject_theme():
    bg_b64 = image_to_base64(HERO_ILLUSTRATION_PATH)
    bg_layer = f"""
    <div style="position:fixed; top:-6%; left:-6%; width:112%; height:112%; z-index:-2;
                background-image:url('{bg_b64}'); background-size:cover; background-position:center 40%;
                filter: blur(28px) brightness(1.1) saturate(0.85);"></div>
    <div style="position:fixed; inset:0; z-index:-1;
                box-shadow: inset 0 0 180px 70px rgba(60,45,25,0.22);
                background: radial-gradient(circle at center, rgba(255,255,255,0) 45%, rgba(40,30,20,0.10) 100%);"></div>
    """ if bg_b64 else ""

    st.markdown(f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@300;500;700&family=Nunito:wght@400;600;700&display=swap');

        #MainMenu, footer, header {{visibility: hidden;}}
        [data-testid="stSidebarCollapsedControl"] {{display: none;}}

        /* One continuous, blurred, vignetted background sits behind the whole app (all pages) */
        body, .stApp {{
            background-color: {BEIGE_BG};
            color: #2a2118;
            font-family: 'Nunito', -apple-system, sans-serif;
        }}
        [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background: transparent !important; }}

        /* Individual elements (hero, cards, metrics, nav) are their own glass surfaces —
           no outer wrapping box. Plain text gets a soft light halo so it stays readable
           directly against the blurred photo background, without needing a solid panel. */
        .block-container {{
            padding: 1.25rem 2rem 2.5rem !important; max-width: 1200px; margin-top: 10px;
        }}

        h1, h2, h3, h4 {{
            font-family: 'Quicksand', 'Nunito', sans-serif !important;
            font-weight: 500 !important;
            color: #201811 !important;
            text-shadow: 0 1px 3px rgba(255,255,255,0.75), 0 0 18px rgba(255,255,255,0.55);
        }}
        p, span, label {{
            color: #201811;
            text-shadow: 0 1px 2px rgba(255,255,255,0.7), 0 0 14px rgba(255,255,255,0.45);
        }}
        /* ...but not text that already sits on its own glass/dark surface — a white halo
           would look wrong there and is unnecessary since contrast is already handled. */
        .hero-panel *, .glass-card *, [data-testid="stMetric"] *,
        [data-testid="stSidebar"] *, .topnav-link, .hero-pill, .sidebar-nav-link {{
            text-shadow: none !important;
        }}

        [data-testid="stSidebar"] {{
            background: {SIDEBAR_GLASS} !important; backdrop-filter: blur(18px) saturate(140%);
            -webkit-backdrop-filter: blur(18px) saturate(140%);
            border-right: 1px solid rgba(255,255,255,0.08);
        }}
        [data-testid="stSidebar"] * {{ color: {CREAM} !important; }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            background: rgba(255,255,255,0.1); border-color: rgba(255,255,255,0.22); border-radius: 10px;
        }}
        [data-testid="stSidebar"] [data-baseweb="tag"] {{ background: {GOLD} !important; border-radius: 6px !important; }}

        .sidebar-nav-link {{
            display: block; padding: 10px 14px; margin-bottom: 6px; border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.15); background: rgba(255,255,255,0.06);
            color: {CREAM} !important; font-size: 13px; text-decoration: none !important;
            transition: transform 0.15s ease, background 0.15s ease;
        }}
        .sidebar-nav-link:hover {{ background: rgba(255,255,255,0.16); transform: scale(1.02); }}
        .sidebar-nav-link.active {{ background: {GOLD}; color: {DARK_BG} !important; font-weight: 700; }}

        .topnav-wrap {{ padding: 10px 0 18px; margin-bottom: 20px; border-bottom: 1px solid rgba(201,154,92,0.3); }}
        .topnav-brand {{
            display: block; font-family: 'Quicksand', sans-serif; font-weight: 700; font-size: 20px;
            color: #201811; margin-bottom: 14px;
        }}
        .topnav-links {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
        .topnav-link {{
            display: inline-block; padding: 9px 18px; border: 1px solid rgba(60,45,25,0.18); border-radius: 10px;
            background: rgba(255,255,255,0.6); backdrop-filter: blur(8px); color: #3a3024 !important;
            font-size: 13px; text-decoration: none !important; white-space: nowrap;
            transition: transform 0.15s ease, background 0.15s ease, border-color 0.15s ease;
        }}
        .topnav-link:hover {{ background: rgba(255,255,255,0.92); border-color: {GOLD}; transform: scale(1.05); }}
        .topnav-link.active {{ background: {DARK_BG}; color: {CREAM} !important; border-color: {DARK_BG}; }}

        [data-testid="stMetricValue"] {{ color: #a97c3f !important; font-family: 'Quicksand', sans-serif; }}
        [data-testid="stMetricLabel"] {{ color: #4a3f30 !important; }}
        [data-testid="stMetric"] {{
            background: {CARD_GLASS}; backdrop-filter: blur(10px); border: 1px solid rgba(201,154,92,0.3);
            border-radius: 14px; padding: 14px 18px; box-shadow: 0 8px 20px rgba(60,45,25,0.1);
            transition: transform 0.2s ease;
        }}
        [data-testid="stMetric"]:hover {{ transform: translateY(-3px); }}
        [data-testid="stMetric"] {{ animation: fadeUp 0.5s ease forwards; }}

        /* Charts ease in on page load instead of popping in fully-formed */
        div[data-testid="stPlotlyChart"] {{ animation: fadeUp 0.7s ease forwards; }}

        [data-testid="stExpander"], .stAlert, [data-testid="stVerticalBlockBorderWrapper"] {{
            background: {CARD_GLASS} !important; backdrop-filter: blur(10px);
            border: 1px solid rgba(201,154,92,0.25) !important; border-radius: 14px !important;
        }}
        hr {{ border-color: rgba(201,154,92,0.3); }}

        .stButton button {{
            background: {CARD_GLASS}; backdrop-filter: blur(8px); border: 1px solid rgba(60,45,25,0.22);
            color: #3a3024; border-radius: 12px; transition: transform 0.15s ease, background 0.15s ease;
        }}
        .stButton button:hover {{ background: rgba(255,255,255,0.95); border-color: {GOLD}; transform: scale(1.04); }}

        /* components.html() iframes (animated metrics) shouldn't show a stray opaque box */
        iframe {{ background: transparent !important; }}
        .stButton button:active {{ transform: scale(0.97); }}
        .stButton button[kind="primary"] {{ background: {DARK_BG}; color: {CREAM}; border: none; }}
        .stButton button[kind="primary"]:hover {{ background: #2f2218; }}

        div[data-baseweb="select"] > div {{ border-radius: 12px !important; background: {CARD_GLASS}; backdrop-filter: blur(8px); }}
        .stTextInput input {{ border-radius: 12px !important; }}

        @keyframes fadeUp {{ from {{ opacity:0; transform:translateY(14px); }} to {{ opacity:1; transform:translateY(0); }} }}
        .fade-in {{ animation: fadeUp 0.6s ease forwards; }}

        /* Glass hero panel — single panel, not split, matching the reference exactly */
        .hero-wrap {{
            position: relative; min-height: 460px; border-radius: 22px; overflow: hidden;
            margin-bottom: 24px; display: flex; align-items: center; padding: 56px;
        }}
        .hero-bg-img {{
            position: absolute !important; inset: 0 !important; width: 100% !important; height: 100% !important;
            background-size: cover !important; background-position: center 35% !important;
            background-repeat: no-repeat !important; transform: scale(1.04);
        }}
        .hero-tint {{ position: absolute; inset: 0; background: rgba(28,20,14,0.06); }}
        .hero-panel {{
            position: relative; z-index: 2; max-width: 640px; width: 100%;
            background: {PANEL_BROWN}; backdrop-filter: blur(22px) saturate(140%);
            -webkit-backdrop-filter: blur(22px) saturate(140%);
            border: 1px solid {PANEL_BORDER}; border-radius: 22px; padding: 44px 48px;
            box-shadow: 0 24px 50px rgba(0,0,0,0.35);
        }}
        .hero-title {{
            font-family: 'Quicksand', sans-serif; font-weight: 500; font-size: 42px;
            line-height: 1.18; color: {CREAM};
        }}
        .hero-sub {{ margin-top: 12px; font-family: 'Nunito', sans-serif; font-size: 14.5px; color: {CREAM_DIM}; line-height: 1.5; }}

        .hero-panel [data-baseweb="select"] > div {{
            background: #ffffff !important; border: none !important; border-radius: 12px !important;
            backdrop-filter: none !important; margin-top: 22px;
        }}
        .hero-panel [data-baseweb="select"] input, .hero-panel [data-baseweb="select"] div {{ color: #2a2118 !important; }}
        .hero-panel label {{ display: none; }}

        .hero-pill {{
            display: inline-block; padding: 10px 20px; margin: 4px 8px 0 0; border-radius: 10px;
            border: 1px solid {PANEL_BORDER}; background: rgba(255,255,255,0.1); backdrop-filter: blur(8px);
            color: {CREAM}; font-size: 13px; transition: transform 0.15s ease, background 0.15s ease;
        }}
        .hero-pill:hover {{ background: rgba(255,255,255,0.22); transform: scale(1.05); }}

        /* Species cards — glass, uniform crop, hover lift */
        .glass-card {{
            background: {CARD_GLASS}; backdrop-filter: blur(10px) saturate(140%);
            -webkit-backdrop-filter: blur(10px) saturate(140%);
            border: 1px solid rgba(255,255,255,0.5); border-radius: 16px;
            box-shadow: 0 14px 30px rgba(60,45,25,0.14), 0 2px 8px rgba(60,45,25,0.08);
            overflow: hidden; margin-bottom: 20px; transition: transform 0.25s ease, box-shadow 0.25s ease;
        }}
        .glass-card:hover {{ transform: translateY(-5px); box-shadow: 0 20px 40px rgba(60,45,25,0.2); }}
        .card-photo-wrap {{ position: relative; }}
        .card-photo-wrap img {{ transition: transform 0.4s ease; }}
        .glass-card:hover .card-photo-wrap img {{ transform: scale(1.12); }}
        .card-photo-glass {{
            position: absolute; inset: 0; background: linear-gradient(180deg, rgba(255,255,255,0.08), transparent 40%);
            pointer-events: none;
        }}

        /* This app doesn't intentionally show code blocks anywhere — hide any stray/empty
           st.code() output (e.g. leftover debug blocks) so they never appear as blank dark boxes.
           Covers multiple Streamlit versions' data-testid naming, plus a blanket <pre> fallback. */
        div[data-testid="stCodeBlock"],
        div[data-testid="stCode"],
        .stApp pre {{ display: none !important; }}

        /* Scroll-triggered reveal. Safe-by-default: elements are fully visible unless our JS
           actively "arms" them (adds .js-armed) — so if the JS ever fails to run, nothing gets
           stuck invisible, it just skips the reveal animation. */
        .scroll-fade {{ opacity: 1; }}
        .scroll-fade.js-armed {{ opacity: 0; }}
        .scroll-fade.js-armed.in-view {{ animation: fadeUp 0.6s ease forwards; }}

        .card-photo-wrap {{ position: relative; overflow: hidden; }}
        .card-photo-wrap img {{ transition: transform 0.4s ease; }}
        .glass-card:hover .card-photo-wrap img {{ transform: scale(1.1); }}
    </style>
    {bg_layer}
    """, unsafe_allow_html=True)


# ---- Scroll-reveal (JS) ----
# components.html runs in a real iframe (unlike st.markdown, which strips <script> tags), and
# since Streamlit's iframe is same-origin, window.parent.document lets it reach the main page.
# Wrapped in try/catch: if that access is ever blocked in some deployment, elements simply keep
# their default fully-visible CSS state — this can never leave content permanently hidden.
_SCROLL_REVEAL_JS = """
<script>
(function() {
  try {
    var doc = window.parent.document;
    var els = doc.querySelectorAll('.scroll-fade:not([data-sr-armed])');
    els.forEach(function(el) {
      el.setAttribute('data-sr-armed', '1');
      el.classList.add('js-armed');
    });
    var observer = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in-view');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.15 });
    els.forEach(function(el) { observer.observe(el); });
  } catch (e) { /* fail safe: elements stay visible via default CSS */ }
})();
</script>
"""


def render_scroll_reveal():
    """Call once, near the bottom of a page — after every .scroll-fade element has already
    been rendered above it, so the script actually finds them in the DOM."""
    components.html(_SCROLL_REVEAL_JS, height=0)


# ---- Animated count-up metric ----
# Streamlit's native st.metric can't be animated (no JS access), so this renders a matching
# look-alike inside a components.html iframe, which is self-contained and can run real JS.
def _animated_metric_html(label: str, value, suffix: str = "", decimals: int = 0, duration_ms: int = 1100):
    uid = f"m{abs(hash((label, str(value)))) % 10_000_000}"
    return f"""
    <style> html, body {{ background: transparent !important; margin: 0; }} </style>
    <div id="{uid}" style="
        font-family: 'Nunito', -apple-system, sans-serif; background: {CARD_GLASS};
        backdrop-filter: blur(10px); border: 1px solid rgba(201,154,92,0.3); border-radius: 14px;
        padding: 14px 18px; box-shadow: 0 8px 20px rgba(60,45,25,0.1);
        transition: transform 0.2s ease; box-sizing: border-box;">
      <div style="color:#4a3f30; font-size:13px; margin-bottom:4px;">{label}</div>
      <div id="{uid}-val" style="color:#a97c3f; font-family:'Quicksand',sans-serif; font-weight:600; font-size:28px;">0{suffix}</div>
    </div>
    <style> #{uid}:hover {{ transform: translateY(-3px); }} </style>
    <script>
      (function() {{
        var target = {float(value)};
        var decimals = {decimals};
        var suffix = {suffix!r};
        var el = document.getElementById("{uid}-val");
        var start = performance.now();
        var duration = {duration_ms};
        function ease(t) {{ return 1 - Math.pow(1 - t, 3); }}
        function fmt(n) {{
          return n.toLocaleString(undefined, {{minimumFractionDigits: decimals, maximumFractionDigits: decimals}});
        }}
        function tick(now) {{
          var p = Math.min(1, (now - start) / duration);
          el.textContent = fmt(target * ease(p)) + suffix;
          if (p < 1) requestAnimationFrame(tick);
        }}
        requestAnimationFrame(tick);
      }})();
    </script>
    """


def render_animated_metric(label: str, value, suffix: str = "", decimals: int = 0, height: int = 104):
    """Drop-in replacement for st.metric(label, value) that counts up from 0 on load."""
    components.html(_animated_metric_html(label, value, suffix, decimals), height=height)


def render_topnav(current_label: str):
    links_html = ""
    for _, label, url_path in PAGES:
        is_current = (label == current_label)
        cls = "topnav-link active" if is_current else "topnav-link"
        href = f"/{url_path}" if url_path else "/"
        links_html += f'<a class="{cls}" href="{href}" target="_self">{label}</a>'
    st.markdown(
        f'<div class="topnav-wrap fade-in">'
        f'<span class="topnav-brand">Bird Observation Analysis</span>'
        f'<div class="topnav-links">{links_html}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


def render_sidebar_nav(current_label: str):
    links_html = '<div style="margin-bottom: 18px;">'
    for _, label, url_path in PAGES:
        is_current = (label == current_label)
        cls = "sidebar-nav-link active" if is_current else "sidebar-nav-link"
        href = f"/{url_path}" if url_path else "/"
        links_html += f'<a class="{cls}" href="{href}" target="_self">{label}</a>'
    links_html += '</div>'
    st.sidebar.markdown(links_html, unsafe_allow_html=True)
    st.sidebar.markdown("---")


def render_filters_sidebar(df):
    st.sidebar.markdown("### Filters")
    admin_units = sorted(df["Admin_Unit_Code"].unique())
    selected_units = st.sidebar.multiselect("Admin Unit", admin_units, default=admin_units)
    habitats = sorted(df["Location_Type"].unique())
    selected_habitats = st.sidebar.multiselect("Habitat Type", habitats, default=habitats)
    years = sorted(df["Year"].unique())
    selected_years = st.sidebar.multiselect("Year", years, default=years)
    species_list = sorted(df["Common_Name"].unique())
    selected_species = st.sidebar.multiselect("Species (optional)", species_list, default=[])
    watchlist_only = st.sidebar.checkbox("Watchlist species only", value=False)

    filtered = df[
        df["Admin_Unit_Code"].isin(selected_units) &
        df["Location_Type"].isin(selected_habitats) &
        df["Year"].isin(selected_years)
    ]
    if selected_species:
        filtered = filtered[filtered["Common_Name"].isin(selected_species)]
    if watchlist_only:
        filtered = filtered[filtered["PIF_Watchlist_Status"] == True]

    st.sidebar.markdown(f"**{len(filtered):,}** observations match your filters")
    return filtered


def card_image_html(path, ratio="4/3"):
    b64 = image_to_base64(path)
    if not b64:
        return f'''<div class="card-photo-wrap" style="aspect-ratio:{ratio}; background:rgba(201,154,92,0.15);
                    display:flex; align-items:center; justify-content:center; color:#8a7a63; font-size:13px;">
                    No photo available</div>'''
    return f'''<div class="card-photo-wrap" style="aspect-ratio:{ratio}; overflow:hidden;">
                 <img src="{b64}" style="width:100%; height:100%; object-fit:cover; display:block;">
                 <div class="card-photo-glass"></div>
               </div>'''


def glass_card_open():
    return '<div class="glass-card fade-in">'


def glass_card_close():
    return '</div>'


def flip_card_html(img_path, name, sci_name, habitat, sightings, peak_month=None, watchlist=False,
                    ratio="4/3", delay=0.0):
    """A species card whose photo flips on hover to reveal quick stats pulled straight from the
    dataset (habitat, sightings, peak month, watchlist status) — no invented trivia.
    `delay` (seconds) staggers cards in a grid via render_scroll_reveal()'s reveal animation."""
    b64 = image_to_base64(img_path)
    front_img = (
        f'<img src="{b64}" style="width:100%; height:100%; object-fit:cover; display:block;">'
        if b64 else
        '<div style="width:100%; height:100%; display:flex; align-items:center; justify-content:center; '
        'color:#8a7a63; font-size:13px; background:rgba(201,154,92,0.15);">No photo available</div>'
    )

    watch_dot = ('<span style="display:inline-block; width:7px; height:7px; border-radius:50%; '
                  'background:#e0b98a; margin-left:6px;"></span>') if watchlist else ''

    peak_line = f' &middot; peak {peak_month}' if peak_month else ''

    return f'''
    <div class="glass-card scroll-fade" style="animation-delay:{delay}s;">
      <div class="card-photo-wrap" style="aspect-ratio:{ratio};">{front_img}</div>
      <div style="padding:14px 16px;">
        <div style="font-weight:700; font-size:14px; color:#2a2118;">{name}{watch_dot}</div>
        <div style="font-style:italic; font-size:12px; color:#6b5c47; margin-top:2px;">{sci_name}</div>
        <div style="font-size:12px; color:#8a7a63; margin-top:6px;">{habitat} &middot; {sightings:,} sightings{peak_line}</div>
      </div>
    </div>
    '''


def render_hero_open(species_name, headline, subhead, bg_image_path=None):
    """Opens the single glass hero panel (unclosed <div>s so the search selectbox
    rendered right after this call visually sits inside the panel).

    By default the background is the top-observed species' photo. Pass
    bg_image_path to use a custom illustration instead (e.g. HERO_ILLUSTRATION_PATH)."""
    img_path = bg_image_path or get_image_path(species_name)
    b64 = image_to_base64(img_path)
    bg_html = f'<div class="hero-bg-img" style="background-image:url(\'{b64}\');"></div>' if b64 else ''

    st.markdown(f"""
    <div class="hero-wrap fade-in">
      {bg_html}
      <div class="hero-tint"></div>
      <div class="hero-panel">
        <div class="hero-title">{headline}</div>
        <div class="hero-sub">{subhead}</div>
    """, unsafe_allow_html=True)


def render_hero_close(pill_labels):
    """Closes the hero panel div, rendering the pill buttons after the search box
    that was placed between render_hero_open() and this call."""
    pills_html = "".join(f'<span class="hero-pill">{p}</span>' for p in pill_labels)
    st.markdown(f'<div style="margin-top:18px;">{pills_html}</div></div></div>', unsafe_allow_html=True)


def plotly_light_layout(fig):
    AXIS_TEXT = "#2a2118"  # dark, high-contrast against the cream background
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=AXIS_TEXT,
        colorway=PLOTLY_COLORWAY,
        xaxis=dict(
            gridcolor="rgba(201,154,92,0.15)", zerolinecolor="rgba(201,154,92,0.25)",
            tickfont=dict(color=AXIS_TEXT, size=13),
            title_font=dict(color=AXIS_TEXT, size=13),
        ),
        yaxis=dict(
            gridcolor="rgba(201,154,92,0.15)", zerolinecolor="rgba(201,154,92,0.25)",
            tickfont=dict(color=AXIS_TEXT, size=13),
            title_font=dict(color=AXIS_TEXT, size=13),
        ),
        legend=dict(font=dict(color=AXIS_TEXT)),
        margin=dict(t=30, b=30, l=10, r=10),
    )
    return fig
