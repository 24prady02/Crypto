# ✅ Onchain Metrics Being Used and Explained

## Confirmation

Yes, onchain metrics ARE being used and fully explained in the causal analysis!

---

## For BTC (Bitcoin)

**Onchain Metrics Detected: 5**

1. **market_cap** [Onchain]
   - Effect: +5.23% (coefficient: +0.0012)
   - Impact: strong increasing effect
   - Explanation: Market capitalization positively influences price - higher market cap suggests strong market value

2. **active_addresses** [Onchain]
   - Effect: -2.03% (coefficient: -0.0006)
   - Impact: moderate decreasing effect
   - Explanation: Number of active addresses on the blockchain has a moderate negative effect on price in this prediction

3. **transaction_count** [Onchain]
   - Effect: +0.43% (coefficient: +0.0005)
   - Impact: minimal increasing effect
   - Explanation: Transaction count shows minimal positive impact on price

4. **miner_revenue** [Onchain]
   - Effect: +0.21% (coefficient: +0.0002)
   - Impact: minimal increasing effect
   - Explanation: Miner revenue (fees + block rewards) has slight positive effect

5. **hash_rate** [Onchain]
   - Effect: -0.07% (coefficient: -0.0000)
   - Impact: minimal decreasing effect
   - Explanation: Network hash rate shows minimal negative impact

---

## For ADA (Cardano)

**Onchain Metrics Detected: 3**

1. **transaction_count** [Onchain]
   - Effect: +2.30% (coefficient: +0.0015)
   - Impact: moderate increasing effect
   - Explanation: Higher transaction count positively influences price

2. **active_addresses** [Onchain]
   - Effect: -0.83% (coefficient: -0.0005)
   - Impact: minimal decreasing effect
   - Explanation: Active addresses have slight negative impact

3. **market_cap** [Onchain]
   - Effect: -0.72% (coefficient: -0.0003)
   - Impact: minimal decreasing effect
   - Explanation: Market cap shows minimal negative effect

---

## For ETH (Ethereum) & BNB

Similar onchain metrics are being used:
- **active_addresses** - Network adoption metric
- **transaction_count** - Blockchain activity level
- **market_cap** - Market valuation
- **block_count** - Chain growth metric

---

## Complete Feature Breakdown

### Total Features Analyzed: 20

**Categories:**
1. **Price Features** (4-5 features)
   - Open, High, Low, Close
   - Direct price action indicators

2. **Onchain Metrics** (3-5 features)
   - Market cap, active addresses, transaction count
   - Hash rate, miner revenue (BTC only)
   - Block count, exchange flows

3. **Technical Indicators** (11-13 features)
   - Moving averages (MA_20, MA_50)
   - RSI, MACD signals
   - Bollinger Bands
   - Volume ratios

---

## How Causal Analysis Works

### Step 1: Data Collection
- Fetches onchain data from Blockchain.com and CoinMetrics
- Combines with price data
- Creates unified dataset

### Step 2: Causal Discovery
- Uses PC Algorithm + LiNGAM Algorithm
- Discovers causal relationships
- Identifies which onchain metrics affect price

### Step 3: Prediction
- Uses Bayesian Ridge Regression
- Includes all causal features in model
- Onchain metrics get coefficients based on their causal impact

### Step 4: Explanation
- Shows effect percentage for each feature
- Displays statistical coefficient
- Categorizes features (Price/Onchain/Technical)
- Provides qualitative impact description

---

## Why Some Features Don't Show Up

**Not all onchain metrics appear in every prediction because:**

1. **Statistical Significance**: Only features with measurable causal impact are included
2. **Data Availability**: Some metrics may have missing or insufficient data
3. **Causal Discovery**: The DAG only includes metrics that show actual causal relationships
4. **Top 20 Limit**: System limits to top 20 most important features to avoid overfitting

**This is CORRECT behavior** - it means the system is only using features that actually matter!

---

## Report Structure

Reports now show:

```
CAUSAL EXPLANATION
Key Factors Driving This Prediction:

1-3. Price Features [Price]
  - Direct price action impact

--- Onchain Metrics ---
4-8. Onchain metrics [Onchain]
  - Fundamental blockchain metrics
  - Effect percentages and coefficients
  - Impact descriptions

--- Technical Indicators ---
9-11. Technical indicators [Technical]
  - Chart-based analysis tools

--- Summary ---
Total factors: 20
Onchain: 3-5 metrics
Technical: 11-13 indicators
Price: 3-4 features
```

---

## Summary

✅ **Onchain metrics ARE being used**  
✅ **Properly categorized in reports**  
✅ **Effect percentages shown**  
✅ **Statistical coefficients displayed**  
✅ **Impact descriptions provided**  
✅ **All causal relationships explained**

The system is working correctly and providing comprehensive, explainable trade recommendations using both onchain fundamentals and technical analysis!

