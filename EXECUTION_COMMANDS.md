# 🚀 Crypto Trading System - Execution Commands

## 📋 **Quick Start Commands**

### 1. **Install Dependencies**
```bash
python install_dependencies.py
```
This will install all missing packages including:
- `cvxpy` (portfolio optimization)
- `pgmpy` (causal discovery)
- `causalml` (superior causal inference)
- `lingam` (linear non-Gaussian causal discovery)
- `causal-learn` (causal discovery algorithms)

### 2. **Test System Components**
```bash
python test_system.py
```
This will test all components and show you what's working.

### 3. **Run Complete System**
```bash
python run_complete_system.py
```
This runs both trading systems together with full integration.

### 4. **Run Individual Demos**
```bash
python run_complete_demo.py
```
This demonstrates each component separately.

## 🔧 **System 1: Futures Options Trading**

### **Purpose**: Determines buy/sell rates and timing for individual crypto assets

### **Key Features**:
- ✅ **Causal-LSTM Signal Generation**: Combines causal analysis with LSTM predictions
- ✅ **Buy/Sell Time Determination**: Precise entry and exit timing
- ✅ **Position Sizing**: Kelly criterion with causal risk constraints
- ✅ **Risk Management**: Dynamic stop-loss and take-profit levels
- ✅ **Explanation Generation**: Hedge fund manager-style explanations

### **What it does**:
1. **Discovers causal relationships** affecting crypto prices
2. **Generates LSTM predictions** across multiple timeframes
3. **Creates trading signals** with buy/sell timing
4. **Calculates position sizes** using Kelly criterion
5. **Manages risk** with dynamic stop-losses
6. **Generates explanations** for each trade decision

## 🏦 **System 2: Hedge Fund Portfolio Optimization**

### **Purpose**: Dynamic portfolio allocation across multiple crypto assets

### **Key Features**:
- ✅ **Multi-Asset Causal Framework**: Models relationships across crypto assets
- ✅ **Black-Litterman Model**: Combines market equilibrium with active views
- ✅ **Risk Parity Allocation**: Ensures balanced risk distribution
- ✅ **Dynamic Rebalancing**: Adapts to changing market conditions
- ✅ **VaR/CVaR Risk Management**: Advanced risk metrics

### **What it does**:
1. **Models causal relationships** across multiple crypto assets
2. **Generates portfolio views** from causal-LSTM analysis
3. **Optimizes allocation** using Black-Litterman model
4. **Rebalances dynamically** based on market changes
5. **Manages risk** with VaR/CVaR metrics
6. **Provides explanations** for allocation decisions

## 🧠 **Causal Analysis Integration**

### **Superior CausalML Library**:
- ✅ **Treatment Effect Estimation**: Advanced causal inference
- ✅ **Propensity Score Matching**: Better causal identification
- ✅ **Uplift Modeling**: Quantifies causal impact
- ✅ **Meta-Learning**: Combines multiple causal estimators

### **Multi-Algorithm Consensus**:
- ✅ **PC Algorithm**: Constraint-based discovery
- ✅ **GES Algorithm**: Score-based discovery
- ✅ **LiNGAM**: Linear non-Gaussian discovery
- ✅ **CausalML**: Treatment effect estimation
- ✅ **Consensus Building**: Multiple algorithms vote

## 🤖 **LSTM Prediction System**

### **Multi-Timeframe Predictions**:
- ✅ **Short-term**: Minute-by-minute momentum
- ✅ **Medium-term**: Hourly swing patterns
- ✅ **Long-term**: Daily trend changes

### **Causal-Informed Features**:
- ✅ **Causal Feature Selection**: Only uses causally relevant features
- ✅ **Dynamic Weighting**: Causal strength influences LSTM weights
- ✅ **Feedback Loop**: LSTM predictions validate causal relationships

## 📊 **Expected Outputs**

### **System 1 Outputs**:
```
Trading Session Results:
- Signals Generated: 15
- Trades Executed: 8
- Trades Closed: 5
- Portfolio P&L: $2,450.00
- Win Rate: 62.5%
- Sharpe Ratio: 1.85
```

### **System 2 Outputs**:
```
Portfolio Allocation:
- bitcoin: 45.2%
- ethereum: 28.7%
- binancecoin: 12.1%
- cardano: 8.3%
- solana: 5.7%

Expected Return: 12.4%
Expected Volatility: 18.2%
Sharpe Ratio: 0.68
Diversification Ratio: 1.24
```

## 🔍 **Troubleshooting Commands**

### **If you get import errors**:
```bash
pip install -r requirements.txt
```

### **If you get missing module errors**:
```bash
python install_dependencies.py
```

### **If you want to test individual components**:
```bash
python system_integration_checker.py
```

### **If you want to see detailed logs**:
```bash
python run_complete_system.py > output.log 2>&1
```

## 📁 **Output Files Generated**

After running the system, you'll find:

- `output/causal_graph_demo.png` - Causal relationship visualization
- `output/complete_system_report.txt` - Comprehensive system report
- `output/session_*.json` - Individual trading session results
- `logs/complete_system.log` - Detailed system logs
- `models/` - Trained LSTM and BERT models

## 🎯 **Key Innovations**

### **1. Causal-LSTM Integration**
- **Causal-Informed Feature Selection (CIFS)**: LSTM features selected by causal importance
- **Causal-LSTM Feedback Loop (CLFL)**: LSTM predictions validate causal relationships
- **Dynamic Causal Weighting (DCW)**: Causal strength influences LSTM weights

### **2. BERT-Based Explanation Generation**
- **Neural Language Generation**: BERT trained on hedge fund explanations
- **Causal-Deterministic Integration**: Causal structure + probabilistic language
- **No Templates**: Pure neural generation from training data

### **3. Multi-Algorithm Causal Consensus**
- **Multiple Algorithms**: PC, GES, LiNGAM, CausalML
- **Consensus Building**: Algorithms vote on relationships
- **Dynamic Weighting**: Recent performance influences weights

## 🚨 **Common Issues & Solutions**

### **Issue 1: Missing Dependencies**
```bash
# Solution:
python install_dependencies.py
```

### **Issue 2: Import Errors**
```bash
# Solution:
pip install -r requirements.txt
```

### **Issue 3: Memory Issues**
```bash
# Solution: Reduce data size in config.py
DATA_LOOKBACK_DAYS = 7  # Instead of 30
```

### **Issue 4: No Causal Relationships Found**
```bash
# Solution: Check data quality and increase sample size
# The system needs at least 100 data points for reliable causal discovery
```

## 🎉 **Success Indicators**

When everything is working correctly, you should see:

1. ✅ **All imports successful**
2. ✅ **Causal relationships discovered** (at least 3-5 relationships)
3. ✅ **LSTM models trained** (short, medium, long-term)
4. ✅ **Trading signals generated** (buy/sell signals with timing)
5. ✅ **Portfolio optimized** (allocation across multiple assets)
6. ✅ **Explanations generated** (hedge fund manager-style explanations)

## 📞 **Next Steps**

1. **Run the installation**: `python install_dependencies.py`
2. **Test the system**: `python test_system.py`
3. **Run complete system**: `python run_complete_system.py`
4. **Check outputs**: Look in the `output/` directory
5. **Customize**: Modify parameters in `config.py`

The system is now fully integrated and ready to use! 🚀







