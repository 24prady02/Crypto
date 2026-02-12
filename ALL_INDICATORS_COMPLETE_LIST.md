# Complete List of All Indicators Used in Backtesting

## 📊 TECHNICAL INDICATORS (38 total)

### **Moving Averages** (7 indicators)
1. **ma_10** - 10-period Simple Moving Average
2. **ma_20** - 20-period Simple Moving Average
3. **ma_50** - 50-period Simple Moving Average
4. **ma_100** - 100-period Simple Moving Average
5. **ema_12** - 12-period Exponential Moving Average
6. **ema_26** - 26-period Exponential Moving Average
7. **ema_50** - 50-period Exponential Moving Average

### **RSI (Relative Strength Index)** (2 indicators)
8. **rsi_7** - 7-day RSI
9. **rsi_14** - 14-day RSI

### **MACD** (3 indicators)
10. **macd** - MACD Line (EMA12 - EMA26)
11. **macd_signal** - Signal Line (9-period EMA of MACD)
12. **macd_hist** - Histogram (MACD - Signal)

### **Bollinger Bands** (5 indicators)
13. **bb_middle** - Middle Band (20-period SMA)
14. **bb_upper** - Upper Band (Middle + 2*StdDev)
15. **bb_lower** - Lower Band (Middle - 2*StdDev)
16. **bb_width** - Band Width (Upper - Lower)
17. **bb_position** - Price Position within Bands (0-1 range)

### **Stochastic Oscillator** (2 indicators)
18. **stoch_k** - %K Line (14-period)
19. **stoch_d** - %D Line (3-period SMA of %K)

### **Momentum & Rate of Change** (3 indicators)
20. **momentum_10** - 10-period Momentum
21. **momentum_20** - 20-period Momentum
22. **roc_10** - 10-period Rate of Change (%)

### **Volume Indicators** (3 indicators)
23. **volume_ma** - 20-period Volume Moving Average
24. **volume_ratio** - Current Volume / Volume MA
25. **volume_change** - Volume Percentage Change

### **Price-Based** (4 indicators)
26. **price_change** - Price Percentage Change
27. **price_change_abs** - Absolute Price Change
28. **high_low_ratio** - High / Low Ratio
29. **price_position** - Price Position in 14-day Range (0-1)

### **Volatility** (2 indicators)
30. **atr_14** - 14-period Average True Range
31. **adx** - Average Directional Index (simplified: ATR / BB Width)

### **Oscillators** (4 indicators)
32. **williams_r** - Williams %R (14-period)
33. **cci_20** - 20-period Commodity Channel Index
34. **obv** - On-Balance Volume (simplified)
35. **Close** - Current Close Price (used as baseline)

### **Raw Price Data** (3 indicators)
36. **Open** - Opening Price
37. **High** - High Price
38. **Low** - Low Price

---

## ⛓️ ONCHAIN INDICATORS

### **BTC (Bitcoin)** - 12 total indicators

**From Blockchain.com API** (3 indicators):
1. **hash_rate** - Bitcoin Network Hash Rate (100-day MA)
2. **difficulty** - Mining Difficulty
3. **miner_revenue** - Daily Miner Revenue (USD)

**From CoinMetrics Free Tier** (6 indicators):
4. **active_addresses** - Active Address Count (AdrActCnt)
5. **transaction_count** - Daily Transaction Count (TxCnt)
6. **market_cap** - Market Cap in USD (CapMrktCurUSD)
7. **price_usd** - Price in USD (PriceUSD)
8. **block_count** - Blocks Mined Count (BlkCnt)
9. **hash_rate_cm** - Hash Rate from CoinMetrics (HashRate)

**Calculated Metrics** (3 indicators):
10. **transaction_volume** - Transaction Volume USD
11. **exchange_netflow** - Net Exchange Flow (Outflow - Inflow)
12. **mvrvt_ratio** - Market Value to Realized Value Ratio
13. **sopr** - Spent Output Profit Ratio (approximation)
14. **realized_cap** - Realized Market Cap
15. **exchange_inflow** - Exchange Inflow USD
16. **exchange_outflow** - Exchange Outflow USD

