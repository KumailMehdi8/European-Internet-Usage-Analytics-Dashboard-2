"""
pages/tab_comparative.py  —  Comparative Analysis
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.chart_utils import (
    style_fig, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_RED, ACCENT_PURPLE,
    TEXT_PRIMARY, TEXT_MUTED, BG_CARD, GRID_COLOR, BORDER_COLOR, BG_PLOT,
    REGION_COLORS, country_color_map
)
from utils.data_loader import INDICATOR_LABELS, FLAG_EMOJI

def render(df_f: pd.DataFrame, filters: dict):
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">⚖️ Comparative Analysis</div>', unsafe_allow_html=True)
    
    # ── Controls ─────────────────────────────────────────────────────────────
    col_c1, col_c2 = st.columns([2, 1])
    
    all_countries = sorted(df_f[df_f["country_code"] != "EU27_2020"]["country"].unique().tolist())
    selected_countries = col_c1.multiselect(
        "👥 Select Countries to Compare",
        options=all_countries,
        default=all_countries[:3] if len(all_countries) >= 3 else all_countries,
        key="comp_countries"
    )
    
    selected_year = col_c2.selectbox(
        "📅 Analysis Year",
        sorted(df_f["year"].unique(), reverse=True),
        index=0,
        key="comp_year"
    )

    if not selected_countries:
        st.warning("Please select at least one country to compare.")
        return

    # Filter data
    df_comp = df_f[
        (df_f["country"].isin(selected_countries)) &
        (df_f["year"] == selected_year)
    ]

    # ── 1. Grouped Bar Chart: Indicators by Country ────────────────────────
    st.markdown('<div class="section-pill">📊 Indicator Comparison</div>', unsafe_allow_html=True)
    
    fig_comp_bar = px.bar(
        df_comp,
        x="indicator_short",
        y="value",
        color="country",
        barmode="group",
        text="value",
        title=f"Cross-Indicator Comparison ({selected_year})",
        color_discrete_sequence=px.colors.qualitative.Plotly,
        labels={"value": "Usage (%)", "indicator_short": "Indicator", "country": "Country"}
    )
    fig_comp_bar.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig_comp_bar = style_fig(fig_comp_bar, f"Indicator Comparison ({selected_year})", 450)
    fig_comp_bar.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_comp_bar, use_container_width=True)

    # ── 2. Parallel Coordinates / Slope Chart ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_slope, col_scatter = st.columns([1, 1])
    
    with col_slope:
        st.markdown('<div class="section-pill">📉 Growth Trajectory (Start vs End)</div>', unsafe_allow_html=True)
        
        # Get start and end years for selected countries
        df_slope = df_f[df_f["country"].isin(selected_countries) & (df_f["indicator_code"] == filters["indicator"])]
        min_yr = df_slope["year"].min()
        max_yr = df_slope["year"].max()
        
        df_slope = df_slope[df_slope["year"].isin([min_yr, max_yr])]
        
        fig_slope = px.line(
            df_slope,
            x="year",
            y="value",
            color="country",
            markers=True,
            title=f"Trajectory: {min_yr} vs {max_yr}",
            color_discrete_sequence=px.colors.qualitative.Plotly
        )
        fig_slope = style_fig(fig_slope, f"Trajectory ({min_yr} vs {max_yr})", 400)
        fig_slope.update_layout(
            xaxis=dict(dtick=max_yr-min_yr)
        )
        st.plotly_chart(fig_slope, use_container_width=True)

    with col_scatter:
        st.markdown('<div class="section-pill">🎯 Indicator Correlation</div>', unsafe_allow_html=True)
        
        # Compare two indicators
        ind_list = list(INDICATOR_LABELS.values())
        ind_x = st.selectbox("X-Axis Indicator", ind_list, index=0, key="comp_ind_x")
        ind_y = st.selectbox("Y-Axis Indicator", ind_list, index=3, key="comp_ind_y")
        
        df_scatter = df_f[df_f["year"] == selected_year].pivot_table(
            index=["country", "region"], columns="indicator_short", values="value"
        ).reset_index()
        
        fig_scat = px.scatter(
            df_scatter,
            x=ind_x,
            y=ind_y,
            color="region",
            hover_name="country",
            title=f"{ind_x} vs {ind_y} ({selected_year})",
            color_discrete_map=REGION_COLORS,
            trendline="ols",
            trendline_color_override=ACCENT_GOLD
        )
        fig_scat.update_traces(marker=dict(size=10, line=dict(width=1, color="white")))
        fig_scat = style_fig(fig_scat, f"Correlation Analysis ({selected_year})", 340)
        st.plotly_chart(fig_scat, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)
