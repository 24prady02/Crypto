# Complete Onchain Metrics and Causal Features - All Sources

## 📊 Overview

This document shows **ALL** onchain metrics and causal features used in the system, and **exactly where they come from**.

---

## 🔗 Data Sources

### **1. FREE APIs (No Key Required)**

#### **Blockchain.com API**
- **URL**: `https://api.blockchain.info`
- **Used For**: Bitcoin (BTC) only
- **Endpoints**:
  - `/charts/hash-rate?timespan={timespan}&format=json`
  - `/charts/difficulty?timespan={timespan}&format=json`
  - `/charts/miners-revenue?timespan={timespan}&format=json`

#### **CoinMetrics Community API**
- **URL**: `https://community-api.coinmetrics.io/v4`
- **Used For**: BTC, ETH, BNB, ADA
- **Endpoint**: `/timeseries/asset-metrics`
- **Parameters**: `assets={btc/eth/bnb/ada}`, `metrics=AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate`

#### **Yahoo Finance (via yfinance)**
- **Library**: `yfinance`
- **Used For**: Price data (Open, High, Low, Close, Volume)
- **Usage**: `yf.Ticker('BTC-USD').history(period='150d')`

---

## 📈 Complete Metrics List

### **BITCOIN (BTC) - 23 Total Features**

#### **Onchain Metrics (9-12 features) - From APIs:**

**From Blockchain.com (3 metrics):**
1. **`hash_rate`** - Network hash rate (100-day moving average, TH/s)
   - Source: `GET /charts/hash-rate`
   - Location: `free_onchain_data.py` lines 109-124

2. **`difficulty`** - Mining difficulty
   - Source: `GET /charts/difficulty`
   - Location: `free_onchain_data.py` lines 127-142

3. **`miner_revenue`** - Total miner revenue (USD)
   - Source: `GET /charts/miners-revenue`
   - Location: `free_onchain_data.py` lines 145-160

**From CoinMetrics (6+ metrics):**
4. **`active_addresses`** - Number of active addresses per day
   - Source: CoinMetrics `AdrActCnt`
   - Location: `free_onchain_data.py` lines 351

5. **`transaction_count`** - Transaction count per day
   - Source: CoinMetrics `TxCnt`
   - Location: `free_onchain_data.py` lines 352

6. **`market_cap`** - Market capitalization (USD)
   - Source: CoinMetrics `CapMrktCurUSD`
   - Location: `free_onchain_data.py` lines 353

7. **`price_usd`** - USD price (from CoinMetrics)
   - Source: CoinMetrics `PriceUSD`
   - Location: `free_onchain_data.py` lines 354

8. **`block_count`** - Total blocks mined
   - Source: CoinMetrics `BlkCnt`
   - Location: `free_onchain_data.py` lines 355

9. **`hash_rate_cm`** - Hash rate from CoinMetrics
   - Source: CoinMetrics `HashRate`
   - Location: `free_onchain_data.py` lines 356

**Calculated from Onchain Data (if available):**
10. **`active_addresses_change_7d`** - 7-day change in active addresses
    - Calculated: `active_addresses.pct_change(7) * 100`
    - Location: `predict_1week_unbiased.py` lines 177-179

11. **`transaction_count_change_7d`** - 7-day change in transaction count
    - Calculated: `transaction_count.pct_change(7) * 100`
    - Location: `predict_1week_unbiased.py` lines 180-181

12. **`hash_rate_change_7d`** - 7-day change in hash rate
    - Calculated: `hash_rate.pct_change(7) * 100`
    - Location: `predict_1week_unbiased.py` lines 173-175

#### **Technical Indicators (11 features) - Calculated from Price:**

**Moving Averages:**
13. **`ma_20`** - 20-day simple moving average
    - Calculated: `close.rolling(20).mean()`
    - Location: `predict_1week_unbiased.py` line 145