---

### **ETH (Ethereum)** - 6 total indicators

**From CoinMetrics Free Tier** (6 indicators):
1. **active_addresses** - Active Address Count (AdrActCnt)
2. **transaction_count** - Daily Transaction Count (TxCnt)
3. **market_cap** - Market Cap in USD (CapMrktCurUSD)
4. **price_usd** - Price in USD (PriceUSD)
5. **block_count** - Blocks Mined Count (BlkCnt)
6. **hash_rate_cm** - Hash Rate from CoinMetrics (HashRate)

---

### **ADA (Cardano)** - 6 total indicators

**From CoinMetrics Free Tier** (6 indicators - same as ETH):
1. **active_addresses** - Active Address Count (AdrActCnt)
2. **transaction_count** - Daily Transaction Count (TxCnt)
3. **market_cap** - Market Cap in USD (CapMrktCurUSD)
4. **price_usd** - Price in USD (PriceUSD)
5. **block_count** - Blocks Mined Count (BlkCnt)
6. **hash_rate_cm** - Hash Rate from CoinMetrics (HashRate)

---

### **BNB (Binance Coin)** - 6 total indicators

**From CoinMetrics Free Tier** (6 indicators - same as ETH):
1. **active_addresses** - Active Address Count (AdrActCnt)
2. **transaction_count** - Daily Transaction Count (TxCnt)
3. **market_cap** - Market Cap in USD (CapMrktCurUSD)
4. **price_usd** - Price in USD (PriceUSD)
5. **block_count** - Blocks Mined Count (BlkCnt)
6. **hash_rate_cm** - Hash Rate from CoinMetrics (HashRate)

---

## 📈 TOTAL INDICATORS SUMMARY

### **By Asset**:

| Asset | Technical | Onchain | Total |
|-------|-----------|---------|-------|
| **BTC** | 38 | 16 | **54** |
| **ETH** | 38 | 6 | **44** |
| **ADA** | 38 | 6 | **44** |
| **BNB** | 38 | 6* | **44** |

*Note: BNB onchain data often returns zeros in free tier*

### **By Category**:

| Category | Count | Description |
|----------|-------|-------------|
| **Price Data** | 4 | Open, High, Low, Close |
| **Moving Averages** | 7 | SMA and EMA at various periods |
| **Oscillators** | 6 | RSI, Stochastic, Williams %R, CCI |
| **MACD** | 3 | MACD, Signal, Histogram |
| **Bollinger Bands** | 5 | Upper, Lower, Middle, Width, Position |
| **Volume** | 3 | Volume MA, Ratio, Change |
| **Momentum** | 3 | 10/20-day Momentum, ROC |
| **Volatility** | 2 | ATR, ADX |
| **Other** | 5 | Price Position, Price Change, OBV, etc. |
| **BTC Onchain** | 16 | Hash rate, difficulty, flows, MVRV, etc. |
| **ETH/ADA/BNB Onchain** | 6 | Active addresses, transactions, market cap, etc. |

---

## 🔍 WHAT THE CAUSAL MODEL USES

The causal discovery algorithms identify which of these **50+ potential indicators** have actual causal relationships with price movements. The model typically finds and uses:

- **20-30 most influential indicators** from the full set
- Priority given to indicators with high variance and correlation
- Mix of technical, onchain, and price-derived features

---

## 📊 SAMPLE CAUSAL FEATURES USED

From recent backtests, commonly used features include:

**From Technical**:
- ma_20, ma_50, rsi_14, macd, bb_upper, bb_lower, volume_ratio, price_change

**From Onchain** (BTC):
- hash_rate, difficulty, active_addresses, transaction_count, market_cap

**From Onchain** (ETH/ADA):
- active_addresses, transaction_count, market_cap, block_count

---

## ✅ VALIDATION

All indicators are validated to ensure:
- No NaN or infinite values
- Proper data types
- Reasonable value ranges
- Consistent timestamps

