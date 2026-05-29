"""
utils/data_loader.py
Loads, cleans, and caches the Eurostat TIN00028 dataset.
"""

import pandas as pd
import numpy as np
import streamlit as st
import os
import requests
import io
import logging
from typing import Optional, Dict, List
from .constants import (
    API_TIMEOUT, CACHE_TTL, MSG_API_ERROR, EUROSTAT_API_URL,
    REQUIRED_COLUMNS, FLAG_COLUMNS, MIN_YEARS_FOR_METRICS
)

logger = logging.getLogger(__name__)

# ── Indicator Mappings ──────────────────────────────────────────────────────
INDICATOR_LABELS = {
    "I_ILT12": "Active Users (Last 12M)",
    "I_IU3":   "Regular Users (Last 3M)",
    "I_IUEVR": "Ever Used Internet",
    "I_IUX":   "Never Used Internet (Exclusion)"
}

# ── Regional & Economic Mappings ────────────────────────────────────────────
REGION_MAP = {
    "Nordic": ["DK", "FI", "IS", "NO", "SE"],
    "Western Europe": ["AT", "BE", "CH", "DE", "FR", "IE", "LU", "NL", "UK"],
    "Southern Europe": ["CY", "EL", "ES", "IT", "MT", "PT"],
    "Eastern Europe": ["CZ", "EE", "HU", "LT", "LV", "PL", "SI", "SK"],
    "Balkans": ["AL", "BA", "BG", "HR", "ME", "MK", "RO", "RS", "TR", "XK"]
}

# Flip the map for easy lookup
COUNTRY_TO_REGION = {c: region for region, countries in REGION_MAP.items() for c in countries}

ECON_TIERS= {
    "Tier 1 (High)": ["AT", "BE", "CH", "DE", "DK", "FI", "FR", "IE", "IS", "LU", "NL", "NO", "SE", "UK"],
    "Tier 2 (Mid)":  ["CY", "CZ", "EE", "EL", "ES", "HR", "HU", "IT", "LT", "LV", "MT", "PL", "PT", "SI", "SK"],
    "Tier 3 (Emerging)": ["AL", "BA", "BG", "ME", "MK", "RO", "RS", "TR", "XK"]
}

COUNTRY_TO_TIER = {c: tier for tier, countries in ECON_TIERS.items() for c in countries}

FLAG_EMOJI = {
    "AL": "🇦🇱", "AT": "🇦🇹", "BA": "🇧🇦", "BE": "🇧🇪", "BG": "🇧🇬", "CH": "🇨🇭", "CY": "🇨🇾",
    "CZ": "🇨🇿", "DE": "🇩🇪", "DK": "🇩🇰", "EE": "🇪🇪", "EL": "🇬🇷", "ES": "🇪🇸", "FI": "🇫🇮",
    "FR": "🇫🇷", "HR": "🇭🇷", "HU": "🇭🇺", "IE": "🇮🇪", "IS": "🇮🇸", "IT": "🇮🇹", "LT": "🇱🇹",
    "LU": "🇱🇺", "LV": "🇱🇻", "ME": "🇲🇪", "MK": "🇲🇰", "MT": "🇲🇹", "NL": "🇳🇱", "NO": "🇳🇴",
    "PL": "🇵🇱", "PT": "🇵🇹", "RO": "🇷🇴", "RS": "🇷🇸", "SE": "🇸🇪", "SI": "🇸🇮", "SK": "🇸🇰",
    "TR": "🇹🇷", "UK": "🇬🇧", "XK": "🇽🇰", "EU27_2020": "🇪🇺"
}


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_eurostat_live() -> Optional[pd.DataFrame]:
    """
    Fetch live data from Eurostat SDMX API.
    
    Returns:
        DataFrame with columns [indicator_code, country_code, year, value, is_flagged, is_provisional]
        or None if fetch fails.
    """
    try:
        logger.info("Fetching data from Eurostat API...")
        response = requests.get(EUROSTAT_API_URL, timeout=API_TIMEOUT)
        
        if response.status_code != 200:
            logger.warning(f"API returned status {response.status_code}")
            return None
            
        df = pd.read_csv(io.StringIO(response.text), sep='\t')
        if df.empty:
            logger.warning("API response was empty")
            return None
            
        # Eurostat TSV requires parsing of the first column
        first_col = df.columns[0]
        df_linear = df.melt(id_vars=[first_col], var_name='year', value_name='value')
        
        # Split the compound ID column
        metadata = df_linear[first_col].str.split(',', expand=True)
        if metadata.shape[1] < 5:
            logger.error("Metadata parsing failed: insufficient columns")
            return None
            
        df_linear['indicator_code'] = metadata[1]
        df_linear['country_code'] = metadata[4]
        
        # Clean value (Eurostat TSV uses ':' for missing, and may have flags)
        df_linear['value'] = df_linear['value'].astype(str).str.replace(':', 'nan')
        df_linear['value'] = df_linear['value'].str.extract(r'(\d+\.?\d*)').astype(float)
        
        # Final cleanup
        df_linear = df_linear[['indicator_code', 'country_code', 'year', 'value']]
        df_linear['year'] = pd.to_numeric(df_linear['year'], errors='coerce')
        df_linear = df_linear.dropna(subset=['year'])
        df_linear['year'] = df_linear['year'].astype(int)
        df_linear['is_flagged'] = False
        df_linear['is_provisional'] = df_linear['year'] == 2025
        
        if df_linear.empty:
            logger.warning("Data is empty after processing")
            return None
            
        logger.info(f"Successfully fetched {len(df_linear)} records from API")
        return df_linear
        
    except requests.Timeout:
        logger.error(f"API request timed out after {API_TIMEOUT}s")
        return None
    except requests.RequestException as e:
        logger.error(f"API request failed: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error during API fetch: {e}")
        return None

