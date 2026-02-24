# TAO Portfolio Strategy
*Last updated: 2026-02-24*

---

## Goal: Maximize TAO Accumulation

The core question is: **where does each TAO unit generate the most TAO per unit time?**

---

## Strategy Tiers

### Tier 1 — Passive Staking (Capital deployed now, zero ops)
- Delegate to high-performing validators on high-emission subnets
- Target subnets with stable, proven emission and low validator churn
- **Best for:** liquid TAO you want compounding without active management

### Tier 2 — Alpha Token Plays (dTAO dynamics)
- Identify subnets where TAO locked (alpha market cap) is low relative to emission share
- Stake TAO → receive alpha → alpha appreciates as more TAO flows in
- **Best for:** early positioning in growing subnets before they attract capital
- **Risk:** subnet loses emission vote → alpha crashes

### Tier 3 — Mining / Validating (Active ops)
- Run miners on subnets where your hardware/skills are competitive
- Key insight: you want subnets with HIGH emission but LOW miner competition
- **Best for:** technical users with spare GPU/CPU capacity

---

## Portfolio Allocation Model

```
Total TAO Holdings
│
├── 50% — Tier 1 (Staking)
│   ├── ~30% → top 2-3 high-emission stable subnets
│   └── ~20% → SN0 root network (broadest diversification)
│
├── 30% — Tier 2 (Alpha plays)
│   ├── ~15% → 2-3 undervalued alpha tokens (early subnets)
│   └── ~15% → rotate into subnets gaining emission votes
│
└── 20% — Tier 3 (Mining/Validating)
    └── Deploy where competitive edge exists
```

---

## Subnet Selection Criteria

Score each subnet 1-5 on:

| Criterion | Weight | Notes |
|-----------|--------|-------|
| Emission rank | 30% | Higher = more TAO/day flowing in |
| Alpha undervaluation | 20% | Low mcap vs emission = upside |
| Competitive moat | 20% | Can you mine/validate here? |
| Subnet utility/demand | 15% | Real usage = sustained emission votes |
| Age & stability | 15% | Older subnets less likely to be zeroed |

**Target:** subnets scoring 3.5+ weighted average

---

## Key Risks

| Risk | Mitigation |
|------|-----------|
| Subnet emission vote drops to 0 | Diversify across 3+ subnets |
| Validator you staked to gets deregistered | Check validator rank weekly |
| Alpha token illiquidity | Only take alpha positions on subnets with active trading |
| dTAO contract bugs | Start with smaller positions on new dTAO subnets |
| Registration cost spikes | Monitor subnet registration prices before entering |

---

## Rebalancing Rules

- **Weekly:** check emission distribution changes, top validator ranks
- **Monthly:** rebalance if any subnet drops more than 2 emission rank positions
- **Trigger-based:** if alpha token price drops >40% from entry, review thesis

---

## Tracking Template

See: `taosubnets/SUBNET_COMPARISON.md` for individual subnet scorecards.
