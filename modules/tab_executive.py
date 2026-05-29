"""
modules/tab_executive.py  —  Executive Summary
High-level KPIs, dynamic AI insights (visually prominent), sparklines, top/bottom performers.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import logging
from typing import Optional, Dict
from utils.chart_utils import (
    style_fig, make_kpi_html, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD,
    ACCENT_RED, ACCENT_PURPLE, TEXT_PRIMARY, TEXT_MUTED, BG_CARD, GRID_COLOR,
    BORDER_COLOR, BG_PLOT, REGION_COLORS,
)
from utils.data_loader import INDICATOR_LABELS, FLAG_EMOJI, load_data, apply_filters
from utils.constants import MAX_COUNTRIES_SPARKLINE, SPARKLINE_COLS_PER_ROW, SPARKLINE_HEIGHT

logger = logging.getLogger(__name__)


def generate_ai_insights(df_f, metrics, filters):
    """Generates dynamic natural-language insights based on current filtered data."""
    if df_f.empty or metrics.empty:
        return None

    indicator_name = INDICATOR_LABELS.get(filters["indicator"], "this metric")
    latest_yr  = df_f["year"].max()
    df_latest  = df_f[df_f["year"] == latest_yr]
    if df_latest.empty:
        return None

    avg_val = df_latest["value"].mean()

    top_row    = df_latest.sort_values("value", ascending=False).iloc[0]
    bottom_row = df_latest.sort_values("value").iloc[0]

    fast_df  = metrics.sort_values("growth_pp", ascending=False)
    fastest  = fast_df.iloc[0] if not fast_df.empty else None

    reg_avg  = df_latest.groupby("region")["value"].mean().sort_values(ascending=False)
    top_reg  = reg_avg.index[0] if not reg_avg.empty else "N/A"
    top_reg_val = reg_avg.iloc[0] if not reg_avg.empty else 0

    divide = top_row["value"] - bottom_row["value"]

    points = [
        f"🏆 <b>{FLAG_EMOJI.get(top_row['country_code'], '')} {top_row['country']}</b> leads "
        f"with <b>{top_row['value']:.1f}%</b> penetration.",
    ]
    if fastest is not None:
        points.append(
            f"🚀 <b>{FLAG_EMOJI.get(fastest['country_code'], '')} {fastest['country']}</b> is the fastest "
            f"growing nation, up <b>{fastest['growth_pp']:.1f}pp</b> since {metrics['earliest_year'].min():.0f}."
        )
    points += [
        f"🌍 <b>{top_reg}</b> is the top-performing region, averaging <b>{top_reg_val:.1f}%</b>.",
        f"⚠️ Digital divide: <b>{divide:.1f}pp</b> gap between "
        f"{top_row['country']} and {bottom_row['country']} ({bottom_row['value']:.1f}%).",
    ]

    return {
        "indicator_name": indicator_name,
        "latest_yr":      latest_yr,
        "avg_val":        avg_val,
        "points":         points,
    }


def render(df_f: pd.DataFrame, metrics: pd.DataFrame, filters: dict):
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)

    # ── Start-here guidance ───────────────────────────────────────────────
    st.markdown(
        """
        <div style="background:rgba(0,194,255,0.07);border:1px solid rgba(0,194,255,0.2);
             border-left:4px solid #00C2FF;border-radius:8px;padding:0.65rem 1rem;
             margin-bottom:1rem;font-size:0.82rem;color:#6B8CAE">
          <b style="color:#00C2FF">👋 Start here →</b>
          Use the filter panel on the left to select a year range, indicator, and countries.
          Explore deeper analysis in the tabs above.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── 1. KPI Cards ──────────────────────────────────────────────────────
    st.markdown('<div class="kpi-row">', unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)

    latest_yr  = df_f["year"].max()
    df_latest  = df_f[df_f["year"] == latest_yr]
    sel_avg    = df_latest["value"].mean()
    prev_yr    = latest_yr - 1
    prev_avg   = df_f[df_f["year"] == prev_yr]["value"].mean() if prev_yr in df_f["year"].values else sel_avg
    delta_avg  = sel_avg - prev_avg

    with k1:
        st.markdown(make_kpi_html(
            "Selection Average", f"{sel_avg:.1f}%",
            delta=f"{delta_avg:+.1f}pp YoY",
            delta_positive=(delta_avg >= 0),
            icon="📊", subtitle=f"Across selected countries ({latest_yr})",
        ), unsafe_allow_html=True)

    # EU27 benchmark — fetched from FULL data, not the filtered slice
    with k2:
        try:
            df_full   = load_data()
            eu_series = df_full[
                (df_full["country_code"] == "EU27_2020") &
                (df_full["indicator_code"] == filters["indicator"])
            ].sort_values("year")

            if not eu_series.empty:
                eu_val  = eu_series.iloc[-1]["value"]
                eu_prev = eu_series.iloc[-2]["value"] if len(eu_series) > 1 else eu_val
                eu_delta = eu_val - eu_prev
                eu_yr    = int(eu_series.iloc[-1]["year"])
                gap_to_eu = sel_avg - eu_val
                st.markdown(make_kpi_html(
                    "EU27 Benchmark", f"{eu_val:.1f}%",
                    delta=f"{eu_delta:+.1f}pp YoY",
                    delta_positive=(eu_delta >= 0),
                    icon="🇪🇺", subtitle=f"Selection gap: {gap_to_eu:+.1f}pp",
                ), unsafe_allow_html=True)
            else:
                st.markdown(make_kpi_html("EU27 Benchmark", "N/A", icon="🇪🇺"), unsafe_allow_html=True)
        except Exception as e:
            logger.error(f"EU27 KPI error: {e}")
            st.markdown(make_kpi_html("EU27 Benchmark", "N/A", icon="🇪🇺"), unsafe_allow_html=True)

    # Top performer
    with k3:
        if not df_latest.empty:
            top_row = df_latest.sort_values("value", ascending=False).iloc[0]
            flag    = FLAG_EMOJI.get(top_row["country_code"], "")
            st.markdown(make_kpi_html(
                "Top Performer", f"{top_row['value']:.1f}%",
                icon=flag, subtitle=top_row["country"],
            ), unsafe_allow_html=True)

    # Countries in scope
    with k4:
        n_countries = df_latest[df_latest["country_code"] != "EU27_2020"]["country"].nunique()
        n_years     = df_f["year"].nunique()
        st.markdown(make_kpi_html(
            "Data Scope", f"{n_countries} Countries",
            icon="🌍", subtitle=f"{n_years} years in selected range",
        ), unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # ── 2. AI Insight Card (prominent) ───────────────────────────────────
    insights = generate_ai_insights(df_f, metrics, filters)
    if insights:
        bullet_html = "".join(
            f'<div style="margin-bottom:6px;font-size:0.87rem;line-height:1.55;color:{TEXT_PRIMARY}">'
            f'{p}</div>'
            for p in insights["points"]
        )
        st.markdown(
            f"""
            <div style="background:linear-gradient(135deg,#071A35 0%,#0C2040 100%);
                 border:1px solid rgba(0,194,255,0.3);border-left:4px solid #00C2FF;
                 border-radius:10px;padding:1.1rem 1.3rem;margin-bottom:1.25rem">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px">
                <span style="font-size:1.1rem">🤖</span>
                <span style="font-family:'Sora',sans-serif;font-size:0.8rem;font-weight:600;
                     color:#00C2FF;text-transform:uppercase;letter-spacing:.08em">
                  AI Insights · {insights['indicator_name']} · {insights['latest_yr']}
                </span>
                <span style="margin-left:auto;font-size:0.75rem;color:{TEXT_MUTED}">
                  European avg: <b style="color:{ACCENT_GOLD}">{insights['avg_val']:.1f}%</b>
                </span>
              </div>
              {bullet_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── 3. Time-series overview + region breakdown ────────────────────────
    col_ts, col_reg = st.columns([1.6, 1])

    with col_ts:
        st.markdown('<div class="section-pill">📈 Trend Overview (EU27 vs Selection Avg)</div>', unsafe_allow_html=True)

        df_agg = (
            df_f[df_f["indicator_code"] == filters["indicator"]]
            .groupby("year")["value"]
            .mean()
            .reset_index()
        )
        eu_ts = (
            df_full[
                (df_full["country_code"] == "EU27_2020") &
                (df_full["indicator_code"] == filters["indicator"])
            ].sort_values("year")
            if "df_full" in dir() else pd.DataFrame()
        )

        fig_ts = go.Figure()
        fig_ts.add_trace(go.Scatter(
            x=df_agg["year"], y=df_agg["value"],
            name="Selection Average",
            line=dict(color=ACCENT_BLUE, width=2.5),
            mode="lines+markers", marker=dict(size=5),
            fill="tozeroy", fillcolor="rgba(0,194,255,0.06)",
            hovertemplate="%{x}: <b>%{y:.1f}%</b><extra>Selection Avg</extra>",
        ))
        if not eu_ts.empty:
            fig_ts.add_trace(go.Scatter(
                x=eu_ts["year"], y=eu_ts["value"],
                name="EU27 Average",
                line=dict(color=ACCENT_GOLD, width=2, dash="dash"),
                mode="lines",
                hovertemplate="%{x}: <b>%{y:.1f}%</b><extra>EU27</extra>",
            ))
        fig_ts = style_fig(fig_ts, "", 300)
        fig_ts.update_layout(
            xaxis=dict(dtick=1, showline=True, linecolor=BORDER_COLOR),
            yaxis=dict(ticksuffix="%", range=[0, 105]),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_ts, use_container_width=True)

    with col_reg:
        st.markdown('<div class="section-pill">🌍 Regional Breakdown</div>', unsafe_allow_html=True)

        reg_df = (
            df_f[
                (df_f["indicator_code"] == filters["indicator"]) &
                (df_f["year"] == latest_yr) &
                (df_f["country_code"] != "EU27_2020")
            ]
            .groupby("region")["value"]
            .mean()
            .sort_values(ascending=True)
            .reset_index()
        )

        fig_reg = go.Figure(go.Bar(
            x=reg_df["value"],
            y=reg_df["region"],
            orientation="h",
            marker=dict(
                color=[REGION_COLORS.get(r, ACCENT_BLUE) for r in reg_df["region"]],
                line=dict(color="rgba(0,0,0,0)"),
            ),
            text=reg_df["value"].apply(lambda v: f"{v:.1f}%"),
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=10),
            hovertemplate="<b>%{y}</b><br>Avg: %{x:.1f}%<extra></extra>",
        ))
        fig_reg = style_fig(fig_reg, "", 300)
        fig_reg.update_layout(
            xaxis=dict(range=[0, 105], ticksuffix="%"),
            margin=dict(l=10, r=60, t=20, b=40),
        )
        st.plotly_chart(fig_reg, use_container_width=True)

    # ── 4. Sparkline Grid ────────────────────────────────────────────────
    st.markdown('<div class="section-pill">⚡ Country Sparklines</div>', unsafe_allow_html=True)
    st.caption("Mini trend lines for each country in your selection.")

    df_spark = df_f[
        (df_f["indicator_code"] == filters["indicator"]) &
        (df_f["country_code"] != "EU27_2020")
    ].sort_values(["country", "year"])

    spark_countries = df_spark["country"].unique()[:MAX_COUNTRIES_SPARKLINE]
    cols = st.columns(SPARKLINE_COLS_PER_ROW)

    for i, ctry in enumerate(spark_countries):
        cdf  = df_spark[df_spark["country"] == ctry].sort_values("year")
        code = cdf["country_code"].iloc[0]
        flag = FLAG_EMOJI.get(code, "")
        lv   = cdf["value"].iloc[-1] if len(cdf) else 0
        trend_color = ACCENT_TEAL if (cdf["value"].iloc[-1] >= cdf["value"].iloc[0] if len(cdf) > 1 else True) else ACCENT_RED

        fig_sp = go.Figure(go.Scatter(
            x=cdf["year"], y=cdf["value"],
            mode="lines",
            line=dict(color=trend_color, width=1.5),
            fill="tozeroy",
            fillcolor=f"rgba(0,255,178,0.06)" if trend_color == ACCENT_TEAL else f"rgba(255,77,109,0.06)",
            hovertemplate="<b>%{x}</b><br>%{y:.1f}%<extra></extra>",
        ))
        fig_sp.update_layout(
            height=SPARKLINE_HEIGHT,
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False, range=[0, 105]),
            showlegend=False,
            hoverlabel=dict(
                bgcolor="#0C1A2E",
                bordercolor="#1A3A5C",
                font=dict(color="#E0EAF4", family="DM Sans, sans-serif", size=12),
            ),
        )
        with cols[i % SPARKLINE_COLS_PER_ROW]:
            st.markdown(
                f'<div style="font-size:0.7rem;color:{TEXT_MUTED};text-align:center">'
                f'{flag} {ctry}<br><b style="color:{trend_color}">{lv:.0f}%</b></div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(fig_sp, use_container_width=True, config={"displayModeBar": False})

    st.markdown("</div>", unsafe_allow_html=True)