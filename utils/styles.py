"""
utils/styles.py
Centralized CSS styling for the dashboard.
"""

DASHBOARD_STYLES = """
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">

<style>
html,body,[data-testid="stAppViewContainer"]{
    background-color:#060E1E !important;
    color:#FFFFFF;
    font-family:'DM Sans',sans-serif
}

[data-testid="stAppViewContainer"]{
    padding-top:7rem !important;
    padding-left:1rem !important;
    padding-right:1rem !important;
    margin:0 !important
}

[data-testid="stMainBlockContainer"]{
    padding-top:0.75rem !important;
    padding-left:0.75rem !important;
    padding-right:0.75rem !important
}

[data-testid="stSidebar"]{
    background:linear-gradient(180deg,#071528 0%,#060E1E 100%) !important;
    border-right:1px solid #132238 !important;
    visibility:visible !important;
    display:block !important
}

[data-testid="stSidebar"] *{
    color:#FFFFFF !important;
    visibility:visible !important
}

#MainMenu,footer,header{
    visibility:hidden
}

[data-testid="stDecoration"]{
    display:none
}

h1,h2,h3{
    font-family:'Sora',sans-serif !important
}

[data-testid="stTabs"] button{
    font-family:'DM Sans',sans-serif;
    font-size:0.9rem;
    font-weight:500;
    color:#6B8CAE !important;
    border-radius:8px 8px 0 0 !important;
    transition:all 0.3s ease !important;
    border-bottom:3px solid transparent !important;
    padding:12px 20px !important;
    margin-right:4px !important;
}

[data-testid="stTabs"] button:hover{
    color:#00A8CC !important;
    border-bottom:3px solid rgba(0,194,255,0.3) !important;
}

[data-testid="stTabs"] button[aria-selected="true"]{
    color:#FFFFFF !important;
    border-bottom:3px solid #00C2FF !important;
    background:linear-gradient(135deg, rgba(0,194,255,.15) 0%, rgba(0,162,200,.08) 100%) !important;
    box-shadow:0 4px 12px rgba(0,194,255,0.2) !important;
    font-weight:600 !important;
}

[data-testid="baseButton-secondary"]{
    background:#0C1A2E !important;
    border:1px solid #1A2D4A !important;
    color:#FFFFFF !important;
    border-radius:6px !important
}

[data-testid="baseButton-secondary"]:hover{
    border-color:#00C2FF !important;
    color:#00C2FF !important
}

[data-testid="stSlider"] .rc-slider-track{
    background:#00C2FF
}

[data-testid="stSlider"] .rc-slider-handle{
    border-color:#00C2FF;
    background:#00C2FF
}

[data-testid="stMultiSelect"] span[data-baseweb="tag"]{
    background-color:rgba(0,194,255,0.25) !important;
    border:1px solid rgba(0,194,255,0.5) !important;
    border-radius:4px !important;
    color:#E2EAF4 !important
}

.kpi-row{
    margin-bottom:1.5rem;
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:1rem
}

.kpi-row [data-testid="column"]{
    height:100%
}

.kpi-card{
    transition:transform 0.25s ease,box-shadow 0.25s ease !important
}

.kpi-card:hover{
    transform:translateY(-5px);
    box-shadow:0 12px 25px rgba(0,0,0,0.4) !important;
    border-color:#00C2FF !important
}

hr{
    border-color:#132238 !important
}

@keyframes fadeUp{
    from{
        opacity:0;
        transform:translateY(16px)
    }
    to{
        opacity:1;
        transform:translateY(0)
    }
}

.fade-in{
    animation:fadeUp .55s ease-out both
}

.section-pill{
    display:inline-block;
    background:rgba(0,194,255,.1);
    border:1px solid rgba(0,194,255,.25);
    color:#00C2FF;
    font-size:.7rem;
    letter-spacing:.1em;
    text-transform:uppercase;
    padding:3px 10px;
    border-radius:20px;
    margin-bottom:10px;
    font-family:'DM Sans',sans-serif
}

/* Right Panel Styling - Minimal Filter Header */
.right-panel-header{
    display:flex;
    align-items:center;
    gap:8px;
    justify-content:flex-start;
    padding:12px 0;
    background:none;
    border:none;
    border-bottom:2px solid rgba(0,194,255,.3);
    border-radius:0;
    margin-bottom:20px;
    box-shadow:none
}

.filter-icon{
    font-size:1.2rem;
    opacity:1;
    display:none
}

.filter-title{
    font-family:'Sora',sans-serif;
    font-size:0.95rem;
    font-weight:600;
    color:#00C2FF;
    letter-spacing:.06em;
    text-transform:uppercase;
    margin:0;
    flex:1
}

/* Filter counter badge */
.filter-counter{
    display:inline-block;
    background:none;
    color:#6B8CAE;
    padding:0;
    border-radius:0;
    font-size:0.75rem;
    font-weight:500;
    font-family:'DM Sans',sans-serif;
    letter-spacing:.03em;
    margin-left:auto
}

[data-testid="column"] h3{
    font-size:0.95rem;
    color:#FFFFFF;
    margin-top:1rem;
    margin-bottom:0.5rem
}

[data-testid="stMultiSelect"]{
    margin-bottom:0.5rem
}

[data-testid="stToggle"]{
    margin-bottom:0.75rem
}

/* Toggle button styling */
[data-testid="stToggle"] button{
    background-color:#0C1A2E !important;
    border:1px solid #1A2D4A !important;
    border-radius:6px !important
}

[data-testid="stToggle"] button:hover{
    background-color:#1A3A52 !important;
    border-color:#00C2FF !important
}

/* Ensure toggle label is always visible */
[data-testid="stToggle"] label{
    color:#FFFFFF !important;
    font-weight:500 !important
}

/* Selectbox styling - bright text in input with DARK background */
[data-testid="stSelectbox"]{
    margin-bottom:0.5rem
}

[data-testid="stSelectbox"] [role="combobox"]{
    color:#FFFFFF !important;
    background-color:#0C1A2E !important;
    border:1px solid #1A2D4A !important;
    border-radius:6px !important
}

[data-testid="stSelectbox"] [role="combobox"]:hover{
    border-color:#00C2FF !important;
    background-color:#0F2238 !important
}

/* AGGRESSIVE: Force dark background on selectbox inputs */
[role="combobox"]{
    background-color:#0C1A2E !important;
    color:#FFFFFF !important;
}

/* Target Streamlit input wrapper classes */
.st-dt, .st-du, .st-dv, .st-dw, .st-dx,
.st-bp, .st-cc, .st-br, .st-cz, .st-bt, .st-bu, .st-c1, .st-e0{
    background-color:#0C1A2E !important;
    color:#FFFFFF !important;
}

/* Force input background globally */
input[type="text"],
input[role="combobox"],
input[aria-autocomplete],
input{
    background-color:#0C1A2E !important;
    color:#FFFFFF !important;
    border:1px solid #1A2D4A !important;
}

.js-plotly-plot .plotly div,
.js-plotly-plot text{
    color:#FFFFFF !important;
}

/* Override Streamlit emotion cache container used for charts */
.st-emotion-cache-1r4qj8v{
    color:#FFFFFF !important;
    background-color:#060E1E !important;
}

/* Force chart text to white */
.js-plotly-plot .plotly text tspan{
    fill:#FFFFFF !important;
}

.js-plotly-plot .plotly .xtick text,
.js-plotly-plot .plotly .ytick text,
.js-plotly-plot .plotly .legendtext{
    fill:#FFFFFF !important;
}

/* Force ALL p tags to be white globally */
p{
    color:#FFFFFF !important;
}

/* Target Streamlit emotion cache paragraphs */
.st-emotion-cache-1o2nani p{
    color:#FFFFFF !important;
}

/* Target all paragraphs everywhere */
[data-testid="stToggle"] p,
div p{
    color:#FFFFFF !important;
}

/* Target Streamlit toggle input wrapper */
input[type="checkbox"] + label,
input[type="checkbox"] ~ label{
    color:#FFFFFF !important
}

/* SUPER AGGRESSIVE: Force ALL toggle text to white */
[data-testid="stToggle"] label,
[data-testid="stToggle"] span,
[data-testid="stToggle"] div,
[data-testid="stToggle"] p,
[data-testid="stToggle"] *{
    color:#FFFFFF !important;
}

/* Override any nested elements */
div[data-testid="stToggle"] *{
    color:#FFFFFF !important;
}

/* Target label text specifically */
[data-testid="stToggle"] label span,
[data-testid="stToggle"] label *{
    color:#FFFFFF !important;
}

[data-testid="stSlider"]{
    margin-bottom:0.75rem
}

/* Filter section titles - small and compact */
.filter-section-title{
    font-size:0.8rem;
    font-weight:600;
    color:#00C2FF;
    text-transform:uppercase;
    letter-spacing:0.05em;
    margin-top:0.75rem;
    margin-bottom:0.5rem;
    display:block;
    font-family:'Sora',sans-serif
}

/* Make all labels EVERYWHERE white - global rule */
label{
    color:#FFFFFF !important;
    font-weight:500 !important;
}

[data-testid="stSelectbox"] label{
    color:#FFFFFF !important;
}

[data-testid="stMultiSelect"] label{
    color:#FFFFFF !important;
}

[data-testid="stToggle"] label{
    color:#FFFFFF !important;
}

[data-testid="stSlider"] label{
    color:#FFFFFF !important;
}

/* Target all text in filter panel to be white */
.left-filter-panel *{
    color:#FFFFFF !important;
}

/* Except section titles which should stay cyan */
.left-filter-panel .filter-section-title{
    color:#00C2FF !important;
}

/* Force input wrapper containers to dark background */
.st-dt, .st-du, .st-dv, .st-dw, .st-dx,
.st-ay, .st-af, .st-ai, .st-dh, .st-di, .st-ag, .st-b0, .st-ah, .st-d0, .st-dj, .st-dk, .st-dl, .st-dm, .st-dn,
.st-bp, .st-cc, .st-br, .st-cz, .st-bt, .st-bu, .st-c1, .st-e0, .st-e1, .st-e2, .st-e3, .st-e4, .st-e5, .st-e6{
    background-color:#0C1A2E !important;
    color:#FFFFFF !important;
}

/* Force input elements to have dark background and white text */
input[type="text"],
input[role="combobox"],
input[aria-autocomplete],
input{
    background-color:#0C1A2E !important;
    color:#FFFFFF !important;
    border:1px solid #1A2D4A !important;
}

[data-testid="stSelectbox"] [role="combobox"]{
    color:#FFFFFF !important;
    background-color:#0C1A2E !important;
    border:1px solid #1A2D4A !important;
    border-radius:6px !important
}

[data-testid="stSelectbox"] [role="combobox"]:hover{
    border-color:#00C2FF !important;
    background-color:#0F2238 !important
}

/* Selectbox dropdown items */
[data-testid="stSelectbox"] [role="option"]{
    color:#FFFFFF !important;
    background-color:#0C1A2E !important
}

[data-testid="stSelectbox"] [role="option"]:hover{
    background-color:#1A3A52 !important;
    color:#00C2FF !important
}

/* Multiselect input and styling */
[data-testid="stMultiSelect"]{
    margin-bottom:0.5rem
}

[data-testid="stMultiSelect"] [role="combobox"]{
    color:#FFFFFF !important;
    background-color:#0C1A2E !important;
    border:1px solid #1A2D4A !important;
    border-radius:6px !important
}

[data-testid="stMultiSelect"] [role="combobox"]:hover{
    border-color:#00C2FF !important;
    background-color:#0F2238 !important
}

/* Multiselect dropdown items */
[data-testid="stMultiSelect"] [role="option"]{
    color:#FFFFFF !important;
    background-color:#0C1A2E !important
}

[data-testid="stMultiSelect"] [role="option"]:hover{
    background-color:#1A3A52 !important;
    color:#00C2FF !important
}

/* Selected tags in multiselect */
[data-testid="stMultiSelect"] span[data-baseweb="tag"]{
    background-color:rgba(0,194,255,0.25) !important;
    border:1px solid rgba(0,194,255,0.5) !important;
    border-radius:4px !important;
    color:#FFFFFF !important
}

/* Left Panel Styling */
.left-filter-panel [data-testid="stColumn"]{
    background:rgba(7,21,40,0.5);
    border:1px solid rgba(19,34,56,0.6);
    border-radius:8px;
    padding:1.5rem !important
}

/* Override ALL button defaults to dark */
button{
    background-color:#00A8CC !important;
    color:#FFFFFF !important;
}

button:hover{
    background-color:#00A8CC !important;
    color:#FFFFFF !important;
}

/* Filter panel buttons - ABSOLUTE PRIORITY */
.left-filter-panel button,
.left-filter-panel button:hover,
.left-filter-panel button:focus,
.left-filter-panel button:active,
.left-filter-panel button:focus-visible{
    background-color:#00A8CC !important;
    color:#FFFFFF !important;
    border:none !important;
    box-shadow:none !important;
    outline:none !important;
}

.left-filter-panel .st-emotion-cache-5qfegl,
.left-filter-panel .st-emotion-cache-5qfegl:hover,
.left-filter-panel .st-emotion-cache-5qfegl:focus,
.left-filter-panel .st-emotion-cache-5qfegl:active,
.left-filter-panel .st-emotion-cache-5qfegl:focus-visible{
    background-color:#00A8CC !important;
    color:#FFFFFF !important;
    border:none !important;
    box-shadow:none !important;
    outline:none !important;
}

/* Override Streamlit button defaults */
[data-testid="baseButton-secondary"]{
    background:#0C1A2E !important;
    border:1px solid #1A2D4A !important;
    color:#E2EAF4 !important;
    border-radius:6px !important
}

[data-testid="baseButton-secondary"]:hover{
    border-color:#00C2FF !important;
    color:#00C2FF !important
}

/* ── Fix Plotly hover tooltip: dark background, visible text ── */
.hoverlayer .hovertext rect,
.hoverlayer .hovertext path {
    fill: #0C1A2E !important;
    stroke: #1A3A5C !important;
    stroke-width: 1px !important;
}

.hoverlayer .hovertext text,
.hoverlayer .hovertext text tspan {
    fill: #E0EAF4 !important;
}

/* Unified hover mode tooltip */
g.hoverlayer g.hovertext {
    filter: drop-shadow(0 2px 8px rgba(0,0,0,0.6));
}

/* ── Hide Plotly modebar on mobile ── */
@media (max-width: 768px) {
    .modebar,
    .modebar-container,
    .modebar-group {
        display: none !important;
    }

    .js-plotly-plot {
        touch-action: pan-y !important;
        overflow: hidden !important;
    }

    .plotly .svg-container {
        overflow: hidden !important;
        width: 100% !important;
    }

    [data-testid="stPlotlyChart"] {
        overflow: hidden !important;
        width: 100% !important;
        max-width: 100% !important;
        position: relative !important;
    }

    [data-testid="stPlotlyChart"] > div {
        width: 100% !important;
        overflow: hidden !important;
    }

    .js-plotly-plot .plotly {
        position: relative !important;
        left: 0 !important;
        top: 0 !important;
    }

    [data-testid="stPlotlyChart"],
    [data-testid="stPlotlyChart"] * {
        transform: none !important;
        transition: none !important;
    }

    [data-testid="stDataFrame"] {
        overflow-x: auto !important;
        width: 100% !important;
        max-width: 100vw !important;
    }

    [data-testid="stDataFrame"] > div {
        overflow-x: auto !important;
    }
}
</style>
"""

