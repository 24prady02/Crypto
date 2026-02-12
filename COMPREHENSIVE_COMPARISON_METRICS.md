# Comprehensive Comparison Metrics for Research Paper
## Complete List of Academic-Standard Metrics

**Purpose:** Provide exhaustive list of metrics that can be compared across models, baselines, and published papers to strengthen your research publication.

---

## 📊 **1. PREDICTION ACCURACY METRICS** (Current + Additional)

### ✅ Already Implemented:
1. **Directional Accuracy (Win Rate)** - 84.03%
2. **RMSE** - 3.46%
3. **Mean Absolute Error (MAE)** - 2.67%
4. **R-squared (R²)** - Can be calculated

### ➕ Additional Prediction Metrics:

5. **Mean Absolute Percentage Error (MAPE)**
   - Formula: `MAPE = (1/n) * Σ|(actual - predicted) / actual| * 100`
   - Interpretation: Percentage error (more interpretable than RMSE)
   - **Why important:** Common in finance papers, easy to understand

6. **Mean Directional Accuracy (MDA)**
   - Formula: Percentage of correct UP/DOWN predictions
   - **Note:** Same as Win Rate, but can be broken down by direction
   - **Why important:** Shows if model is biased towards up/down predictions

7. **Hit Rate (HR)**
   - Formula: Percentage of predictions within X% of actual (e.g., within 5%)
   - Interpretation: How often predictions are "close enough"
   - **Why important:** Practical trading relevance

8. **Confidence-Weighted Accuracy**
   - Formula: Weight accuracy by prediction confidence/std
   - Interpretation: More confident predictions should be more accurate
   - **Why important:** Shows model calibration quality

9. **Theil's U Statistic**
   - Formula: `U = RMSE_model / RMSE_naive`
   - Interpretation: Comparison to naive forecast (e.g., random walk)
   - **Why important:** Shows if model beats simple baseline

10. **Bias (Mean Error)**
    - Formula: `Bias = Mean(predicted - actual)`
    - Interpretation: Systematic over/under-prediction
    - **Why important:** Identifies prediction bias

11. **Symmetric MAPE (sMAPE)**
    - Formula: `sMAPE = (200/n) * Σ|actual - predicted| / (|actual| + |predicted|)`
    - Interpretation: Symmetric error percentage
    - **Why important:** Better for near-zero values

12. **Quantile Loss (Pinball Loss)**
    - Formula: Quantile-specific loss for prediction intervals
    - Interpretation: How well model estimates uncertainty
    - **Why important:** Shows prediction confidence calibration

---

## 💰 **2. TRADING PERFORMANCE METRICS** (Critical for Finance Papers)

### ✅ Already Implemented:
1. **Sharpe Ratio** - 1.35 (mentioned in docs)
2. **Max Drawdown** - -22.8% (mentioned in docs)
3. **Total Return** - Can be calculated

### ➕ Additional Trading Metrics:

4. **Sortino Ratio**
   - Formula: `Sortino = (Return - RiskFree) / Downside_Deviation`
   - Interpretation: Sharpe ratio using only downside volatility
   - **Why important:** Better for asymmetric returns (crypto)

5. **Calmar Ratio**
   - Formula: `Calmar = Annualized_Return / |Max_Drawdown|`
   - Interpretation: Return per unit of maximum pain
   - **Why important:** Common in hedge fund evaluation

6. **Information Ratio**
   - Formula: `IR = (Portfolio_Return - Benchmark_Return) / Tracking_Error`
   - Interpretation: Excess return per unit of active risk
   - **Why important:** Shows outperformance vs benchmark (buy & hold)

7. **Omega Ratio**
   - Formula: `Ω = ∫[0,∞] (1-F(x))dx / ∫[-∞,0] F(x)dx`
   - Interpretation: Ratio of gains above threshold to losses below threshold
   - **Why important:** Captures entire return distribution

