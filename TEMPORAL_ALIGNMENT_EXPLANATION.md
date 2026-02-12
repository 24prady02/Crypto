# Temporal Alignment Implementation: Code Explanation

## Overview

**Temporal alignment** ensures that all features (price, technical indicators, on-chain, sentiment) are synchronized to the same daily closing price timestamps. This document explains how this is implemented in the code.

---

## 1. Hourly to Daily Resampling (Weekly Backtests)

### Location: `comprehensive_multi_horizon_backtest.py` (Lines 463-473)

**Code:**
```python
# Resample hourly to daily
if 'timestamp' in data.columns:
    data = data.set_index('timestamp')

daily = data.resample('D').agg({
    'open': 'first',    # First price of the day
    'high': 'max',      # Maximum price during the day
    'low': 'min',       # Minimum price during the day
    'close': 'last',    # ✅ LAST PRICE = DAILY CLOSING PRICE
    'volume': 'sum'     # Total volume during the day
}).reset_index()
```

**Explanation:**
- **Input:** Hourly price data (24 hourly bars per day)
- **Process:** Uses pandas `resample('D')` to group data by day
- **Output:** Daily data with:
  - `close` = **last price of the day** (daily closing price)
  - All other OHLCV values aggregated appropriately
- **Result:** All price data is now aligned to daily closing timestamps (00:00:00 each day)

---

## 2. On-chain Data Alignment (Daily Frequency)

### Location: `comprehensive_multi_horizon_backtest.py` (Lines 530-542)

**Code:**
```python
# Merge onchain data
if symbol in onchain_data:
    onchain_df = onchain_data[symbol]
    
    # Handle timezone
    if price_data.index.tz is not None:
        price_data.index = price_data.index.tz_localize(None)
    if onchain_df.index.tz is not None:
        onchain_df.index = onchain_df.index.tz_localize(None)
    
    # ✅ Merge daily data (both already daily, no forward fill needed)
    price_data = price_data.merge(onchain_df, left_index=True, right_index=True, how='left')
    logger.info(f"[OK] Merged onchain data for {symbol}")
```

**Explanation:**
- **On-chain data source:** Fetched daily (typically updates once per day)
- **Price data:** Already resampled to daily closing prices (step 1)
- **Alignment:** Uses pandas `merge()` with `left_index=True, right_index=True` to align on daily timestamps
- **Result:** On-chain metrics (hash rate, difficulty, active addresses) are synchronized to the same daily closing price timestamps

---

## 3. Sentiment Data Alignment (Daily Frequency)

### Location: `comprehensive_multi_horizon_backtest.py` (Lines 544-554)

**Code:**
```python
# Merge sentiment data
if symbol in sentiment_data:
    sentiment_df = sentiment_data[symbol]
    
    # Handle timezone
    if sentiment_df.index.tz is not None:
        sentiment_df.index = sentiment_df.index.tz_localize(None)
    
    # ✅ Merge sentiment data (already daily, aligns to price data timestamps)
    price_data = price_data.merge(sentiment_df, left_index=True, right_index=True, how='left')
    logger.info(f"[OK] Merged sentiment data for {symbol}")
```

**Explanation:**
- **Sentiment data source:** Aggregated daily (Fear & Greed Index, news sentiment, social volume)
- **Price data:** Already daily closing prices (step 1)
- **Alignment:** Uses pandas `merge()` to align on daily timestamps
- **Result:** Sentiment features are synchronized to the same daily closing price timestamps

---

## 4. Hourly Backtest Alignment (On-chain Data to Hourly)

### Location: `backtest_historical_causal.py` (Lines 247-260)

**Code:**
```python
# Add onchain data if available
if symbol in historical_onchain:
    onchain_df = historical_onchain[symbol]
    
    # Handle timezone mismatch and resample daily onchain data to hourly
    # Make indices timezone-naive for compatibility
    if price_data.index.tz is not None:
        price_data.index = price_data.index.tz_localize(None)
    if onchain_df.index.tz is not None:
        onchain_df.index = onchain_df.index.tz_localize(None)
    
    # ✅ Resample onchain data to hourly to match price data frequency
    # Use forward fill to propagate daily values to hourly
    onchain_hourly = onchain_df.reindex(price_data.index, method='ffill')
    
    # Now merge with same index
    price_data = pd.concat([price_data, onchain_hourly], axis=1)
```

