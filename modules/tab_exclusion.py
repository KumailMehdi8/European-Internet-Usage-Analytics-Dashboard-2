"""
pages/tab_exclusion.py  —  Digital Exclusion
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.chart_utils import (
    style_fig, make_kpi_html, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_RED, ACCENT_PURPLE,
    TEXT_PRIMARY, TEXT_MUTED, BG_CARD, GRID_COLOR, BORDER_COLOR, BG_PLOT,
    REGION_COLORS
)
from utils.data_loader import FLAG_EMOJI

def render(df_f: pd.DataFrame, filters: dict):
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">❌ Digital Exclusion Analysis</div>', unsafe_allow_html=True)
    
    # Filter for Digital Exclusion indicator (I_IUX)
    df_excl = df_f[df_f["indicator_code"] == "I_IUX"].copy()
    
    if df_excl.empty:
        st.warning("No Digital Exclusion data available for the current filters.")
        return

    # ── 1. KPI Cards for Exclusion ──────────────────────────────────────────
    # EU Avg Exclusion
    eu_excl = df_excl[df_excl["country_code"] == "EU27_2020"]
    if not eu_excl.empty:
        latest_eu = eu_excl.sort_values("year").iloc[-1]["value"]
        prev_eu   = eu_excl.sort_values("year").iloc[-2]["value"] if len(eu_excl) > 1 else latest_eu
    else:
        tmp = df_excl[df_excl["country_code"] != "EU27_2020"]
        latest_eu = tmp[tmp["year"] == tmp["year"].max()]["value"].mean()
        prev_eu   = tmp[tmp["year"] == (tmp["year"].max()-1)]["value"].mean()
    
    delta_eu = latest_eu - prev_eu
    
    # Highest exclusion country
    latest_yr = df_excl[df_excl["country_code"] != "EU27_2020"]["year"].max()
    df_latest = df_excl[(df_excl["year"] == latest_yr) & (df_excl["country_code"] != "EU27_2020")]
    
    if not df_latest.empty:
        max_excl = df_latest.loc[df_latest["value"].idxmax()]
        min_excl = df_latest.loc[df_latest["value"].idxmin()]
    else:
        max_excl = min_excl = None

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(make_kpi_html(
            "EU Avg Exclusion", f"{latest_eu:.1f}%",
            delta=f"{delta_eu:+.1f}pp YoY",
            delta_positive=(delta_eu <= 0), # Decrease in exclusion is positive
            icon="🇪🇺", subtitle="Never used internet"
        ), unsafe_allow_html=True)
    with k2:
        if max_excl is not None:
            st.markdown(make_kpi_html(
                "Highest Exclusion", f"{max_excl['value']:.1f}%",
                icon="⚠️", subtitle=f"{FLAG_EMOJI.get(max_excl['country_code'],'')} {max_excl['country']}"
            ), unsafe_allow_html=True)
    with k3:
        if min_excl is not None:
            st.markdown(make_kpi_html(
                "Most Digitally Inclusive", f"{min_excl['value']:.1f}%",
                icon="✅", subtitle=f"{FLAG_EMOJI.get(min_excl['country_code'],'')} {min_excl['country']}"
            ), unsafe_allow_html=True)
    with k4:
        st.markdown(make_kpi_html(
            "Exclusion Gap", f"{(max_excl['value'] - min_excl['value']):.1f}pp",
            icon="↔️", subtitle="Max vs Min exclusion"
        ), unsafe_allow_html=True)

    # ── 2. Exclusion Trends ─────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_map, col_scatter = st.columns([1.2, 1])
    
    with col_map:
        st.markdown('<div class="section-pill">🗺️ Exclusion Choropleth</div>', unsafe_allow_html=True)
        
        # ISO3 mapping (can be imported or redefined, let's redefine for simplicity)
        ISO3_MAP = {
            "AL":"ALB","AT":"AUT","BA":"BIH","BE":"BEL","BG":"BGR","CH":"CHE",
            "CY":"CYP","CZ":"CZE","DE":"DEU","DK":"DNK","EE":"EST","EL":"GRC",
            "ES":"ESP","FI":"FIN","FR":"FRA","HR":"HRV","HU":"HUN",
            "IE":"IRL","IS":"ISL","IT":"ITA","LT":"LTU","LU":"LUX","LV":"LVA",
            "ME":"MNE","MK":"MKD","MT":"MLT","NL":"NLD","NO":"NOR","PL":"POL",
            "PT":"PRT","RO":"ROU","RS":"SRB","SE":"SWE","SI":"SVN","SK":"SVK",
            "TR":"TUR","UK":"GBR","XK":"XKX",
        }
        
        df_latest_map = df_latest.copy()
        df_latest_map["iso3"] = df_latest_map["country_code"].map(ISO3_MAP)
        df_latest_map = df_latest_map.dropna(subset=["iso3"])
        
        fig_excl_map = px.choropleth(
            df_latest_map, locations="iso3", locationmode="ISO-3",
            color="value", hover_name="country",
            color_continuous_scale="Reds",
            scope="europe",
            title=f"Never Used Internet (%) · {latest_yr}",
            labels={"value": "Never Used %"}
        )
        fig_excl_map = style_fig(fig_excl_map, "", 400)
        fig_excl_map.update_layout(
            geo=dict(bgcolor="rgba(0,0,0,0)", showframe=False, scope="europe")
        )
        st.plotly_chart(fig_excl_map, use_container_width=True)

    with col_scatter:
        st.markdown('<div class="section-pill">⚖️ Exclusion vs Penetration</div>', unsafe_allow_html=True)
        # Scatter of I_IUX vs I_ILT12
        df_scat = df_f[df_f["year"] == latest_yr].pivot_table(
            index=["country", "region"], columns="indicator_code", values="value"
        ).reset_index()
        
        if "I_IUX" in df_scat.columns and "I_ILT12" in df_scat.columns:
            fig_excl_scat = px.scatter(
                df_scat, x="I_ILT12", y="I_IUX",
                color="region", hover_name="country",
                color_discrete_map=REGION_COLORS,
                title=f"Penetration vs Exclusion ({latest_yr})",
                labels={"I_ILT12": "Active Users (Last 12M %)", "I_IUX": "Never Used (%)"},
                trendline="ols", trendline_color_override=ACCENT_GOLD
            )
            fig_excl_scat = style_fig(fig_excl_scat, "Correlation Analysis", 400)
            st.plotly_chart(fig_excl_scat, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)
