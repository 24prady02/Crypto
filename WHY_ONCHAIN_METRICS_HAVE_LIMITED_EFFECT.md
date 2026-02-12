# Why Onchain Metrics Have Limited Effect on Predictions

## Summary of Results

### Historical Backtest Performance (BTC)
- **1 Hour Horizon**: 48.40% direction accuracy, 0.37% mean error
- **4 Hour Horizon**: 53.18% direction accuracy, 0.60% mean error  
- **24 Hour Horizon**: 58.78% direction accuracy, 1.39% mean error

### Current Prediction Feature Contributions (BTC)
- **Price Features**: Close (+130.38%), High (-120.92%) = **~250% combined**
- **Technical Indicators**: ma_20 (-8.01%), bb_upper (+1.66%)
- **Onchain Metrics**: hash_rate_cm (+2.64%), transaction_count (-2.21%), hash_rate (+0.54%), price_usd (+2.07%) = **~3% combined**

## Why Onchain Metrics Have Limited Predictive Power

### 1. **Temporal Mismatch**
- **Onchain metrics update**: Daily frequency (e.g., hash rate, difficulty changes happen over days/weeks)
- **Predictions target**: Hourly horizons (1h, 4h, 24h)
- **Result**: Daily/weekly metrics can't capture hourly price movements driven by short-term trading activity

### 2. **Low Variance Relative to Price**
- **Algorithm limitation**: PC algorithm (line 198-203 in `causal_dag_system.py`) selects top 15 variables by variance for speed
- **Onchain metrics**: Change slowly (e.g., Bitcoin difficulty adjusts every ~2 weeks)
- **Price features**: Change every minute/hour with high variance
- **Result**: Onchain metrics get filtered out in variance-based selection

### 3. **Dominance of Price Autocorrelation**
- **The Problem**: Price features (Close, High, Open, Low) have extremely high correlation with future price
- **Combined effect**: ~250% impact from just Close and High (dominated by autocorrelation)
- **Onchain effect**: Only 3% total impact across all onchain metrics
- **Result**: Price autocorrelation overwhelms any onchain signal

### 4. **Bayesian Ridge Regression Limitation**
- **Method**: Bayesian Ridge assumes linear relationships
- **Reality**: Onchain metrics likely have **non-linear** or **time-delayed** effects
  - Example: High hash rate might indicate long-term bullishness, but not predict next hour's price
  - Example: Transaction count might correlate with adoption trend, but has noise from day-of-week effects
- **Result**: Linear model can't capture complex onchain relationships

### 5. **Weak Causal Structure at Short Horizons**
- **Onchain → Price causation**: Exists at weekly/monthly scale (e.g., adoption drives long-term demand)
- **Short-term horizons**: Dominated by speculation, market making, order flow
- **Result**: True causal relationships are too slow to matter for hourly predictions

### 6. **Data Quality Issues**
- **Historical onchain data**: Forward-filled daily values to hourly frequency
- **This creates**: Flat periods where same value repeated for 24 hours
- **Result**: Artificially low variance and weak signal strength

### 7. **Limited Sample Size**
- **Historical data**: 60 days (~1,400 hourly data points)
- **Complex models need**: Much more data to learn non-linear relationships
- **Result**: Model falls back to simple linear price-based predictions

## Evidence of Model Weakness

### Direction Accuracy Analysis
- **1h predictions**: 48.40% (basically coin flip, slightly worse than random)
- **4h predictions**: 53.18% (minimal edge)
- **24h predictions**: 58.78% (moderate edge, still not strong)

A good predictive model should achieve **>60%** direction accuracy consistently. Current results suggest:
- **Model is essentially**: Predicting recent price trend continuation
- **Onchain metrics**: Not adding meaningful signal
- **Best case**: Onchain provides ~3% marginal improvement, but this is within noise level

### Overfitting to Price
The huge combined impact of Close (+130%) and High (-120%) suggests the model is:
- **Overfitting to**: Minute-to-minute price movements
- **Learning**: Price momentum and mean reversion patterns
- **Missing**: Fundamental onchain drivers that take days/weeks to affect price

## What Would Actually Help

### For Short-Term Predictions (1-24h):
1. **Order book data**: Best predictor of immediate price movements
2. **Volume patterns**: Intraday trading volume changes
3. **Sentiment data**: Social media/news sentiment for short-term price impact
4. **Market microstructure**: Spread, depth, large trade detection

### For Onchain Metrics to Matter:
1. **Longer horizons**: Weekly/monthly predictions where fundamentals dominate
2. **Better metrics**: 
   - Exchange flows (whale movements)
   - Miner behavior (accumulation vs selling)
   - Institutional adoption signals
3. **Non-linear models**: Neural networks that can capture complex relationships
4. **More data**: Years of historical data to learn long-term patterns

## Conclusion

**Onchain metrics ARE included in the model**, but they have **minimal predictive power** for hourly predictions because:
1. They operate on daily/weekly timescales
2. Price autocorrelation dominates short-term movements  
3. Linear models can't capture their complex relationships
4. 60 days of data isn't enough for deep learning

The model is working as designed - it's including all available data, building causal DAGs, and making predictions. **The problem is that onchain fundamentals simply don't predict next hour's price** - they predict next month's trend.