BANNER_HTML = """
<div class="fade-in" style="background:linear-gradient(90deg,#0C1A2E 0%,#0A1628 100%);border-bottom:1px solid #132238;padding:1.8rem 1.4rem 1.6rem;display:flex;align-items:center;gap:12px;position:fixed;top:0;left:0;right:0;width:100%;z-index:1000;">
  <span style="font-size:2rem">🌐</span>
  <div>
    <div style="font-family:'Sora',sans-serif;font-size:1.45rem;font-weight:700;color:#FFFFFF;line-height:1.2">
      European Internet Use Dashboard
    </div>
    <div style="font-size:0.8rem;color:#6B8CAE;letter-spacing:.08em;text-transform:uppercase">
      Eurostat TIN00028 · 39 Countries · 2014–2025 · 4 Indicators
    </div>
  </div>
</div>
"""

SIDEBAR_HEADER_HTML = """
<div style="
    background:rgba(0,194,255,.12);
    border:1px solid rgba(0,194,255,.3);
    border-radius:8px;
    padding:12px 14px;
    margin-bottom:16px;
    text-align:center
">
    <div style="font-size:1.3rem;margin-bottom:4px">🎛️</div>

    <div style="
        font-family:'Sora',sans-serif;
        font-size:0.95rem;
        font-weight:600;
        color:#00C2FF;
        letter-spacing:.05em;
        text-transform:uppercase
    ">
        FILTERS
    </div>
</div>
"""

