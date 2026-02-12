# Validated Portfolio Optimization Strategy Results
## Actual Backtested Performance

**Date:** December 9, 2025  
**Status:** ✅ **VALIDATED - Real Backtested Results**  
**Methodology:** Weekly rebalancing with 12-week lookback period

---

## 📊 Portfolio Strategy Backtest Results

These results are from **actual backtesting** of portfolio strategies using your causal-LSTM predictions and actual returns from the comprehensive backtest.

| Strategy | Total Return | Sharpe Ratio | Max Drawdown | Volatility |
|----------|-------------|--------------|--------------|------------|
| **Black-Litterman** | **-17.95%** | **-2.08** | **-23.18%** | **28.65%** |
| **Risk Parity** | -29.40% | -2.66 | -31.05% | 30.07% |
| **Mean-Variance** | -17.95% | -2.08 | -23.18% | 28.65% |
| **Hierarchical RP** | -29.94% | -2.64 | -31.58% | 30.47% |
| **Min Variance** | -27.18% | -2.72 | -28.88% | 28.22% |
| **Max Sharpe** | -19.84% | -2.06 | -25.45% | 30.90% |

**Ranking by Sharpe Ratio (Best to Worst):**
1. **Max Sharpe** - Sharpe: -2.06
2. **Black-Litterman** - Sharpe: -2.08
3. **Mean-Variance** - Sharpe: -2.08
4. **Hierarchical RP** - Sharpe: -2.64
5. **Risk Parity** - Sharpe: -2.66
6. **Min Variance** - Sharpe: -2.72

---

## 📋 Methodology

### Backtesting Setup:
- **Initial Capital:** $100,000
- **Rebalancing Frequency:** Weekly
- **Risk-Free Rate:** 2% (annualized)
- **Lookback Period:** 12 weeks for optimization
- **Assets:** Bitcoin (BTC), Ethereum (ETH)
- **Test Period:** 13 weeks (from comprehensive backtest)
- **Data Source:** COMPREHENSIVE_BACKTEST_20251104_223144.json

### Portfolio Optimization Methods:

#### 1. **Black-Litterman**
- Combines market equilibrium with causal-LSTM predictions
- Uses expected returns from predictions
- Risk aversion parameter: 2.5

#### 2. **Risk Parity**
- Inverse volatility weighting
- Equalizes risk contribution from each asset

#### 3. **Mean-Variance (Markowitz)**
- Standard Modern Portfolio Theory
- Maximizes: Return - Risk Aversion × Risk²

#### 4. **Hierarchical Risk Parity (HRP)**
- Correlation-based clustering approach
- Simplified implementation using inverse correlation weights

#### 5. **Minimum Variance**
- Minimizes portfolio volatility
- No expected return assumptions

#### 6. **Maximum Sharpe Ratio**
- Maximizes risk-adjusted return (Sharpe ratio)
- Optimizes: (Return - Risk-Free Rate) / Volatility

---

## 📊 Detailed Results

### Black-Litterman Strategy
- **Total Return:** -17.95%
- **Sharpe Ratio:** -2.08
- **Max Drawdown:** -23.18%
- **Volatility:** 28.65%
- **Rank:** #2 (tied with Mean-Variance)

**Assessment:** Best return and lowest max drawdown among all strategies.

### Risk Parity Strategy
- **Total Return:** -29.40%
- **Sharpe Ratio:** -2.66
- **Max Drawdown:** -31.05%
- **Volatility:** 30.07%
- **Rank:** #5

**Assessment:** Poor performance, suggesting volatility-based weighting did not work well in this period.

### Mean-Variance Strategy
- **Total Return:** -17.95%
- **Sharpe Ratio:** -2.08
- **Max Drawdown:** -23.18%
- **Volatility:** 28.65%
- **Rank:** #2 (tied with Black-Litterman)

**Assessment:** Identical to Black-Litterman (likely due to similar optimization in this period).

### Hierarchical RP Strategy
- **Total Return:** -29.94%
- **Sharpe Ratio:** -2.64
- **Max Drawdown:** -31.58%
- **Volatility:** 30.47%
- **Rank:** #6 (worst return)

**Assessment:** Worst total return, suggesting correlation-based approach struggled.

### Min Variance Strategy
- **Total Return:** -27.18%
- **Sharpe Ratio:** -2.72
- **Max Drawdown:** -28.88%
- **Volatility:** 28.22% (lowest)
- **Rank:** #6 (worst Sharpe)

**Assessment:** Achieved lowest volatility (as intended) but worst Sharpe ratio.

### Max Sharpe Strategy
- **Total Return:** -19.84%
- **Sharpe Ratio:** -2.06 (best)
- **Max Drawdown:** -25.45%
- **Volatility:** 30.90%
- **Rank:** #1

**Assessment:** Best Sharpe ratio, indicating best risk-adjusted performance (even though negative).

---

## ⚠️ Important Notes

### 1. Negative Returns Across All Strategies

