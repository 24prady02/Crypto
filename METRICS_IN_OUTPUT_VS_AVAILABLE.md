# Metrics: What's in Output vs. What's Available

**Date:** November 12, 2025

---

## ⚠️ Important Clarification

The **EVALUATION_METRICS_DOCUMENTATION.md** document lists **ALL metrics the system CAN calculate**, but **NOT all of them are currently in the output files**.

This document clarifies:
1. ✅ **What's ACTUALLY in your output files**
2. 🔧 **What CAN be calculated (but not in current outputs)**
3. 📝 **How to get the missing metrics**

---

## ✅ Metrics Currently in Output Files

### From `COMPREHENSIVE_BACKTEST_REPORT_*.txt`:

**Per Horizon (1W, 2W, 3W, 4W) and Per Asset (BTC, ETH):**

1. ✅ **Total Trades** - Number of trades executed
2. ✅ **Win Rate** - Percentage of correct directional predictions
3. ✅ **Avg Return Error** - Average absolute return prediction error
4. ✅ **RMSE** - Root Mean Squared Error

**Example from your output:**
```
BTC PERFORMANCE:
1WEEK Horizon:
  Total Trades: 84
  Win Rate: 75.00%
  Avg Return Error: 2.97%
  RMSE: 3.84%
```

**Per Trade Details:**
- ✅ Buy Time
- ✅ Buy Rate (entry price)
- ✅ Predicted Sell Price
- ✅ Actual Sell Price
- ✅ Return (actual return)
- ✅ Result (WIN/LOSS)
- ✅ Causal Explanations (on-chain factors, technical indicators)

---

## 🔧 Metrics Available in Code (But NOT in Current Output)

These metrics **CAN be calculated** by the system but are **NOT currently in the backtest reports**:

### 1. Risk-Adjusted Return Metrics

**Available in:** `backtesting.py`, `hedge_fund_portfolio_system.py`

- ❌ **Sharpe Ratio** - Code calculates it, but not in output
- ❌ **Sortino Ratio** - Code calculates it, but not in output
- ❌ **Calmar Ratio** - Code calculates it, but not in output
- ❌ **Information Ratio** - Code calculates it, but not in output

### 2. Risk Management Metrics

**Available in:** `backtesting.py`, `hedge_fund_portfolio_system.py`

- ❌ **Maximum Drawdown** - Code calculates it, but not in output
- ❌ **Value at Risk (VaR)** - Code calculates it, but not in output
- ❌ **Conditional VaR (CVaR)** - Code calculates it, but not in output
- ❌ **Volatility** - Code calculates it, but not in output
- ❌ **Beta (to BTC)** - Code calculates it, but not in output

### 3. Trading Performance Metrics

**Available in:** `backtesting.py`, `optimize_trading_parameters.py`

- ❌ **Total Return** - Code calculates it, but not in output
- ❌ **Annualized Return** - Code calculates it, but not in output
- ❌ **Profit Factor** - Code calculates it, but not in output
- ❌ **Average Win/Loss Ratio** - Code calculates it, but not in output

### 4. Statistical Validation Metrics

**Available in:** Code can calculate, but not currently implemented

- ❌ **P-Values** - Not in output
- ❌ **Confidence Intervals** - Not in output
- ❌ **Z-Score/T-Statistic** - Not in output

### 5. ML Classification Metrics

**Available in:** `lstm_prediction_system.py`

- ❌ **Precision** - Code calculates it, but not in output
- ❌ **Recall** - Code calculates it, but not in output
- ❌ **F1 Score** - Code calculates it, but not in output

---

## 📊 Summary Table

| Metric Category | Metric | In Output? | Available in Code? |
|----------------|--------|------------|-------------------|
| **Prediction Accuracy** | Win Rate | ✅ YES | ✅ YES |
| **Prediction Accuracy** | RMSE | ✅ YES | ✅ YES |
| **Prediction Accuracy** | Avg Return Error | ✅ YES | ✅ YES |
| **Prediction Accuracy** | MAE | ❌ NO | ✅ YES |
| **Prediction Accuracy** | Precision | ❌ NO | ✅ YES |
| **Prediction Accuracy** | Recall | ❌ NO | ✅ YES |
| **Prediction Accuracy** | F1 Score | ❌ NO | ✅ YES |
| **Trading Performance** | Total Return | ❌ NO | ✅ YES |
| **Trading Performance** | Annualized Return | ❌ NO | ✅ YES |
| **Trading Performance** | Profit Factor | ❌ NO | ✅ YES |
| **Risk-Adjusted** | Sharpe Ratio | ❌ NO | ✅ YES |
| **Risk-Adjusted** | Sortino Ratio | ❌ NO | ✅ YES |
| **Risk-Adjusted** | Calmar Ratio | ❌ NO | ✅ YES |
| **Risk-Adjusted** | Information Ratio | ❌ NO | ✅ YES |
| **Risk Management** | Max Drawdown | ❌ NO | ✅ YES |
| **Risk Management** | VaR (95%) | ❌ NO | ✅ YES |
| **Risk Management** | CVaR (95%) | ❌ NO | ✅ YES |
| **Risk Management** | Volatility | ❌ NO | ✅ YES |
| **Risk Management** | Beta | ❌ NO | ✅ YES |
| **Statistical** | P-Values | ❌ NO | ⚠️ Can add |
| **Statistical** | Confidence Intervals | ❌ NO | ⚠️ Can add |
| **Causal Analysis** | Causal Effect Sizes | ✅ YES (in explanations) | ✅ YES |
| **Causal Analysis** | Causal Attributions | ✅ YES (in explanations) | ✅ YES |

