"""
utils/filter_panel.py (renamed from right_panel.py)
Left-side filter panel for the dashboard.
Includes hierarchical filters with collapsible Advanced section,
active filter counter, and year range validation.
"""

import streamlit as st
import pandas as pd
from typing import Dict, Tuple, List


def render_filter_panel(df: pd.DataFrame) -> Dict:
    """
    Render a vertical filter panel on the left side of the dashboard.

    Returns:
        Dictionary containing all filter selections
    """
    from utils.constants import DEFAULT_YEAR_RANGE, DEFAULT_INDICATOR, DEFAULT_VAL_RANGE
    from utils.data_loader import INDICATOR_LABELS

    # ── Year range ────────────────────────────────────────────────────────
    st.markdown("<div class='filter-section-title'>📅 Time Period</div>", unsafe_allow_html=True)
    years = sorted(df["year"].unique())

    year_start = st.selectbox("From Year", options=years, index=0, key="year_start_filter")
    year_end   = st.selectbox("To Year",   options=years, index=len(years) - 1, key="year_end_filter")

    # ── Validation: prevent inverted range ───────────────────────────────
    if year_start > year_end:
        st.warning("⚠️ 'From Year' must be ≤ 'To Year'. Resetting to full range.")
        year_start = years[0]
        year_end   = years[-1]

    year_range = (int(year_start), int(year_end))

    st.markdown("---")

    # ── Indicator ─────────────────────────────────────────────────────────
    st.markdown("<div class='filter-section-title'>📊 Indicator</div>", unsafe_allow_html=True)
    indicator: str = st.selectbox(
        "Select Indicator",
        options=list(INDICATOR_LABELS.keys()),
        format_func=lambda x: INDICATOR_LABELS[x],
        key="indicator_filter",
    )

    st.markdown("---")

    # ── Region ────────────────────────────────────────────────────────────
    st.markdown("<div class='filter-section-title'>🌍 Regions</div>", unsafe_allow_html=True)
    all_regions = sorted(df[df["region"] != "Other"]["region"].unique().tolist())
    selected_regions: list = st.multiselect(
        "Select Regions", options=all_regions, default=all_regions, key="regions_filter"
    )

    st.markdown("---")

    # ── Economic Tier ─────────────────────────────────────────────────────
    st.markdown("<div class='filter-section-title'>💰 Economic Tier</div>", unsafe_allow_html=True)
    econ_tiers = sorted(df["economic_tier"].unique().tolist())
    selected_tiers: list = st.multiselect(
        "Select Tiers", options=econ_tiers, default=econ_tiers, key="tiers_filter"
    )

    st.markdown("---")

    # ── Country ───────────────────────────────────────────────────────────
    st.markdown("<div class='filter-section-title'>📍 Countries</div>", unsafe_allow_html=True)
    available_countries = df[df["region"].isin(selected_regions)] if selected_regions else df
    country_options = sorted(
        available_countries[available_countries["country_code"] != "EU27_2020"]["country"].unique().tolist()
    )

    # FIXED: use set_index to guarantee correct country→ISO mapping
    country_iso_map = (
        available_countries[available_countries["country_code"] != "EU27_2020"]
        .drop_duplicates(subset=["country"])
        .set_index("country")["country_code"]
        .to_dict()
    )

    selected_countries: list = st.multiselect(
        "Select Countries", options=country_options, default=[], key="countries_filter"
    )
    selected_iso = [country_iso_map[n] for n in selected_countries if n in country_iso_map]

    st.markdown("---")

    # ── Advanced (collapsible) ────────────────────────────────────────────
    with st.expander("⚙️ Advanced Options", expanded=False):
        exclude_eu = st.toggle("Exclude EU Aggregate",    value=False, key="exclude_eu_filter")
        include_flagged = st.toggle("Include Flagged Data",   value=True,  key="include_flagged_filter")
        include_2025    = st.toggle("Include 2025 Provisional", value=True, key="include_2025_filter")

        st.markdown("<div class='filter-section-title'>📈 Usage % Range</div>", unsafe_allow_html=True)
        val_range: Tuple[float, float] = st.slider(
            "Adjust Range", 0.0, 100.0, DEFAULT_VAL_RANGE,
            step=0.1, format="%.1f%%",
            key="val_range_filter", label_visibility="collapsed",
        )

    st.markdown("---")

    # ── Active filter counter ─────────────────────────────────────────────
    active = sum([
        year_range != DEFAULT_YEAR_RANGE,
        indicator  != DEFAULT_INDICATOR,
        len(selected_regions) < len(all_regions),
        len(selected_tiers)   < len(econ_tiers),
        bool(selected_countries),
        exclude_eu,
        not include_flagged,
        not include_2025,
        val_range  != DEFAULT_VAL_RANGE,
    ])

    st.markdown(
        f"""
        <div class="right-panel-header">
            <span class="filter-title">🎛️ FILTERS</span>
            <span class="filter-counter" style="color:{'#00C2FF' if active else '#6B8CAE'}">
                {active} Active
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Reset only (Apply is redundant in Streamlit) ──────────────────────
    if st.button("↺ Reset All Filters", use_container_width=True, key="reset_filters_btn"):
        st.session_state.clear()
        st.rerun()

    return {
        "year_range":       year_range,
        "indicator":        indicator,
        "indicator_label":  INDICATOR_LABELS.get(indicator, "Unknown"),
        "regions":          selected_regions,
        "countries":        selected_iso,
        "economic_tiers":   selected_tiers,
        "include_eu_agg":   not exclude_eu,
        "include_flagged":  include_flagged,
        "include_2025":     include_2025,
        "val_range":        val_range,
    }