@st.cache_data(show_spinner=False)
def load_data(csv_path: Optional[str] = None) -> pd.DataFrame:
    """
    Load and enrich the Eurostat TIN00028 dataset.
    
    Tries live API first, falls back to local CSV if API fails.
    
    Args:
        csv_path: Optional path to local CSV file
        
    Returns:
        Enriched DataFrame with country info, regions, and economic tiers
    """
    df = fetch_eurostat_live()
    
    # Fallback to Local CSV if API fails or is empty/broken
    if df is None or df.empty or 'indicator_code' not in df.columns:
        logger.info("Falling back to local CSV data...")
        if csv_path is None:
            base = os.path.dirname(os.path.dirname(__file__))
            csv_path = os.path.join(base, "data", "tin00028_linear_2_0.csv")
        
        if not os.path.exists(csv_path):
            logger.error(f"CSV file not found: {csv_path}")
            raise FileNotFoundError(f"Data file not found: {csv_path}")
            
        df = pd.read_csv(csv_path)
        # Standardize columns for local CSV
        rename_map = {
            "indic_is": "indicator_code",
            "geo": "country_code",
            "TIME_PERIOD": "year",
            "OBS_VALUE": "value"
        }
        df = df.rename(columns=rename_map)

    # Indicator mapping
    df["indicator_short"] = df["indicator_code"].map(INDICATOR_LABELS)
    
    # Country Name Mapping (Common Eurostat Codes)
    country_names = {
        "AL": "Albania", "AT": "Austria", "BA": "Bosnia", "BE": "Belgium", "BG": "Bulgaria",
        "CH": "Switzerland", "CY": "Cyprus", "CZ": "Czechia", "DE": "Germany", "DK": "Denmark",
        "EE": "Estonia", "EL": "Greece", "ES": "Spain", "FI": "Finland", "FR": "France",
        "HR": "Croatia", "HU": "Hungary", "IE": "Ireland", "IS": "Iceland", "IT": "Italy",
        "LT": "Lithuania", "LU": "Luxembourg", "LV": "Latvia", "ME": "Montenegro",
        "MK": "North Macedonia", "MT": "Malta", "NL": "Netherlands", "NO": "Norway",
        "PL": "Poland", "PT": "Portugal", "RO": "Romania", "RS": "Serbia", "SE": "Sweden",
        "SI": "Slovenia", "SK": "Slovakia", "TR": "Türkiye", "UK": "United Kingdom",
        "XK": "Kosovo", "EU27_2020": "EU27 Average"
    }
    df["country"] = df["country_code"].map(country_names)
    
    # Enrich with Region and Economic Tier
    df["region"] = df["country_code"].map(COUNTRY_TO_REGION).fillna("Other")
    df["economic_tier"] = df["country_code"].map(COUNTRY_TO_TIER).fillna("Other")
    df["flag_emoji"] = df["country_code"].map(FLAG_EMOJI).fillna("🌍")
    
    # Additional derived columns
    if "is_eu_member" not in df.columns:
        eu_members = ["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","EL","HU","IE","IT",
                      "LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE"]
        df["is_eu_member"] = df["country_code"].isin(eu_members)
    
    if "is_provisional" not in df.columns:
        df["is_provisional"] = df["year"] == 2025
    
    if "is_flagged" not in df.columns:
        flag_col = next((col for col in FLAG_COLUMNS if col in df.columns), None)
        df["is_flagged"] = df[flag_col].notna() if flag_col else False
    
    # Clean numeric types
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    # Drop rows without names (non-target countries)
    df = df.dropna(subset=["country"])
    
    logger.info(f"Data loaded: {len(df)} records across {df['country'].nunique()} countries")
    return df