14. **`ma_50`** - 50-day simple moving average
    - Calculated: `close.rolling(50).mean()`
    - Location: `predict_1week_unbiased.py` line 146

15. **`ema_12`** - 12-day exponential moving average
    - Calculated: `close.ewm(span=12).mean()`
    - Location: `predict_1week_unbiased.py` line 147

16. **`ema_26`** - 26-day exponential moving average
    - Calculated: `close.ewm(span=26).mean()`
    - Location: `predict_1week_unbiased.py` line 148

**RSI:**
17. **`rsi_14`** - 14-day Relative Strength Index
    - Calculated: `100 - (100 / (1 + gain / loss))`
    - Location: `predict_1week_unbiased.py` lines 151-154

**MACD:**
18. **`macd`** - MACD line (EMA12 - EMA26)
    - Calculated: `ema_12 - ema_26`
    - Location: `predict_1week_unbiased.py` line 157

19. **`macd_signal`** - MACD signal line (9-day EMA of MACD)
    - Calculated: `macd.ewm(span=9).mean()`
    - Location: `predict_1week_unbiased.py` line 158

20. **`macd_hist`** - MACD histogram (MACD - Signal)
    - Calculated: `macd - macd_signal`
    - Location: `predict_1week_unbiased.py` line 159

**Bollinger Bands:**
21. **`bb_upper`** - Upper Bollinger Band (MA20 + 2*std)
    - Calculated: `bb_middle + bb_std * 2`
    - Location: `predict_1week_unbiased.py` lines 162-164

22. **`bb_middle`** - Middle Bollinger Band (20-day MA)
    - Calculated: `close.rolling(20).mean()`
    - Location: `predict_1week_unbiased.py` line 162

23. **`bb_lower`** - Lower Bollinger Band (MA20 - 2*std)
    - Calculated: `bb_middle - bb_std * 2`
    - Location: `predict_1week_unbiased.py` lines 162-165

24. **`bb_position`** - Position within Bollinger Bands (0-1)
    - Calculated: `(close - bb_lower) / (bb_upper - bb_lower)`
    - Location: `predict_1week_unbiased.py` line 166

**Price Momentum:**
25. **`price_change_7d`** - 7-day price change percentage
    - Calculated: `close.pct_change(7) * 100`
    - Location: `predict_1week_unbiased.py` line 169

26. **`price_change_14d`** - 14-day price change percentage
    - Calculated: `close.pct_change(14) * 100`
    - Location: `predict_1week_unbiased.py` line 170

---

### **ETHEREUM (ETH) - 20 Total Features**

#### **Onchain Metrics (6 features) - From CoinMetrics:**

1. **`active_addresses`** - Number of active addresses
   - Source: CoinMetrics `AdrActCnt`
   - Location: `free_onchain_data.py` lines 302-366

2. **`transaction_count`** - Transaction count
   - Source: CoinMetrics `TxCnt`
   - Location: `free_onchain_data.py` lines 302-366

3. **`market_cap`** - Market capitalization (USD)
   - Source: CoinMetrics `CapMrktCurUSD`
   - Location: `free_onchain_data.py` lines 302-366

4. **`price_usd`** - USD price
   - Source: CoinMetrics `PriceUSD`
   - Location: `free_onchain_data.py` lines 302-366

5. **`block_count`** - Total blocks mined
   - Source: CoinMetrics `BlkCnt`
   - Location: `free_onchain_data.py` lines 302-366

6. **`hash_rate_cm`** - Network hash rate
   - Source: CoinMetrics `HashRate`
   - Location: `free_onchain_data.py` lines 302-366

**Note**: ETH uses the same technical indicators as BTC (11 features), plus calculated momentum features.

---

## 🔍 Where Metrics Are Fetched

### **File: `free_onchain_data.py`**