8. **Upside Capture / Downside Capture**
   - Formula: Portfolio return / Market return in up/down periods
   - Interpretation: How much of market moves you capture
   - **Why important:** Shows asymmetric performance

9. **Win/Loss Ratio**
   - Formula: `Average_Winning_Trade / Average_Losing_Trade`
   - Interpretation: Profitability of wins vs losses
   - **Why important:** Trading efficiency indicator

10. **Profit Factor**
    - Formula: `Gross_Profit / Gross_Loss`
    - Interpretation: How much you win per unit lost
    - **Why important:** Common in trading system evaluation

11. **Expectancy**
    - Formula: `(Win_Rate * Avg_Win) - (Loss_Rate * Avg_Loss)`
    - Interpretation: Expected value per trade
    - **Why important:** Expected profitability indicator

12. **Recovery Factor**
    - Formula: `Net_Profit / Max_Drawdown`
    - Interpretation: How quickly system recovers from drawdowns
    - **Why important:** Resilience indicator

13. **Ulcer Index**
    - Formula: `√(Σ(drawdown²) / n)`
    - Interpretation: Severity of drawdowns over time
    - **Why important:** Better than max drawdown (considers duration)

14. **Sterling Ratio**
    - Formula: `Return / (Avg_Annual_Max_Drawdown + 10%)`
    - Interpretation: Return adjusted for average drawdown
    - **Why important:** Drawdown-adjusted performance

15. **Burke Ratio**
    - Formula: `Return / (Sum_of_Squared_Drawdowns)^0.5`
    - Interpretation: Return per unit of drawdown severity
    - **Why important:** Penalizes multiple drawdowns

16. **Tail Ratio**
    - Formula: `95th_Percentile_Return / 5th_Percentile_Return`
    - Interpretation: Extreme positive vs extreme negative returns
    - **Why important:** Shows tail risk characteristics

---

## 📈 **3. RISK METRICS** (Academic Standard)

### ➕ Risk Metrics to Add:

1. **Value at Risk (VaR) - 95%**
   - Formula: 5th percentile of returns
   - Interpretation: Maximum loss with 95% confidence
   - **Why important:** Standard risk metric in finance

2. **Conditional VaR (CVaR) / Expected Shortfall - 95%**
   - Formula: Mean of returns below 5th percentile
   - Interpretation: Expected loss in worst 5% of cases
   - **Why important:** Better than VaR (captures tail risk)

3. **Semivariance**
   - Formula: `Var(returns | returns < 0)`
   - Interpretation: Downside volatility only
   - **Why important:** Captures downside risk better

4. **Downside Deviation**
   - Formula: `Std(returns | returns < threshold)`
   - Interpretation: Risk of negative returns
   - **Why important:** Used in Sortino ratio

5. **Maximum Adverse Excursion (MAE)**
   - Formula: Maximum loss from entry before recovery
   - Interpretation: Worst case intra-trade loss
   - **Why important:** Trading execution risk

6. **Maximum Favorable Excursion (MFE)**
   - Formula: Maximum gain from entry before reversal
   - Interpretation: Best case intra-trade gain
   - **Why important:** Profit potential indicator

7. **Kelly Criterion**
   - Formula: `f* = (p*b - q) / b` (optimal position sizing)
   - Interpretation: Optimal bet size for growth
   - **Why important:** Theoretical maximum growth rate

8. **Risk-Adjusted Return (RAR)**
   - Formula: Various (e.g., Return / Volatility)
   - Interpretation: Return per unit risk
   - **Why important:** Efficiency metric

---

## 📊 **4. REGIME-SPECIFIC METRICS** (Market Condition Analysis)

### ➕ Regime Metrics:

1. **Bull Market Performance**
   - Metrics: Win rate, return, Sharpe in bull periods
   - **Why important:** Shows if system works in uptrends

2. **Bear Market Performance**
   - Metrics: Win rate, return, drawdown in bear periods
   - **Why important:** Shows robustness in downtrends

3. **High Volatility Performance**
   - Metrics: Performance during high VIX/volatility periods
   - **Why important:** Stress testing