**Explanation:**
- **On-chain data:** Daily frequency (updates once per day)
- **Price data:** Hourly frequency (for hourly backtests)
- **Process:** Uses `reindex()` with `method='ffill'` (forward fill) to propagate daily on-chain values to all hourly timestamps within that day
- **Example:**
  ```
  Daily on-chain (Day 1): hash_rate = 200
  After forward fill:
    Hour 00:00 -> hash_rate = 200
    Hour 01:00 -> hash_rate = 200
    ...
    Hour 23:00 -> hash_rate = 200
  ```
- **Result:** On-chain metrics are aligned to hourly timestamps, matching hourly price data

---

## 5. Future Return Alignment (Preventing Look-ahead Bias)

### Location: `comprehensive_multi_horizon_backtest.py` (Lines 599-612, 632-639)

**Code:**

**Training Alignment:**
```python
# Create training pairs: X[t] predicts y[t+lag]
# Use data from index 0 to (train_end_idx - lag) as inputs
# Use data from index lag to train_end_idx as targets
X_train = X_train_full[:-lag]  # Features: 0 to (train_end_idx - lag - 1)
y_train = y_train_full[lag:]   # Targets: lag to (train_end_idx - 1)
```

**Prediction Alignment:**
```python
# Make predictions on test period only
for i in range(test_start_idx, len(X) - lag):
    current_price = y[i]                    # ✅ Price at time t (daily close)
    X_pred = X[i:i+1]                       # ✅ Features at time t (aligned to daily close)
    future_price, future_std = model.predict(X_pred, return_std=True)
    
    predicted_return = (future_price - current_price) / current_price
```

**Evaluation Alignment:**
```python
# Find actual future price (from comprehensive_multi_horizon_backtest.py line 890-920)
def _evaluate_predictions(self, predictions, data, lag):
    for pred in predictions:
        pred_time = pred['timestamp']        # ✅ Time t (daily close)
        current_price = pred['current_price']  # ✅ Price at time t
        
        # Find future index (horizon days later)
        future_idx = pred_idx + lag          # ✅ Time t + lag days
        future_time = sorted_indices[future_idx]
        actual_price = data['Close'].loc[future_time]  # ✅ Price at time t + lag (daily close)
        
        actual_return = (actual_price - current_price) / current_price
```

**Explanation:**
- **Training:** 
  - Features `X[t]` (aligned to daily close at time t) predict `y[t+lag]` (price at time t+lag)
  - Ensures model learns: "Features at daily close t → Price at daily close t+lag"
- **Prediction:**
  - Uses features `X[t]` (at daily close t) to predict future price at t+lag
- **Evaluation:**
  - Compares predicted price at t+lag with actual price at t+lag (both aligned to daily closes)
- **Result:** All predictions and evaluations are properly aligned to daily closing prices, with correct temporal lag, preventing look-ahead bias

---

## 6. Complete Alignment Flow (Weekly Backtests)

### Step-by-Step Process:

```
STEP 1: Fetch Data
├─ Price data: Hourly (24 bars/day)
├─ On-chain data: Daily (1 update/day)
└─ Sentiment data: Daily (1 update/day)

STEP 2: Resample Price to Daily
├─ Hourly OHLCV → Daily OHLCV
├─ close = last price of day ✅ (Daily closing price)
└─ Index = daily timestamps (00:00:00 each day)

STEP 3: Align On-chain Data
├─ On-chain data: Already daily
├─ Merge with daily price data on timestamp
└─ Result: On-chain features aligned to daily closes ✅

STEP 4: Align Sentiment Data
├─ Sentiment data: Already daily
├─ Merge with daily price data on timestamp
└─ Result: Sentiment features aligned to daily closes ✅

STEP 5: Add Technical Indicators
├─ Calculated on daily price data
├─ All indicators use daily Close price
└─ Result: Technical indicators aligned to daily closes ✅

STEP 6: Create Feature-Target Pairs
├─ X[t] = All features at daily close t
├─ y[t+lag] = Price at daily close t+lag
└─ Result: Proper temporal alignment for prediction ✅

STEP 7: Evaluation
├─ Predicted price at t+lag vs Actual price at t+lag
├─ Both aligned to daily closes
└─ Result: Fair evaluation with no look-ahead bias ✅
```

