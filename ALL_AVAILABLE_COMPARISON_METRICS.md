# All Available Comparison Metrics for Research Paper
## Complete List - 60+ Metrics

**Generated:** 2025  
**Purpose:** Comprehensive list of all metrics that can be calculated and compared for your research paper

---

## 📊 **COMPLETE METRICS BREAKDOWN**

### **✅ PREDICTION ACCURACY METRICS** (12 metrics)

| # | Metric | Description | Formula | Why Important |
|---|--------|-------------|---------|---------------|
| 1 | **Directional Accuracy** | % correct UP/DOWN predictions | `(correct / total) × 100` | ✅ Already have: 84.03% |
| 2 | **RMSE** | Root Mean Squared Error | `√(Σ(pred-act)²/n)` | ✅ Already have: 3.46% |
| 3 | **MAE** | Mean Absolute Error | `Σ\|pred-act\|/n` | ✅ Already have: 2.67% |
| 4 | **MAPE** | Mean Absolute Percentage Error | `(1/n) × Σ\|(act-pred)/act\|×100` | Easy to interpret |
| 5 | **sMAPE** | Symmetric MAPE | `200 × Σ\|pred-act\|/(\|act\|+\|pred\|)` | Better for near-zero |
| 6 | **R-squared** | Coefficient of determination | `1 - SS_res/SS_tot` | Model fit quality |
| 7 | **Bias** | Mean prediction error | `Mean(pred - actual)` | Systematic error |
| 8 | **Hit Rate** | % within X% of actual | `(within_threshold / total) × 100` | Practical relevance |
| 9 | **Theil's U** | vs naive forecast | `RMSE_model / RMSE_naive` | Benchmark comparison |
| 10 | **MDA Breakdown** | Accuracy by direction | Separate up/down accuracy | Bias detection |
| 11 | **Confidence-Weighted Acc** | Weighted by prediction std | `Σ(acc × conf)/Σ(conf)` | Calibration quality |
| 12 | **Quantile Loss** | Pinball loss | Quantile-specific error | Uncertainty estimation |

---

### **💰 TRADING PERFORMANCE METRICS** (17 metrics)

| # | Metric | Description | Formula | Why Important |
|---|--------|-------------|---------|---------------|
| 1 | **Total Return** | Cumulative return | `(Final/Initial - 1) × 100` | Overall performance |
| 2 | **Annualized Return** | Yearly return | `(1+R)^(252/days) - 1` | Standardized metric |
| 3 | **Sharpe Ratio** | Risk-adjusted return | `(R - Rf) / σ` | ✅ Already have: 1.35 |
| 4 | **Sortino Ratio** | Downside Sharpe | `(R - Rf) / σ_downside` | Better for asymmetric |
| 5 | **Calmar Ratio** | Return/MaxDD | `Annual_R / \|MaxDD\|` | Common in hedge funds |
| 6 | **Information Ratio** | Active return/tracking error | `(R_port - R_bench) / TE` | vs Benchmark |
| 7 | **Omega Ratio** | Gain/Loss ratio | `∫[0,∞](1-F)dx / ∫[-∞,0]Fdx` | Entire distribution |
| 8 | **Max Drawdown** | Maximum peak-to-trough | `Min((Value - Peak)/Peak)` | ✅ Already have: -22.8% |
| 9 | **Average Drawdown** | Mean drawdown | `Mean(drawdowns)` | Typical pain |
| 10 | **Win Rate** | % winning trades | `Wins / Total × 100` | Trading success |
| 11 | **Win/Loss Ratio** | Avg win / Avg loss | `Avg_Win / \|Avg_Loss\|` | Trade efficiency |
| 12 | **Profit Factor** | Gross profit / Gross loss | `Σ(wins) / \|Σ(losses)\|` | Trading efficiency |
| 13 | **Expectancy** | Expected value per trade | `(WR×Win) - (LR×Loss)` | Expected profit |
| 14 | **Recovery Factor** | Profit / MaxDD | `Net_Profit / \|MaxDD\|` | Recovery speed |
| 15 | **Ulcer Index** | Drawdown severity | `√(Σ(dd²)/n)` | Drawdown quality |
| 16 | **Sterling Ratio** | Return / Avg drawdown | `R / (Avg_DD + 10%)` | Drawdown-adjusted |
| 17 | **Tail Ratio** | 95th / 5th percentile | `P95 / \|P5\|` | Tail risk |

