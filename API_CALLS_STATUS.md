# API CALLS STATUS - What's Being Fetched vs What's Not

## ✅ **API CALLS THAT ARE BEING MADE (REAL DATA):**

### **For Bitcoin (BTC):**

#### 1. Glassnode Free API Calls (NO API KEY NEEDED):
- ✅ `GET https://api.glassnode.com/v1/metrics/mining/hash_rate_mean` - **Hash Rate** (LATEST VALUE ONLY)
- ✅ `GET https://api.glassnode.com/v1/metrics/addresses/active_count` - **Active Addresses** (LATEST VALUE ONLY)
- ✅ `GET https://api.glassnode.com/v1/metrics/transactions/count` - **Transaction Count** (LATEST VALUE ONLY)
- ✅ `GET https://api.glassnode.com/v1/metrics/distribution/balance_exchanges` - **Exchange Balance** (LATEST 2 VALUES ONLY)

#### 2. CryptoQuant Free API Calls:
- ✅ `GET https://api.cryptoquant.com/v1/btc/exchange-inflow` - **Exchange Inflow** (LATEST VALUE ONLY)
- ✅ `GET https://api.cryptoquant.com/v1/btc/exchange-outflow` - **Exchange Outflow** (LATEST VALUE ONLY)
- ✅ `GET https://api.cryptoquant.com/v1/btc/miner-outflow` - **Miner Outflow** (LATEST VALUE ONLY)

#### 3. Blockchain.info API Calls (NO API KEY):
- ✅ `GET https://blockchain.info/q/hashrate` - **Hash Rate** (CURRENT)
- ✅ `GET https://blockchain.info/q/getdifficulty` - **Difficulty** (CURRENT)
- ✅ `GET https://blockchain.info/q/24hrtransactioncount` - **24hr Transaction Count** (CURRENT)

#### 4. Yahoo Finance (yfinance):
- ✅ Price data (historical)
- ✅ Volume data (historical)

#### 5. Etherscan API (for stablecoins only):
- ✅ `GET https://api.etherscan.io/api?module=stats&action=tokensupply` - **Total Supply**
- ✅ `GET https://api.etherscan.io/api?module=account&action=tokentx` - **Token Transfers** (last 1000)

---

## ❌ **API CALLS THAT ARE NOT BEING MADE (USING SYNTHETIC DATA):**

### **What's Missing - NO Historical Time Series:**

#### **For Bitcoin:**
1. ❌ **Glassnode Historical Data** - NOT fetching time series, only latest value
   - Missing: Historical hash_rate (time series)
   - Missing: Historical active_addresses (time series)
   - Missing: Historical transaction_count (time series)
   - Missing: Historical exchange_balance (time series)

2. ❌ **Historical Miner Outflow** - Only latest value, no time series
3. ❌ **Historical Exchange Flows** - Only latest value, no time series
4. ❌ **SOPR (Spent Output Profit Ratio)** - NOT being fetched at all
5. ❌ **MVRV Ratio** - NOT being fetched at all
6. ❌ **Realized Cap** - NOT being fetched at all
7. ❌ **Network Value** - NOT being fetched at all
8. ❌ **NVT Ratio** - NOT being fetched at all

#### **For Ethereum/Other Coins:**
1. ❌ ALL on-chain metrics - Using 100% synthetic data
2. ❌ Gas fees - NOT fetched
3. ❌ Active contracts - NOT fetched
4. ❌ Staking data - NOT fetched

#### **For Stablecoins (USDT, USDC, DAI, TUSD):**
1. ❌ **Historical Transfer Data** - Only last 1000 transfers (snapshot), no time series
2. ❌ **Daily Active Addresses History** - NOT fetched
3. ❌ **Historical Supply Changes** - NOT fetched
4. ❌ **Pool Imbalance History** - NOT fetched from DeFiLlama

---

## 🔍 **KEY PROBLEM:**

### **Current Implementation:**
- ✅ Gets LATEST/current values (snapshots)
- ❌ Does NOT get HISTORICAL time series data
- ❌ Falls back to synthetic data when APIs fail

### **What You Need for Causal Analysis:**
- ✅ Historical time series (daily/weekly data over months/years)
- ✅ Consistent date ranges across all metrics
- ✅ No synthetic data fallbacks

---

## 📋 **SUMMARY:**

### **REAL API CALLS MADE (But Only Latest Values):**
- Glassnode: 4 endpoints (hash rate, active addresses, tx count, exchange balance) - **LATEST VALUE ONLY**
- CryptoQuant: 3 endpoints (exchange inflow/outflow, miner outflow) - **LATEST VALUE ONLY**
- Blockchain.info: 3 endpoints (hash rate, difficulty, tx count) - **CURRENT VALUE ONLY**
- Etherscan: 2 endpoints (total supply, token transfers) - **LAST 1000 TRANSFERS ONLY**

### **NOT FETCHED (Using Synthetic):**
- ❌ Historical time series for ANY metric
- ❌ SOPR, MVRV, Realized Cap
- ❌ Ethereum/other coins on-chain data
- ❌ Historical stablecoin metrics

### **SOLUTION NEEDED:**
To get historical Glassnode data, you need to:
1. Add date range parameters (`s` for start date, `u` for end date) to Glassnode API calls
2. Fetch time series data, not just latest value
3. Store historical data for causal analysis

**Would you like me to implement historical time series fetching from these APIs?**