4. **Low Volatility Performance**
   - Metrics: Performance in calm markets
   - **Why important:** Consistency indicator

5. **Trending vs Range-Bound**
   - Metrics: Performance in different market regimes
   - **Why important:** Shows when system works best

6. **Market Crash Performance**
   - Metrics: Performance during >20% drops
   - **Why important:** Crisis resilience

---

## 🔬 **5. STATISTICAL METRICS** (Research Rigor)

### ✅ Already Implemented:
1. **Diebold-Mariano Test** - Forecast comparison
2. **Paired t-test** - Error comparison
3. **Wilcoxon Test** - Non-parametric comparison

### ➕ Additional Statistical Tests:

4. **Granger Causality Test**
   - Purpose: Test if features actually cause price changes
   - **Why important:** Validates causal relationships

5. **Stationarity Tests (ADF, KPSS)**
   - Purpose: Test if time series is stationary
   - **Why important:** Model assumptions validation

6. **Jarque-Bera Test**
   - Purpose: Test for normality of residuals
   - **Why important:** Model diagnostic

7. **Ljung-Box Test**
   - Purpose: Test for autocorrelation in residuals
   - **Why important:** Model validation

8. **Breusch-Godfrey Test**
   - Purpose: Test for serial correlation
   - **Why important:** Time series model validation

9. **Durbin-Watson Statistic**
   - Purpose: Detect autocorrelation
   - **Why important:** Regression diagnostic

10. **Variance Ratio Test**
    - Purpose: Test for random walk vs mean reversion
    - **Why important:** Market efficiency testing

11. **Kolmogorov-Smirnov Test**
    - Purpose: Compare prediction error distributions
    - **Why important:** Distributional comparison

12. **Mann-Whitney U Test**
    - Purpose: Compare two independent samples
    - **Why important:** Non-parametric comparison

---

## 🎯 **6. FEATURE IMPORTANCE METRICS** (Explainability)

### ➕ Feature Analysis Metrics:

1. **Permutation Importance**
   - Formula: Performance drop when feature is shuffled
   - Interpretation: How much feature contributes
   - **Why important:** Shows which features matter

2. **SHAP Values (Shapley Additive Explanations)**
   - Formula: Game-theoretic feature contributions
   - Interpretation: Fair attribution of prediction to features
   - **Why important:** State-of-the-art explainability

3. **Causal Effect Strength**
   - Formula: DML causal effect estimates
   - Interpretation: Quantified causal impact
   - **Why important:** Your unique contribution!

4. **Feature Correlation with Errors**
   - Formula: Correlation between feature values and prediction errors
   - Interpretation: Which features cause errors
   - **Why important:** Error analysis

5. **Mutual Information**
   - Formula: Information-theoretic dependency
   - Interpretation: Information feature provides
   - **Why important:** Non-linear dependency detection

---

## 🔄 **7. PORTFOLIO OPTIMIZATION METRICS** (Multi-Asset)

### ✅ Already Implemented:
1. **Sharpe Ratio** (portfolio level)
2. **Max Drawdown** (portfolio level)

### ➕ Additional Portfolio Metrics:

1. **Tracking Error**
   - Formula: `Std(Portfolio_Return - Benchmark_Return)`
   - Interpretation: Deviation from benchmark
   - **Why important:** Active risk measure

2. **Beta**
   - Formula: `Cov(Portfolio, Market) / Var(Market)`
   - Interpretation: Sensitivity to market moves
   - **Why important:** Market exposure measure

