# Bittensor (TAO) — Research Overview
*Last updated: 2026-02-24*

---

## What is TAO?

Bittensor is a decentralized machine learning network where **subnets** compete to produce intelligence. TAO is the native token. The core mechanic:

- **Total emission:** ~7,200 TAO/day → split across all active subnets
- **Subnet emission share:** determined by root network (SN0) validator votes
- **Within each subnet:** 41% to validators, 41% to miners, 18% to subnet owner

---

## TAO Accumulation Methods

### 1. Staking (Lowest effort)
- Delegate TAO to a validator on any subnet
- Earn a share of that validator's 41% cut
- **Risk:** validator performance, subnet deregistration
- **Yield:** highly variable, roughly 15-30% APY historically (changes constantly)

### 2. Mining (Active, technical)
- Run a miner on a subnet
- Compete for 41% of subnet emissions
- **Risk:** hardware costs, getting deregistered if performance drops
- **Reward:** potentially much higher than staking if you're competitive

### 3. Validating (Capital-intensive)
- Need large TAO stake to be in top 64 validators on a subnet
- Earn from scoring miners + delegation fees
- **Minimum:** varies by subnet (can be 1,000+ TAO)

### 4. Running a Subnet (SN Owner)
- Own a subnet → earn 18% of subnet emissions forever
- **Cost:** subnet registration = ~1 TAO (was higher before, dynamic now)
- **Effort:** very high — need to attract miners and validators

### 5. Alpha Token Strategies (Dynamic TAO / dTAO)
- With dTAO upgrade: each subnet has its own alpha token
- TAO staked to subnet → minted as alpha tokens
- Alpha token price fluctuates like AMM
- **Play:** stake early to undervalued subnets, alpha appreciates as TAO flows in

---

## Key Metrics to Track Per Subnet

| Metric | What it tells you |
|--------|-------------------|
| Emission rate | How much TAO the subnet earns daily |
| # of validators | Competition for validation slots |
| # of miners | Competition for miner slots |
| Trust / Rank scores | Miner quality distribution |
| Registration cost | Cost to enter as miner/validator |
| Subnet age | Maturity, stability |
| dTAO alpha price | Market valuation vs TAO locked |
| Alpha market cap | Total TAO locked in subnet |

---

## Where to Get Data

- **Taostats.io** — best subnet explorer, emissions, validator stats
- **Taomarketcap.com** — subnet market caps, alpha prices
- **bittensor.com/subnets** — official listing
- **Subtensor on-chain** — raw on-chain data via Python SDK
- **`btcli` CLI tool** — official CLI for all operations
- **Taoshi API** — some subnets have public APIs (SN8)

---

## Portfolio Strategy Framework

See: `../TAO_Portfolio_Strategy.md`
Subnet analysis: `../taosubnets/`

---

## Resources

- Bittensor docs: https://docs.bittensor.com
- Discord: bittensor.org/discord
- GitHub: github.com/opentensor/bittensor
- Whitepaper: https://bittensor.com/whitepaper
