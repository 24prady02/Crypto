# Ethereum (ETH) Causal Factors Analysis

## Summary

Based on the current prediction report and codebase analysis, here are the **causal factors discovered and used for Ethereum predictions**.

---

## Current Prediction (Nov 17, 2025)

**Model Details:**
- **Training Period**: 101 days
- **Total Features Used**: 20 features
- **Methodology**: Expanding Window (Bayesian Ridge Regression)

---

## Top 10 Causal Factors (By Model Importance)

From the prediction report, these are the most influential factors for ETH:

| Rank | Feature | Impact | Current Value | Type |
|------|---------|--------|---------------|------|
| 1 | **bb_lower** (Bollinger Lower Band) | BULLISH (+0.0003) | $2,898.65 | Technical |
| 2 | **ma_50** (50-day Moving Average) | BULLISH (+0.0001) | $3,870.76 | Technical |
| 3 | **ma_20** (20-day Moving Average) | BULLISH (+0.0001) | $3,469.58 | Technical |
| 4 | **bb_middle** (Bollinger Middle Band) | BULLISH (+0.0001) | $3,469.58 | Technical |
| 5 | **ema_26** (26-day EMA) | BULLISH (+0.0001) | $3,516.57 | Technical |
| 6 | **bb_upper** (Bollinger Upper Band) | BEARISH (-0.0001) | $4,040.50 | Technical |
| 7 | **macd** (MACD Line) | BEARISH (-0.0000) | -222.47 | Technical |
| 8 | **ema_12** (12-day EMA) | BULLISH (+0.0000) | $3,294.09 | Technical |
| 9 | **macd_signal** (MACD Signal) | BEARISH (-0.0000) | -190.25 | Technical |
| 10 | **macd_hist** (MACD Histogram) | BEARISH (-0.0000) | -32.22 | Technical |

**Observation**: The top 10 factors shown are ALL technical indicators. Onchain metrics are included in the model but may not appear in the top 10.

---

## Complete Feature Set (20 Features Total)

### 1. **Technical Indicators** (11-13 features)
These are calculated from price data:

- **Moving Averages**:
  - `ma_20`: 20-day simple moving average
  - `ma_50`: 50-day simple moving average
  - `ema_12`: 12-day exponential moving average
  - `ema_26`: 26-day exponential moving average

- **Bollinger Bands**:
  - `bb_upper`: Upper Bollinger Band (2 std dev above MA)
  - `bb_middle`: Middle Bollinger Band (20-day MA)
  - `bb_lower`: Lower Bollinger Band (2 std dev below MA)
  - `bb_position`: Position within Bollinger Bands (0-1)

- **MACD**:
  - `macd`: MACD line (EMA12 - EMA26)
  - `macd_signal`: MACD signal line (9-day EMA of MACD)
  - `macd_hist`: MACD histogram (MACD - Signal)

- **RSI**:
  - `rsi_14`: 14-day Relative Strength Index

- **Price Momentum**:
  - `price_change_7d`: 7-day price change percentage
  - `price_change_14d`: 14-day price change percentage

### 2. **Onchain Metrics** (5-6 features)
Fetched from CoinMetrics Community API (FREE):

- **Network Activity**:
  - `active_addresses` (AdrActCnt): Number of active addresses per day
  - `transaction_count` (TxCnt): Number of transactions per day
  - `block_count` (BlkCnt): Number of blocks per day

- **Market Metrics**:
  - `market_cap` (CapMrktCurUSD): Market capitalization in USD
  - `price_usd` (PriceUSD): Price in USD (from CoinMetrics)

- **Network Security** (if available):
  - `hash_rate` (HashRate): Network hash rate (may not be available for ETH in free tier)

**Note**: The onchain metrics are fetched but may not appear in the top 10 if their coefficients are smaller than technical indicators.

### 3. **Onchain Momentum Features** (if available)
Calculated from onchain metrics:

- `active_addresses_change_7d`: 7-day change in active addresses
- `transaction_count_change_7d`: 7-day change in transaction count

---

## How Causal Factors Are Determined

### Method 1: Model Coefficients (Current Approach)
The "TOP 10 CAUSAL FACTORS" shown in the report are based on:
- **Bayesian Ridge Regression coefficients**
- Features with largest absolute coefficients are considered most important
- This is a **statistical importance**, not formal causal discovery