---

### **📉 RISK METRICS** (5 metrics)

| # | Metric | Description | Formula | Why Important |
|---|--------|-------------|---------|---------------|
| 1 | **VaR (95%)** | Value at Risk | 5th percentile of returns | Standard risk metric |
| 2 | **CVaR (95%)** | Conditional VaR | Mean of returns < 5th percentile | Tail risk capture |
| 3 | **Semivariance** | Downside variance | `Var(returns \| returns < 0)` | Downside risk |
| 4 | **Downside Deviation** | Downside volatility | `Std(returns \| returns < threshold)` | Used in Sortino |
| 5 | **Max Adverse Excursion** | Worst intra-trade loss | Max loss from entry | Execution risk |

---

### **📈 PORTFOLIO METRICS** (6 metrics - if benchmark provided)

| # | Metric | Description | Formula | Why Important |
|---|--------|-------------|---------|---------------|
| 1 | **Tracking Error** | Deviation from benchmark | `Std(R_port - R_bench)` | Active risk |
| 2 | **Beta** | Market sensitivity | `Cov(Port, Market) / Var(Market)` | Market exposure |
| 3 | **Alpha (Jensen's)** | Excess risk-adjusted return | `R_port - (Rf + β(Rm-Rf))` | Skill vs luck |
| 4 | **Information Ratio** | Active return / TE | `(R_port - R_bench) / TE` | Active performance |
| 5 | **Upside Capture** | % of market gains | `R_port_up / R_market_up × 100` | Bull performance |
| 6 | **Downside Capture** | % of market losses | `R_port_down / R_market_down × 100` | Bear performance |

---

### **🔬 STATISTICAL TESTS** (12 tests)

| # | Test | Purpose | Interpretation |
|---|------|---------|----------------|
| 1 | **Diebold-Mariano** | Forecast comparison | H0: Equal accuracy |
| 2 | **Paired t-test** | Error comparison | H0: Equal means |
| 3 | **Wilcoxon Signed-Rank** | Non-parametric comparison | H0: Equal medians |
| 4 | **Granger Causality** | Causal relationships | H0: No causality |
| 5 | **ADF Test** | Stationarity | H0: Non-stationary |
| 6 | **KPSS Test** | Stationarity | H0: Stationary |
| 7 | **Jarque-Bera** | Normality | H0: Normal distribution |
| 8 | **Ljung-Box** | Autocorrelation | H0: No autocorrelation |
| 9 | **Durbin-Watson** | Autocorrelation | DW ≈ 2 = no autocorr |
| 10 | **Kolmogorov-Smirnov** | Distribution comparison | H0: Same distribution |
| 11 | **Mann-Whitney U** | Independent samples | H0: Same distribution |
| 12 | **Variance Ratio** | Random walk test | H0: Random walk |

---

### **🎯 CAUSAL INFERENCE METRICS** (6 metrics - **YOUR UNIQUE CONTRIBUTION!**)

| # | Metric | Description | Why Important |
|---|--------|-------------|---------------|
| 1 | **Causal Effect Strength** | DML estimates for each relationship | ⭐ **Your novel contribution!** |
| 2 | **Causal Effect Consistency** | Stability over time | Robustness validation |
| 3 | **Causal Feature Coverage** | % predictions from causal features | Shows value of causal |
| 4 | **Causal vs Correlation** | Performance comparison | Proves causal works |
| 5 | **DAG Stability** | Graph structure consistency | Model validation |
| 6 | **Causal Attribution Accuracy** | Explanation quality | Explainability validation |

---

### **📊 REGIME-SPECIFIC METRICS** (6 scenarios × multiple metrics each)

For each regime (Bull/Bear/High-Vol/Low-Vol/Crash/Trending), calculate:
- Directional Accuracy
- Sharpe Ratio
- Total Return
- Max Drawdown
- Win Rate
- RMSE
- Sample Size

---

## 📋 **COMPARISON TABLES GENERATED**

### **Table 1: Prediction Accuracy Comparison**
Compares: Our System vs Random Forest vs Gradient Boosting vs Linear Regression

**Metrics:**
- Directional Accuracy
- RMSE
- MAE
- MAPE
- sMAPE
- R-squared
- Hit Rate
- Bias
- Theil's U

### **Table 2: Trading Performance Comparison**
Compares: Our System vs Baselines vs Buy & Hold

**Metrics:**
- Total Return
- Annualized Return
- Sharpe Ratio
- Sortino Ratio
- Calmar Ratio
- Max Drawdown
- Information Ratio
- Win Rate
- Profit Factor
- Win/Loss Ratio
- Expectancy
- Recovery Factor
- Ulcer Index
- Sterling Ratio
- Tail Ratio

### **Table 3: Risk Metrics Comparison**
Compares: Our System vs Baselines

**Metrics:**
- VaR (95%)
- CVaR (95%)
- Semivariance
- Downside Deviation
- Max Adverse Excursion
- Ulcer Index

### **Table 4: Published Paper Comparison**
Compares: Our System vs 5 Published Papers

**Metrics:**
- Directional Accuracy
- RMSE
- Sharpe Ratio
- Max Drawdown
- Sample Size
- Explainability
- Causal Analysis

### **Table 5: Statistical Significance Tests**
Tests: Our System vs Each Baseline

**Tests:**
- Diebold-Mariano (statistic, p-value)
- Paired t-test (statistic, p-value)
- Wilcoxon (statistic, p-value)
- Conclusion

### **Table 6: Causal Analysis Metrics** ⭐
**YOUR UNIQUE CONTRIBUTION!**

**Metrics:**
- Top Causal Effects (by factor)
- Causal Effect Strengths
- Causal Feature Coverage
- Causal vs Correlation Performance
- DAG Stability
- Causal Attribution Accuracy

### **Table 7: Black-Litterman Comparison**
Compares: Our Causal-LSTM BL vs Standard BL vs Markowitz vs Risk Parity

**Metrics:**
- Sharpe Ratio
- Total Return
- Volatility
- Max Drawdown
- Turnover (if available)

---

## 🚀 **HOW TO GENERATE ALL TABLES**

### **Option 1: Quick Generation (from existing results)**
```bash
python run_generate_paper_tables.py
```
- Uses latest backtest results
- Generates all 7 tables
- Saves in CSV, LaTeX, Markdown

### **Option 2: Complete Run (run backtest + generate tables)**
```bash
python run_complete_research_comparison.py
```
- Runs backtest first
- Trains baseline models
- Generates all tables
- Complete comparison

### **Option 3: Custom Generation**
```python
from generate_research_paper_tables import ResearchPaperTableGenerator

generator = ResearchPaperTableGenerator()
tables = generator.generate_all_tables(backtest_file="path/to/your/results.json")
```

---

## 📊 **OUTPUT FORMATS**

Each table is saved in 3 formats:

1. **CSV** (`table_name_timestamp.csv`)
   - Excel-compatible
   - Easy to view/edit

2. **LaTeX** (`table_name_timestamp.tex`)
   - Ready for research paper
   - Copy-paste into LaTeX document

3. **Markdown** (`table_name_timestamp.md`)
   - Easy to read
   - Good for documentation

---

## ✅ **SUMMARY: What You Can Now Provide**

### **Metrics Count:**
- **Prediction Accuracy:** 12 metrics
- **Trading Performance:** 17 metrics
- **Risk Metrics:** 5 metrics
- **Portfolio Metrics:** 6 metrics
- **Statistical Tests:** 12 tests
- **Causal Metrics:** 6 metrics (unique!)
- **Regime-Specific:** 6 scenarios × 7 metrics = 42 metrics

### **Total: 100+ Metrics Available!**

### **Tables Generated:**
1. ✅ Prediction Accuracy Comparison
2. ✅ Trading Performance Comparison
3. ✅ Risk Metrics Comparison
4. ✅ Published Paper Comparison
5. ✅ Statistical Significance Tests
6. ✅ Causal Analysis Metrics (unique!)
7. ✅ Black-Litterman Comparison

---

## 🎓 **For Your Research Paper**

### **What You'll Have:**
- ✅ **7 comprehensive comparison tables**
- ✅ **100+ academic-standard metrics**
- ✅ **Statistical significance proof**
- ✅ **Regime-specific robustness**
- ✅ **Causal inference metrics (unique!)**
- ✅ **Published paper benchmarks**

### **Ready to Include:**
- Copy LaTeX tables directly into paper
- Use metrics in Results section
- Reference in Discussion section
- Support claims with statistical tests

---

**Status:** ✅ Complete! Run `python run_generate_paper_tables.py` to generate all tables.








