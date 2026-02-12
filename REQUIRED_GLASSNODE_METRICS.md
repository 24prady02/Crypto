# Required Glassnode On-Chain Metrics for Causal Analysis

## 📊 **ALL IMPORTANT ON-CHAIN METRICS THAT NEED TO BE CALLED**

---

## ✅ **CURRENTLY BEING CALLED (4 metrics):**
1. ✅ `mining/hash_rate_mean` - Hash Rate
2. ✅ `addresses/active_count` - Active Addresses
3. ✅ `transactions/count` - Transaction Count
4. ✅ `distribution/balance_exchanges` - Exchange Balance

---

## ❌ **MISSING - NEED TO BE CALLED (15+ critical metrics):**

### **🔴 CRITICAL - Miner Metrics:**
1. ❌ `transactions/transfers_volume_from_miners_to_exchanges` - **Miner Outflow to Exchanges**
   - Endpoint: `/v1/metrics/transactions/transfers_volume_from_miners_to_exchanges`
   - Purpose: Direct miner selling pressure
   - Impact: High miner outflow = selling pressure

2. ❌ `transactions/transfers_volume_to_exchanges_sum` - **Total Exchange Inflow**
   - Endpoint: `/v1/metrics/transactions/transfers_volume_to_exchanges_sum`
   - Purpose: Total volume entering exchanges
   - Impact: High inflow = selling pressure

3. ❌ `transactions/transfers_volume_from_exchanges_sum` - **Total Exchange Outflow**
   - Endpoint: `/v1/metrics/transactions/transfers_volume_from_exchanges_sum`
   - Purpose: Total volume exiting exchanges
   - Impact: High outflow = buying pressure

---

### **🔴 CRITICAL - Exchange Flow Metrics:**

4. ❌ `transactions/transfers_volume_to_exchanges` - **Exchange Inflow (Detailed)**
   - Endpoint: `/v1/metrics/transactions/transfers_volume_to_exchanges`
   - Purpose: Inflow by exchange
   - Impact: Specific exchange selling pressure

5. ❌ `transactions/transfers_volume_from_exchanges` - **Exchange Outflow (Detailed)**
   - Endpoint: `/v1/metrics/transactions/transfers_volume_from_exchanges`
   - Purpose: Outflow by exchange
   - Impact: Specific exchange buying pressure

6. ❌ `distribution/exchange_net_position_change` - **Exchange Net Position Change**
   - Endpoint: `/v1/metrics/distribution/exchange_net_position_change`
   - Purpose: Net change in exchange balances
   - Impact: Positive = accumulation, Negative = distribution

---

### **🔴 CRITICAL - Valuation Metrics:**

7. ❌ `indicators/mvrv` - **MVRV Ratio (Market Value to Realized Value)**
   - Endpoint: `/v1/metrics/indicators/mvrv`
   - Purpose: Valuation indicator
   - Impact: MVRV > 3 = overvalued, MVRV < 1 = undervalued

8. ❌ `indicators/mvrv_long_short_diff` - **MVRV Long/Short Term Difference**
   - Endpoint: `/v1/metrics/indicators/mvrv_long_short_diff`
   - Purpose: Comparison of short-term vs long-term holders
   - Impact: Shows distribution cycles

9. ❌ `indicators/sopr` - **SOPR (Spent Output Profit Ratio)**
   - Endpoint: `/v1/metrics/indicators/sopr`
   - Purpose: Profit/loss realization indicator
   - Impact: SOPR > 1 = profits being taken, SOPR < 1 = losses realized

10. ❌ `indicators/sopr_adjusted` - **Adjusted SOPR**
    - Endpoint: `/v1/metrics/indicators/sopr_adjusted`
    - Purpose: SOPR adjusted for coin age
    - Impact: Better signal quality

11. ❌ `market/price_realized_usd` - **Realized Price**
    - Endpoint: `/v1/metrics/market/price_realized_usd`
    - Purpose: Average price at which coins moved
    - Impact: Support/resistance level

12. ❌ `market/mvrv_usd` - **Realized Cap**
    - Endpoint: `/v1/metrics/market/mvrv_usd` (or `market/cap_realized_usd`)
    - Purpose: Market cap based on realized price
    - Impact: True market value calculation

---

### **🔴 CRITICAL - Network Health Metrics:**

13. ❌ `addresses/active_count` - **Active Addresses** (ALREADY CALLED)
    - ✅ Currently being called

14. ❌ `addresses/sending_count` - **Addresses Sending**
    - Endpoint: `/v1/metrics/addresses/sending_count`
    - Purpose: Number of addresses sending BTC
    - Impact: Network activity indicator

15. ❌ `addresses/receiving_count` - **Addresses Receiving**
    - Endpoint: `/v1/metrics/addresses/receiving_count`
    - Purpose: Number of addresses receiving BTC
    - Impact: Network adoption indicator

---

### **🔴 CRITICAL - Large Transaction Metrics (Whale Activity):**

16. ❌ `transactions/transfers_volume_large` - **Large Transaction Volume**
    - Endpoint: `/v1/metrics/transactions/transfers_volume_large`
    - Purpose: Volume of large transactions (>$1M)
    - Impact: Whale activity indicator