@st.cache_data(show_spinner=False)
def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute per-country derived metrics for the primary indicator (I_ILT12).
    
    Args:
        df: Input DataFrame with all indicators
        
    Returns:
        DataFrame with metrics [latest_value, growth_pp, cagr_pct, rank, etc.]
    """
    base = df[df["indicator_code"] == "I_ILT12"].copy()

    pivot = base.pivot_table(index="country_code", columns="year", values="value")

    records = []
    for code in pivot.index:
        row = pivot.loc[code]
        valid = row.dropna()
        if len(valid) < MIN_YEARS_FOR_METRICS:
            continue
            
        latest_yr  = valid.index.max()
        earliest_yr= valid.index.min()
        latest_val = valid[latest_yr]
        earliest_val = valid[earliest_yr]
        growth     = latest_val - earliest_val
        n_years    = latest_yr - earliest_yr
        cagr       = ((latest_val / earliest_val) ** (1 / max(n_years, 1)) - 1) * 100 if earliest_val > 0 else 0

        # YoY for latest available pair
        yrs_sorted = sorted(valid.index)
        yoy = valid[yrs_sorted[-1]] - valid[yrs_sorted[-2]] if len(yrs_sorted) >= 2 else 0

        records.append({
            "country_code": code,
            "latest_year":  latest_yr,
            "latest_value": round(latest_val, 2),
            "earliest_year": earliest_yr,
            "earliest_value": round(earliest_val, 2),
            "growth_pp":    round(growth, 2),
            "cagr_pct":     round(cagr, 3),
            "yoy_change":   round(yoy, 2),
        })

    metrics = pd.DataFrame(records)

    # Merge country info
    info = df[["country_code","country","region","economic_tier","is_eu_member","flag_emoji"]].drop_duplicates()
    metrics = metrics.merge(info, on="country_code", how="left")

    # EU27 benchmark gap
    eu_val = metrics.loc[metrics["country_code"] == "EU27_2020", "latest_value"]
    eu_benchmark = eu_val.values[0] if len(eu_val) else metrics["latest_value"].mean()
    metrics["eu_gap"] = metrics["latest_value"] - eu_benchmark

    # Rank (exclude EU aggregate)
    country_only = metrics[metrics["country_code"] != "EU27_2020"].copy()
    country_only["rank"] = country_only["latest_value"].rank(ascending=False).astype(int)
    metrics = metrics.merge(country_only[["country_code","rank"]], on="country_code", how="left")

    logger.info(f"Computed metrics for {len(metrics)} countries")
    return metrics


def apply_filters(df: pd.DataFrame, filters: Dict, include_indicator: bool = True) -> pd.DataFrame:
    """
    Apply the global filter dict to the dataframe.
    
    Args:
        df: Input DataFrame
        filters: Filter dictionary with year_range, indicator, countries, etc.
        include_indicator: Whether to filter by specific indicator
        
    Returns:
        Filtered DataFrame
    """
    out = df.copy()

    if filters.get("year_range"):
        y0, y1 = filters["year_range"]
        out = out[(out["year"] >= y0) & (out["year"] <= y1)]

    # Only filter if the list is NOT empty. Empty list = All.
    countries = filters.get("countries") or []
    if countries:
        out = out[out["country_code"].isin(countries)]

    regions = filters.get("regions") or []
    if regions:
        out = out[out["region"].isin(regions)]

    tiers = filters.get("economic_tiers") or []
    if tiers:
        out = out[out["economic_tier"].isin(tiers)]

    if include_indicator and filters.get("indicator"):
        out = out[out["indicator_code"] == filters["indicator"]]

    if not filters.get("include_eu_agg", True):
        out = out[out["country_code"] != "EU27_2020"]

    if not filters.get("include_flagged", True):
        out = out[~out["is_flagged"]]

    if not filters.get("include_2025", True):
        out = out[~out["is_provisional"]]

    if filters.get("val_range"):
        v0, v1 = filters["val_range"]
        out = out[(out["value"] >= v0) & (out["value"] <= v1)]

    return out