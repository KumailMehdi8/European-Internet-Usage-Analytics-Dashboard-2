"""
pages/tab_timeseries.py  —  Time Series & Trends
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
    ind   = filters["indicator"]
    label = filters["indicator_label"]

    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">📈 Time Series & Trends</div>', unsafe_allow_html=True)
    st.markdown(f"### Temporal Analysis · {label}")

    # ── Controls ─────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
    highlight = c1.selectbox(
        "🔦 Highlight Country",
        ["None"] + sorted(df_f["country"].unique().tolist()),
        key="ts_highlight"
    )
    show_eu_avg  = c2.toggle("Show EU Avg Band", value=True, key="ts_eu")
    show_trend   = c3.toggle("Show Trendline",   value=False, key="ts_trend")
    yoy_dir      = c4.selectbox("YoY Filter", ["All","Increases","Decreases"], key="ts_yoy")

    df_ts = df_f[
        (df_f["indicator_code"] == ind) &
        (df_f["country_code"] != "EU27_2020")
    ].sort_values(["country","year"])

    countries = df_ts["country"].unique().tolist()
    color_map  = country_color_map(countries)

    # ── Multi-line time series ────────────────────────────────────────────────
    st.markdown('<div class="section-pill">📉 Multi-Country Time Series</div>', unsafe_allow_html=True)

    fig_ts = go.Figure()

    # EU band
    if show_eu_avg:
        eu_df = df_f[(df_f["indicator_code"] == ind) & (df_f["country_code"] == "EU27_2020")].sort_values("year")
        if len(eu_df):
            fig_ts.add_trace(go.Scatter(
                x=eu_df["year"], y=eu_df["value"],
                name="EU27 Average",
                line=dict(color="rgba(255,209,102,0.9)", width=2, dash="dash"),
                mode="lines",
                hovertemplate="EU27 Avg %{x}: <b>%{y:.1f}%</b><extra></extra>",
            ))

    for ctry in countries:
        cdf = df_ts[df_ts["country"] == ctry].sort_values("year")
        code = cdf["country_code"].iloc[0]
        is_highlight = (ctry == highlight)
        opacity = 1.0 if (highlight == "None" or is_highlight) else 0.18
        width   = 2.5 if is_highlight else 1.2

        fig_ts.add_trace(go.Scatter(
            x=cdf["year"], y=cdf["value"],
            name=f"{FLAG_EMOJI.get(code,'')} {ctry}",
            line=dict(color=color_map[ctry], width=width),
            opacity=opacity,
            mode="lines+markers" if is_highlight else "lines",
            marker=dict(size=5 if is_highlight else 0),
            hovertemplate=f"<b>{ctry}</b><br>%{{x}}: %{{y:.1f}}%<extra></extra>",
        ))

    # Optional trendline for highlighted country
    if show_trend and highlight != "None":
        cdf = df_ts[df_ts["country"] == highlight].dropna(subset=["value"])
        if len(cdf) >= 2:
            z = np.polyfit(cdf["year"], cdf["value"], 1)
            p = np.poly1d(z)
            x_ext = np.arange(cdf["year"].min(), cdf["year"].max() + 1)
            fig_ts.add_trace(go.Scatter(
                x=x_ext, y=p(x_ext),
                name=f"{highlight} Trend",
                line=dict(color=ACCENT_GOLD, dash="dot", width=1.5),
                mode="lines",
                hovertemplate="Trend %{x}: %{y:.1f}%<extra></extra>",
            ))

    fig_ts = style_fig(fig_ts, "", 420)
    fig_ts.update_layout(
        xaxis=dict(dtick=1, showline=True, linecolor=BORDER_COLOR),
        yaxis=dict(ticksuffix="%", showline=True, linecolor=BORDER_COLOR),
        legend=dict(orientation="v", x=1.01),
    )
    st.plotly_chart(fig_ts, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── YoY change + Growth CAGR side by side ───────────────────────────────
    col_yoy, col_cagr = st.columns(2)

    with col_yoy:
        st.markdown('<div class="section-pill">📊 Year-over-Year Change</div>', unsafe_allow_html=True)

        df_ts2 = df_ts.copy()
        df_ts2 = df_ts2.sort_values(["country","year"])
        df_ts2["yoy"] = df_ts2.groupby("country")["value"].diff()
        
        # More robust YoY extraction
        yoy_records = []
        for c in df_ts2["country"].unique():
            sub = df_ts2[df_ts2["country"] == c].dropna(subset=["yoy"])
            if not sub.empty:
                last_row = sub.iloc[-1]
                yoy_records.append({
                    "country": c,
                    "country_code": last_row["country_code"],
                    "yoy": last_row["yoy"]
                })
        
        if yoy_records:
            yoy_df = pd.DataFrame(yoy_records)
            if yoy_dir == "Increases":
                yoy_df = yoy_df[yoy_df["yoy"] > 0]
            elif yoy_dir == "Decreases":
                yoy_df = yoy_df[yoy_df["yoy"] < 0]
            yoy_df = yoy_df.sort_values("yoy", ascending=True)

            colors_yoy = [ACCENT_TEAL if v >= 0 else ACCENT_RED for v in yoy_df["yoy"]]

            fig_yoy = go.Figure(go.Bar(
                x=yoy_df["yoy"],
                y=yoy_df["country"],
                orientation="h",
                marker=dict(color=colors_yoy, line=dict(color="rgba(0,0,0,0)")),
                text=yoy_df["yoy"].apply(lambda v: f"{v:+.1f}pp"),
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=9),
                hovertemplate="<b>%{y}</b><br>YoY: %{x:+.1f}pp<extra></extra>",
            ))
            fig_yoy = style_fig(fig_yoy, "", 420)
            fig_yoy.update_layout(
                xaxis=dict(ticksuffix="pp", zeroline=True, zerolinecolor=BORDER_COLOR),
                yaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=10)),
            )
            st.plotly_chart(fig_yoy, use_container_width=True)

    with col_cagr:
        st.markdown('<div class="section-pill">🚀 Convergence Scatter (Start vs Growth)</div>', unsafe_allow_html=True)

        # CAGR scatter: starting value vs 10-year growth — shows convergence
        conv_records = []
        for c in df_ts["country"].unique():
            sub = df_ts[df_ts["country"] == c].sort_values("year")
            if len(sub) >= 2:
                start_val = sub.iloc[0]["value"]
                end_val = sub.iloc[-1]["value"]
                conv_records.append({
                    "country": c,
                    "region": sub.iloc[0]["region"],
                    "start_value": start_val,
                    "growth": end_val - start_val,
                    "end_value": end_val
                })
        
        if conv_records:
            conv = pd.DataFrame(conv_records)
            fig_conv = px.scatter(
                conv, x="start_value", y="growth",
                color="region",
                color_discrete_map=REGION_COLORS,
                hover_name="country",
                hover_data={"start_value": ":.1f", "growth": ":.1f", "end_value": ":.1f"},
                labels={"start_value": "Starting Value (%)",
                        "growth": "Total Growth (pp)",
                        "region": "Region"},
                trendline="ols",
                trendline_color_override=ACCENT_GOLD,
            )
            fig_conv = style_fig(fig_conv, "", 420)
            fig_conv.update_traces(
                marker=dict(size=9, line=dict(width=1, color="rgba(0,0,0,0.3)")),
                selector=dict(mode="markers"),
            )
            fig_conv.update_layout(
                xaxis=dict(ticksuffix="%", title_font=dict(color=TEXT_MUTED)),
                yaxis=dict(ticksuffix="pp", title_font=dict(color=TEXT_MUTED)),
                annotations=[dict(
                    text="← Low start = High growth (convergence thesis)",
                    x=0.02, y=0.97, xref="paper", yref="paper",
                    font=dict(color=TEXT_MUTED, size=10), showarrow=False,
                )],
            )
            st.plotly_chart(fig_conv, use_container_width=True)

    # ── All-Indicators overlay for EU avg ───────────────────────────────────
    st.markdown('<div class="section-pill">📊 All Indicators · EU27 Average Over Time</div>', unsafe_allow_html=True)

    eu_all = df_f[df_f["country_code"] == "EU27_2020"].sort_values(["indicator_code","year"])
    if not eu_all.empty:
        ind_colors = {
            "I_ILT12": ACCENT_BLUE, "I_IU3": ACCENT_TEAL,
            "I_IUEVR": ACCENT_GOLD, "I_IUX":  ACCENT_RED,
        }
        fig_all = go.Figure()
        for icode, idf in eu_all.groupby("indicator_code"):
            idf = idf.sort_values("year")
            fig_all.add_trace(go.Scatter(
                x=idf["year"], y=idf["value"],
                name=idf["indicator_short"].iloc[0],
                line=dict(color=ind_colors.get(icode, ACCENT_BLUE), width=2.2),
                mode="lines+markers",
                marker=dict(size=5),
                hovertemplate=f"<b>{idf['indicator_short'].iloc[0]}</b><br>%{{x}}: %{{y:.1f}}%<extra></extra>",
            ))
        fig_all = style_fig(fig_all, "", 320)
        fig_all.update_layout(
            xaxis=dict(dtick=1, showline=True, linecolor=BORDER_COLOR),
            yaxis=dict(ticksuffix="%", showline=True, linecolor=BORDER_COLOR),
        )
        st.plotly_chart(fig_all, use_container_width=True)

    # ── New Section: Anomaly Detection ─────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-pill">🔍 Growth Anomaly Detection</div>', unsafe_allow_html=True)
    
    with st.expander("ℹ️ How anomalies are detected", expanded=False):
        st.caption("Anomalies are defined as Year-over-Year (YoY) changes that exceed ±2 Standard Deviations from the average growth rate across all countries for the selected indicator.")

    df_anom = df_ts.copy()
    df_anom["yoy"] = df_anom.groupby("country")["value"].diff()
    
    # Calculate global growth stats for the indicator
    all_yoy = df_anom["yoy"].dropna()
    if not all_yoy.empty:
        mean_yoy = all_yoy.mean()
        std_yoy  = all_yoy.std()
        upper_bound = mean_yoy + 2 * std_yoy
        lower_bound = mean_yoy - 2 * std_yoy
        
        anomalies = df_anom[(df_anom["yoy"] > upper_bound) | (df_anom["yoy"] < lower_bound)].copy()
        
        if not anomalies.empty:
            anomalies["type"] = np.where(anomalies["yoy"] > upper_bound, "🚀 Unusual Spike", "⚠️ Unusual Drop")
            anomalies = anomalies.sort_values("year", ascending=False)
            
            # Display as a clean table/list
            for _, row in anomalies.head(10).iterrows():
                color = ACCENT_TEAL if "Spike" in row["type"] else ACCENT_RED
                st.markdown(f"""
                <div style="padding:10px; border-left:4px solid {color}; background:{BG_CARD}; margin-bottom:8px; border-radius:4px">
                    <span style="color:{TEXT_MUTED}; font-size:0.8rem">{row['year']}</span> | 
                    <b>{FLAG_EMOJI.get(row['country_code'],'')} {row['country']}</b>: 
                    <span style="color:{color}">{row['type']}</span> of 
                    <b>{row['yoy']:+.1f}pp</b> (Value: {row['value']:.1f}%)
                </div>
                """, unsafe_allow_html=True)
        else:
            st.write("No major growth anomalies detected in the current filtered dataset.")

    st.markdown('</div>', unsafe_allow_html=True)