# Where Sharpe Ratio and Max Drawdown Are Output

## 📊 Summary

**Sharpe Ratio and Max Drawdown are calculated and output in multiple places:**

1. ✅ **`backtesting.py`** - Main backtesting system (TEXT reports)
2. ✅ **`analyze_backtest.py`** - Analysis script (JSON output)
3. ✅ **`optimize_trading_parameters.py`** - Optimization script (console + JSON)
4. ✅ **`final_complete_system.py`** - Comprehensive reports (TEXT)

**However, the multi-horizon backtest reports (`comprehensive_multi_horizon_backtest.py`) do NOT currently include these metrics.**

---

## 📍 Location 1: `backtesting.py` - Main Backtesting Reports

### **File:** `backtesting.py`

### **Calculation:**
- **Lines 321**: Sharpe Ratio calculation
- **Lines 332**: Max Drawdown calculation

### **Output:**
- **Lines 385**: Sharpe Ratio in report
- **Lines 390**: Max Drawdown in report

### **Report Format:**
```
⚖️  RISK-ADJUSTED METRICS
Sharpe Ratio: 1.23
Sortino Ratio: 1.45
Calmar Ratio: 2.10

📉 RISK METRICS
Maximum Drawdown: -15.50%
Win Rate: 65.20%
```

### **How to Generate:**
```python
from backtesting import TradingBacktester

backtester = TradingBacktester(initial_capital=100000)
results = backtester.run_backtest(...)
report = backtester.generate_performance_report(results)
print(report)
```

---

## 📍 Location 2: `analyze_backtest.py` - JSON Analysis

### **File:** `analyze_backtest.py`

### **Calculation:**
- **Lines 34**: Sharpe Ratio (weekly, annualized)
- **Lines 36-38**: Max Drawdown calculation

### **Output:**
- **Lines 56-57**: Outputs to JSON file
- **Output file**: `output/backtest_metrics_YYYYMMDD_HHMMSS.json`

### **JSON Format:**
```json
{
  "trades": 588,
  "win_rate": 0.8403,
  "cum_return": 0.1523,
  "sharpe_weekly": 1.45,
  "max_drawdown": -0.1250,
  "by_symbol": {
    "BTC": {
      "trades": 294,
      "win_rate": 0.8503,
      "cum_return": 0.1623
    }
  }
}
```

### **How to Run:**
```bash
python analyze_backtest.py
```

**This will:**
1. Find latest `output/backtest_trades_*.csv` file
2. Calculate Sharpe ratio and max drawdown
3. Save to `output/backtest_metrics_*.json`
4. Print metrics to console

---

## 📍 Location 3: `optimize_trading_parameters.py` - Optimization Output

### **File:** `optimize_trading_parameters.py`

### **Calculation:**
- **Lines 39**: Sharpe Ratio (annualized, weekly trades)
- **Lines 42-45**: Max Drawdown calculation

### **Output:**
- **Lines 166-168**: Printed to console
- **Also saved to JSON**: `output/optimization_results_*.json`

### **Console Output:**
```
Performance with these parameters:
  Total Return: 15.23%
  Sharpe Ratio: 1.45
  Win Rate: 84.0%
  Max Drawdown: -12.50%
  Total Trades: 588
```

### **How to Run:**
```bash
python optimize_trading_parameters.py
```

---

## 📍 Location 4: `final_complete_system.py` - Comprehensive Reports

### **File:** `final_complete_system.py`

### **Output:**
- **Line 1640**: Sharpe Ratio in report
- **Line 1642**: Max Drawdown in report

### **Report Format:**
```
PORTFOLIO OPTIMIZATION OVERVIEW:
Expected Portfolio Return: 15.23%
Expected Portfolio Risk: 12.50%
Sharpe Ratio: 1.45
Diversification Score: 0.85
Max Drawdown: -12.50%
```

---

## ❌ Missing: Multi-Horizon Backtest Reports

### **File:** `comprehensive_multi_horizon_backtest.py`

### **Current Output:**
- ✅ Win Rate
- ✅ Avg Return Error
- ✅ RMSE
- ❌ **NO Sharpe Ratio**
- ❌ **NO Max Drawdown**

### **Why Missing:**
The multi-horizon backtest focuses on prediction accuracy metrics, not portfolio performance metrics. It doesn't track portfolio value over time, so it can't calculate Sharpe ratio or drawdown.

---

## 🔧 How to Get Sharpe Ratio and Max Drawdown

### **Option 1: Use `analyze_backtest.py` (Easiest)**

If you have a backtest CSV file:

```bash
python analyze_backtest.py
```

**Output:**
- JSON file with Sharpe ratio and max drawdown
- Console output with metrics

### **Option 2: Use `backtesting.py`**

If you want a full performance report:

```python
from backtesting import TradingBacktester

backtester = TradingBacktester(initial_capital=100000)
# Run your backtest
results = backtester.run_backtest(...)
report = backtester.generate_performance_report(results)
print(report)  # Contains Sharpe ratio and max drawdown
```

### **Option 3: Calculate from CSV**

If you have a trades CSV file:

```python
import pandas as pd
import numpy as np

df = pd.read_csv('output/backtest_trades_*.csv')
rets = df['ret'].values

# Sharpe Ratio (weekly, annualized)
mean_r = np.mean(rets)
std_r = np.std(rets, ddof=1)
sharpe = (mean_r / std_r) * np.sqrt(52) if std_r > 0 else 0

# Max Drawdown
equity = np.cumprod(1 + rets)
peak = np.maximum.accumulate(equity)
drawdown = (equity - peak) / peak
max_dd = drawdown.min()

print(f"Sharpe Ratio: {sharpe:.2f}")
print(f"Max Drawdown: {max_dd:.2%}")
```

---

## 📂 File Locations Summary

| File | Sharpe Ratio | Max Drawdown | Output Format |
|------|--------------|--------------|---------------|
| `backtesting.py` | ✅ Line 385 | ✅ Line 390 | TEXT report |
| `analyze_backtest.py` | ✅ Line 34 | ✅ Line 38 | JSON + Console |
| `optimize_trading_parameters.py` | ✅ Line 39 | ✅ Line 45 | Console + JSON |
| `final_complete_system.py` | ✅ Line 1640 | ✅ Line 1642 | TEXT report |
| `comprehensive_multi_horizon_backtest.py` | ❌ Missing | ❌ Missing | N/A |

---

## 🎯 Quick Answer

**To get Sharpe Ratio and Max Drawdown:**

1. **If you have a backtest CSV:**
   ```bash
   python analyze_backtest.py
   ```
   Output: `output/backtest_metrics_*.json`

2. **If you want a full report:**
   Use `backtesting.py` which outputs both metrics in text format

3. **If you're running optimization:**
   `optimize_trading_parameters.py` prints both metrics

**The multi-horizon backtest reports do NOT include these metrics** - you need to use one of the scripts above to calculate them separately.