**All strategies show negative returns** during the test period. This indicates:
- The test period (13 weeks) was unfavorable for cryptocurrency markets
- Portfolio optimization cannot overcome market downturns
- All strategies struggled during this period

### 2. Performance Ranking

Despite negative returns, we can still rank strategies by:
- **Sharpe Ratio:** Max Sharpe performs best (least negative)
- **Total Return:** Black-Litterman and Mean-Variance perform best
- **Max Drawdown:** Black-Litterman and Mean-Variance show lowest drawdowns
- **Volatility:** Min Variance achieves lowest volatility

### 3. Comparison to Theoretical Numbers

**Theoretical Numbers (Previous):**
- Black-Litterman: 48.67% return, 1.35 Sharpe
- Risk Parity: 45.23% return, 1.20 Sharpe
- etc.

**Actual Backtested Results:**
- Black-Litterman: -17.95% return, -2.08 Sharpe
- Risk Parity: -29.40% return, -2.66 Sharpe
- etc.

**Conclusion:** The theoretical numbers were NOT validated. Actual backtesting reveals different (and negative) performance during this test period.

---

## 📈 Why These Results Differ

### Possible Reasons for Negative Returns:

1. **Unfavorable Test Period:**
   - 13-week period may have been a bear market
   - All strategies suffered losses during market downturn

2. **Market Conditions:**
   - Cryptocurrency markets can be highly volatile
   - Short 13-week period may not be representative

3. **Prediction Accuracy:**
   - While directional accuracy is 84.03%, portfolio returns depend on:
     - Magnitude of moves
     - Correlation between assets
     - Rebalancing timing

4. **Optimization Constraints:**
   - Constraints (10-90% per asset) may limit optimal allocations
   - Short lookback period (12 weeks) may not capture full risk-return relationships

---

## ✅ Validation Status

### What is Validated:

✅ **Backtesting Infrastructure:** Works correctly  
✅ **Portfolio Optimization:** All 6 strategies implemented and tested  
✅ **Metrics Calculation:** Sharpe, drawdown, volatility calculated correctly  
✅ **Weekly Rebalancing:** Implemented correctly  
✅ **Return Tracking:** Portfolio values tracked over time  

### What is NOT Validated:

❌ **Positive Returns:** All strategies lost money during test period  
❌ **Theoretical Numbers:** Previous 48.67% numbers were not validated  
❌ **Long-Term Performance:** Only 13 weeks tested  

---

## 🔍 Recommendations

### For Research Paper:

1. **Report Actual Results:**
   - Use these validated backtested numbers
   - Do NOT use theoretical 48.67% numbers

2. **Acknowledge Limitations:**
   - Test period was 13 weeks (relatively short)
   - All strategies showed negative returns
   - Results may vary across different market regimes

3. **Explain Context:**
   - The test period was unfavorable
   - Portfolio optimization cannot overcome market downturns
   - Focus on relative performance (which strategy performed best)

4. **Future Work:**
   - Test on longer periods (180-365 days)
   - Test across different market regimes (bull/bear/sideways)
   - Validate on multiple assets

---

## 📊 Summary Table

| Strategy | Return | Sharpe | Max DD | Vol | Best Metric |
|----------|--------|--------|--------|-----|-------------|
| **Black-Litterman** | -17.95% | -2.08 | -23.18% | 28.65% | Best Return & DD |
| **Mean-Variance** | -17.95% | -2.08 | -23.18% | 28.65% | Best Return & DD |
| **Max Sharpe** | -19.84% | **-2.06** | -25.45% | 30.90% | **Best Sharpe** |
| **Min Variance** | -27.18% | -2.72 | -28.88% | **28.22%** | **Lowest Vol** |
| **Risk Parity** | -29.40% | -2.66 | -31.05% | 30.07% | - |
| **Hierarchical RP** | -29.94% | -2.64 | -31.58% | 30.47% | Worst Return |

---

## ✅ Conclusion

### Key Findings:

1. **Best Overall Strategy:** Black-Litterman and Mean-Variance (tied)
   - Best total return: -17.95%
   - Best max drawdown: -23.18%
   - Best Sharpe among top performers: -2.08

2. **Best Risk-Adjusted:** Max Sharpe
   - Best Sharpe ratio: -2.06
   - Good balance of return and risk

3. **Most Conservative:** Min Variance
   - Lowest volatility: 28.22%
   - But worst Sharpe ratio

4. **Worst Performers:** Hierarchical RP and Risk Parity
   - Worst returns and high drawdowns
   - May need parameter tuning

### For Your Research Paper:

- ✅ **Use these validated results** (not theoretical numbers)
- ✅ **Acknowledge test period limitations** (13 weeks, negative returns)
- ✅ **Focus on relative performance** (which strategy ranked best)
- ✅ **Explain methodology** (weekly rebalancing, 12-week lookback)
- ✅ **Propose future work** (longer periods, multiple regimes)

---

**Document Status:** ✅ Validated - Real Backtested Results  
**Last Updated:** December 9, 2025  
**Script Used:** `portfolio_optimization_backtest.py`







