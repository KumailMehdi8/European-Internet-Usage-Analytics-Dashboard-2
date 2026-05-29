"""
utils/constants.py
Centralized constants for the dashboard to reduce magic numbers.
"""

# ── UI Constants ─────────────────────────────────────────────────────────────
MAX_COUNTRIES_SPARKLINE = 39
SPARKLINE_COLS_PER_ROW = 6
MAX_CLUSTERS = 6
MIN_CLUSTERS = 2
ANOMALY_CONTAMINATION = 0.1

# ── API & Data Constants ─────────────────────────────────────────────────────
API_TIMEOUT = 10
CACHE_TTL = 3600  # 1 hour
MIN_YEARS_FOR_METRICS = 2

# ── Chart Heights ────────────────────────────────────────────────────────────
CHART_HEIGHT_LARGE = 450
CHART_HEIGHT_MEDIUM = 400
CHART_HEIGHT_SMALL = 250
SPARKLINE_HEIGHT = 90

# ── Default Filters ────────────────────────────────────────────────────────
DEFAULT_YEAR_RANGE = (2014, 2025)
DEFAULT_INDICATOR = "I_ILT12"
DEFAULT_VAL_RANGE = (0.0, 100.0)

# ── Data Columns ─────────────────────────────────────────────────────────
REQUIRED_COLUMNS = ["year", "value", "country_code", "indicator_code"]
FLAG_COLUMNS = ["flag", "OBS_FLAG", "Observation status (Flag) V2 structure"]
DISPLAY_COLUMNS_TO_DROP = ["is_eu_member", "is_provisional", "is_flagged", "flag_emoji"]

# ── Logging Configuration ────────────────────────────────────────────────
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = "dashboard.log"

# ── Error Messages ───────────────────────────────────────────────────────
MSG_NO_DATA = "⚠️ No data matches the current filters."
MSG_METRICS_FAILED = "⚠️ Metrics could not be computed."
MSG_SIDEBAR_ERROR = "❌ Sidebar rendering failed: {}"
MSG_API_ERROR = "Failed to fetch data from Eurostat API"
MSG_MISSING_COLUMNS = "Missing required columns: {}"

# ── API URLs ────────────────────────────────────────────────────────────
EUROSTAT_API_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tin00028?format=TSV&lang=EN"
EUROSTAT_DATASET = "TIN00028"

# ── Metrics Thresholds ──────────────────────────────────────────────────
MIN_DATA_POINTS = 1  # Minimum data points required for a country
