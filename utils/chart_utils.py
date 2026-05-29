"""
utils/chart_utils.py
Shared Plotly theme, colour palettes, and helper functions.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# ── Colour palette ───────────────────────────────────────────────────────────
BG_PRIMARY   = "#060E1E"
BG_CARD      = "#0C1A2E"
BG_PLOT      = "#0A1628"
ACCENT_BLUE  = "#00C2FF"
ACCENT_TEAL  = "#00FFB2"
ACCENT_GOLD  = "#FFD166"
ACCENT_RED    = "#FF4D6D"
ACCENT_PURPLE = "#C77DFF"
TEXT_PRIMARY  = "#E2EAF4"
TEXT_MUTED   = "#6B8CAE"
GRID_COLOR   = "#1A2D4A"
BORDER_COLOR = "#132238"

REGION_COLORS = {
    "Nordic":         ACCENT_TEAL,
    "Western Europe": ACCENT_BLUE,
    "Eastern Europe": ACCENT_PURPLE,
    "Southern Europe": ACCENT_GOLD,
    "Balkans":        ACCENT_RED,
    "EU Aggregate":   "#FFFFFF",
    "Other":          TEXT_MUTED,
}

SEQUENTIAL_BLUE  = "Blues"
SEQUENTIAL_TEAL  = [[0,"#0C1A2E"],[0.5,"#0077B6"],[1.0,"#00FFB2"]]
DIVERGING_PALETTE= [[0,ACCENT_RED],[0.5,"#1A2D4A"],[1.0,ACCENT_TEAL]]

def base_layout(title: str = "", height: int = 420) -> dict:
    """Return a base Plotly layout dict with the dashboard theme."""
    return dict(
        title=dict(text=title, font=dict(color=TEXT_PRIMARY, size=15, family="Sora, sans-serif"), x=0.01),
        height=height,
        margin=dict(l=50, r=30, t=50, b=50),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=BG_PLOT,
        font=dict(color=TEXT_PRIMARY, family="DM Sans, sans-serif", size=12),
        xaxis=dict(
            gridcolor=GRID_COLOR, zeroline=False,
            showline=True, linecolor=BORDER_COLOR,
            tickfont=dict(color=TEXT_MUTED, size=11),
        ),
        yaxis=dict(
            gridcolor=GRID_COLOR, zeroline=False,
            showline=True, linecolor=BORDER_COLOR,
            tickfont=dict(color=TEXT_MUTED, size=11),
        ),
        legend=dict(
            bgcolor="rgba(12,26,46,0.85)",
            bordercolor=BORDER_COLOR,
            borderwidth=1,
            font=dict(color=TEXT_PRIMARY, size=11),
        ),
        hoverlabel=dict(
            bgcolor=BG_CARD,
            bordercolor=ACCENT_BLUE,
            font=dict(color=TEXT_PRIMARY, size=12),
        ),
    )


def style_fig(fig: go.Figure, title: str = "", height: int = 420) -> go.Figure:
    """Apply base layout to an existing figure."""
    fig.update_layout(**base_layout(title, height))
    return fig


def indicator_color(indicator_code: str) -> str:
    return {
        "I_ILT12": ACCENT_BLUE,
        "I_IU3":   ACCENT_TEAL,
        "I_IUEVR": ACCENT_GOLD,
        "I_IUX":   ACCENT_RED,
    }.get(indicator_code, ACCENT_BLUE)


def country_color_map(countries: list) -> dict:
    palette = px.colors.qualitative.Plotly + px.colors.qualitative.D3
    return {c: palette[i % len(palette)] for i, c in enumerate(countries)}


def make_kpi_html(label: str, value: str, delta: str = "", delta_positive: bool = True,
                  icon: str = "🌐", subtitle: str = "") -> str:
    delta_color = ACCENT_TEAL if delta_positive else ACCENT_RED
    delta_arrow = "▲" if delta_positive else "▼"
    delta_html  = f'<div style="color:{delta_color};font-size:0.8rem;margin-top:2px;font-weight:600">{delta_arrow} {delta}</div>' if delta else ""
    sub_html    = f'<div style="color:{TEXT_MUTED};font-size:0.72rem;margin-top:6px;font-weight:400">{subtitle}</div>' if subtitle else ""
    
    return f"""
<div class="kpi-card" style="
    background:linear-gradient(145deg,{BG_CARD} 0%,#0F2040 100%);
    border:1px solid {BORDER_COLOR};
    border-top:3px solid {ACCENT_BLUE};
    border-radius:12px;
    padding:1.25rem 1.4rem;
    height:100%;
    min-height:160px;
    display:flex;
    flex-direction:column;
    justify-content:space-between;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
">
  <div style="color:{TEXT_MUTED};font-size:0.75rem;letter-spacing:.08em;text-transform:uppercase;margin-bottom:8px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{icon} {label}</div>
  <div style="color:{TEXT_PRIMARY};font-size:1.8rem;font-weight:700;font-family:'Sora',sans-serif;line-height:1.1;margin-bottom:auto">{value}</div>
  {delta_html}
  {sub_html}
</div>"""


def aggregate_values(series: pd.Series, method: str) -> float:
    funcs = {"Mean": "mean","Median": "median","Min": "min","Max": "max","Sum": "sum"}
    return getattr(series, funcs.get(method,"mean"))()