17. ❌ `transactions/transfers_count_large` - **Large Transaction Count**
    - Endpoint: `/v1/metrics/transactions/transfers_count_large`
    - Purpose: Number of large transactions
    - Impact: Whale transaction frequency

---

### **🔴 CRITICAL - HODLer Metrics:**

18. ❌ `distribution/balance_1d_1w` - **HODLer 1 Day to 1 Week**
    - Endpoint: `/v1/metrics/distribution/balance_1d_1w`
    - Purpose: Short-term holder balance
    - Impact: Weak hand distribution

19. ❌ `distribution/balance_1w_1m` - **HODLer 1 Week to 1 Month**
    - Endpoint: `/v1/metrics/distribution/balance_1w_1m`
    - Purpose: Medium-term holder balance
    - Impact: Trading activity indicator

20. ❌ `distribution/balance_1y_2y` - **HODLer 1 Year to 2 Years**
    - Endpoint: `/v1/metrics/distribution/balance_1y_2y`
    - Purpose: Long-term holder balance
    - Impact: Strong hand accumulation

21. ❌ `distribution/balance_2y_3y` - **HODLer 2 Years to 3 Years**
    - Endpoint: `/v1/metrics/distribution/balance_2y_3y`
    - Purpose: Very long-term holder balance
    - Impact: Diamond hands indicator

---

### **🔴 CRITICAL - Profit/Loss Metrics:**

22. ❌ `indicators/net_unrealized_profit_loss` - **NUPL (Net Unrealized Profit/Loss)**
    - Endpoint: `/v1/metrics/indicators/net_unrealized_profit_loss`
    - Purpose: Unrealized profit/loss ratio
    - Impact: Market sentiment indicator

23. ❌ `indicators/realized_profit_loss_ratio` - **Realized Profit/Loss Ratio**
    - Endpoint: `/v1/metrics/indicators/realized_profit_loss_ratio`
    - Purpose: Profit vs loss realization
    - Impact: Market cycle indicator

---

### **🔴 CRITICAL - Mining Metrics:**

24. ❌ `mining/hash_rate_mean` - **Hash Rate** (ALREADY CALLED)
    - ✅ Currently being called

25. ❌ `mining/difficulty_mean` - **Difficulty** (Available from blockchain.info)
    - Endpoint: `/v1/metrics/mining/difficulty_mean`
    - Purpose: Mining difficulty
    - Impact: Network security indicator

26. ❌ `mining/miners_outflow` - **Miners Outflow (Alternative)**
    - Endpoint: `/v1/metrics/mining/miners_outflow`
    - Purpose: Direct miner outflow metric
    - Impact: Miner selling pressure

---

### **🔴 CRITICAL - Supply Metrics:**

27. ❌ `supply/liquid` - **Liquid Supply**
    - Endpoint: `/v1/metrics/supply/liquid`
    - Purpose: Supply available for trading
    - Impact: Liquidity indicator

28. ❌ `supply/illiquid` - **Illiquid Supply**
    - Endpoint: `/v1/metrics/supply/illiquid`
    - Purpose: Supply locked/inactive
    - Impact: HODLing indicator

---

## 📋 **SUMMARY - METRICS PRIORITY:**

### **TIER 1 - MUST HAVE (Currently Missing):**
1. ❌ Miner Outflow (`transactions/transfers_volume_from_miners_to_exchanges`)
2. ❌ Exchange Inflow (`transactions/transfers_volume_to_exchanges_sum`)
3. ❌ Exchange Outflow (`transactions/transfers_volume_from_exchanges_sum`)
4. ❌ SOPR (`indicators/sopr`)
5. ❌ MVRV (`indicators/mvrv`)
6. ❌ NUPL (`indicators/net_unrealized_profit_loss`)
7. ❌ Large Transaction Volume (`transactions/transfers_volume_large`)

### **TIER 2 - VERY IMPORTANT:**
8. ❌ Realized Cap (`market/cap_realized_usd`)
9. ❌ Realized Price (`market/price_realized_usd`)
10. ❌ Exchange Net Position Change (`distribution/exchange_net_position_change`)
11. ❌ HODLer Distribution (`distribution/balance_1y_2y`, `distribution/balance_2y_3y`)
12. ❌ Liquid/Illiquid Supply (`supply/liquid`, `supply/illiquid`)

### **TIER 3 - NICE TO HAVE:**
13. ❌ Adjusted SOPR (`indicators/sopr_adjusted`)
14. ❌ MVRV Long/Short Diff (`indicators/mvrv_long_short_diff`)
15. ❌ Sending/Receiving Address Counts (`addresses/sending_count`, `addresses/receiving_count`)

---

## 🎯 **WHAT YOUR SYSTEM NEEDS:**

For proper causal analysis, you need **AT MINIMUM** these 7 metrics:
1. Miner Outflow
2. Exchange Inflow/Outflow
3. SOPR
4. MVRV
5. NUPL
6. Large Transaction Volume
7. HODLer Distribution (1y+)

**Currently getting:** 4 basic metrics
**Missing:** 15+ critical metrics

