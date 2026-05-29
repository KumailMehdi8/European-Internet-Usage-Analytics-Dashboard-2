"""
pages/tab_deepdive.py  —  Country Deep Dive
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.chart_utils import (
    style_fig, make_kpi_html, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_RED,
    TEXT_PRIMARY, TEXT_MUTED, BG_CARD, GRID_COLOR, BORDER_COLOR, BG_PLOT, ACCENT_PURPLE
)
from utils.data_loader import INDICATOR_LABELS, FLAG_EMOJI


def render(df: pd.DataFrame, filters: dict):
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">🔬 Country Deep Dive</div>', unsafe_allow_html=True)

    all_countries = sorted(
        df[df["country_code"] != "EU27_2020"]["country"].unique().tolist()
    )

    col_sel, col_comp = st.columns([2, 2])
    selected_country = col_sel.selectbox(
        "🌍 Select Country", all_countries,
        index=all_countries.index("Germany") if "Germany" in all_countries else 0,
        key="dd_country"
    )
    compare_country = col_comp.selectbox(
        "⚖️ Compare Against",
        ["EU27 Average"] + [c for c in all_countries if c != selected_country],
        key="dd_compare"
    )

    code = df[df["country"] == selected_country]["country_code"].iloc[0]
    flag = FLAG_EMOJI.get(code, "")

    st.markdown(f"## {flag} {selected_country}")

    # ── KPI cards for selected country ─────────────────────────────────────
    df_ctry = df[df["country"] == selected_country].copy()

    def latest_val(icode):
        sub = df_ctry[df_ctry["indicator_code"] == icode].sort_values("year")
        return sub.iloc[-1]["value"] if len(sub) else None

    def prev_val(icode):
        sub = df_ctry[df_ctry["indicator_code"] == icode].sort_values("year")
        return sub.iloc[-2]["value"] if len(sub) >= 2 else None

    v_12m  = latest_val("I_ILT12");  p_12m  = prev_val("I_ILT12")
    v_3m   = latest_val("I_IU3");    p_3m   = prev_val("I_IU3")
    v_ever = latest_val("I_IUEVR");  p_ever = prev_val("I_IUEVR")
    v_never= latest_val("I_IUX");    p_never= prev_val("I_IUX")

    k1,k2,k3,k4 = st.columns(4)
    for col, label, val, prev, icon, pos in [
        (k1, "12-Month Usage",  v_12m,  p_12m,  "📶", True),
        (k2, "3-Month Usage",   v_3m,   p_3m,   "📱", True),
        (k3, "Ever Used",       v_ever, p_ever, "🌐", True),
        (k4, "Never Used",      v_never,p_never,"🚫", False),
    ]:
        if val is not None:
            delta_v = val - prev if prev is not None else 0
            with col:
                st.markdown(make_kpi_html(
                    label, f"{val:.1f}%",
                    delta=f"{delta_v:+.1f}pp YoY",
                    delta_positive=(delta_v >= 0) if pos else (delta_v <= 0),
                    icon=icon
                ), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── All 4 indicators over time ──────────────────────────────────────────
    col_line, col_radar = st.columns([1.6, 1])

    with col_line:
        st.markdown('<div class="section-pill">📈 All Indicators Over Time</div>', unsafe_allow_html=True)

        ind_colors = {
            "I_ILT12": ACCENT_BLUE, "I_IU3": ACCENT_TEAL,
            "I_IUEVR": ACCENT_GOLD, "I_IUX":  ACCENT_RED,
        }
        fig_4 = go.Figure()
        for icode, idf in df_ctry.groupby("indicator_code"):
            idf = idf.sort_values("year")
            fig_4.add_trace(go.Scatter(
                x=idf["year"], y=idf["value"],
                name=INDICATOR_LABELS.get(icode, icode),
                line=dict(color=ind_colors.get(icode, ACCENT_BLUE), width=2.2),
                mode="lines+markers",
                marker=dict(size=6),
                hovertemplate=f"<b>{INDICATOR_LABELS.get(icode,'')}</b><br>%{{x}}: %{{y:.1f}}%<extra></extra>",
            ))

        # EU27 comparison
        if compare_country == "EU27 Average":
            eu_df = df[df["country_code"] == "EU27_2020"]
            for icode, idf in eu_df.groupby("indicator_code"):
                idf = idf.sort_values("year")
                fig_4.add_trace(go.Scatter(
                    x=idf["year"], y=idf["value"],
                    name=f"EU27 {INDICATOR_LABELS.get(icode,'')}",
                    line=dict(color=ind_colors.get(icode, ACCENT_BLUE), width=1, dash="dot"),
                    opacity=0.5,
                    mode="lines",
                    hovertemplate=f"EU27 {INDICATOR_LABELS.get(icode,'')}<br>%{{x}}: %{{y:.1f}}%<extra></extra>",
                ))
        else:
            comp_df = df[df["country"] == compare_country]
            for icode, idf in comp_df.groupby("indicator_code"):
                idf = idf.sort_values("year")
                fig_4.add_trace(go.Scatter(
                    x=idf["year"], y=idf["value"],
                    name=f"{compare_country} {INDICATOR_LABELS.get(icode,'')}",
                    line=dict(color=ind_colors.get(icode, ACCENT_BLUE), width=1, dash="dot"),
                    opacity=0.5,
                    mode="lines",
                    hovertemplate=f"{compare_country}<br>%{{x}}: %{{y:.1f}}%<extra></extra>",
                ))

        fig_4 = style_fig(fig_4, "", 380)
        fig_4.update_layout(
            xaxis=dict(dtick=1, showline=True, linecolor=BORDER_COLOR),
            yaxis=dict(ticksuffix="%", range=[0, 105], showline=True, linecolor=BORDER_COLOR),
            legend=dict(font=dict(size=10)),
        )
        st.plotly_chart(fig_4, use_container_width=True)

    with col_radar:
        st.markdown('<div class="section-pill">🕸️ Radar Profile</div>', unsafe_allow_html=True)

        categories = list(INDICATOR_LABELS.values())
        ind_order  = list(INDICATOR_LABELS.keys())

        def get_radar_vals(country_name):
            cdf = df[df["country"] == country_name] if country_name != "EU27 Average" \
                  else df[df["country_code"] == "EU27_2020"]
            vals = []
            for ic in ind_order:
                sub = cdf[cdf["indicator_code"] == ic].sort_values("year")
                vals.append(sub.iloc[-1]["value"] if len(sub) else 0)
            return vals

        vals_main = get_radar_vals(selected_country)
        vals_comp = get_radar_vals(compare_country)

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=vals_main + [vals_main[0]],
            theta=categories + [categories[0]],
            fill="toself",
            fillcolor=f"rgba(0,194,255,0.15)",
            line=dict(color=ACCENT_BLUE, width=2),
            name=selected_country,
        ))
        fig_radar.add_trace(go.Scatterpolar(
            r=vals_comp + [vals_comp[0]],
            theta=categories + [categories[0]],
            fill="toself",
            fillcolor="rgba(255,209,102,0.1)",
            line=dict(color=ACCENT_GOLD, width=2, dash="dot"),
            name=compare_country,
        ))
        fig_radar = style_fig(fig_radar, "", 380)
        fig_radar.update_layout(
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                angularaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=10), gridcolor=GRID_COLOR),
                radialaxis=dict(
                    tickfont=dict(color=TEXT_MUTED, size=9),
                    gridcolor=GRID_COLOR,
                    range=[0, 105],
                    ticksuffix="%",
                    showticklabels=True,
                ),
            ),
            legend=dict(font=dict(size=11)),
            margin=dict(l=30, r=30, t=30, b=30),
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # ── Linear forecast to 2030 ─────────────────────────────────────────────
    st.markdown('<div class="section-pill">🔮 Simple Forecast to 2030 (I_ILT12)</div>', unsafe_allow_html=True)

    df_fc = df_ctry[df_ctry["indicator_code"] == "I_ILT12"].sort_values("year").dropna(subset=["value"])
    if len(df_fc) >= 3:
        x = df_fc["year"].values
        y = df_fc["value"].values
        z = np.polyfit(x, y, 1)
        p = np.poly1d(z)

        x_fut = np.arange(x.min(), 2031)
        y_fut = np.clip(p(x_fut), 0, 100)

        # Confidence envelope (±1 std of residuals)
        residuals = y - p(x)
        std_r     = residuals.std()

        fig_fc = go.Figure()
        # Historical
        fig_fc.add_trace(go.Scatter(
            x=x, y=y, name="Historical",
            mode="lines+markers",
            line=dict(color=ACCENT_BLUE, width=2.5),
            marker=dict(size=6),
        ))
        # Forecast
        x_forecast = x_fut[x_fut > x.max()]
        y_forecast  = y_fut[x_fut > x.max()]
        fig_fc.add_trace(go.Scatter(
            x=x_forecast, y=y_forecast, name="Forecast",
            mode="lines",
            line=dict(color=ACCENT_TEAL, width=2, dash="dash"),
        ))
        # CI band
        fig_fc.add_trace(go.Scatter(
            x=np.concatenate([x_forecast, x_forecast[::-1]]),
            y=np.concatenate([
                np.clip(y_forecast + 1.96*std_r, 0, 100),
                np.clip(y_forecast - 1.96*std_r, 0, 100)[::-1],
            ]),
            fill="toself",
            fillcolor="rgba(0,255,178,0.08)",
            line=dict(color="rgba(0,0,0,0)"),
            name="95% CI",
        ))
        # 95% threshold line
        fig_fc.add_hline(
            y=95, line=dict(color=ACCENT_GOLD, dash="dot", width=1.5),
            annotation_text="95% Saturation Target",
            annotation_font=dict(color=ACCENT_GOLD, size=11),
        )

        # Annotate year when 95% is reached
        yrs_above = x_fut[y_fut >= 95]
        if len(yrs_above):
            target_yr = int(yrs_above[0])
            fig_fc.add_annotation(
                x=target_yr, y=95,
                text=f"Reaches 95% in {target_yr}",
                showarrow=True, arrowhead=2,
                arrowcolor=ACCENT_GOLD,
                font=dict(color=ACCENT_GOLD, size=11),
                bgcolor="rgba(12,26,46,0.85)",
                bordercolor=ACCENT_GOLD,
            )

        fig_fc = style_fig(fig_fc, "", 320)
        fig_fc.update_layout(
            xaxis=dict(dtick=1, showline=True, linecolor=BORDER_COLOR),
            yaxis=dict(ticksuffix="%", range=[0, 105], showline=True, linecolor=BORDER_COLOR),
        )
        st.plotly_chart(fig_fc, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)