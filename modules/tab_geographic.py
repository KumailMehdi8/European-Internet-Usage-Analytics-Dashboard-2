"""
modules/tab_geographic.py  —  Geographic Overview
Includes: animated choropleth timeline, static choropleth, bar ranking.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.chart_utils import (
    style_fig, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_RED, ACCENT_PURPLE,
    TEXT_PRIMARY, TEXT_MUTED, BG_CARD, GRID_COLOR, BORDER_COLOR, BG_PLOT,
)
from utils.data_loader import FLAG_EMOJI

# ISO-Alpha-3 mapping for choropleth
ISO3 = {
    "AL": "ALB", "AT": "AUT", "BA": "BIH", "BE": "BEL", "BG": "BGR", "CH": "CHE",
    "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK", "EE": "EST", "EL": "GRC",
    "ES": "ESP", "EU27_2020": "", "FI": "FIN", "FR": "FRA", "HR": "HRV", "HU": "HUN",
    "IE": "IRL", "IS": "ISL", "IT": "ITA", "LT": "LTU", "LU": "LUX", "LV": "LVA",
    "ME": "MNE", "MK": "MKD", "MT": "MLT", "NL": "NLD", "NO": "NOR", "PL": "POL",
    "PT": "PRT", "RO": "ROU", "RS": "SRB", "SE": "SWE", "SI": "SVN", "SK": "SVK",
    "TR": "TUR", "UK": "GBR", "XK": "XKX",
}


def render(df_f: pd.DataFrame, metrics: pd.DataFrame, filters: dict):
    ind   = filters["indicator"]
    label = filters["indicator_label"]
    yr0, yr1 = filters["year_range"]

    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">🗺️ Geographic Overview</div>', unsafe_allow_html=True)
    st.markdown(f"### Internet Penetration by Country · {label}")

    # ── Controls ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns([1.5, 1.5, 1, 1])
    selected_year = c1.selectbox(
        "📅 Map Year", sorted(df_f["year"].unique(), reverse=True),
        index=0, key="geo_year",
    )
    color_scale = c2.selectbox(
        "🎨 Color Scale", ["Blues", "Viridis", "Plasma", "RdYlGn", "Teal"],
        index=0, key="geo_color",
    )
    top_n   = c3.selectbox("🏆 Top N", [5, 10, 15, 20, "All"], index=1, key="geo_topn")
    sort_by = c4.selectbox("Sort By", ["Latest Value", "Growth (pp)", "Country Name"], key="geo_sort")

    if color_scale == "Teal":
        color_scale = [[0, "#0C1A2E"], [0.5, "#0077B6"], [1, "#00FFB2"]]

    # Prepare single-year data
    df_yr = df_f[
        (df_f["indicator_code"] == ind) &
        (df_f["year"] == selected_year) &
        (df_f["country_code"] != "EU27_2020")
    ].copy()
    df_yr["iso3"] = df_yr["country_code"].map(ISO3)
    df_yr = df_yr.dropna(subset=["value", "iso3"])
    df_yr = df_yr[df_yr["iso3"] != ""]

    # ── Choropleth tabs: Static | Animated ───────────────────────────────
    map_tab1, map_tab2 = st.tabs(["📍 Static Map", "▶️ Animated Timeline"])

    with map_tab1:
        if not df_yr.empty:
            fig_map = px.choropleth(
                df_yr,
                locations="iso3",
                locationmode="ISO-3",
                color="value",
                hover_name="country",
                hover_data={"iso3": False, "value": ":.1f", "year": True, "region": True},
                color_continuous_scale=color_scale,
                range_color=[df_yr["value"].min() * 0.9, 100],
                scope="europe",
                labels={"value": "Usage %"},
                title=f"{label} · {selected_year}",
            )
            fig_map.update_layout(
                height=450,
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                coloraxis_colorbar=dict(
                            title=dict(
                                text="Usage %",
                                font=dict(color=TEXT_PRIMARY)
                            ),
                            tickfont=dict(color=TEXT_PRIMARY),
               ),
                geo=dict(
                    bgcolor="rgba(0,0,0,0)",
                    showframe=False,
                    showcoastlines=True,
                    coastlinecolor=BORDER_COLOR,
                    landcolor="#0A1628",
                    showlakes=False,
                ),
                hoverlabel=dict(
                    bgcolor="#0C1A2E",
                    bordercolor="#1A3A5C",
                    font=dict(color="#E0EAF4", family="DM Sans, sans-serif", size=13),
                ),
            )
            st.plotly_chart(fig_map, use_container_width=True)
        else:
            st.warning("No map data available for the selected filters.")

    with map_tab2:
        st.caption("▶ Click Play to watch internet adoption spread across Europe year by year.")

        # Prepare all-year data for animation
        df_anim = df_f[
            (df_f["indicator_code"] == ind) &
            (df_f["country_code"] != "EU27_2020")
        ].copy()
        df_anim["iso3"] = df_anim["country_code"].map(ISO3)
        df_anim = df_anim.dropna(subset=["value", "iso3"])
        df_anim = df_anim[df_anim["iso3"] != ""]
        df_anim["year_str"] = df_anim["year"].astype(str)

        if not df_anim.empty:
            fig_anim = px.choropleth(
                df_anim.sort_values("year"),
                locations="iso3",
                locationmode="ISO-3",
                color="value",
                animation_frame="year_str",
                hover_name="country",
                hover_data={"iso3": False, "value": ":.1f", "region": True},
                color_continuous_scale=color_scale if isinstance(color_scale, list) else "Blues",
                range_color=[30, 100],
                scope="europe",
                labels={"value": "Usage %"},
                title=f"{label} — Timeline {yr0}–{yr1}",
            )
            fig_anim.update_layout(
                height=480,
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                coloraxis_colorbar=dict(
                    title=dict(
                        text="Usage %",
                        font=dict(color=TEXT_PRIMARY)
                    ),
                tickfont=dict(color=TEXT_PRIMARY),
                ),
                geo=dict(
                    bgcolor="rgba(0,0,0,0)",
                    showframe=False,
                    showcoastlines=True,
                    coastlinecolor=BORDER_COLOR,
                    landcolor="#0A1628",
                ),
                sliders=[{"currentvalue": {"prefix": "Year: "}}],
                hoverlabel=dict(
                    bgcolor="#0C1A2E",
                    bordercolor="#1A3A5C",
                    font=dict(color="#E0EAF4", family="DM Sans, sans-serif", size=13),
                ),
            )
            fig_anim.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 700
            fig_anim.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = 300
            st.plotly_chart(fig_anim, use_container_width=True)
        else:
            st.warning("No data available for animation.")

    # ── Bar Ranking ───────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-pill">🏆 Country Rankings</div>', unsafe_allow_html=True)

    if not df_yr.empty:
        # Merge growth info from metrics for sorting
        rank_df = df_yr.copy()
        if not metrics.empty:
            rank_df = rank_df.merge(
                metrics[["country_code", "growth_pp"]].drop_duplicates(),
                on="country_code", how="left",
            )
        else:
            rank_df["growth_pp"] = 0

        if sort_by == "Latest Value":
            rank_df = rank_df.sort_values("value", ascending=False)
        elif sort_by == "Growth (pp)":
            rank_df = rank_df.sort_values("growth_pp", ascending=False)
        else:
            rank_df = rank_df.sort_values("country")

        if top_n != "All":
            rank_df = rank_df.head(int(top_n))

        rank_df["label"] = rank_df.apply(
            lambda r: f"{FLAG_EMOJI.get(r['country_code'], '')} {r['country']}", axis=1
        )

        colors = [
            ACCENT_TEAL if i == 0 else (ACCENT_BLUE if i < 3 else ACCENT_PURPLE)
            for i in range(len(rank_df))
        ]

        fig_bar = go.Figure(go.Bar(
            x=rank_df["value"],
            y=rank_df["label"],
            orientation="h",
            marker=dict(color=colors, line=dict(color="rgba(0,0,0,0)")),
            text=rank_df["value"].apply(lambda v: f"{v:.1f}%"),
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=10),
            hovertemplate="<b>%{y}</b><br>Usage: %{x:.1f}%<extra></extra>",
        ))
        h = max(350, len(rank_df) * 30)
        fig_bar = style_fig(fig_bar, f"Ranking · {label} ({selected_year})", h)
        fig_bar.update_layout(
            xaxis=dict(range=[0, 105], ticksuffix="%"),
            yaxis=dict(autorange="reversed"),
            margin=dict(l=10, r=60, t=50, b=40),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)
