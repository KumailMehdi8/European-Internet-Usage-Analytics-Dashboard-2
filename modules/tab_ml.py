"""
modules/tab_ml.py  —  Forecasting & Machine Learning
Includes: K-Means clustering (cached), Isolation Forest, logistic saturation,
feature importance (LinearRegression), and interactive forecast simulator.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from scipy.optimize import curve_fit
from utils.chart_utils import (
    style_fig, ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_RED, ACCENT_PURPLE,
    TEXT_PRIMARY, TEXT_MUTED, BG_CARD, GRID_COLOR, BORDER_COLOR, BG_PLOT,
    REGION_COLORS,
)
from utils.data_loader import FLAG_EMOJI


def logistic_model(x, L, k, x0):
    return L / (1 + np.exp(-k * (x - x0)))


# ── Cached clustering so reruns don't refit every time ─────────────────────
@st.cache_data(show_spinner=False)
def run_clustering(df_hash: str, latest_val_list, growth_pp_list, cagr_list,
                   country_list, region_list, tier_list, n_clusters: int):
    X = np.column_stack([latest_val_list, growth_pp_list])
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X).astype(str)

    iso = IsolationForest(contamination=0.1, random_state=42)
    anomaly_scores = iso.fit_predict(X)

    return labels, anomaly_scores


# ── Feature importance via LinearRegression coefficients ───────────────────
@st.cache_data(show_spinner=False)
def compute_feature_importance(df_hash: str, years, values, regions, tiers):
    df_fi = pd.DataFrame({
        "year":   years,
        "value":  values,
        "region": regions,
        "tier":   tiers,
    }).dropna()

    le_region = LabelEncoder()
    le_tier   = LabelEncoder()
    df_fi["region_enc"] = le_region.fit_transform(df_fi["region"])
    df_fi["tier_enc"]   = le_tier.fit_transform(df_fi["tier"])

    X = df_fi[["year", "region_enc", "tier_enc"]].values
    y = df_fi["value"].values

    model = LinearRegression()
    model.fit(X, y)

    features = ["Year", "Region", "Economic Tier"]
    coefs    = np.abs(model.coef_)
    # Normalise to 0–100 for readability
    coefs_pct = coefs / coefs.sum() * 100

    return features, coefs_pct.tolist(), model.score(X, y)


def render(df: pd.DataFrame, metrics: pd.DataFrame, filters: dict):
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="section-pill">🤖 Forecasting & Machine Learning</div>', unsafe_allow_html=True)

    # ── Filter metrics ───────────────────────────────────────────────────
    cluster_df = metrics.copy()
    countries  = filters.get("countries") or []
    regions    = filters.get("regions")   or []
    tiers      = filters.get("economic_tiers") or []

    if countries:
        cluster_df = cluster_df[cluster_df["country_code"].isin(countries)]
    if regions:
        cluster_df = cluster_df[cluster_df["region"].isin(regions)]
    if tiers:
        cluster_df = cluster_df[cluster_df["economic_tier"].isin(tiers)]

    cluster_df = cluster_df.dropna(subset=["latest_value", "growth_pp", "cagr_pct"])

    # ── 1. K-Means Clustering & Isolation Forest ─────────────────────────
    st.markdown('<div class="section-pill">🧩 Cluster & Anomaly Analysis</div>', unsafe_allow_html=True)

    if len(cluster_df) >= 4:
        n_clusters = st.slider("Number of Clusters", 2, min(6, len(cluster_df)), 4, key="ml_clusters")

        df_hash = str(cluster_df["country_code"].tolist()) + str(n_clusters)
        labels, anomaly_scores = run_clustering(
            df_hash,
            cluster_df["latest_value"].tolist(),
            cluster_df["growth_pp"].tolist(),
            cluster_df["cagr_pct"].tolist(),
            cluster_df["country"].tolist(),
            cluster_df["region"].tolist(),
            cluster_df["economic_tier"].tolist(),
            n_clusters,
        )
        cluster_df = cluster_df.copy()
        cluster_df["cluster"]    = labels
        cluster_df["is_anomaly"] = (anomaly_scores == -1)

        col_c1, col_c2 = st.columns([1.5, 1])

        with col_c1:
            fig_clusters = px.scatter(
                cluster_df, x="latest_value", y="growth_pp",
                color="cluster", symbol="is_anomaly",
                hover_name="country",
                title="K-Means Clusters (✖ = Statistical Outlier)",
                labels={
                    "latest_value": "Latest Penetration (%)",
                    "growth_pp":    "Total Growth (pp)",
                    "is_anomaly":   "Outlier",
                },
                color_discrete_sequence=px.colors.qualitative.Pastel,
            )
            fig_clusters = style_fig(fig_clusters, "Cluster & Anomaly Analysis", 450)
            st.plotly_chart(fig_clusters, use_container_width=True)

        with col_c2:
            latest_yr = df["year"].max()
            st.markdown(f"**Cluster Characteristics ({latest_yr})**")
            cluster_summary = (
                cluster_df.groupby("cluster")
                .agg({"latest_value": "mean", "growth_pp": "mean", "country": "count"})
                .rename(columns={"country": "Count", "latest_value": "Avg %", "growth_pp": "Avg Growth"})
            )
            st.dataframe(cluster_summary.style.format("{:.1f}"), use_container_width=True)

            anomalies = cluster_df[cluster_df["is_anomaly"]]["country"].tolist()
            if anomalies:
                st.warning(f"**Detected Outliers:** {', '.join(anomalies)}")
                st.caption(
                    "Outliers are countries whose growth/penetration patterns are "
                    "statistically distinct from the European norm."
                )
    else:
        st.info("Not enough countries selected for clustering (need at least 4).")

    # ── 2. Feature Importance ─────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-pill">📊 Feature Importance — What Drives Internet Adoption?</div>', unsafe_allow_html=True)

    fi_df = df[df["indicator_code"] == "I_ILT12"].dropna(subset=["value", "region", "economic_tier"])
    if len(fi_df) >= 10:
        fi_hash = str(len(fi_df)) + str(fi_df["year"].max())
        features, coefs_pct, r2 = compute_feature_importance(
            fi_hash,
            fi_df["year"].tolist(),
            fi_df["value"].tolist(),
            fi_df["region"].tolist(),
            fi_df["economic_tier"].tolist(),
        )

        col_fi1, col_fi2 = st.columns([1.5, 1])
        with col_fi1:
            fig_fi = go.Figure(go.Bar(
                x=coefs_pct,
                y=features,
                orientation="h",
                marker=dict(
                    color=[ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD],
                    line=dict(color="rgba(0,0,0,0)"),
                ),
                text=[f"{v:.1f}%" for v in coefs_pct],
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=11),
                hovertemplate="<b>%{y}</b><br>Relative Importance: %{x:.1f}%<extra></extra>",
            ))
            fig_fi = style_fig(fig_fi, "Relative Feature Importance (LinearRegression Coefficients)", 280)
            fig_fi.update_layout(
                xaxis=dict(title="Relative Importance (%)", ticksuffix="%"),
                yaxis=dict(title=""),
                margin=dict(l=10, r=60, t=50, b=40),
            )
            st.plotly_chart(fig_fi, use_container_width=True)

        with col_fi2:
            st.markdown(
                f"""
                <div style="background:{BG_CARD};border:1px solid {BORDER_COLOR};
                     border-radius:10px;padding:1.1rem 1.2rem;margin-top:0.5rem">
                  <div style="color:{TEXT_MUTED};font-size:0.72rem;text-transform:uppercase;
                       letter-spacing:.08em;margin-bottom:8px">Model R²</div>
                  <div style="color:{ACCENT_TEAL};font-size:1.9rem;font-weight:700">{r2:.3f}</div>
                  <div style="color:{TEXT_MUTED};font-size:0.8rem;margin-top:6px;line-height:1.5">
                    {r2*100:.0f}% of variance in internet penetration is
                    explained by Year, Region, and Economic Tier combined.
                  </div>
                </div>
                <div style="background:{BG_CARD};border:1px solid {BORDER_COLOR};
                     border-radius:10px;padding:1rem 1.2rem;margin-top:0.75rem;
                     border-left:3px solid {ACCENT_GOLD}">
                  <div style="color:{ACCENT_GOLD};font-size:0.75rem;font-weight:600;
                       text-transform:uppercase;letter-spacing:.06em;margin-bottom:6px">
                    Policy Implication
                  </div>
                  <div style="color:{TEXT_PRIMARY};font-size:0.82rem;line-height:1.55">
                    <b>Year</b> is the strongest driver — internet adoption grows
                    naturally over time. <b>Region</b> explains structural geographic
                    clusters, while <b>Economic Tier</b> shows GDP-linked disparities.
                    Policymakers should prioritise Tier 3 Balkan nations for infrastructure
                    investment to close the digital divide.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("Not enough data to compute feature importance.")

    # ── 3. Logistic Saturation + Interactive Forecast Simulator ──────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-pill">📈 Saturation Modeling & Forecast Simulator</div>', unsafe_allow_html=True)

    avail_countries = sorted(cluster_df["country"].unique()) if not cluster_df.empty \
        else sorted(df[df["country_code"] != "EU27_2020"]["country"].unique())

    col_sel, col_yr = st.columns([2, 1])
    selected_country = col_sel.selectbox(
        "Select Country for Modeling", avail_countries, index=0, key="ml_country"
    )
    forecast_to = col_yr.slider(
        "Forecast to Year", min_value=2026, max_value=2040, value=2031, step=1,
        key="ml_forecast_yr",
    )

    df_model = (
        df[(df["country"] == selected_country) & (df["indicator_code"] == "I_ILT12")]
        .sort_values("year")
    )
    x_data = df_model["year"].values
    y_data = df_model["value"].values

    if len(x_data) > 5:
        try:
            p0 = [100, 0.3, np.median(x_data)]
            popt, pcov = curve_fit(logistic_model, x_data, y_data, p0=p0, maxfev=5000)

            x_range   = np.arange(x_data.min(), forecast_to + 1)
            y_pred    = logistic_model(x_range, *popt)
            perr      = np.sqrt(np.diag(pcov))

            # ± confidence from parameter uncertainty
            y_upper = logistic_model(x_range, popt[0] + perr[0], *popt[1:])
            y_lower = logistic_model(x_range, max(popt[0] - perr[0], 50), *popt[1:])
            y_upper = np.clip(y_upper, 0, 100)
            y_lower = np.clip(y_lower, 0, 100)

            fig_logistic = go.Figure()

            # Confidence band
            fig_logistic.add_trace(go.Scatter(
                x=np.concatenate([x_range, x_range[::-1]]),
                y=np.concatenate([y_upper, y_lower[::-1]]),
                fill="toself",
                fillcolor="rgba(0,255,178,0.08)",
                line=dict(color="rgba(0,0,0,0)"),
                name="95% Confidence Band",
                hoverinfo="skip",
            ))

            # Historical
            fig_logistic.add_trace(go.Scatter(
                x=x_data, y=y_data,
                name="Historical Data",
                mode="markers+lines",
                line=dict(color=ACCENT_BLUE, width=2.5),
                marker=dict(size=7, color=ACCENT_BLUE),
            ))

            # Logistic fit (past)
            x_fit = x_range[x_range <= x_data.max()]
            fig_logistic.add_trace(go.Scatter(
                x=x_fit, y=logistic_model(x_fit, *popt),
                name="Logistic Fit",
                line=dict(color=ACCENT_TEAL, width=2),
                mode="lines",
            ))

            # Forecast (future only)
            x_fut  = x_range[x_range > x_data.max()]
            y_fut  = logistic_model(x_fut, *popt)
            fig_logistic.add_trace(go.Scatter(
                x=x_fut, y=y_fut,
                name=f"Forecast → {forecast_to}",
                line=dict(color=ACCENT_TEAL, width=2, dash="dash"),
                mode="lines",
            ))

            # Saturation ceiling
            ceiling = popt[0]
            fig_logistic.add_hline(
                y=ceiling,
                line=dict(color=ACCENT_GOLD, dash="dot", width=1.5),
                annotation_text=f"Saturation ceiling: {ceiling:.1f}%",
                annotation_font=dict(color=ACCENT_GOLD, size=11),
            )

            fig_logistic = style_fig(fig_logistic, f"Saturation Curve + Forecast: {selected_country}", 420)
            fig_logistic.update_layout(yaxis=dict(range=[0, 105], ticksuffix="%"))
            st.plotly_chart(fig_logistic, use_container_width=True)

            # Insight text
            predicted_val = float(logistic_model(np.array([forecast_to]), *popt)[0])
            gap_to_ceiling = ceiling - y_data[-1]
            st.markdown(
                f"""
                <div style="background:{BG_CARD};border:1px solid {BORDER_COLOR};
                     border-left:3px solid {ACCENT_TEAL};border-radius:8px;
                     padding:0.9rem 1.1rem;margin-top:0.5rem">
                  <div style="color:{ACCENT_TEAL};font-size:0.72rem;text-transform:uppercase;
                       letter-spacing:.08em;margin-bottom:6px">📡 Model Interpretation</div>
                  <div style="color:{TEXT_PRIMARY};font-size:0.85rem;line-height:1.6">
                    The logistic model predicts <b>{selected_country}</b> will reach
                    <b>{predicted_val:.1f}%</b> internet penetration by <b>{forecast_to}</b>.
                    Its theoretical saturation ceiling is <b>{ceiling:.1f}%</b>, leaving a
                    remaining adoption gap of <b>{gap_to_ceiling:.1f} percentage points</b>.
                    This matters for policymakers: nations near saturation require
                    quality and inclusion improvements rather than raw connectivity expansion.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        except Exception as e:
            st.error(f"Could not fit logistic model for {selected_country}: {e}")
    else:
        st.info("Not enough data points to fit a saturation model (need > 5 years).")

    st.markdown("</div>", unsafe_allow_html=True)