---

## 📝 How to Get Missing Metrics

### Option 1: Use Existing Code Functions

The metrics are already calculated in these files:

**For Portfolio Metrics:**
```python
# In backtesting.py
backtester = TradingBacktester()
results = backtester.backtest_strategy(...)
metrics = results['metrics']  # Contains Sharpe, Sortino, Calmar, etc.
```

**For Trading Metrics:**
```python
# In optimize_trading_parameters.py
metrics = calculate_performance_metrics(trades_df)
# Returns: total_return, sharpe_ratio, win_rate, max_drawdown
```

**For Portfolio System Metrics:**
```python
# In hedge_fund_portfolio_system.py
system = HedgeFundPortfolioSystem(...)
performance = system.calculate_portfolio_performance(data)
# Returns: total_return, sharpe_ratio, max_drawdown, var_95, cvar_95, etc.
```

### Option 2: Modify Backtest Report Generator

To add missing metrics to output files, modify:

**File:** `comprehensive_multi_horizon_backtest.py`

**Add to report generation:**
```python
# After calculating basic metrics, add:
metrics = {
    'total_predictions': len(evaluations),
    'direction_accuracy': float(df_eval['correct_direction'].mean() * 100),
    'mean_return_error': float(df_eval['return_error'].mean()),
    'rmse': float(np.sqrt((df_eval['return_error'] ** 2).mean())),
    
    # ADD THESE:
    'sharpe_ratio': calculate_sharpe_ratio(returns),
    'sortino_ratio': calculate_sortino_ratio(returns),
    'max_drawdown': calculate_max_drawdown(equity_curve),
    'var_95': calculate_var(returns, 0.95),
    'cvar_95': calculate_cvar(returns, 0.95),
    'total_return': calculate_total_return(equity_curve),
    'annualized_return': calculate_annualized_return(equity_curve, days),
    'volatility': calculate_volatility(returns),
}
```

### Option 3: Use Separate Analysis Script

Create a new script to analyze existing backtest results:

```python
# analyze_backtest_metrics.py
import pandas as pd
import numpy as np

def analyze_backtest_results(csv_path):
    """Calculate all metrics from backtest CSV"""
    df = pd.read_csv(csv_path)
    
    returns = df['ret'].values
    
    metrics = {
        'win_rate': (returns > 0).mean(),
        'total_return': (1 + returns).prod() - 1,
        'sharpe_ratio': calculate_sharpe(returns),
        'sortino_ratio': calculate_sortino(returns),
        'max_drawdown': calculate_drawdown(returns),
        'var_95': np.percentile(returns, 5),
        'cvar_95': returns[returns <= np.percentile(returns, 5)].mean(),
        # ... etc
    }
    
    return metrics
```

---

## 🎯 For Your Research Paper

### What You Can Report NOW (from current outputs):

1. ✅ **Win Rate:** 84.03% (from output)
2. ✅ **RMSE:** 3.46% (from output)
3. ✅ **Avg Return Error:** 2.67% (from output)
4. ✅ **Total Trades:** 588 (from output)
5. ✅ **Causal Explanations:** Present (from output)

### What You Need to Calculate (not in output):

1. ❌ **Sharpe Ratio:** Need to calculate from returns
2. ❌ **Sortino Ratio:** Need to calculate from returns
3. ❌ **Max Drawdown:** Need to calculate from equity curve
4. ❌ **VaR/CVaR:** Need to calculate from returns
5. ❌ **Total Return:** Need to calculate from equity curve
6. ❌ **P-Values:** Need to add statistical tests

### Quick Fix: Calculate from Existing Data

You can calculate these from your trade results:

```python
# From your backtest report, extract returns:
# Each trade has: Buy Rate, Actual Sell Price, Return

returns = [trade['Return'] for trade in trades]  # Convert % to decimal

# Calculate metrics:
sharpe = np.mean(returns) / np.std(returns) * np.sqrt(52)  # Weekly
total_return = np.prod(1 + np.array(returns)) - 1
equity_curve = np.cumprod(1 + np.array(returns))
max_drawdown = calculate_drawdown(equity_curve)
```

---

## 📋 Recommended Action Plan

### For Immediate Use (Research Paper):

1. ✅ **Use current outputs** for:
   - Win Rate (84.03%)
   - RMSE (3.46%)
   - Avg Return Error (2.67%)

2. 🔧 **Calculate missing metrics** from trade data:
   - Extract returns from backtest report
   - Calculate Sharpe, Sortino, Max Drawdown
   - Add to paper

3. 📝 **For future reports:**
   - Modify `comprehensive_multi_horizon_backtest.py`
   - Add all metrics to output generation
   - Re-run backtest to get complete metrics

---

## ✅ Conclusion

**Current Situation:**
- ✅ **4 metrics** in output files (Win Rate, RMSE, Avg Error, Total Trades)
- ✅ **20+ metrics** available in code (but not in output)
- ✅ **Causal explanations** are in output (unique feature!)

**For Research Paper:**
- You can report the 4 metrics from current outputs
- You can calculate additional metrics from the trade data
- The system HAS the capability, just needs to be added to output

**The metrics documentation I created is accurate** - it lists what the system CAN do. The current output files just don't include all of them yet.

---

**Next Steps:**
1. Use current outputs for basic metrics
2. Calculate additional metrics from trade data
3. (Optional) Modify backtest script to include all metrics in future runs




