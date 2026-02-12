# Advanced Crypto Trading System

A sophisticated cryptocurrency trading and portfolio management system that integrates causal inference, deep learning predictions, and real-time market execution. The system consists of two main components:

1. **Futures Options Trading System** - High-frequency trading with causal-LSTM integration
2. **Hedge Fund Portfolio Optimization** - Institutional-grade portfolio management

## 🚀 Key Features

### Causal Analysis Engine
- **Dynamic Causal DAG Discovery** using multiple algorithms (PC, GES, LiNGAM, PGMPy)
- **Real-time Causal Relationship Updates** with regime change detection
- **Causal Feature Selection** for intelligent LSTM input selection
- **Multi-timeframe Causal Analysis** (1-hour, 4-hour, daily)

### LSTM Prediction System
- **Multi-timeframe LSTM Models** (short-term, medium-term, long-term)
- **Causal-Informed Feature Selection** using DAG insights
- **Ensemble Prediction System** with confidence scoring
- **Dynamic Model Updating** based on market conditions

### Futures Options Trading
- **Causal-LSTM Signal Generation** with convergence detection
- **Advanced Position Sizing** using modified Kelly criterion
- **Dynamic Risk Management** with causal breakpoint stop-losses
- **Multi-factor Exit Strategies** combining technical and causal analysis

### Hedge Fund Portfolio Optimization
- **Black-Litterman Model** with causal-LSTM active views
- **Risk Parity Allocation** with dynamic rebalancing
- **Multi-asset Causal Framework** across crypto ecosystem
- **Institutional-grade Risk Management** with VaR/CVaR

## 📁 System Architecture

```
crypto_trading_system/
├── config.py                          # Configuration management
├── data_collector.py                  # Multi-source data collection
├── causal_dag_system.py              # Causal discovery and management
├── lstm_prediction_system.py         # LSTM prediction models
├── futures_options_trading_system.py # Trading execution system
├── hedge_fund_portfolio_system.py    # Portfolio optimization
├── integrated_trading_system.py      # Main integration system
├── run_complete_demo.py              # Comprehensive demo script
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- 8GB+ RAM recommended
- GPU support for LSTM training (optional)

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd crypto_trading_system
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure API keys** (optional)
```bash
# Copy template and add your API keys
cp env_template.txt .env

# Edit .env with your API keys:
# COINGECKO_API_KEY=your_key_here
# FRED_API_KEY=your_key_here
# BINANCE_API_KEY=your_key_here
# etc.
```

4. **Run the demo**
```bash
python run_complete_demo.py
```

## 🔧 Configuration

The system is highly configurable through `config.py`. Key parameters:

### Causal Analysis
```python
causal_config = {
    'significance_level': 0.01,      # Statistical significance threshold
    'max_lag': 5,                    # Maximum causal lag
    'min_causal_strength': 0.1       # Minimum causal relationship strength
}
```

### LSTM Models
```python
lstm_config = {
    'short_term_lookback': 168,      # 1 week of hourly data
    'medium_term_lookback': 168,     # 4 weeks of 4-hour data
    'long_term_lookback': 90,        # 3 months of daily data
    'batch_size': 32,
    'epochs': 100,
    'learning_rate': 0.001
}
```

### Trading Parameters
```python
trading_config = {
    'max_position_size': 0.1,        # 10% max position
    'stop_loss_pct': 0.02,           # 2% stop loss
    'take_profit_pct': 0.06,         # 6% take profit
    'kelly_fraction': 0.25,          # Kelly criterion fraction
    'min_confidence': 0.6            # Minimum signal confidence
}
```

## 📊 Usage Examples

### Basic Trading Session
```python
from integrated_trading_system import IntegratedTradingSystem

# Initialize system
system = IntegratedTradingSystem()
system.initialize_system()

# Run trading session
session = system.run_trading_session('bitcoin')
print(f"Executed {session.trades_executed} trades")
```

### Portfolio Optimization
```python
from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass

# Initialize portfolio system
portfolio = HedgeFundPortfolioSystem(causal_system, lstm_system)

# Add assets
portfolio.add_asset('bitcoin', 'Bitcoin', AssetClass.CRYPTO, 1000000000000, 0.9)

# Optimize portfolio
allocation = portfolio.optimize_portfolio(views)
print(f"Expected return: {allocation.expected_return:.2%}")
```

### Causal Analysis
```python
from causal_dag_system import CausalDAGSystem

# Initialize causal system
causal_system = CausalDAGSystem()