3. **Alpha (Jensen's Alpha)**
   - Formula: `Return - (RiskFree + Beta * (Market - RiskFree))`
   - Interpretation: Excess risk-adjusted return
   - **Why important:** Skill vs luck indicator

4. **Turnover Ratio**
   - Formula: `Sum(|Weight_Change|) / 2`
   - Interpretation: Portfolio rebalancing frequency
   - **Why important:** Transaction cost impact

5. **Diversification Ratio**
   - Formula: `Sum(Weighted_Vol) / Portfolio_Vol`
   - Interpretation: Diversification benefit
   - **Why important:** Portfolio efficiency

6. **Concentration Risk (Herfindahl Index)**
   - Formula: `Σ(Weight²)`
   - Interpretation: Portfolio concentration
   - **Why important:** Risk concentration measure

7. **Effective Number of Assets**
   - Formula: `1 / Σ(Weight²)`
   - Interpretation: Diversification level
   - **Why important:** Portfolio diversity

8. **Maximum Drawdown Duration**
   - Formula: Longest period in drawdown
   - Interpretation: How long to recover
   - **Why important:** Recovery time

---

## 🧠 **8. MODEL-SPECIFIC METRICS** (ML/AI Evaluation)

### ➕ ML Metrics:

1. **Precision/Recall/F1-Score** (for classification)
   - Interpretation: Trade-off between accuracy types
   - **Why important:** If treating as classification problem

2. **ROC-AUC**
   - Interpretation: Classification performance across thresholds
   - **Why important:** Threshold-independent metric

3. **Precision-Recall AUC**
   - Interpretation: Better for imbalanced classes
   - **Why important:** Crypto might have imbalanced up/down

4. **Log Loss / Cross-Entropy**
   - Interpretation: Probability calibration quality
   - **Why important:** Prediction confidence quality

5. **Brier Score**
   - Formula: `Mean((predicted_prob - actual_binary)²)`
   - Interpretation: Probability prediction accuracy
   - **Why important:** Calibration metric

6. **Confidence Interval Coverage**
   - Formula: Percentage of actuals within predicted intervals
   - Interpretation: Uncertainty estimation quality
   - **Why important:** Shows if uncertainty estimates are correct

7. **Feature Stability**
   - Formula: Correlation of feature importance across time
   - Interpretation: Feature importance consistency
   - **Why important:** Model robustness

8. **Prediction Stability**
   - Formula: Variance of predictions for similar inputs
   - Interpretation: Prediction consistency
   - **Why important:** Model reliability

---

## 📉 **9. COMPARATIVE METRICS** (vs Baselines/Benchmarks)

### ➕ Comparison Metrics:

1. **Relative RMSE Reduction**
   - Formula: `(RMSE_baseline - RMSE_ours) / RMSE_baseline * 100`
   - Interpretation: % improvement vs baseline
   - **Why important:** Quantifies improvement

2. **Relative Sharpe Improvement**
   - Formula: `(Sharpe_ours - Sharpe_baseline) / |Sharpe_baseline| * 100`
   - Interpretation: % improvement in risk-adjusted returns
   - **Why important:** Risk-adjusted comparison

3. **Outperformance Frequency**
   - Formula: `% of periods where our method beats baseline`
   - Interpretation: Consistency of outperformance
   - **Why important:** Shows robustness

4. **Risk-Adjusted Outperformance**
   - Formula: `(Return_ours - Return_baseline) / Tracking_Error`
   - Interpretation: Information ratio vs baseline
   - **Why important:** Risk-adjusted comparison

5. **Relative Drawdown Improvement**
   - Formula: `(MaxDD_baseline - MaxDD_ours) / |MaxDD_baseline| * 100`
   - Interpretation: % reduction in maximum drawdown
   - **Why important:** Risk reduction measure

6. **Win Rate Difference**
   - Formula: `WinRate_ours - WinRate_baseline`
   - Interpretation: Absolute improvement in accuracy
   - **Why important:** Simple comparison metric

---

## 🎲 **10. CAUSAL INFERENCE METRICS** (Your Unique Contribution!)

### ➕ Causal-Specific Metrics:

1. **Causal Effect Strength**
   - Formula: DML estimates for each causal relationship
   - Interpretation: Quantified causal impact
   - **Why important:** **Your novel contribution!**

2. **Causal Effect Consistency**
   - Formula: Stability of causal effects over time
   - Interpretation: Robustness of causal relationships
   - **Why important:** Shows causal relationships are stable

3. **Causal Feature Coverage**
   - Formula: `% of predictions explained by causal features`
   - Interpretation: How much predictions rely on causal vs correlation
   - **Why important:** Shows value of causal analysis

4. **Causal vs Correlation Comparison**
   - Formula: Performance using causal features vs correlated features
   - Interpretation: Value-add of causal analysis
   - **Why important:** **Proves your method works!**

5. **DAG Stability**
   - Formula: Consistency of causal graph structure over time
   - Interpretation: Robustness of discovered relationships
   - **Why important:** Model validation

6. **Causal Attribution Accuracy**
   - Formula: Correlation between attributed importance and actual impact
   - Interpretation: Accuracy of causal explanations
   - **Why important:** Explainability validation

---

## 📋 **SUMMARY: Recommended Metrics for Your Paper**

### **Tier 1: Must Have** (Critical for Publication)
1. ✅ Directional Accuracy (Win Rate)
2. ✅ RMSE
3. ✅ Sharpe Ratio
4. ✅ Max Drawdown
5. ✅ Sortino Ratio
6. ✅ Information Ratio (vs Buy & Hold)
7. ✅ Statistical Significance Tests (Diebold-Mariano, t-test)
8. ✅ Scenario Testing (Bull/Bear/High-Vol)

### **Tier 2: Strongly Recommended** (Strengthens Paper)
9. VaR / CVaR (95%)
10. Calmar Ratio
11. Win/Loss Ratio
12. Profit Factor
13. Alpha (vs Market)
14. Beta
15. Regime-Specific Performance

### **Tier 3: Nice to Have** (Adds Depth)
16. Omega Ratio
17. Ulcer Index
18. Recovery Factor
19. Tail Ratio
20. Feature Importance (SHAP/Permutation)
21. Causal Effect Strength (your unique metric!)
22. Turnover Ratio (for portfolio)
23. Tracking Error (for portfolio)

---

## 🎯 **Recommended Comparison Tables for Your Paper**

### **Table 1: Prediction Accuracy Comparison**
- Directional Accuracy
- RMSE
- MAE
- MAPE
- Hit Rate (within 5%)
- R-squared

### **Table 2: Trading Performance Comparison**
- Total Return
- Sharpe Ratio
- Sortino Ratio
- Calmar Ratio
- Max Drawdown
- Information Ratio

### **Table 3: Risk Metrics Comparison**
- VaR (95%)
- CVaR (95%)
- Downside Deviation
- Tail Ratio
- Ulcer Index

### **Table 4: Regime-Specific Performance**
- Bull Market: Return, Sharpe, Win Rate
- Bear Market: Return, Sharpe, Win Rate
- High Volatility: Return, Sharpe, Win Rate
- Low Volatility: Return, Sharpe, Win Rate

### **Table 5: Statistical Significance**
- Diebold-Mariano (vs each baseline)
- Paired t-test (vs each baseline)
- Wilcoxon (vs each baseline)
- Information Ratio (vs each baseline)

### **Table 6: Causal Analysis Metrics** (Your Unique Contribution!)
- Causal Effect Strengths (top 10)
- Causal Feature Coverage
- Causal vs Correlation Performance
- DAG Stability

---

## ✅ **Implementation Priority**

### **Phase 1: Immediate (Critical)**
1. Sortino Ratio
2. Information Ratio
3. VaR/CVaR
4. Regime-specific metrics
5. Statistical tests (already in framework)

### **Phase 2: High Priority**
6. Calmar Ratio
7. Win/Loss Ratio
8. Profit Factor
9. Alpha/Beta
10. Causal effect strength metrics

### **Phase 3: Enhancement**
11. Omega Ratio
12. Ulcer Index
13. SHAP values
14. Turnover analysis
15. Feature importance stability

---

**Total Metrics Available:** 60+ academic-standard metrics

**Recommended for Paper:** 15-20 core metrics across all categories




