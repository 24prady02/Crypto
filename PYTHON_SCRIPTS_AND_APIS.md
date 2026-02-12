# Python Scripts and APIs Used for Dataset Analysis

## 📁 Main Python Scripts

### 1. **`free_onchain_data.py`** - FREE On-Chain Data Fetcher
**Location:** Root directory  
**Purpose:** Fetches on-chain metrics from FREE APIs (no payment needed)

**Key Functions:**
- `fetch_btc_onchain_metrics(days)` - Fetches Bitcoin on-chain data
- `fetch_ethereum_onchain_metrics(days)` - Fetches Ethereum on-chain data
- `_fetch_blockchain_com_data()` - Fetches from Blockchain.com API
- `_fetch_coinmetrics_data_generic()` - Fetches from CoinMetrics API

**APIs Used:**
```python
# Blockchain.com API (FREE, no key needed)
self.blockchain_api = "https://api.blockchain.info"

# Endpoints:
- GET /charts/hash-rate?timespan={timespan}&format=json
- GET /charts/difficulty?timespan={timespan}&format=json  
- GET /charts/miners-revenue?timespan={timespan}&format=json

# CoinMetrics Community API (FREE, no key needed)
self.coinmetrics_api = "https://community-api.coinmetrics.io/v4"

# Endpoint:
- GET /timeseries/asset-metrics
  Params: assets=btc/eth, metrics=AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate
```

---

### 2. **`predict_1week_unbiased.py`** - Weekly Price Predictor
**Location:** Root directory  
**Purpose:** Predicts Bitcoin/Ethereum prices for next week using expanding window method

**Key Functions:**
- `predict_1week()` - Main prediction function
- `_fetch_price()` - Fetches price data using yfinance
- `_fetch_onchain()` - Fetches on-chain data
- `_predict_expanding_window()` - Makes predictions using BayesianRidge model

**APIs Used:**
```python
# Yahoo Finance (via yfinance library - FREE)
import yfinance as yf
ticker = yf.Ticker('BTC-USD')
data = ticker.history(period='150d', interval='1d')

# On-chain data (via free_onchain_data.py)
from free_onchain_data import FreeOnChainDataFetcher
fetcher = FreeOnChainDataFetcher()
btc_data = fetcher.fetch_btc_onchain_metrics(days=150)
```

---

### 3. **`data_integration.py`** - Main Data Integration Module
**Location:** Root directory  
**Purpose:** Integrates data from multiple sources

**Key Functions:**
- `fetch_onchain_data(symbol, metrics)` - Fetches on-chain data
- `_fetch_glassnode_data()` - Fetches from Glassnode (if API key available)
- `fetch_stablecoin_data()` - Fetches stablecoin data
- `fetch_market_sentiment()` - Fetches sentiment data

**APIs Used:**
```python
# Glassnode API (if API key available)
base_url = "https://api.glassnode.com/v1/metrics"
GET /v1/metrics/{metric}?a={asset}&i=24h&s={start_date}&u={end_date}

# Falls back to FREE APIs:
- Blockchain.com API
- CoinMetrics Community API
```

---

### 4. **`data_collector.py`** - Comprehensive Data Collection
**Location:** Root directory  
**Purpose:** Collects data from multiple sources and stores in SQLite database

**Key Functions:**
- `collect_crypto_price_data()` - Collects price data
- `collect_onchain_data()` - Collects on-chain data
- `collect_sentiment_data()` - Collects sentiment data
- `get_combined_dataset()` - Combines all data types

**APIs Used:**
```python
# Yahoo Finance (yfinance)
yf.Ticker('BTC-USD').history()

# CCXT (for exchange data - if API keys available)
ccxt.binance().fetch_ohlcv()

# CoinGecko API
GET https://api.coingecko.com/api/v3/coins/{id}/market_chart

# Fear & Greed Index
GET https://api.alternative.me/fng/
```

---

## 🔗 Complete API Endpoint List

### **FREE APIs (No Key Needed):**

1. **Blockchain.com API**
   - Base URL: `https://api.blockchain.info`
   - Hash Rate: `GET /charts/hash-rate?timespan={timespan}&format=json`
   - Difficulty: `GET /charts/difficulty?timespan={timespan}&format=json`
   - Miner Revenue: `GET /charts/miners-revenue?timespan={timespan}&format=json`

2. **CoinMetrics Community API**
   - Base URL: `https://community-api.coinmetrics.io/v4`
   - Asset Metrics: `GET /timeseries/asset-metrics?assets={asset}&metrics={metrics}&start_time={start}&end_time={end}&frequency=1d`
   - Metrics: `AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate`

3. **Yahoo Finance (via yfinance)**
   - Library: `yfinance`
   - Usage: `yf.Ticker('BTC-USD').history(period='150d')`