# Discover causal relationships
graph = causal_system.discover_causal_graph(data)

# Get causal features for LSTM
features = causal_system.get_causal_features('bitcoin')
```

## 🔍 System Components

### 1. Data Collection (`data_collector.py`)
- **Multi-source Integration**: CoinGecko, FRED, Yahoo Finance, CCXT
- **Real-time Updates**: Automated data refresh with quality validation
- **Feature Engineering**: Technical indicators, sentiment analysis
- **Data Storage**: SQLite database with efficient querying

### 2. Causal Discovery (`causal_dag_system.py`)
- **Algorithm Suite**: PC, GES, LiNGAM, PGMPy implementations
- **Consensus Building**: Multi-algorithm relationship validation
- **Dynamic Updates**: Real-time causal graph evolution
- **Regime Detection**: Automatic model rebuilding on regime changes

### 3. LSTM Prediction (`lstm_prediction_system.py`)
- **Multi-timeframe Models**: Short (1h), Medium (4h), Long (1d) term
- **Causal Integration**: DAG-informed feature selection
- **Ensemble Methods**: Multiple model prediction combination
- **Confidence Scoring**: Uncertainty quantification for risk management

### 4. Trading Execution (`futures_options_trading_system.py`)
- **Signal Generation**: Causal-LSTM convergence detection
- **Position Sizing**: Kelly criterion with causal constraints
- **Risk Management**: Dynamic stop-losses based on causal breakpoints
- **Performance Tracking**: Comprehensive trade analysis and reporting

### 5. Portfolio Optimization (`hedge_fund_portfolio_system.py`)
- **Black-Litterman Model**: Causal-LSTM active views integration
- **Risk Parity**: Equal risk contribution allocation
- **Multi-asset Framework**: Cross-asset causal relationships
- **Institutional Features**: VaR, CVaR, drawdown management

## 📈 Performance Metrics

### Trading System Metrics
- **Signal Accuracy**: Percentage of correct directional predictions
- **Sharpe Ratio**: Risk-adjusted returns
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Gross profit / Gross loss

### Portfolio System Metrics
- **Expected Return**: Mean portfolio return
- **Expected Volatility**: Portfolio risk measure
- **Diversification Ratio**: Risk diversification effectiveness
- **VaR/CVaR**: Value at Risk and Conditional VaR
- **Information Ratio**: Active return per unit of active risk

## 🔧 Advanced Features

### Causal-LSTM Integration
The system's core innovation is the integration of causal analysis with LSTM predictions:

1. **Causal Feature Selection**: DAG identifies truly influential variables
2. **LSTM Prediction**: Deep learning quantifies timing and magnitude
3. **Causal Validation**: Predictions validated against causal relationships
4. **Feedback Loop**: Market outcomes refine causal understanding

### Dynamic Risk Management
- **Causal Breakpoints**: Stop-losses based on causal relationship invalidation
- **Regime Adaptation**: Automatic model updates on market regime changes
- **Multi-layer Protection**: Position sizing, stop-losses, and portfolio limits

### Real-time Adaptation
- **Continuous Learning**: Models update with new market data
- **Regime Detection**: Automatic system reconfiguration
- **Performance Monitoring**: Real-time system health tracking

## 🚨 Risk Warnings

⚠️ **Important Disclaimers**:
- This system is for educational and research purposes
- Past performance does not guarantee future results
- Cryptocurrency trading involves substantial risk
- Never trade with money you cannot afford to lose
- Always test thoroughly before live trading

## 📚 Documentation

### API Reference
- `config.py`: Configuration parameters and settings
- `data_collector.py`: Data collection and preprocessing
- `causal_dag_system.py`: Causal discovery algorithms
- `lstm_prediction_system.py`: LSTM model implementation
- `futures_options_trading_system.py`: Trading execution logic
- `hedge_fund_portfolio_system.py`: Portfolio optimization
- `integrated_trading_system.py`: Main system integration

### Tutorials
- `run_complete_demo.py`: Comprehensive system demonstration
- `output/`: Generated reports and visualizations
- `logs/`: Detailed system logs and debugging information

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Causal discovery algorithms from various research papers
- LSTM implementations based on TensorFlow/Keras
- Portfolio optimization inspired by modern portfolio theory
- Data sources: CoinGecko, FRED, Yahoo Finance

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Check the logs in the `logs/` directory
- Review the demo script for usage examples

---

**Disclaimer**: This software is for educational purposes only. Trading cryptocurrencies involves substantial risk and may not be suitable for all investors. Past performance is not indicative of future results.