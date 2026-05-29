"""
modules/tab_data.py  —  Data & Export
Includes: raw data explorer, Digital Maturity Score leaderboard, CSV/Excel/JSON export.
"""

import streamlit as st
import pandas as pd
import numpy as np
import io
from utils.chart_utils import (
    style_fig, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_RED,
    TEXT_PRIMARY, TEXT_MUTED, BG_CARD, BORDER_COLOR,
)
from utils.data_loader import FLAG_EMOJI


def compute_maturity_score(df_all: pd.DataFrame) -> pd.DataFrame:
    """
    Composite Digital Maturity Score (0–100) per country for the latest year.
    Weights: 40% latest penetration + 30% total growth + 30% CAGR (normalised).
    """
    df_main = df_all[df_all["indicator_code"] == "I_ILT12"].copy()
    df_main = df_main[df_main["country_code"] != "EU27_2020"]

    latest_yr = df_main["year"].max()
    df_lat    = df_main[df_main["year"] == latest_yr][["country", "country_code", "region", "economic_tier", "value"]].copy()
    df_lat    = df_lat.rename(columns={"value": "latest_pct"})

    # Growth: earliest to latest
    pivot = df_main.pivot_table(index="country_code", columns="year", values="value")
    growth_map = {}
    cagr_map   = {}
    for code in pivot.index:
        row   = pivot.loc[code].dropna()
        if len(row) < 2:
            continue
        start = row.iloc[0]
        end   = row.iloc[-1]
        n     = row.index[-1] - row.index[0]
        growth_map[code] = end - start
        cagr_map[code]   = ((end / start) ** (1 / max(n, 1)) - 1) * 100 if start > 0 else 0

    df_lat["growth_pp"] = df_lat["country_code"].map(growth_map)
    df_lat["cagr_pct"]  = df_lat["country_code"].map(cagr_map)
    df_lat = df_lat.dropna(subset=["growth_pp", "cagr_pct"])

    # Normalise each dimension to 0–100
    def norm(s):
        mn, mx = s.min(), s.max()
        return (s - mn) / (mx - mn) * 100 if mx > mn else s * 0 + 50

    df_lat["score_penetration"] = norm(df_lat["latest_pct"])
    df_lat["score_growth"]      = norm(df_lat["growth_pp"])
    df_lat["score_cagr"]        = norm(df_lat["cagr_pct"])

    df_lat["maturity_score"] = (
        0.40 * df_lat["score_penetration"] +
        0.30 * df_lat["score_growth"]      +
        0.30 * df_lat["score_cagr"]
    ).round(1)

    df_lat["rank"] = df_lat["maturity_score"].rank(ascending=False).astype(int)
    df_lat["flag"] = df_lat["country_code"].map(FLAG_EMOJI).fillna("🌍")
    return df_lat.sort_values("rank")