#### **Blockchain.com API Calls:**
```python
# Lines 109-124: Hash Rate
url_hash = f"{self.blockchain_api}/charts/hash-rate?timespan={timespan}&format=json"
response_hash = requests.get(url_hash, timeout=10)

# Lines 127-142: Difficulty
url_diff = f"{self.blockchain_api}/charts/difficulty?timespan={timespan}&format=json"
response_diff = requests.get(url_diff, timeout=10)

# Lines 145-160: Miner Revenue
url_revenue = f"{self.blockchain_api}/charts/miners-revenue?timespan={timespan}&format=json"
response_revenue = requests.get(url_revenue, timeout=10)
```

#### **CoinMetrics API Calls:**
```python
# Lines 308-321: Generic CoinMetrics fetcher
url = f"{self.coinmetrics_api}/timeseries/asset-metrics"
params = {
    'assets': asset,  # 'btc', 'eth', 'bnb', 'ada'
    'metrics': 'AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate',
    'start_time': start_str,
    'end_time': end_str,
    'frequency': '1d'
}
response = requests.get(url, params=params, headers=headers, timeout=15)
```

### **File: `predict_1week_unbiased.py`**

#### **Price Data (Yahoo Finance):**
```python
# Lines 96-97: Fetch price data
sym = f'{symbol}-USD'
ticker = yf.Ticker(sym)
data = ticker.history(period=f'{days}d', interval='1d')
```

#### **Onchain Data:**
```python
# Lines 121-123: Fetch onchain data
if symbol == 'BTC':
    data = self.onchain_fetcher.fetch_btc_onchain_metrics(days=days)
elif symbol == 'ETH':
    data = self.onchain_fetcher.fetch_ethereum_onchain_metrics(days=days)
```

#### **Technical Indicators (Calculated):**
```python
# Lines 139-183: Add all technical indicators
def _add_technical_indicators(self, df):
    # Moving averages, RSI, MACD, Bollinger Bands, etc.
    # All calculated from price data
```

---

## 🎯 How Metrics Are Used in Predictions

### **Step 1: Data Collection**
1. Fetch price data from Yahoo Finance → `predict_1week_unbiased.py` lines 92-115
2. Fetch onchain data from APIs → `free_onchain_data.py` lines 41-88
3. Merge price + onchain data → `predict_1week_unbiased.py` lines 185-199

### **Step 2: Feature Engineering**
1. Add technical indicators → `predict_1week_unbiased.py` lines 139-183
2. Calculate momentum features → `predict_1week_unbiased.py` lines 172-181
3. Select all numeric features → `predict_1week_unbiased.py` lines 209-210

### **Step 3: Model Training**
1. Train BayesianRidge on ALL historical data → `predict_1week_unbiased.py` lines 214-222
2. Use today's features to predict 7 days ahead → `predict_1week_unbiased.py` lines 224-230
3. Extract top 10 features by coefficient importance → `predict_1week_unbiased.py` lines 243-246

### **Step 4: Feature Selection**
- **All features** are included in the model (typically 20-23 for BTC, 20 for ETH)
- **Top 10 features** are shown in the report (by absolute coefficient value)
- Features with **zero variance** are automatically excluded

---

## 📋 Complete Feature Breakdown by Category

### **BTC (23 features total):**

| Category | Count | Features |
|---------|-------|----------|
| **Onchain (API)** | 9 | hash_rate, difficulty, miner_revenue, active_addresses, transaction_count, market_cap, price_usd, block_count, hash_rate_cm |
| **Onchain (Calculated)** | 3 | active_addresses_change_7d, transaction_count_change_7d, hash_rate_change_7d |
| **Technical Indicators** | 11 | ma_20, ma_50, ema_12, ema_26, rsi_14, macd, macd_signal, macd_hist, bb_upper, bb_middle, bb_lower, bb_position, price_change_7d, price_change_14d |

### **ETH (20 features total):**

