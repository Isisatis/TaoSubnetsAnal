"""
TAO Min-Max Dashboard
Live dTAO subnet tracker with:
  - TAO accumulation projections (30/60/90d)
  - Alpha fair value vs market price (undervaluation signal)
  - Phase classification (1-4)
  - Rotation opportunity ranking

Run: streamlit run tao_projection.py
"""

import os
import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="TAO Min-Max Dashboard", layout="wide", page_icon="⚡")

API_BASE = "https://api.taostats.io"
AUTH = os.environ.get("TAOSTATS_AUTH")
if not AUTH:
    st.error("Missing TAOSTATS_AUTH environment variable. Set it in your .env file or shell.")
    st.stop()
HEADERS = {"Authorization": AUTH}

# ── Data fetch ─────────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_data():
    pool    = requests.get(f"{API_BASE}/api/dtao/pool/latest/v1?limit=200",   headers=HEADERS, timeout=15)
    subnet  = requests.get(f"{API_BASE}/api/subnet/latest/v1?limit=200",      headers=HEADERS, timeout=15)
    pool.raise_for_status()
    subnet.raise_for_status()
    return pool.json()["data"], subnet.json()["data"]

@st.cache_data(ttl=60)
def fetch_tao_price():
    """Fetch TAO/USDT 24h ticker from Binance (no auth required)."""
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/24hr?symbol=TAOUSDT", timeout=10)
        r.raise_for_status()
        d = r.json()
        return {
            "price": float(d["lastPrice"]),
            "change_pct": float(d["priceChangePercent"]),
            "high": float(d["highPrice"]),
            "low": float(d["lowPrice"]),
            "volume": float(d["quoteVolume"]),
        }
    except Exception:
        return None

def safe_float(val, default=0.0):
    try:
        return float(val) if val is not None else default
    except (TypeError, ValueError):
        return default

# ── Projection model ────────────────────────────────────────────────────────────

