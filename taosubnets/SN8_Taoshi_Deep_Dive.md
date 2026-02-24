# SN8 — Taoshi Deep Dive
*Last updated: 2026-02-24*
*Priority: HIGH — most relevant to your trading/quant background*

---

## Overview

**Taoshi** (Subnet 8) is a financial time series prediction subnet. Miners submit price predictions for crypto assets; validators score them on accuracy. The best predictions earn the most TAO.

- **Website:** taoshi.io
- **Subnet purpose:** Produce alpha signals for trading
- **External product:** Proprietary Trading Network (PTN) — sells signals to traders/funds
- **Why it matters:** Real paying customers → real demand for quality mining → stable emissions

---

## Why SN8 is Relevant to You

You already have:
- `quants-lab` — quantitative research infrastructure
- `Hum dashboard` — trading bot framework (VWAP, BB, Kalman, MACD strategies)
- Alpha strategy research (`15-Alpha-Strategies.md`)

**SN8 miners are essentially doing what you already do** — building predictive models for crypto price action. You could potentially compete here.

---

## Mining SN8

### What miners submit
- Price predictions for BTC, ETH, and other supported pairs
- Predictions are scored on directional accuracy and magnitude
- Time horizons: short (5m, 1h) and longer (1d)

### Competitive requirements
- Strong backtested prediction models
- Low latency submission (validators penalize late responses)
- Continuous uptime (deregistration if you miss too many rounds)

### Infrastructure needed
- Python environment with bittensor SDK
- Taoshi miner repo: github.com/taoshiio/proprietary-trading-network
- A GPU is not required — prediction is compute-light
- VPS with good uptime (99.9%+)

### Realistic entry assessment
| Factor | Assessment |
|--------|-----------|
| Technical barrier | Medium — need working prediction model |
| Capital to register | Low (~1 TAO typically) |
| Competition level | High — top miners are well-funded |
| Your edge | You have trading infra already built |
| Time to competitive | 2-4 weeks to get first model running |

---

## Staking SN8

### Validator landscape
- Multiple validators available on taostats.io
- Choose validators with:
  - High vtrust score
  - Been registered >3 months
  - Reasonable take rate (<18%)
- Delegation earns ~15-25% APY (estimate — verify current rate)

### How to stake
```bash
# List validators on SN8
btcli root list_delegates --netuid 8

# Stake to a validator
btcli stake add --wallet.name <wallet> --hotkey <validator_hotkey> --netuid 8 --amount <TAO>
```

---

## Alpha Token (α8)

- With dTAO: staking TAO to SN8 → receive α8
- α8 price reflects market's belief in SN8's future emission value
- Taoshi has external revenue → arguably most "real business" backed subnet
- **Thesis:** α8 is undervalued relative to long-term emission + Taoshi revenue growth

---

## Action Plan for SN8

### Short term (Week 1-2)
- [ ] Check current α8 price on taomarketcap.com
- [ ] Calculate fair value using emission model in `dTAO_Alpha_Playbook.md`
- [ ] If undervalued → stake TAO to SN8 for α8 exposure
- [ ] Identify top 3 validators by vtrust and take rate

### Medium term (Month 1-3)
- [ ] Fork Taoshi miner repo, run in dry-run mode
- [ ] Adapt your existing signal research (SN8's scoring favors directional accuracy)
- [ ] Paper trade predictions before registering as miner

### Long term
- [ ] Register as miner if dry-run performance is competitive
- [ ] Use your trading infra (quants-lab + Hum) to generate prediction signals

---

## Key Links

- Taoshi docs: docs.taoshi.io
- Miner repo: github.com/taoshiio/proprietary-trading-network
- Subnet stats: taostats.io/subnet/8
- Signal product: app.taoshi.io