4. **Fear & Greed Index**
   - URL: `https://api.alternative.me/fng/`
   - Returns: Current fear & greed index value

### **APIs Requiring Keys (Optional):**

5. **Glassnode API** (if API key available)
   - Base URL: `https://api.glassnode.com/v1/metrics`
   - Endpoint: `GET /v1/metrics/{metric}?a={asset}&i=24h&s={start}&u={end}`

6. **NewsAPI** (if API key available)
   - Base URL: `https://newsapi.org/v2`
   - Endpoint: `GET /everything?q={query}&apiKey={key}`

7. **CryptoPanic** (if API key available)
   - Base URL: `https://cryptopanic.com/api/v1`
   - Endpoint: `GET /posts/?auth_token={token}&currencies={currencies}`

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    PREDICTION REQUEST                       │
│              (predict_1week_unbiased.py)                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              DATA COLLECTION LAYER                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Price Data (yfinance)                                    │
│     └─> yf.Ticker('BTC-USD').history()                      │
│                                                              │
│  2. On-Chain Data (free_onchain_data.py)                    │
│     ├─> Blockchain.com API                                   │
│     │   ├─> Hash Rate                                        │
│     │   ├─> Difficulty                                       │
│     │   └─> Miner Revenue                                   │
│     │                                                         │
│     └─> CoinMetrics API                                      │
│         ├─> Active Addresses                                 │
│         ├─> Transaction Count                               │
│         ├─> Market Cap                                       │
│         └─> Price USD                                        │
│                                                              │
│  3. Technical Indicators (calculated)                       │
│     ├─> Moving Averages (MA_20, MA_50)                      │
│     ├─> RSI, MACD                                           │
│     └─> Bollinger Bands                                     │
│                                                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              DATA MERGING & PREPROCESSING                    │
│              (_merge_data, _add_technical_indicators)        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              MODEL TRAINING & PREDICTION                     │
│              (BayesianRidge - Expanding Window)             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              PREDICTION OUTPUT                               │
│              (output 2/1WEEK_PREDICTION_*.txt)                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 Key Code Locations

### **Where Datasets Are Analyzed:**

1. **`predict_1week_unbiased.py`** (Lines 201-264)
   - `_predict_expanding_window()` - Main analysis function
   - Trains BayesianRidge model on all historical data
   - Uses today's features to predict 7 days ahead

2. **`free_onchain_data.py`** (Lines 90-172)
   - `_fetch_blockchain_com_data()` - Fetches from Blockchain.com
   - `_fetch_coinmetrics_data_generic()` - Fetches from CoinMetrics

3. **`data_integration.py`** (Lines 88-121)
   - `fetch_onchain_data()` - Main integration point
   - Tries Glassnode first, then falls back to free APIs

### **Where APIs Are Called:**

1. **Blockchain.com API Calls:**
   - File: `free_onchain_data.py`
   - Lines: 109, 127, 145
   - Method: `requests.get(url, timeout=10)`

2. **CoinMetrics API Calls:**
   - File: `free_onchain_data.py`
   - Lines: 200, 321
   - Method: `requests.get(url, params=params, headers=headers, timeout=15)`

3. **Yahoo Finance API Calls:**
   - File: `predict_1week_unbiased.py`
   - Lines: 96-97
   - Method: `yf.Ticker(sym).history(period=f'{days}d')`

---

## 📝 Example Usage

```python
# 1. Fetch on-chain data
from free_onchain_data import FreeOnChainDataFetcher

fetcher = FreeOnChainDataFetcher()
btc_data = fetcher.fetch_btc_onchain_metrics(days=150)
# Returns DataFrame with: hash_rate, difficulty, active_addresses, 
# transaction_count, market_cap, etc.

# 2. Make prediction
from predict_1week_unbiased import UnbiasedWeeklyPredictor

predictor = UnbiasedWeeklyPredictor()
results = predictor.predict_1week()
# Returns predictions for BTC and ETH for next 7 days
```

---

## 🎯 Summary

**Main Scripts:**
- `free_onchain_data.py` - FREE API data fetching
- `predict_1week_unbiased.py` - Weekly predictions
- `data_integration.py` - Data integration layer
- `data_collector.py` - Comprehensive data collection

**APIs Used:**
- ✅ Blockchain.com (FREE, no key)
- ✅ CoinMetrics Community API (FREE, no key)
- ✅ Yahoo Finance via yfinance (FREE)
- ⚠️ Glassnode (optional, requires paid key)
- ⚠️ NewsAPI/CryptoPanic (optional, requires free key)

**Data Analysis Location:**
- Primary: `predict_1week_unbiased.py` → `_predict_expanding_window()`
- Secondary: `data_integration.py` → `fetch_onchain_data()`


