"""
main.py  —  Internet Use Dashboard · Eurostat TIN00028
Entry point: streamlit run main.py
"""

import streamlit as st
import pandas as pd
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Page config (must be first Streamlit call) ───────────────────────────
st.set_page_config(
    page_title="Internet Use Dashboard · Eurostat",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Styles & constants ───────────────────────────────────────────────────
from utils.styles import DASHBOARD_STYLES, BANNER_HTML, FOOTER_HTML
from utils.constants import (
    DEFAULT_YEAR_RANGE, DEFAULT_INDICATOR, DEFAULT_VAL_RANGE,
    MSG_NO_DATA, MSG_METRICS_FAILED, MSG_SIDEBAR_ERROR,
)

st.markdown(DASHBOARD_STYLES, unsafe_allow_html=True)
st.markdown(BANNER_HTML,      unsafe_allow_html=True)

# ── Data utilities ───────────────────────────────────────────────────────
from utils.data_loader import (
    load_data, compute_metrics, apply_filters,
    REGION_MAP, INDICATOR_LABELS, FLAG_EMOJI,
)
from utils.right_panel import render_filter_panel

# ── Tab modules ──────────────────────────────────────────────────────────
from modules.tab_executive   import render as render_exec
from modules.tab_geographic  import render as render_geo
from modules.tab_timeseries  import render as render_ts
from modules.tab_deepdive    import render as render_dd
from modules.tab_comparative import render as render_comp
from modules.tab_correlation import render as render_corr
from modules.tab_ml          import render as render_ml
from modules.tab_exclusion   import render as render_excl
from modules.tab_data        import render as render_data

# ── Load data (once, cached) ─────────────────────────────────────────────
try:
    df      = load_data()
    df_full = df          # passed as independent benchmark reference
    metrics = compute_metrics(df)
    logger.info(f"Data loaded: {len(df)} records")
except FileNotFoundError as e:
    st.error(f"❌ Data Error: {e}")
    st.stop()
except Exception as e:
    st.error(f"❌ Unexpected error loading data: {e}")
    logger.error(f"Data loading failed: {e}", exc_info=True)
    st.stop()

# ── Two-column layout: filter panel | main content ───────────────────────
try:
    filter_col, main_col = st.columns([0.8, 3], gap="medium")

    with filter_col:
        st.markdown('<div class="left-filter-panel">', unsafe_allow_html=True)
        filters = render_filter_panel(df)
        st.markdown("</div>", unsafe_allow_html=True)

except Exception as e:
    logger.error(f"Filter panel error: {e}", exc_info=True)
    st.error(MSG_SIDEBAR_ERROR.format(str(e)))
    filters = {
        "year_range":      DEFAULT_YEAR_RANGE,
        "indicator":       DEFAULT_INDICATOR,
        "indicator_label": INDICATOR_LABELS.get(DEFAULT_INDICATOR, ""),
        "regions":         [],
        "countries":       [],
        "economic_tiers":  [],
        "include_eu_agg":  True,
        "include_flagged": True,
        "include_2025":    True,
        "val_range":       DEFAULT_VAL_RANGE,
    }

# ── Apply filters ────────────────────────────────────────────────────────
df_f   = apply_filters(df, filters, include_indicator=True)
df_all = apply_filters(df, filters, include_indicator=False)

logger.info(f"Filtered: {len(df_f)} records (indicator), {len(df_all)} (all)")

# ── Tabs ─────────────────────────────────────────────────────────────────
with main_col:
    tabs = st.tabs([
        "🏠 Executive Summary",
        "🗺️ Geographic Overview",
        "📈 Time Series & Trends",
        "🔬 Country Deep Dive",
        "⚖️ Comparative Analysis",
        "🔗 Correlation & Stats",
        "🤖 Forecasting & ML",
        "❌ Digital Exclusion",
        "📋 Data & Export",
    ])

    with tabs[0]:
        if df_f.empty:
            st.warning(MSG_NO_DATA)
        else:
            try:
                render_exec(df_f, metrics, filters)
            except Exception as e:
                logger.error(f"Executive tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Executive Summary: {e}")

    with tabs[1]:
        if df_f.empty:
            st.warning(MSG_NO_DATA)
        else:
            try:
                render_geo(df_f, metrics, filters)
            except Exception as e:
                logger.error(f"Geographic tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Geographic Overview: {e}")

    with tabs[2]:
        if df_f.empty:
            st.warning(MSG_NO_DATA)
        else:
            try:
                render_ts(df_f, filters)
            except Exception as e:
                logger.error(f"Time Series tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Time Series: {e}")

    with tabs[3]:
        try:
            render_dd(df, filters)
        except Exception as e:
            logger.error(f"Deep Dive tab: {e}", exc_info=True)
            st.error(f"❌ Error rendering Country Deep Dive: {e}")

    with tabs[4]:
        if df_all.empty:
            st.warning(MSG_NO_DATA)
        else:
            try:
                render_comp(df_all, filters)
            except Exception as e:
                logger.error(f"Comparative tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Comparative Analysis: {e}")

    with tabs[5]:
        if df_all.empty:
            st.warning(MSG_NO_DATA)
        else:
            try:
                render_corr(df_all, filters)
            except Exception as e:
                logger.error(f"Correlation tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Correlation: {e}")

    with tabs[6]:
        if metrics.empty:
            st.warning(MSG_METRICS_FAILED)
        else:
            try:
                render_ml(df, metrics, filters)
            except Exception as e:
                logger.error(f"ML tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Forecasting & ML: {e}")

    with tabs[7]:
        if df_all.empty:
            st.warning(MSG_NO_DATA)
        else:
            try:
                render_excl(df_all, filters)
            except Exception as e:
                logger.error(f"Exclusion tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Digital Exclusion: {e}")

    with tabs[8]:
        if df_all.empty:
            st.warning(MSG_NO_DATA)
        else:
            try:
                render_data(df_all, filters)
            except Exception as e:
                logger.error(f"Data tab: {e}", exc_info=True)
                st.error(f"❌ Error rendering Data & Export: {e}")

    # ── Footer ────────────────────────────────────────────────────────────
    st.markdown(FOOTER_HTML, unsafe_allow_html=True)