SIDEBAR_FOOTER_HTML = """
<div style="
    text-align:center;
    font-size:0.75rem;
    color:#6B8CAE;
    line-height:1.6
">
    <div style="margin-top:8px">
        <strong>📊 Data Source</strong>
    </div>

    Eurostat TIN00028<br>
    39 Countries · 2014–2025<br>
    BS RAI · University of Lahore
</div>
"""

FOOTER_HTML = """
<div class="dashboard-footer">
    <div class="footer-inner">
        <div class="footer-left">
            <span style="font-size:1.1rem">🌐</span>
            <span class="footer-brand">European Internet Use Dashboard</span>
        </div>
        <div class="footer-center">
            <span>📊 Data: <strong>Eurostat TIN00028</strong></span>
            <span class="footer-divider">|</span>
            <span>🗓️ Coverage: <strong>2014 – 2025</strong></span>
            <span class="footer-divider">|</span>
            <span>🌍 <strong>39</strong> Countries</span>
        </div>
        <div class="footer-right">
            BS RAI · University of Lahore
        </div>
    </div>
</div>

<style>
.dashboard-footer {
    margin-top: 3rem;
    border-top: 1px solid #132238;
    background: linear-gradient(90deg, #0C1A2E 0%, #060E1E 100%);
    padding: 0.85rem 1.4rem;
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    width: 100%;
    z-index: 999;
}
.footer-inner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.footer-left {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #6B8CAE;
    font-size: 0.78rem;
}
.footer-brand {
    font-family: 'Sora', sans-serif;
    font-weight: 600;
    color: #FFFFFF;
    font-size: 0.8rem;
}
.footer-center {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.75rem;
    color: #6B8CAE !important;
    flex-wrap: wrap;
    justify-content: center;
}
.footer-center strong {
    color: #A0C4D8 !important;
}
.footer-divider {
    color: #1A2D4A;
}
.footer-right {
    font-size: 0.72rem;
    color: #4A6A8A;
    text-align: right;
}
</style>
"""