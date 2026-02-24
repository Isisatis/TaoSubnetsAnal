# dTAO Alpha Token Playbook
*Last updated: 2026-02-24*

---

## How dTAO Works (Dynamic TAO)

With the dTAO upgrade, every subnet has its own **alpha token** (e.g., SN8's token is α8).

### The Mechanics
1. You stake TAO into a subnet → the subnet's AMM mints alpha tokens for you
2. The alpha token price = TAO reserves / alpha supply (like a Uniswap pool)
3. As more TAO flows into the subnet, alpha price rises
4. Your TAO accumulation = alpha tokens × alpha price (denominated in TAO)
5. Emissions are distributed as alpha tokens, then convertible to TAO

### The Key Insight
> **Early stakers get cheap alpha. Later stakers pump the price. Early stakers win.**

This is identical to early LP in a DeFi token launch.

---

## Alpha Token Investment Framework

### Phase 1 — Discovery (Best entry)
- Subnet is new or recently got emission vote boost
- Alpha price is low, TAO locked is low
- **Entry signal:** subnet just passed governance vote for emission increase
- **Risk:** subnet may fail to attract quality miners → lose emission votes

### Phase 2 — Growth (Good entry)
- Subnet proving utility, emission rank climbing
- Alpha price rising, but still below fair value vs emission rate
- **Entry signal:** emission rank improved 5+ spots in last 30 days

### Phase 3 — Maturity (Hold or rotate)
- Subnet well-known, alpha price reflects emission fairly
- Staking yield still good but alpha upside limited
- **Action:** hold for yield, consider rotating capital to Phase 1/2 subnets

### Phase 4 — Decline (Exit)
- Emission votes dropping, competition increasing
- Alpha price falling relative to TAO
- **Exit signal:** emission rank drops 3+ spots, alpha price -30% vs peak

---

## Alpha Valuation Model

```
Fair Alpha Price = (Daily Emission to Subnet × 365) / Total Alpha Supply
                  ÷ Required Yield Rate

Example:
- Subnet earns 100 TAO/day = 36,500 TAO/year
- Total alpha supply = 1,000,000 α
- Required yield = 20% APY
- Fair price = 36,500 / (1,000,000 × 0.20) = 0.1825 TAO per α

If market price < 0.1825 → UNDERVALUED → buy
If market price > 0.1825 → OVERVALUED → reduce/exit
```

---

## Rotation Strategy

### The Flywheel
1. Stake TAO early in subnet → get cheap alpha
2. Alpha appreciates as subnet grows
3. Sell alpha (convert back to TAO) at Phase 3/4
4. Redeploy TAO into next Phase 1/2 subnet
5. Repeat

### Portfolio Split for Alpha Plays
- **Core (60%):** Hold alpha in 2-3 proven subnets (SN8, SN25, SN0)
- **Speculative (30%):** Rotate through Phase 1/2 subnets (3-6 month horizon)
- **Reserve (10%):** Liquid TAO ready to deploy on new opportunities

---

## Execution Steps (btcli)

```bash
# Check alpha token price for a subnet
btcli subnet list

# Stake TAO to a specific subnet's validator
btcli stake add --wallet.name <wallet> --netuid <SN_ID> --amount <TAO>

# Check your alpha positions
btcli wallet overview --wallet.name <wallet>

# Unstake from subnet
btcli stake remove --wallet.name <wallet> --netuid <SN_ID> --amount <alpha>
```

---

## Risk Management

| Risk | Signal | Action |
|------|--------|--------|
| Emission vote drops | Watch weekly emission % | Reduce if -20% in a month |
| Alpha liquidity dries up | Bid-ask spread widens >5% | Don't enter large positions |
| Subnet owner abandons | GitHub activity stops, no updates | Exit |
| dTAO contract exploit | On-chain anomaly | Emergency exit all alpha |
| Competition floods in | # miners doubles in 30 days | Re-evaluate yield math |