| Category | Count | Features |
|---------|-------|----------|
| **Onchain (API)** | 6 | active_addresses, transaction_count, market_cap, price_usd, block_count, hash_rate_cm |
| **Technical Indicators** | 11 | Same as BTC (ma_20, ma_50, ema_12, ema_26, rsi_14, macd, macd_signal, macd_hist, bb_upper, bb_middle, bb_lower, bb_position, price_change_7d, price_change_14d) |
| **Onchain (Calculated)** | 3 | Same as BTC (if onchain data available) |

---

## 🔄 Data Flow

```
┌─────────────────────────────────────────────────────────┐
│ 1. PRICE DATA (Yahoo Finance)                           │
│    File: predict_1week_unbiased.py:96-97                │
│    → Open, High, Low, Close, Volume                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ 2. ONCHAIN DATA (APIs)                                   │
│    File: free_onchain_data.py                           │
│    → Blockchain.com: hash_rate, difficulty, revenue    │
│    → CoinMetrics: active_addresses, transactions, etc.  │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ 3. MERGE DATA                                            │
│    File: predict_1week_unbiased.py:185-199             │
│    → Combine price + onchain                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ 4. TECHNICAL INDICATORS (Calculated)                    │
│    File: predict_1week_unbiased.py:139-183              │
│    → MA, EMA, RSI, MACD, Bollinger Bands               │
│    → Price momentum features                            │
│    → Onchain momentum features                          │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ 5. FEATURE SELECTION                                    │
│    File: predict_1week_unbiased.py:209-210              │
│    → All numeric columns (exclude: Open, High, Low,    │
│      Close, Volume, Dividends, Stock Splits)            │
│    → Typically 20-23 features for BTC                  │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ 6. MODEL TRAINING                                        │
│    File: predict_1week_unbiased.py:214-222              │
│    → BayesianRidge on ALL historical data             │
│    → Use today's features → predict 7 days ahead        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ 7. TOP FEATURES EXTRACTION                              │
│    File: predict_1week_unbiased.py:243-246             │
│    → Top 10 by absolute coefficient value              │
│    → Shown in prediction report                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📍 Key Code Locations

### **Onchain Metrics Fetching:**
- **Blockchain.com**: `free_onchain_data.py` lines 90-172
- **CoinMetrics**: `free_onchain_data.py` lines 302-373
- **BTC Specific**: `free_onchain_data.py` lines 41-88
- **ETH Specific**: `free_onchain_data.py` lines 278-282

### **Technical Indicators:**
- **All Indicators**: `predict_1week_unbiased.py` lines 139-183
- **Momentum Features**: `predict_1week_unbiased.py` lines 172-181

### **Data Integration:**
- **Price Fetching**: `predict_1week_unbiased.py` lines 92-115
- **Onchain Fetching**: `predict_1week_unbiased.py` lines 117-137
- **Data Merging**: `predict_1week_unbiased.py` lines 185-199

### **Model Training:**
- **Feature Selection**: `predict_1week_unbiased.py` lines 208-212
- **Model Training**: `predict_1week_unbiased.py` lines 214-222
- **Prediction**: `predict_1week_unbiased.py` lines 224-230
- **Top Features**: `predict_1week_unbiased.py` lines 243-246

---

## ✅ Summary

**Total Features Used:**
- **BTC**: 23 features (9 onchain + 11 technical + 3 calculated)
- **ETH**: 20 features (6 onchain + 11 technical + 3 calculated)

**Data Sources:**
- ✅ **Blockchain.com API** (FREE) - BTC only: hash_rate, difficulty, miner_revenue
- ✅ **CoinMetrics API** (FREE) - All coins: active_addresses, transaction_count, market_cap, etc.
- ✅ **Yahoo Finance** (FREE) - Price data: Open, High, Low, Close, Volume
- ✅ **Calculated** - Technical indicators from price data

**All metrics are fetched from FREE APIs or calculated from price data. No paid subscriptions required!**