---

## 7. Key Code Locations Summary

| Functionality | File | Line Range | Key Method |
|--------------|------|------------|------------|
| **Hourly → Daily Resampling** | `comprehensive_multi_horizon_backtest.py` | 463-473 | `resample('D').agg({'close': 'last'})` |
| **On-chain Daily Alignment** | `comprehensive_multi_horizon_backtest.py` | 530-542 | `merge(left_index=True, right_index=True)` |
| **Sentiment Daily Alignment** | `comprehensive_multi_horizon_backtest.py` | 544-554 | `merge(left_index=True, right_index=True)` |
| **On-chain Hourly Alignment** | `backtest_historical_causal.py` | 247-260 | `reindex(..., method='ffill')` |
| **Training Lag Alignment** | `comprehensive_multi_horizon_backtest.py` | 599-612 | `X_train[:-lag]` → `y_train[lag:]` |
| **Prediction Lag Alignment** | `comprehensive_multi_horizon_backtest.py` | 632-639 | `X[i]` predicts `y[i+lag]` |
| **Evaluation Alignment** | `comprehensive_multi_horizon_backtest.py` | 890-920 | `future_idx = pred_idx + lag` |

---

## 8. Why This Matters

### ✅ **Prevents Look-ahead Bias:**
- Features at time t are used to predict price at time t+lag
- No future information leaks into past predictions

### ✅ **Ensures Fair Comparison:**
- All features are synchronized to the same daily closing timestamps
- Predictions and actual prices are compared at the same time points

### ✅ **Matches Real Trading:**
- In real trading, you have all features at daily close t
- You predict future price at t+lag (e.g., 7 days later)
- This alignment simulates exactly that scenario

### ✅ **Consistent Data Quality:**
- All data sources (price, on-chain, sentiment) use the same temporal resolution (daily closes)
- Reduces noise and improves prediction accuracy

---

## 9. Example: Weekly Prediction Flow

**Timeline:**
```
Day 0 (Monday 23:59:59): Daily close = $50,000
├─ Features calculated:
│  ├─ Technical indicators (MA, RSI, MACD, etc.)
│  ├─ On-chain metrics (hash rate, difficulty, etc.)
│  └─ Sentiment metrics (Fear & Greed, news, etc.)
│
Day 7 (Monday 23:59:59): Daily close = $52,000 (7 days later)
├─ Prediction made on Day 0: $52,000
├─ Actual price on Day 7: $52,000
└─ Evaluation: Predicted vs Actual (both at daily closes)
```

**Alignment:**
- ✅ Features at Day 0 close → Predict Day 7 close
- ✅ Evaluation compares Day 7 predicted vs Day 7 actual
- ✅ All timestamps aligned to daily closing prices

---

## Conclusion

**Temporal alignment** in your code ensures:
1. ✅ All features (price, technical, on-chain, sentiment) are synchronized to daily closing price timestamps
2. ✅ Predictions use features at time t to predict price at time t+lag
3. ✅ Evaluations compare predicted and actual prices at the same time points
4. ✅ No look-ahead bias (no future information leaks into past predictions)
5. ✅ Realistic simulation of real-world trading scenarios

This rigorous alignment is crucial for:
- **Accurate backtesting** (results reflect real trading)
- **Fair model comparison** (all models use same temporal alignment)
- **Trustworthy research** (no data leakage or bias)






