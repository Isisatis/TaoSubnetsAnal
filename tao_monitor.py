"""
TAO Subnet Monitor — Bittensor staking yield comparison tool
Fetches live data from taostats.io public API
Run: streamlit run tao_monitor.py
"""

import streamlit as st
import requests
import pandas as pd
import time

# ── Config ────────────────────────────────────────────────────────────────────
API_BASE = "https://api.taostats.io/api"
REFRESH_INTERVAL = 60  # seconds

st.set_page_config(page_title="TAO Subnet Monitor", page_icon="⚡", layout="wide")
st.title("⚡ TAO Subnet Monitor")
st.caption("Live Bittensor subnet comparison — best staking yield at a glance")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Filters")
    min_emission = st.slider("Min emission %", 0.0, 20.0, 0.0, 0.1)
    sort_by = st.selectbox(
        "Sort by",
        ["score", "emission_pct", "emission_24h_tao", "reg_cost", "n_validators", "n_miners"],
        index=0,
    )
    sort_asc = st.checkbox("Sort ascending", value=False)
    auto_refresh = st.checkbox("Auto-refresh (60s)", value=False)
    manual_refresh = st.button("🔄 Refresh now")

    st.divider()
    st.markdown("**Score** = emission % / max(reg_cost, 0.01)")
    st.markdown("Higher score → better bang for buck as a miner.")

# ── Auto-refresh ──────────────────────────────────────────────────────────────
if auto_refresh:
    try:
        from streamlit_autorefresh import st_autorefresh
        st_autorefresh(interval=REFRESH_INTERVAL * 1000, key="auto_refresh")
    except ImportError:
        st.sidebar.warning("streamlit-autorefresh not installed; using manual refresh only.")

# ── Data fetching ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=55, show_spinner=False)
def fetch_subnets() -> pd.DataFrame:
    """Fetch subnet list from taostats API and return a cleaned DataFrame."""
    try:
        resp = requests.get(f"{API_BASE}/subnet/latest/all/?limit=100&page=1", timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        return None, str(e)

    # The taostats v1 API wraps results in data.results
    results = data.get("data", data) if isinstance(data, dict) else data
    if isinstance(results, dict):
        results = results.get("results", [])

    rows = []
    for s in results:
        try:
            netuid       = int(s.get("netuid", s.get("net_uid", 0)))
            name         = s.get("name", s.get("subnet_name", f"subnet-{netuid}")) or f"subnet-{netuid}"
            emission_pct = float(s.get("emission", s.get("emission_percent", 0)) or 0)
            # emission might be in RAO (1e-9 TAO) or already a percent — normalise
            if emission_pct > 100:
                emission_pct = emission_pct / 1e9 * 100  # RAO → fraction → percent
            reg_cost     = float(s.get("burn", s.get("registration_cost", s.get("recycle", 0))) or 0)
            if reg_cost > 1e6:
                reg_cost = reg_cost / 1e9  # RAO → TAO
            n_miners     = int(s.get("active_miners", s.get("n_miners", s.get("neurons", 0))) or 0)
            n_validators = int(s.get("active_validators", s.get("n_validators", 0)) or 0)
            tempo        = int(s.get("tempo", 0) or 0)

            # 24-hour emission estimate (TAO): emission_pct% of ~7200 TAO/day
            emission_24h = emission_pct / 100 * 7200

            score = emission_pct / max(reg_cost, 0.01)

            rows.append(dict(
                netuid=netuid,
                name=name,
                emission_pct=round(emission_pct, 4),
                emission_24h_tao=round(emission_24h, 2),
                reg_cost=round(reg_cost, 4),
                n_validators=n_validators,
                n_miners=n_miners,
                tempo=tempo,
                score=round(score, 3),
            ))
        except Exception:
            continue

    if not rows:
        return None, "No subnet rows parsed — API response format may have changed."

    df = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    return df, None

# ── Main display ──────────────────────────────────────────────────────────────
if manual_refresh:
    st.cache_data.clear()

with st.spinner("Fetching live subnet data…"):
    df, err = fetch_subnets()

if err:
    st.error(f"API error: {err}")
    st.info("taostats.io API may be temporarily unavailable. Try refreshing.")
    st.stop()

# Apply filters
df_filtered = df[df["emission_pct"] >= min_emission].copy()
df_filtered = df_filtered.sort_values(sort_by, ascending=sort_asc).reset_index(drop=True)

# ── Summary metrics ───────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Subnets shown", len(df_filtered))
if not df_filtered.empty:
    top = df_filtered.iloc[0]
    col2.metric("Top score subnet", f"#{int(top.netuid)} {top['name']}", f"score {top.score}")
    col3.metric("Highest emission", f"{df_filtered['emission_pct'].max():.3f}%")
    col4.metric("Lowest reg cost", f"{df_filtered['reg_cost'].min():.4f} TAO")

st.divider()

# ── Styled table ──────────────────────────────────────────────────────────────
def color_score(val):
    """Green gradient for score column."""
    if pd.isna(val):
        return ""
    norm = min(val / max(df_filtered["score"].max(), 1), 1.0)
    g = int(80 + 175 * norm)
    r = int(255 - 175 * norm)
    return f"background-color: rgb({r},{g},80); color: black"

styled = (
    df_filtered.style
    .applymap(color_score, subset=["score"])
    .format({
        "emission_pct": "{:.4f}%",
        "emission_24h_tao": "{:.2f}",
        "reg_cost": "{:.4f}",
        "score": "{:.3f}",
    })
)

st.dataframe(styled, use_container_width=True, height=600)

st.caption(f"Data via taostats.io · Last fetched: {time.strftime('%H:%M:%S')} · {len(df)} total subnets")
