# Backtest Data Sources

## 📊 Data Sources for Historical Backtesting

### 1. **Price Data** - Yahoo Finance (via `yfinance`)
- **Source**: `yfinance` library
- **Symbols**: `BTC-USD`, `ETH-USD`
- **Frequency**: Hourly data
- **Period**: Last 60-90 days
- **Columns**: Open, High, Low, Close, Volume
- **Code**: 
  ```python
  ticker = yf.Ticker('BTC-USD')
  data = ticker.history(period='90d', interval='1h')
  ```

### 2. **Onchain Data** - Free APIs

#### **BTC (Bitcoin)**:
- **Source**: Blockchain.com API (`https://api.blockchain.info`)
- **Metrics**:
  - Hash Rate
  - Difficulty
  - Miner Revenue
- **Source**: CoinMetrics (free tier)
- **Metrics**:
  - Active Addresses
  - Transaction Count
  - Market Cap
  - Price USD
  - Block Count
  - Hash Rate

#### **ETH (Ethereum)**:
- **Source**: CoinMetrics (free tier)
- **Metrics**:
  - Active Addresses
  - Transaction Count
  - Market Cap
  - Price USD
  - Block Count

### 3. **Technical Indicators** - Computed from Price Data
All technical indicators are **calculated** from the Yahoo Finance price data:

#### **Moving Averages**:
- MA_10, MA_20, MA_50, MA_100
- EMA_12, EMA_26, EMA_50

#### **Oscillators**:
- RSI (7-day, 14-day)
- MACD (with Signal & Histogram)
- Stochastic (%K, %D)
- Williams %R
- CCI (Commodity Channel Index)

#### **Volatility**:
- Bollinger Bands (Upper, Lower, Middle, Width, Position)
- ATR (Average True Range)
- ADX (Average Directional Index)

#### **Volume**:
- Volume Moving Average
- Volume Ratio
- Volume Change

#### **Momentum**:
- 10-day Momentum
- 20-day Momentum
- Rate of Change (ROC)

#### **Other**:
- OBV (On-Balance Volume)
- High/Low Ratio
- Price Position

---

## 📈 Data Flow for Backtesting

```
1. Yahoo Finance → Hourly Price Data (OHLCV)
   ↓
2. Calculate Technical Indicators from OHLCV
   ↓
3. Fetch Onchain Data from APIs
   ↓
4. Merge Price + Technical + Onchain Data
   ↓
5. Causal Discovery (PC, LiNGAM algorithms)
   ↓
6. Bayesian Ridge Regression for Predictions
   ↓
7. Evaluate against Future Prices from Yahoo Finance
   ↓
8. Generate Backtest Report
```

---

## 🔍 How Backtesting Works

### **Historical Data Fetching**:
1. Fetches **hourly price data** from Yahoo Finance for last 60-90 days
2. Fetches **onchain metrics** from free APIs for the same period
3. Calculates **technical indicators** from price data
4. Merges all data sources together

### **Prediction Generation**:
1. Causal discovery algorithms find relationships between features
2. Bayesian Ridge Regression predicts future price using causal features
3. Each prediction made at time `T` predicts price at time `T+horizon`

### **Evaluation**:
1. Compares predicted price vs **actual future price** from Yahoo Finance
2. Determines direction accuracy (up vs down)
3. Calculates magnitude error (RMSE, MAE)
4. Generates trade-by-trade report

---

## ⚠️ Important Notes

1. **All price data is from Yahoo Finance** - hourly intervals
2. **Onchain data is real historical data** from free APIs
3. **Technical indicators are calculated** from price data
4. **Weekly backtests use daily aggregations** of hourly data
5. **Evaluations compare predictions to actual future prices** from Yahoo Finance

---

## 📅 Data Freshness

- **Hourly Data**: Up to ~90 days of history from Yahoo Finance
- **Daily Onchain Data**: Varies by API (typically 30-90 days)
- **All backtests use historical data** fetched at the time the backtest runs

---

## ✅ Validation

The backtesting system has been validated to ensure:
- Correct calculation of actual returns from buy/sell prices
- Accurate direction matching logic
- Proper WIN/LOSS assignment
- Metrics match calculated statistics

