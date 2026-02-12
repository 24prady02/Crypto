# Onchain Metrics Summary - Free Tier

## Overview
This document summarizes all onchain metrics currently being fetched for each cryptocurrency in the free tier.

---

## Bitcoin (BTC)

### Data Sources
1. **Blockchain.com API** (100% Free, No Key Required)
2. **CoinMetrics Community API** (100% Free, No Key Required)

### Metrics Available

#### From Blockchain.com:
- **hash_rate** - Bitcoin network hash rate (TH/s)
- **difficulty** - Mining difficulty
- **miner_revenue** - Daily miner revenue (USD)

#### From CoinMetrics (Generic Metrics):
- **active_addresses** - Daily count of active addresses
- **transaction_count** - Daily transaction count
- **market_cap** - Market capitalization in USD (CapMrktCurUSD)
- **price_usd** - Price in USD (PriceUSD)
- **block_count** - Number of blocks created
- **hash_rate_cm** - Hash rate from CoinMetrics (HashRate)

**Total Metrics for BTC: 9**

---

## Ethereum (ETH)

### Data Sources
1. **CoinMetrics Community API** (100% Free, No Key Required)

### Metrics Available

#### From CoinMetrics (Generic Metrics):
- **active_addresses** - Daily count of active addresses (AdrActCnt)
- **transaction_count** - Daily transaction count (TxCnt)
- **market_cap** - Market capitalization in USD (CapMrktCurUSD)
- **price_usd** - Price in USD (PriceUSD)
- **block_count** - Number of blocks created (BlkCnt)
- **hash_rate_cm** - Hash rate from CoinMetrics (HashRate)

**Total Metrics for ETH: 6**

---

## BNB (Binance Coin)

### Data Sources
1. **CoinMetrics Community API** (100% Free, No Key Required)

### Metrics Available

#### From CoinMetrics (Generic Metrics):
- **active_addresses** - Daily count of active addresses (AdrActCnt)
- **transaction_count** - Daily transaction count (TxCnt)
- **market_cap** - Market capitalization in USD (CapMrktCurUSD)
- **price_usd** - Price in USD (PriceUSD)
- **block_count** - Number of blocks created (BlkCnt)
- **hash_rate_cm** - Hash rate from CoinMetrics (HashRate)

**Total Metrics for BNB: 6**

---

## Cardano (ADA)

### Data Sources
1. **CoinMetrics Community API** (100% Free, No Key Required)

### Metrics Available

#### From CoinMetrics (Generic Metrics):
- **active_addresses** - Daily count of active addresses (AdrActCnt)
- **transaction_count** - Daily transaction count (TxCnt)
- **market_cap** - Market capitalization in USD (CapMrktCurUSD)
- **price_usd** - Price in USD (PriceUSD)
- **block_count** - Number of blocks created (BlkCnt)
- **hash_rate_cm** - Hash rate from CoinMetrics (HashRate)

**Total Metrics for ADA: 6**

---

## Solana (SOL) - Not Available

### Status: **NOT SUPPORTED**
Solana onchain data is **not available** in the free CoinMetrics tier.

---

## Notes

### What's NOT Included (Requires Paid Tier):
1. **Exchange Flow Data** (FlowInExInclUSD, FlowOutExInclUSD)
   - These require paid CoinMetrics subscription
   
2. **Advanced MVRV Metrics** (CapRealUSD for MVRV calculation)
   - Not available in free tier for most assets
   
3. **Transaction Value Metrics** (TxTfrValAdjUSD)
   - Requires paid tier
   
4. **Miner Revenue** (for non-BTC assets)
   - Only available for BTC via Blockchain.com

### Current Limitations
1. Most metrics are **daily frequency** (resampled to hourly for price data)
2. Historical data may be limited (typically ~2 weeks for free tier)
3. Some metrics may have missing values for certain time periods

### Integration
All onchain data is:
- Forward-filled from daily to hourly to match price data
- Merged with real-time price data from Yahoo Finance
- Used as causal features in the Bayesian Ridge regression model
- Included in causal DAG discovery

---

## Summary Table

| Cryptocurrency | Data Sources | Metrics Count | Unique Metrics |
|---------------|--------------|---------------|----------------|
| BTC | Blockchain.com + CoinMetrics | 9 | hash_rate, difficulty, miner_revenue |
| ETH | CoinMetrics | 6 | - |
| BNB | CoinMetrics | 6 | - |
| ADA | CoinMetrics | 6 | - |
| SOL | None | 0 | Not supported |

---

## Future Enhancements (Requiring Paid APIs)

To get additional onchain metrics, you would need paid subscriptions to:
1. **CoinMetrics Pro** - For exchange flows, MVRV ratios, realized cap
2. **Glassnode** - For onchain analytics (NUPL, aSOPR, etc.)
3. **CryptoQuant** - For exchange reserves and whale movements

---

*Last Updated: Based on current free_onchain_data.py implementation*
