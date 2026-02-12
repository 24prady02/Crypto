# 🎯 Causal Trading System

A complete trading system that uses **causal analysis** with **real onchain data** to generate trading signals with:

- ✅ **Buy Time & Price**
- ✅ **Sell Time & Price**
- ✅ **Stop Loss**
- ✅ **Expected Return**
- ✅ **Confidence Score**

## 🚀 Features

1. **100% Real Data**: Uses FREE APIs (CoinMetrics, Blockchain.com, Yahoo Finance)
2. **Causal Analysis**: Identifies predictive relationships between onchain metrics and price
3. **Trading Signals**: Generates actionable buy/sell signals with exact timing and prices
4. **Stop Loss**: Automatically calculates stop loss based on volatility and confidence

## 📊 How It Works

1. **Data Collection**: Fetches real onchain data and price data
2. **Causal Analysis**: Runs Double Machine Learning (DML) to find causal relationships
3. **Prediction**: Uses causal effects to predict future returns
4. **Signal Generation**: Creates trading signals when predictions are confident enough

## 🛠️ Usage

### Quick Start

```python
from causal_trading_system import CausalTradingSystem

# Initialize system
system = CausalTradingSystem(symbol='BTC-USD', lookback_days=365)

# Fetch data
system.fetch_all_data()

# Run causal analysis
system.analyze_causal_relationships()

# Generate trading signals
signals = system.generate_trading_signals(min_confidence=0.6)

# Print results
print(system.get_signals_summary(signals))
```

### Run Test Script

```bash
python test_causal_trading.py
```

This will:
1. Fetch real data from free APIs
2. Run causal analysis
3. Generate trading signals
4. Save results to `trading_signals.csv`

## 📋 Output Format

Each trading signal contains:

```python
TradingSignal(
    symbol='BTC-USD',
    action='BUY',  # or 'SELL'
    buy_time=datetime(2024, 1, 15, 10, 30, 0),
    buy_rate=42500.00,
    sell_time=datetime(2024, 1, 20, 10, 30, 0),
    sell_rate=44500.00,
    stop_loss=41000.00,
    confidence=0.75,
    expected_return=0.047,  # 4.7%
    time_horizon_days=5,
    causal_factors=['exchange_netflow', 'mvrvt_ratio', 'hash_rate']
)
```

## 📈 Data Sources

All data comes from **FREE APIs**:

| Data Type | Source | Metrics |
|-----------|--------|---------|
| **Onchain** | CoinMetrics (FREE) | Exchange flows, MVRV, active addresses, realized cap |
| **Onchain** | Blockchain.com (FREE) | Hash rate, difficulty |
| **Price** | Yahoo Finance (FREE) | OHLCV data |
| **Calculated** | System | SOPR, volatility, returns |

## 🔍 Causal Analysis

The system analyzes causal relationships such as:

- **Exchange flows** → Price movement
- **MVRV ratio** → Valuation signals
- **Hash rate** → Network security → Price
- **Active addresses** → Adoption → Returns

Only **significant** causal relationships are used for predictions.

## ⚙️ Configuration

### Parameters

- `symbol`: Trading pair (e.g., 'BTC-USD', 'ETH-USD')
- `lookback_days`: How much historical data to use (default: 365)
- `min_confidence`: Minimum confidence threshold for signals (default: 0.6)

### Stop Loss Calculation

Stop loss is calculated as:
```
stop_loss = buy_rate * (1 - volatility * 2.0 * (1 - confidence))
```

This means:
- Higher volatility → Wider stop loss
- Lower confidence → Wider stop loss
- Protects against false signals

## 📊 Example Output

```
============================================================
TRADING SIGNALS SUMMARY - BTC-USD
============================================================

Signal #1: BUY
  Buy Time:  2024-01-15 10:30:00
  Buy Rate:   $42,500.00
  Sell Time:  2024-01-20 10:30:00
  Sell Rate:   $44,500.00
  Stop Loss:   $41,000.00
  Expected Return: 4.70%
  Confidence: 75.00%
  Time Horizon: 5 days
  Causal Factors: exchange_netflow, mvrvt_ratio, hash_rate
```

## 🔧 Requirements

```bash
pip install pandas numpy scikit-learn yfinance econml
```

## ⚠️ Important Notes

1. **Real Data Only**: System uses ONLY real data from free APIs - no synthetic data
2. **No Guarantees**: Trading signals are predictions, not guarantees
3. **Risk Management**: Always use stop loss and risk management
4. **Backtesting**: Test strategies before using real money

## 🎯 What Makes This Different?

1. **Causal Analysis**: Not just correlation - identifies actual cause-effect relationships
2. **Real Data**: Uses actual onchain metrics, not approximations
3. **Actionable**: Provides exact entry/exit prices and times
4. **Transparent**: Shows which factors drive each signal

## 📝 File Structure

- `causal_trading_system.py` - Main trading system
- `test_causal_trading.py` - Test script
- `free_onchain_data.py` - Real onchain data fetcher
- `causal_analysis.py` - Causal analysis engine
- `trading_signals.csv` - Output file with signals

## 🚨 Risk Warning

This is a trading tool for educational purposes. Always:
- Use proper risk management
- Test thoroughly before live trading
- Never invest more than you can afford to lose
- Understand that past performance ≠ future results

---

**Created with**: Real onchain data + Causal analysis + FREE APIs




