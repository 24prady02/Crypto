# Glassnode API Endpoints Currently Being Called

## ✅ **GLASSNODE API CALLS FOR BITCOIN (BTC):**

### **Total: 4 Endpoints**

---

### **1. Hash Rate (Mean)**
```
GET https://api.glassnode.com/v1/metrics/mining/hash_rate_mean
Parameters:
  - a: 'BTC'
  - f: 'JSON'
  - timestamp_format: 'unix'

Returns: Latest hash rate value only
Extracts: data['hash_rate'] = last value from array
```

---

### **2. Active Addresses Count**
```
GET https://api.glassnode.com/v1/metrics/addresses/active_count
Parameters:
  - a: 'BTC'
  - f: 'JSON'
  - timestamp_format: 'unix'

Returns: Latest active addresses count only
Extracts: data['active_addresses'] = last value from array
```

---

### **3. Transaction Count**
```
GET https://api.glassnode.com/v1/metrics/transactions/count
Parameters:
  - a: 'BTC'
  - f: 'JSON'
  - timestamp_format: 'unix'

Returns: Latest transaction count only
Extracts: data['transaction_count'] = last value from array
```

---

### **4. Exchange Balance**
```
GET https://api.glassnode.com/v1/metrics/distribution/balance_exchanges
Parameters:
  - a: 'BTC'
  - f: 'JSON'
  - timestamp_format: 'unix'

Returns: Latest 2 values from array
Extracts: 
  - data['exchange_netflow'] = difference between last 2 values
  - data['exchange_inflow'] = positive difference
  - data['exchange_outflow'] = negative difference (if any)
```

---

## 📊 **SUMMARY:**

### **What's Being Called:**
1. ✅ `mining/hash_rate_mean` - Hash Rate
2. ✅ `addresses/active_count` - Active Addresses
3. ✅ `transactions/count` - Transaction Count
4. ✅ `distribution/balance_exchanges` - Exchange Balance

### **What's NOT Being Called:**
- ❌ No historical time series (missing `s` and `u` date parameters)
- ❌ No SOPR metrics
- ❌ No MVRV metrics
- ❌ No realized cap
- ❌ No miner flow metrics
- ❌ No exchange flow metrics (inflow/outflow separately)
- ❌ No NVT ratio
- ❌ No network value metrics

### **Current Limitation:**
All calls fetch **ONLY the latest value** because:
- Missing `s` parameter (start date)
- Missing `u` parameter (end date)
- Missing `i` parameter (interval: 24h, 1w, etc.)

**To get historical data, need to add:**
```python
params = {
    'a': 'BTC',
    'f': 'JSON',
    's': start_timestamp,  # START DATE (missing)
    'u': end_timestamp,    # END DATE (missing)
    'i': '24h'             # INTERVAL (missing)
}
```

---

## 🔍 **CODE LOCATION:**
File: `final_complete_system.py`
Function: `_fetch_glassnode_free_data()`
Lines: 2787-2837