### Method 2: Formal Causal Discovery (Available in System)
The codebase also includes formal causal discovery using:
- **PC Algorithm**: Discovers causal relationships using conditional independence tests
- **LiNGAM Algorithm**: Linear Non-Gaussian Acyclic Model for causal structure learning
- **Causal DAG System**: Builds directed acyclic graphs showing cause-effect relationships

**However**, the current weekly prediction script (`predict_1week_unbiased.py`) uses **Method 1** (coefficient-based importance) rather than formal causal discovery.

---

## Why Onchain Metrics May Not Appear in Top 10

Based on the codebase analysis (`WHY_ONCHAIN_METRICS_HAVE_LIMITED_EFFECT.md`):

1. **Price Autocorrelation Dominance**: 
   - Price features and technical indicators have ~250% combined impact
   - Onchain metrics have only ~3% combined impact
   - Technical indicators derived from price have very high correlation with future price

2. **Temporal Mismatch**:
   - Onchain metrics update daily
   - Technical indicators update with every price tick
   - For short-term predictions, price momentum dominates

3. **Variance-Based Selection**:
   - Some algorithms prioritize high-variance features
   - Onchain metrics change slowly (daily/weekly)
   - Technical indicators change frequently (hourly/daily)

4. **Linear Model Limitation**:
   - Bayesian Ridge assumes linear relationships
   - Onchain metrics may have non-linear or time-delayed effects
   - Linear models struggle to capture complex onchain relationships

---

## What Onchain Metrics Are Actually Fetched for ETH

From `free_onchain_data.py`, Ethereum onchain metrics are fetched from CoinMetrics:

**Requested Metrics:**
- `AdrActCnt`: Active addresses count
- `TxCnt`: Transaction count
- `CapMrktCurUSD`: Market cap
- `PriceUSD`: Price
- `BlkCnt`: Block count
- `HashRate`: Hash rate (may not be available for ETH)

**Parsed and Used:**
- `active_addresses`: Daily active addresses
- `transaction_count`: Daily transaction count
- `market_cap`: Market capitalization
- `price_usd`: Price from CoinMetrics
- `block_count`: Daily block count
- `hash_rate`: Network hash rate (if available)

**Additional Calculated Metrics:**
- `active_addresses_change_7d`: 7-day change in active addresses
- `transaction_count_change_7d`: 7-day change in transaction count

---

## Interpretation of Current ETH Prediction

**Current Price**: $3,008.07
**Predicted Price (7 days)**: $3,081.46 (+2.44%)

### Bullish Factors:
1. **Bollinger Lower Band** (bb_lower): Price is near lower band, suggesting potential bounce
2. **Moving Averages**: MA20 and MA50 are above current price, indicating uptrend
3. **EMA Indicators**: EMA12 and EMA26 show bullish alignment

### Bearish Factors:
1. **MACD**: MACD line and signal are negative, suggesting bearish momentum
2. **Bollinger Upper Band**: Price is well below upper band, but upper band acts as resistance

### Overall Assessment:
- **Technical indicators are mixed** but lean bullish
- **Onchain metrics** (active addresses, transactions) are included but their specific impact isn't shown in top 10
- **Model predicts +2.44%** based on weighted combination of all 20 features

---

## Recommendations for Better Causal Factor Visibility

To see onchain metrics in the top factors:

1. **Use Longer Horizons**: Onchain metrics work better for weekly/monthly predictions
2. **Formal Causal Discovery**: Run causal DAG discovery to see actual cause-effect relationships
3. **Feature Importance Analysis**: Calculate feature importance separately for onchain vs technical
4. **Regime-Aware Models**: Train separate models for different market regimes where onchain metrics may matter more

---

## Conclusion

**For Ethereum, the model uses 20 features total:**
- **11-13 Technical Indicators** (derived from price)
- **5-6 Onchain Metrics** (from CoinMetrics API)
- **2-4 Momentum Features** (calculated from onchain data)

**The top 10 factors shown are all technical indicators** because:
- They have higher coefficients in the linear model
- Price autocorrelation dominates short-term predictions
- Onchain metrics have smaller but still meaningful impact

**Onchain metrics ARE included** in the model and contribute to predictions, but their impact is smaller than technical indicators for 1-week horizons.

---

*Generated: 2025-11-17*
*Based on prediction report and codebase analysis*

