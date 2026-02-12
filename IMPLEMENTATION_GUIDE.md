# Implementation Guide - Crypto Trading System

## 🎯 System Overview

This system integrates:
- **Causal DAG Discovery** - Finds causal relationships in data
- **LSTM Predictions** - Multi-timeframe price forecasting  
- **Trading Signals** - Buy/sell recommendations with timing
- **Portfolio Optimization** - Asset allocation strategies

---

## 🚀 Quick Start Implementation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Verify System Components

Test that all components are working:

```bash
python test_system.py
```

This will check:
- ✅ Data collection
- ✅ Causal DAG system
- ✅ LSTM predictions
- ✅ Trading signal generation

### Step 3: Run the Complete System

**Option A: Full System (Recommended)**
```bash
python run_complete_system.py
```

This runs:
1. Data collection from free APIs
2. Causal relationship discovery
3. LSTM price predictions
4. Trading signal generation
5. Portfolio optimization
6. Comprehensive report generation

**Option B: Demo System**
```bash
python run_complete_demo.py
```

Shows each component working step-by-step.

**Option C: Main Entry Point**
```bash
python main.py
```

Interactive menu with all features.

---

## 📊 What the System Does

### 1. Data Collection
- Fetches real-time price data (Yahoo Finance)
- Gets on-chain metrics (Blockchain.com, CoinMetrics - FREE)
- Retrieves sentiment data (Fear & Greed Index)
- **Falls back to synthetic data** if APIs fail

### 2. Causal Analysis
- Discovers causal relationships between variables
- Uses multiple algorithms (PC, GES, LiNGAM)
- Identifies which factors drive price movements
- Updates relationships dynamically

### 3. Price Prediction
- LSTM models for 1-hour, 4-hour, and 1-day horizons
- Uses causal features from DAG discovery
- Provides confidence scores
- Ensemble predictions

### 4. Trading Signals
- Generates buy/sell signals
- Calculates optimal entry/exit prices
- Determines position sizes (Kelly criterion)
- Sets stop-loss and take-profit levels
- Provides timing recommendations

### 5. Portfolio Optimization
- Black-Litterman model for asset allocation
- Risk parity strategies
- Multi-asset causal framework
- Dynamic rebalancing recommendations

---

## 🔧 Configuration

### Basic Configuration

Edit `config.py` or create a `.env` file:

```python
# .env file (optional)
COINGECKO_API_KEY=your_key
FRED_API_KEY=your_key
NEWSAPI_KEY=your_key
```

**Note:** System works with FREE APIs by default. API keys are optional.

### Symbols to Trade

Default symbols: `['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']`

To change, edit in:
- `run_complete_system.py` (line 56)
- `integrated_trading_system.py` (line 72)
- Or pass as parameter to system functions

### Data Lookback Period

Default: 30 days

Change in:
- `run_complete_system.py` (line 57)
- `integrated_trading_system.py` (line 71)

---

## 📁 Output Files

The system generates output in:

### `output/` directory
- `complete_system_report.txt` - Full system report
- `trading_signals.json` - Generated signals
- `portfolio_allocation.json` - Portfolio recommendations
- `causal_relationships.json` - Discovered causal relationships

### `models/` directory
- Trained LSTM models (saved automatically)
- Model checkpoints

### `logs/` directory
- System logs
- Error logs

---

## 🔍 Understanding the Results

### Trading Signals Format

```json
{
  "symbol": "BTC",
  "direction": "long",
  "entry_price": 45000.00,
  "confidence": 0.75,
  "stop_loss": 44000.00,
  "take_profit": 46000.00,
  "position_size": 0.1,
  "time_horizon": "1h"
}
```

### Prediction Format

```json
{
  "symbol": "BTC",
  "current_price": 45000.00,
  "predicted_price_1h": 45150.00,
  "predicted_price_4h": 45300.00,
  "predicted_price_1d": 45600.00,
  "confidence_1h": 0.72,
  "confidence_4h": 0.68,
  "confidence_1d": 0.65
}
```

---

## 🐛 Troubleshooting

### Common Issues

**1. Import Errors**
```bash
# If you see import errors, install missing packages:
pip install pandas numpy scikit-learn tensorflow yfinance requests
```

**2. API Rate Limits**
- System automatically falls back to synthetic data
- You'll see warnings in logs
- Results will still be generated

**3. LSTM Training Takes Too Long**
- Models train on first run
- Subsequent runs use cached models
- Reduce `data_lookback_days` for faster training

**4. Out of Memory**
- Reduce number of symbols
- Reduce `data_lookback_days`
- Close other applications

---

## 📝 Custom Implementation

### Using Components Separately

```python
from causal_dag_system import CausalDAGSystem
from lstm_prediction_system import LSTMPredictionSystem
from futures_options_trading_system import FuturesOptionsTradingSystem
import pandas as pd

# 1. Initialize systems
causal_system = CausalDAGSystem()
lstm_system = LSTMPredictionSystem(causal_system)
trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)

# 2. Load your data
data = pd.read_csv('your_data.csv')

# 3. Discover causal relationships
causal_graph = causal_system.discover_causal_graph(data)

# 4. Generate predictions
predictions = lstm_system.predict_ensemble(data)

# 5. Generate trading signals
signals = trading_system.generate_trading_signals(data, symbol='BTC')

# 6. Use the signals
for signal in signals:
    print(f"Action: {signal.direction}")
    print(f"Entry: ${signal.entry_price}")
    print(f"Stop Loss: ${signal.stop_loss}")
    print(f"Take Profit: ${signal.take_profit}")
```

---

## 🎓 Next Steps

1. **Start Simple**: Run `python run_complete_demo.py` to see it in action
2. **Check Results**: Look in `output/` directory for generated reports
3. **Customize**: Edit symbols, timeframes, or parameters in config
4. **Integrate**: Use the components in your own trading scripts
5. **Monitor**: Check logs in `logs/` for system status

---

## 📚 Additional Resources

- `README.md` - Full system documentation
- `QUICK_START.md` - Quick start guide
- `SYSTEM_INTEGRATION_GUIDE.md` - Integration details
- `EXECUTION_COMMANDS.md` - Command reference

---

## ⚠️ Important Notes

1. **Not Financial Advice**: This is for educational/research purposes
2. **Paper Trading First**: Test with small amounts or paper trading
3. **API Limits**: Free APIs have rate limits; system handles gracefully
4. **Synthetic Data**: System uses synthetic data as fallback if APIs fail
5. **Backtesting**: Use `run_backtest.py` to test strategies on historical data

---

## ✅ System Checklist

Before running, ensure:
- [ ] Python 3.8+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] At least 8GB RAM available
- [ ] Internet connection (for API data)
- [ ] `output/`, `models/`, `logs/` directories exist (created automatically)

Ready to go? Run:
```bash
python run_complete_system.py
```

