"""
pages/tab_correlation.py  —  Correlation & Stats
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.chart_utils import (
    style_fig, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_RED, ACCENT_PURPLE,
    TEXT_PRIMARY, TEXT_MUTED, BG_CARD, GRID_COLOR, BORDER_COLOR, BG_PLOT,
    REGION_COLORS
)

def render(df_f: pd.DataFrame, filters: dict):
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">🔗 Correlation & Stats</div>', unsafe_allow_html=True)
    
    # Prepare wide data for correlation
    df_wide = df_f.pivot_table(
        index=["country", "region", "economic_tier", "year"],
        columns="indicator_short",
        values="value"
    ).reset_index()

    # ── 1. Correlation Heatmap ──────────────────────────────────────────────
    st.markdown('<div class="section-pill">🌡️ Indicator Correlation Matrix</div>', unsafe_allow_html=True)
    
    corr = df_wide[list(df_f["indicator_short"].unique())].corr()
    
    fig_corr = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.index,
        colorscale='RdBu',
        zmin=-1, zmax=1,
        text=np.round(corr.values, 2),
        texttemplate="%{text}",
        hoverinfo='z'
    ))
    fig_corr = style_fig(fig_corr, "Indicator Correlation Matrix", 400)
    fig_corr.update_layout(
        xaxis=dict(side="top")
    )
    st.plotly_chart(fig_corr, use_container_width=True)

    # ── 2. Scatter Matrix & Distribution ───────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_scat, col_dist = st.columns([1.5, 1])
    
    with col_scat:
        st.markdown('<div class="section-pill">🎯 Indicator Relationships</div>', unsafe_allow_html=True)
        inds = list(df_f["indicator_short"].unique())
        sel_inds = st.multiselect("Select Indicators for Matrix", inds, default=inds[:3])
        
        if len(sel_inds) >= 2:
            fig_matrix = px.scatter_matrix(
                df_wide,
                dimensions=sel_inds,
                color="region",
                color_discrete_map=REGION_COLORS,
                hover_name="country",
                opacity=0.7
            )
            fig_matrix = style_fig(fig_matrix, "Scatter Matrix", 500)
            fig_matrix.update_layout(
                font=dict(size=9)
            )
            st.plotly_chart(fig_matrix, use_container_width=True)
        else:
            st.info("Select at least 2 indicators to see the relationship matrix.")

    with col_dist:
        st.markdown('<div class="section-pill">📊 Value Distribution</div>', unsafe_allow_html=True)
        sel_ind_dist = st.selectbox("Select Indicator for Distribution", inds)
        
        fig_hist = px.histogram(
            df_wide,
            x=sel_ind_dist,
            color="region",
            marginal="box",
            color_discrete_map=REGION_COLORS,
            title=f"Distribution of {sel_ind_dist}"
        )
        fig_hist = style_fig(fig_hist, f"Distribution: {sel_ind_dist}", 440)
        st.plotly_chart(fig_hist, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)