def project_tao(your_alpha, alpha_staked, daily_emission, daily_dilution, days):
    if alpha_staked <= 0 or daily_emission <= 0 or your_alpha <= 0:
        return 0.0
    accumulated = 0.0
    pool = float(alpha_staked)
    step = 7
    for _ in range(max(1, days // step)):
        share = your_alpha / (pool + your_alpha)
        accumulated += share * daily_emission * step
        pool *= (1 + daily_dilution) ** step
    return accumulated

# ── Phase classifier ────────────────────────────────────────────────────────────

def classify_phase(net_flow_7d_pct, price_change_1m, emission_rank_pct):
    """
    Phase 1 — Discovery:  new/growing, low capital, rising flow
    Phase 2 — Growth:     proven, rising emission rank, sustained inflow
    Phase 3 — Maturity:   established, stable, limited upside
    Phase 4 — Decline:    outflows, falling emission, alpha dropping

    emission_rank_pct: subnet's emission as % of max emission (higher = top-ranked)
    net_flow_7d_pct: 7d net TAO flow as % of total staked (positive = inflow)
    price_change_1m: alpha price change over 1 month in %
    """
    if net_flow_7d_pct > 2 and price_change_1m > 5 and emission_rank_pct < 30:
        return "1 — Discovery", "🟢"
    elif net_flow_7d_pct > 0.5 and emission_rank_pct < 60:
        return "2 — Growth", "🔵"
    elif net_flow_7d_pct >= -1 and emission_rank_pct >= 30:
        return "3 — Maturity", "🟡"
    else:
        return "4 — Decline", "🔴"

# ── Fair value model ─────────────────────────────────────────────────────────────

def fair_alpha_price(annual_emission_tao, total_alpha_supply, required_yield=0.20):
    """
    Fair Price = (annual TAO emissions to subnet) / (total_alpha_supply × required_yield)
    If market price < fair price → undervalued → buy signal
    """
    if total_alpha_supply <= 0 or required_yield <= 0:
        return 0.0
    return annual_emission_tao / (total_alpha_supply * required_yield)

# ── Main compute ────────────────────────────────────────────────────────────────

def compute_all(pool_rows, subnet_rows, stake_tao, required_yield, price_appreciation):
    subnet_map = {int(r["netuid"]): r for r in subnet_rows}

    # Find max emission for rank percentile
    max_emission = max(
        (safe_float(subnet_map[int(safe_float(p.get("netuid", -1)))].get("projected_emission"))
         if int(safe_float(p.get("netuid", -1))) in subnet_map else 0)
        for p in pool_rows
    )

    results = []
    for p in pool_rows:
        netuid = int(safe_float(p.get("netuid", -1)))
        if netuid <= 0:
            continue
        s = subnet_map.get(netuid)
        if s is None:
            continue
        if p.get("startup_mode", False):
            continue

        name                = str(p.get("name") or f"SN{netuid}")
        price               = safe_float(p.get("price"))
        alpha_staked        = safe_float(p.get("alpha_staked"))        # rao
        alpha_in            = safe_float(p.get("alpha_in"))            # total minted alpha (rao) — proxy for supply
        tao_in              = safe_float(p.get("tao_in"))              # TAO reserves in pool
        price_change_1m     = safe_float(p.get("price_change_1_month"))
        price_change_7d     = safe_float(p.get("price_change_7_days", p.get("price_change_7d", 0)))
        projected_emission  = safe_float(s.get("projected_emission"))
        tempo               = max(1, int(safe_float(s.get("tempo"), 360)))
        net_flow_7d         = safe_float(s.get("net_flow_7_days"))

        if price <= 0 or alpha_staked <= 0:
            continue

        # Convert rao → tokens
        alpha_staked_t  = alpha_staked / 1e9
        alpha_in_t      = alpha_in     / 1e9   # use as proxy for circulating supply
        net_flow_7d_t   = net_flow_7d  / 1e9

        # Daily emission (TAO) to all stakers in this subnet
        tempos_per_day  = 7200 / tempo
        daily_emission  = projected_emission * tempos_per_day
        annual_emission = daily_emission * 365

        # Your alpha position
        your_alpha      = stake_tao / price

        # Dilution rate
        daily_dilution  = net_flow_7d_t / alpha_staked_t / 7 if alpha_staked_t > 0 else 0
        daily_dilution  = max(-0.05, min(0.05, daily_dilution))

        # Project returns
        tao_30 = project_tao(your_alpha, alpha_staked_t, daily_emission, daily_dilution, 30)
        tao_60 = project_tao(your_alpha, alpha_staked_t, daily_emission, daily_dilution, 60)
        tao_90 = project_tao(your_alpha, alpha_staked_t, daily_emission, daily_dilution, 90)

        if price_appreciation:
            daily_drift = price_change_1m / 100 / 30
            tao_30 *= max(0, 1 + daily_drift * 30)
            tao_60 *= max(0, 1 + daily_drift * 60)
            tao_90 *= max(0, 1 + daily_drift * 90)

        apy = (tao_30 / max(stake_tao, 0.001)) * (365 / 30) * 100

        # Fair value
        supply_for_fv   = alpha_in_t if alpha_in_t > 0 else alpha_staked_t
        fair_px         = fair_alpha_price(annual_emission, supply_for_fv, required_yield)
        if fair_px > 0:
            valuation_ratio = price / fair_px   # <1 = undervalued, >1 = overvalued
            pct_vs_fair     = (price - fair_px) / fair_px * 100
        else:
            valuation_ratio = None
            pct_vs_fair     = None

        # Phase
        emission_rank_pct   = (projected_emission / max_emission * 100) if max_emission > 0 else 0
        net_flow_7d_pct     = (net_flow_7d_t / alpha_staked_t * 100) if alpha_staked_t > 0 else 0
        phase_label, phase_icon = classify_phase(net_flow_7d_pct, price_change_1m, emission_rank_pct)

        # Opportunity score: high APY + undervalued + good phase
        valuation_bonus = max(0, 1 - valuation_ratio) * 50 if valuation_ratio else 0
        phase_bonus     = {"1 — Discovery": 30, "2 — Growth": 20, "3 — Maturity": 5, "4 — Decline": -20}
        opp_score       = apy + valuation_bonus + phase_bonus.get(phase_label, 0)

        results.append({
            "SN":               netuid,
            "Name":             name,
            "Phase":            f"{phase_icon} {phase_label}",
            "α Price":          round(price, 6),
            "Fair Value":       round(fair_px, 6) if fair_px > 0 else None,
            "vs Fair %":        round(pct_vs_fair, 1) if pct_vs_fair is not None else None,
            "APY %":            round(apy, 1),
            "TAO 30d":          round(tao_30, 5),
            "TAO 60d":          round(tao_60, 5),
            "TAO 90d":          round(tao_90, 5),
            "Dilution %/d":     round(daily_dilution * 100, 3),
            "Daily Emit":       round(daily_emission, 4),
            "7d Flow %":        round(net_flow_7d_pct, 2),
            "1m Δ%":            round(price_change_1m, 1),
            "Opp Score":        round(opp_score, 1),
            # raw for sorting
            "_valuation_ratio": valuation_ratio,
        })

    return pd.DataFrame(results)

# ── Sidebar ─────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("⚡ TAO Min-Max")

    # ── Live TAO/USDT price ────────────────────────────────────────────────────
    tao_price = fetch_tao_price()
    if tao_price:
        st.metric(
            "TAO/USDT",
            f"${tao_price['price']:,.2f}",
            f"{tao_price['change_pct']:+.2f}% (24h)",
        )
        c1, c2 = st.columns(2)
        c1.caption(f"24h High: ${tao_price['high']:,.2f}")
        c2.caption(f"24h Low: ${tao_price['low']:,.2f}")
        st.caption(f"24h Vol: ${tao_price['volume']:,.0f}")
    else:
        st.warning("TAO price unavailable (Binance API)")

    st.divider()

    stake_tao           = st.number_input("TAO to stake", min_value=0.01, max_value=10000.0, value=1.0, step=0.1, format="%.2f")
    required_yield      = st.slider("Required yield (for fair value)", 0.05, 0.50, 0.20, 0.01,
                                    help="Lower = more conservative fair value (higher fair price = more undervalued)")
    horizon             = st.radio("Projection horizon", [30, 60, 90], index=2, format_func=lambda x: f"{x}d")
    price_appreciation  = st.toggle("Include α price trend", value=False)
    phases_shown        = st.multiselect(
        "Show phases",
        ["🟢 1 — Discovery", "🔵 2 — Growth", "🟡 3 — Maturity", "🔴 4 — Decline"],
        default=["🟢 1 — Discovery", "🔵 2 — Growth", "🟡 3 — Maturity", "🔴 4 — Decline"]
    )
    if st.button("🔄 Refresh data"):
        st.cache_data.clear()
    st.caption("Data: taostats.io · refreshes every 5 min")

# ── Load data ──────────────────────────────────────────────────────────────────

with st.spinner("Fetching live data…"):
    try:
        pool_rows, subnet_rows = fetch_data()
    except Exception as e:
        st.error(f"API error: {e}")
        st.stop()

df = compute_all(pool_rows, subnet_rows, stake_tao, required_yield, price_appreciation)

if df.empty:
    st.warning("No data after processing.")
    st.stop()

# Filter
if phases_shown:
    # match any selected phase string
    phase_filter = [p.split(" ", 1)[1] for p in phases_shown]  # strip emoji for matching
    df = df[df["Phase"].str.contains("|".join(phase_filter), regex=True)]

horizon_col = f"TAO {horizon}d"
df_sorted   = df.sort_values("Opp Score", ascending=False).reset_index(drop=True)

# ── USD helper ──────────────────────────────────────────────────────────────────

tao_usd = tao_price["price"] if tao_price else None

# ── Tabs ────────────────────────────────────────────────────────────────────────

tab1, tab2, tab3 = st.tabs(["📊 Rankings & Projections", "💎 Valuation (Fair Value)", "🔄 Phase Map"])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — RANKINGS
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    st.subheader(f"Opportunity ranking — {stake_tao:.2f} TAO · {horizon}d horizon")

    # Top KPIs
    top3 = df_sorted.head(3)
    cols = st.columns(3)
    for i, (_, row) in enumerate(top3.iterrows()):
        usd_note = f" (${row[horizon_col] * tao_usd:,.2f})" if tao_usd else ""
        cols[i].metric(
            f"#{i+1} SN{int(row['SN'])} {row['Name']}",
            f"{row['APY %']:.1f}% APY",
            f"{row[horizon_col]:.5f} TAO{usd_note} ({horizon}d)"
        )

    st.divider()

    # Inline explanation
    st.markdown("""
**How the numbers work:**
- **Opp Score** = APY + valuation bonus (up to +50 if undervalued) + phase bonus (+30 Discovery, +20 Growth, +5 Maturity, -20 Decline). Higher = better overall opportunity.
- **TAO 30/60/90d** = projected TAO earned by staking your amount. The model simulates your share of daily emissions week-by-week, accounting for pool dilution (new stakers entering).
- **Dilution %/d** = how fast the staking pool is growing daily. Positive = more stakers joining = your share shrinks over time. Negative = stakers leaving = your share grows.
- **APY %** = annualized return based on 30d projection. `(TAO_30d / stake) × (365/30) × 100`.
    """)

    st.divider()

    # Sort toggle
    sort_col = st.selectbox("Sort by", ["Opp Score", "APY %", horizon_col, "vs Fair %", "7d Flow %"], index=0)
    sort_asc = st.checkbox("Ascending", value=False)
    df_display = df_sorted.sort_values(sort_col, ascending=sort_asc).reset_index(drop=True)

    display_cols = ["SN", "Name", "Phase", "α Price", "APY %", horizon_col, "vs Fair %", "7d Flow %", "1m Δ%", "Opp Score"]

    def color_table(df):
        styles = pd.DataFrame("", index=df.index, columns=df.columns)
        # Color vs Fair %
        if "vs Fair %" in df.columns:
            for i, val in enumerate(df["vs Fair %"]):
                if val is None or pd.isna(val):
                    continue
                if val < -20:
                    styles.loc[i, "vs Fair %"] = "background-color:#0f3d0f; color:#7fff7f"  # green = undervalued
                elif val < 0:
                    styles.loc[i, "vs Fair %"] = "background-color:#1a3d1a; color:#aaffaa"
                elif val > 50:
                    styles.loc[i, "vs Fair %"] = "background-color:#3d0f0f; color:#ff9999"  # red = overvalued
                elif val > 20:
                    styles.loc[i, "vs Fair %"] = "background-color:#3d1f0f; color:#ffcc99"
        # Color APY
        if "APY %" in df.columns:
            max_apy = df["APY %"].max()
            for i, val in enumerate(df["APY %"]):
                if max_apy > 0:
                    norm = min(val / max_apy, 1.0)
                    g = int(80 + 100 * norm)
                    styles.loc[i, "APY %"] = f"background-color:rgb(30,{g},30); color:white"
        return styles

    fmt = {
        "α Price":      "{:.6f}",
        "APY %":        "{:.1f}",
        "TAO 30d":      "{:.5f}",
        "TAO 60d":      "{:.5f}",
        "TAO 90d":      "{:.5f}",
        "vs Fair %":    "{:.1f}",
        "7d Flow %":    "{:.2f}",
        "1m Δ%":        "{:.1f}",
        "Opp Score":    "{:.1f}",
    }
    active_fmt = {k: v for k, v in fmt.items() if k in display_cols}

    styled = (
        df_display[display_cols]
        .style
        .apply(color_table, axis=None)
        .format(active_fmt, na_rep="—")
    )
    st.dataframe(styled, use_container_width=True, height=620)
    st.caption(f"{len(df_display)} subnets · Opp Score = APY + undervaluation bonus + phase bonus")

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — VALUATION
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    st.subheader("Alpha fair value analysis")
    st.markdown(f"""
**The model:** `Fair Price = Annual TAO Emissions / (α Supply × Required Yield)`

Using **{required_yield*100:.0f}% required yield** — adjust in sidebar. This is the annualized return you *demand* for holding this alpha. A lower required yield means you accept lower returns, which raises the fair price (making more subnets look undervalued).

**Reading the numbers:**
- **vs Fair % < 0** → market price is *below* fair value → undervalued → potential buy
- **vs Fair % > 0** → market price is *above* fair value → overvalued → yield-only play or avoid
- **Fair Value** = the alpha price at which you'd earn exactly your required yield from emissions alone

The model only captures emission yield — it ignores speculative price appreciation, team quality, and subnet utility. Use it as one signal alongside phase and APY.
    """)

    val_df = df[df["vs Fair %"].notna()].copy()
    val_df = val_df.sort_values("vs Fair %", ascending=True).reset_index(drop=True)

    # Chart: current price vs fair value
    top_n = st.slider("Show top N by fair value gap", 5, 30, 15)
    chart_df = val_df.head(top_n)

    fig = go.Figure()
    fig.add_bar(
        name="Market Price (α TAO)",
        x=[f"SN{int(r['SN'])} {r['Name']}" for _, r in chart_df.iterrows()],
        y=chart_df["α Price"],
        marker_color="steelblue"
    )
    fig.add_bar(
        name="Fair Value (α TAO)",
        x=[f"SN{int(r['SN'])} {r['Name']}" for _, r in chart_df.iterrows()],
        y=chart_df["Fair Value"],
        marker_color="limegreen",
        opacity=0.7
    )
    fig.update_layout(
        barmode="group",
        title="Market Price vs Fair Value (green above blue = undervalued)",
        xaxis_tickangle=-45,
        height=450,
        legend=dict(orientation="h"),
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        font=dict(color="white")
    )
    st.plotly_chart(fig, use_container_width=True)

    # Undervalued table
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### Most Undervalued (vs Fair %)")
        under = val_df[val_df["vs Fair %"] < 0].head(10)
        if not under.empty:
            st.dataframe(
                under[["SN", "Name", "Phase", "α Price", "Fair Value", "vs Fair %", "APY %"]]
                .style.format({"α Price": "{:.6f}", "Fair Value": "{:.6f}", "vs Fair %": "{:.1f}", "APY %": "{:.1f}"}, na_rep="—"),
                use_container_width=True, height=350
            )
        else:
            st.info("No undervalued subnets at current required yield.")

    with col_b:
        st.markdown("#### Most Overvalued (vs Fair %)")
        over = val_df[val_df["vs Fair %"] > 0].sort_values("vs Fair %", ascending=False).head(10)
        if not over.empty:
            st.dataframe(
                over[["SN", "Name", "Phase", "α Price", "Fair Value", "vs Fair %", "APY %"]]
                .style.format({"α Price": "{:.6f}", "Fair Value": "{:.6f}", "vs Fair %": "{:.1f}", "APY %": "{:.1f}"}, na_rep="—"),
                use_container_width=True, height=350
            )
        else:
            st.info("No overvalued subnets found.")

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — PHASE MAP
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    st.subheader("Subnet phase map")

    st.markdown("""
**How phases are classified** — each subnet is scored on 3 signals:

| Signal | Source | What it measures |
|--------|--------|-----------------|
| **7d Flow %** | `net_flow_7_days / alpha_staked × 100` | Capital momentum — positive = TAO flowing in |
| **1m Price Δ%** | `price_change_1_month` from taostats | Market sentiment over the last month |
| **Emission Rank %** | `projected_emission / max_emission × 100` | How large this subnet's share of total emissions is (higher = more established) |

**Phase thresholds and actions:**

| Phase | Condition | Action |
|-------|-----------|--------|
| 🟢 1 — Discovery | Flow > 2% AND price Δ > 5% AND emission rank < 30% | **Best entry** — cheap alpha, early mover advantage |
| 🔵 2 — Growth | Flow > 0.5% AND emission rank < 60% | **Good entry** — proven subnet, still growing |
| 🟡 3 — Maturity | Flow >= -1% AND emission rank >= 30% | Hold for yield, start planning rotation |
| 🔴 4 — Decline | Everything else (outflows, falling metrics) | **Exit** — rotate capital to better opportunities |
    """)

    for phase_label, phase_icon, bg in [
        ("1 — Discovery", "🟢", "#0f3d0f"),
        ("2 — Growth",    "🔵", "#0f1f3d"),
        ("3 — Maturity",  "🟡", "#3d3d0f"),
        ("4 — Decline",   "🔴", "#3d0f0f"),
    ]:
        phase_df = df[df["Phase"].str.contains(phase_label, regex=False)].copy()
        phase_df = phase_df.sort_values("APY %", ascending=False)
        count = len(phase_df)

        with st.expander(f"{phase_icon} Phase {phase_label} — {count} subnets", expanded=(phase_label in ["1 — Discovery", "2 — Growth"])):
            if phase_df.empty:
                st.write("None currently.")
            else:
                cols_show = ["SN", "Name", "α Price", "vs Fair %", "APY %", horizon_col, "7d Flow %", "1m Δ%", "Opp Score"]
                cols_show = [c for c in cols_show if c in phase_df.columns]
                st.dataframe(
                    phase_df[cols_show]
                    .style.format({
                        "α Price": "{:.6f}", "vs Fair %": "{:.1f}", "APY %": "{:.1f}",
                        "TAO 30d": "{:.5f}", "TAO 60d": "{:.5f}", "TAO 90d": "{:.5f}",
                        "7d Flow %": "{:.2f}", "1m Δ%": "{:.1f}", "Opp Score": "{:.1f}"
                    }, na_rep="—"),
                    use_container_width=True,
                    height=min(300, 35 * count + 40)
                )

    # Scatter: APY vs undervaluation
    st.divider()
    st.markdown("#### APY vs Undervaluation scatter — ideal = top-left (high APY + undervalued)")
    scatter_df = df[df["vs Fair %"].notna() & df["APY %"].notna()].copy()

    fig2 = go.Figure()
    phase_colors = {
        "1 — Discovery": "limegreen",
        "2 — Growth":    "steelblue",
        "3 — Maturity":  "gold",
        "4 — Decline":   "tomato",
    }
    for ph, color in phase_colors.items():
        sub = scatter_df[scatter_df["Phase"].str.contains(ph, regex=False)]
        if sub.empty:
            continue
        fig2.add_trace(go.Scatter(
            x=sub["vs Fair %"],
            y=sub["APY %"],
            mode="markers+text",
            text=[f"SN{int(r['SN'])}" for _, r in sub.iterrows()],
            textposition="top center",
            textfont=dict(size=9),
            marker=dict(size=10, color=color),
            name=ph
        ))
    fig2.add_vline(x=0, line_dash="dash", line_color="white", opacity=0.4)
    fig2.update_layout(
        xaxis_title="vs Fair % (negative = undervalued)",
        yaxis_title="APY %",
        height=500,
        paper_bgcolor="#0e1117",
        plot_bgcolor="#111820",
        font=dict(color="white")
    )
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("Target: subnets in top-left quadrant (high APY + undervalued) — best opportunity score")