def render(df_all: pd.DataFrame, filters: dict):
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">📋 Data & Export</div>', unsafe_allow_html=True)

    # ── Digital Maturity Score Leaderboard ───────────────────────────────
    st.markdown('<div class="section-pill">🏅 Digital Maturity Score — WOW Feature</div>', unsafe_allow_html=True)
    st.caption(
        "A composite index (0–100) combining current internet penetration (40%), "
        "total growth since 2014 (30%), and CAGR (30%). Higher = more digitally mature."
    )

    score_df = compute_maturity_score(df_all)

    if not score_df.empty:
        col_top, col_bottom = st.columns(2)

        with col_top:
            st.markdown(
                f'<div style="color:{ACCENT_TEAL};font-size:0.8rem;font-weight:600;'
                f'text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px">'
                f'🏆 Top 10 Most Digitally Mature</div>',
                unsafe_allow_html=True,
            )
            for _, row in score_df.head(10).iterrows():
                bar_pct = row["maturity_score"]
                medal   = {1: "🥇", 2: "🥈", 3: "🥉"}.get(row["rank"], f"#{row['rank']}")
                st.markdown(
                    f"""
                    <div style="display:flex;align-items:center;gap:8px;
                         padding:6px 0;border-bottom:1px solid {BORDER_COLOR}">
                      <span style="font-size:0.9rem;min-width:28px">{medal}</span>
                      <span style="font-size:0.85rem;color:{TEXT_PRIMARY};min-width:130px">
                        {row['flag']} {row['country']}
                      </span>
                      <div style="flex:1;background:rgba(255,255,255,0.06);border-radius:4px;
                           height:8px;overflow:hidden">
                        <div style="width:{bar_pct}%;height:100%;background:{ACCENT_TEAL};
                             border-radius:4px"></div>
                      </div>
                      <span style="font-size:0.82rem;color:{ACCENT_TEAL};
                           min-width:36px;text-align:right;font-weight:600">
                        {row['maturity_score']:.0f}
                      </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with col_bottom:
            st.markdown(
                f'<div style="color:{ACCENT_RED};font-size:0.8rem;font-weight:600;'
                f'text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px">'
                f'⚠️ Bottom 10 — Digital Gap Nations</div>',
                unsafe_allow_html=True,
            )
            for _, row in score_df.tail(10).iloc[::-1].iterrows():
                bar_pct = row["maturity_score"]
                st.markdown(
                    f"""
                    <div style="display:flex;align-items:center;gap:8px;
                         padding:6px 0;border-bottom:1px solid {BORDER_COLOR}">
                      <span style="font-size:0.85rem;color:{TEXT_MUTED};min-width:28px">
                        #{row['rank']}
                      </span>
                      <span style="font-size:0.85rem;color:{TEXT_PRIMARY};min-width:130px">
                        {row['flag']} {row['country']}
                      </span>
                      <div style="flex:1;background:rgba(255,255,255,0.06);border-radius:4px;
                           height:8px;overflow:hidden">
                        <div style="width:{bar_pct}%;height:100%;background:{ACCENT_RED};
                             border-radius:4px"></div>
                      </div>
                      <span style="font-size:0.82rem;color:{ACCENT_RED};
                           min-width:36px;text-align:right;font-weight:600">
                        {row['maturity_score']:.0f}
                      </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        # Scatter: maturity score vs economic tier
        st.markdown("<br>", unsafe_allow_html=True)
        import plotly.express as px
        from utils.chart_utils import REGION_COLORS

        fig_score = px.scatter(
            score_df,
            x="latest_pct", y="maturity_score",
            color="region",
            hover_name="country",
            size="growth_pp",
            color_discrete_map=REGION_COLORS,
            labels={
                "latest_pct":      "Latest Penetration (%)",
                "maturity_score":  "Digital Maturity Score",
                "growth_pp":       "Growth (pp)",
            },
            title="Digital Maturity Score vs Current Penetration",
        )
        fig_score.update_traces(marker=dict(line=dict(width=1, color="rgba(0,0,0,0.3)")))
        fig_score = style_fig(fig_score, "Digital Maturity Score vs Penetration", 380)
        st.plotly_chart(fig_score, use_container_width=True)

    st.markdown("---")

    # ── Raw data table ────────────────────────────────────────────────────
    st.markdown("### Raw Dataset Explorer")
    st.caption("Browse and export the filtered dataset.")

    display_df = df_all.copy().drop(
        columns=["is_eu_member", "is_provisional", "is_flagged", "flag_emoji"],
        errors="ignore",
    )

    st.dataframe(
        display_df, use_container_width=True, hide_index=True,
        column_config={
            "year":             st.column_config.NumberColumn(format="%d"),
            "value":            st.column_config.NumberColumn(format="%.2f%%"),
            "indicator_code":   "Code",
            "indicator_short":  "Indicator",
            "country":          "Country",
            "country_code":     "ISO",
            "region":           "Region",
            "economic_tier":    "Tier",
        },
    )

    # ── Export ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-pill">💾 Export Data</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    csv = display_df.to_csv(index=False).encode("utf-8")
    col1.download_button("📥 Download CSV",  data=csv, file_name="eurostat_internet.csv",
                         mime="text/csv", use_container_width=True)

    try:
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            display_df.to_excel(w, index=False, sheet_name="Data")
            if not score_df.empty:
                score_df[["rank","flag","country","region","economic_tier",
                           "maturity_score","latest_pct","growth_pp","cagr_pct"]].to_excel(
                    w, index=False, sheet_name="Maturity Scores"
                )
        col2.download_button("📥 Download Excel", data=buf.getvalue(),
                             file_name="eurostat_internet.xlsx",
                             mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                             use_container_width=True)
    except ImportError:
        col2.warning("openpyxl required for Excel export.")

    json_data = display_df.to_json(orient="records")
    col3.download_button("📥 Download JSON", data=json_data,
                         file_name="eurostat_internet.json",
                         mime="application/json", use_container_width=True)

    if not score_df.empty:
        score_csv = score_df.to_csv(index=False).encode("utf-8")
        col4.download_button("🏅 Download Scores", data=score_csv,
                             file_name="digital_maturity_scores.csv",
                             mime="text/csv", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)
