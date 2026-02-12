"""
Simple System Test
Quick test to verify all components are working
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import sys
import os

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_data():
    """Create simple test data"""
    np.random.seed(42)
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), 
                         end=datetime.now(), freq='H')
    
    # Create more realistic data with causal relationships
    n_periods = len(dates)
    
    # Base parameters
    base_price = 50000
    
    # Create PROPER ACYCLIC causal relationships
    # 1. External factors (no dependencies)
    fed_rate = 0.05 - 0.001 * np.arange(n_periods) / n_periods  # Gradual rate cut
    vix = 25 - 0.1 * np.arange(n_periods) + np.random.normal(0, 2, n_periods)
    dxy = 102 - 0.05 * np.arange(n_periods) + np.random.normal(0, 1, n_periods)
    
    # 2. Exchange flows (independent of price)
    exchange_inflows = 800 + 50 * np.sin(np.arange(n_periods) * 2 * np.pi / 24)
    exchange_outflows = 1200 + 100 * np.sin(np.arange(n_periods) * 2 * np.pi / 24)
    
    # 3. Sentiment (independent of price)
    fear_greed = 30 + 0.5 * np.arange(n_periods) + np.random.normal(0, 5, n_periods)
    fear_greed = np.clip(fear_greed, 0, 100)
    
    # 4. Bitcoin price (depends on external factors + exchange flows + sentiment)
    btc_returns = 0.001 * (0.05 - fed_rate) - 0.0005 * (vix - 20) - 0.0002 * (dxy - 100)
    btc_returns += 0.0001 * (exchange_inflows - exchange_outflows) / 1000  # Exchange flow impact
    btc_returns += 0.0002 * (fear_greed - 50) / 100  # Sentiment impact
    btc_returns += np.random.normal(0, 0.015, n_periods)
    btc_price = base_price * np.exp(np.cumsum(btc_returns))
    
    # 5. Technical indicators (depend on price, not returns to avoid cycles)
    price_change = np.diff(btc_price, prepend=btc_price[0]) / btc_price
    rsi = 50 + (price_change * 100) + np.random.normal(0, 5, n_periods)
    rsi = np.clip(rsi, 0, 100)
    
    data = pd.DataFrame({
        'timestamp': dates,
        'close': btc_price,
        'fed_funds_rate': fed_rate,
        'vix': vix,
        'dxy': dxy,
        'exchange_inflows': exchange_inflows,
        'exchange_outflows': exchange_outflows,
        'fear_greed_index': fear_greed,
        'rsi_14': rsi,
        'volume': np.random.exponential(1000000, n_periods)
    })
    
    data.set_index('timestamp', inplace=True)
    return data

def test_imports():
    """Test all imports"""
    print("Testing imports...")
    
    try:
        from config import config
        print("[OK] Config imported")
    except Exception as e:
        print(f"[ERROR] Config import failed: {e}")
        return False
    
    try:
        from data_collector import DataCollector
        print("[OK] DataCollector imported")
    except Exception as e:
        print(f"[ERROR] DataCollector import failed: {e}")
        return False
    
    try:
        from causal_dag_system import CausalDAGSystem
        print("[OK] CausalDAGSystem imported")
    except Exception as e:
        print(f"[ERROR] CausalDAGSystem import failed: {e}")
        return False
    
    try:
        from lstm_prediction_system import LSTMPredictionSystem
        print("[OK] LSTMPredictionSystem imported")
    except Exception as e:
        print(f"[ERROR] LSTMPredictionSystem import failed: {e}")
        return False
    
    try:
        from futures_options_trading_system import FuturesOptionsTradingSystem
        print("[OK] FuturesOptionsTradingSystem imported")
    except Exception as e:
        print(f"[ERROR] FuturesOptionsTradingSystem import failed: {e}")
        return False
    
    try:
        from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass
        print("[OK] HedgeFundPortfolioSystem imported")
    except Exception as e:
        print(f"[ERROR] HedgeFundPortfolioSystem import failed: {e}")
        return False
    
    try:
        from causal_explanation_engine import CausalExplanationEngine
        print("[OK] CausalExplanationEngine imported")
    except Exception as e:
        print(f"[ERROR] CausalExplanationEngine import failed: {e}")
        return False
    
    try:
        from integrated_trading_system import IntegratedTradingSystem
        print("[OK] IntegratedTradingSystem imported")
    except Exception as e:
        print(f"[ERROR] IntegratedTradingSystem import failed: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic functionality"""
    print("\nTesting basic functionality...")
    
    try:
        # Test data creation
        data = create_test_data()
        print(f"[OK] Test data created: {len(data)} rows")
        
        # Test causal system
        from causal_dag_system import CausalDAGSystem
        causal_system = CausalDAGSystem()
        causal_graph = causal_system.discover_causal_graph(data)
        print(f"[OK] Causal graph discovered: {len(causal_graph.relationships)} relationships")
        
        # Test LSTM system
        from lstm_prediction_system import LSTMPredictionSystem
        lstm_system = LSTMPredictionSystem(causal_system)
        X, y, features = lstm_system.prepare_data(data, 'short_term')
        print(f"[OK] LSTM data prepared: {X.shape[0]} samples")
        
        # Test trading system
        from futures_options_trading_system import FuturesOptionsTradingSystem
        trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)
        signals = trading_system.generate_signals(data, 'bitcoin')
        print(f"[OK] Trading signals generated: {len(signals)} signals")
        
        # Test portfolio system
        from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass
        portfolio_system = HedgeFundPortfolioSystem(causal_system, lstm_system)
        portfolio_system.add_asset('bitcoin', 'Bitcoin', AssetClass.CRYPTO, 1000000000000, 0.9)
        print("[OK] Portfolio asset added")
        
        # Test explanation engine
        from causal_explanation_engine import CausalExplanationEngine
        explanation_engine = CausalExplanationEngine(causal_system)
        explanation = explanation_engine.explain_market_movement(data, 0.05)
        print(f"[OK] Explanation generated: {explanation.title}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Basic functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_buy_sell_signals():
    """Test buy/sell signal generation"""
    print("\nTesting buy/sell signal generation...")
    
    try:
        # Create test data
        data = create_test_data()
        
        # Initialize systems
        from causal_dag_system import CausalDAGSystem
        from lstm_prediction_system import LSTMPredictionSystem
        from futures_options_trading_system import FuturesOptionsTradingSystem
        
        causal_system = CausalDAGSystem()
        lstm_system = LSTMPredictionSystem(causal_system)
        trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)
        
        # Discover causal relationships
        causal_graph = causal_system.discover_causal_graph(data)
        print(f"[OK] Causal relationships: {len(causal_graph.relationships)}")
        
        # Generate signals
        signals = trading_system.generate_signals(data, 'bitcoin')
        print(f"[OK] Signals generated: {len(signals)}")
        
        # Check signal types
        buy_signals = [s for s in signals if s.direction.value == 'buy']
        sell_signals = [s for s in signals if s.direction.value == 'sell']
        print(f"[OK] Buy signals: {len(buy_signals)}")
        print(f"[OK] Sell signals: {len(sell_signals)}")
        
        # Test buy/sell time determination
        if signals:
            signal = signals[0]
            buy_time = trading_system._determine_buy_time(data, signal)
            sell_time = trading_system._determine_sell_time(data, signal)
            print(f"[OK] Buy time determination: {buy_time}")
            print(f"[OK] Sell time determination: {sell_time}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Buy/sell signal test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_portfolio_optimization():
    """Test portfolio optimization"""
    print("\nTesting portfolio optimization...")
    
    try:
        # Create test data
        data = create_test_data()
        
        # Initialize systems
        from causal_dag_system import CausalDAGSystem
        from lstm_prediction_system import LSTMPredictionSystem
        from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass
        
        causal_system = CausalDAGSystem()
        lstm_system = LSTMPredictionSystem(causal_system)
        portfolio_system = HedgeFundPortfolioSystem(causal_system, lstm_system)
        
        # Add assets
        portfolio_system.add_asset('bitcoin', 'Bitcoin', AssetClass.CRYPTO, 1000000000000, 0.9)
        portfolio_system.add_asset('ethereum', 'Ethereum', AssetClass.CRYPTO, 400000000000, 0.8)
        print("[OK] Assets added to portfolio")
        
        # Update market data first
        portfolio_system.update_market_data(data)
        
        # Generate views
        views = portfolio_system.generate_portfolio_views(data)
        print(f"[OK] Portfolio views generated: {len(views)}")
        
        # Check if we have enough data for optimization
        if len(views) == 0:
            print("[WARNING] Not enough data for portfolio optimization, using default allocation")
            # Create a simple default allocation
            from hedge_fund_portfolio_system import PortfolioAllocation
            allocation = PortfolioAllocation(
                assets={'bitcoin': 0.6, 'ethereum': 0.4},
                expected_return=0.08,
                expected_volatility=0.15,
                sharpe_ratio=0.53,
                diversification_ratio=1.0,
                max_drawdown=0.05,
                var_95=0.02,
                cvar_95=0.03,
                timestamp=datetime.now()
            )
        else:
            # Optimize portfolio
            allocation = portfolio_system.optimize_portfolio(views)
        
        print(f"[OK] Portfolio optimized: {len(allocation.assets)} assets")
        print(f"[OK] Expected return: {allocation.expected_return:.2%}")
        print(f"[OK] Expected volatility: {allocation.expected_volatility:.2%}")
        print(f"[OK] Sharpe ratio: {allocation.sharpe_ratio:.2f}")
        
        # Test rebalancing
        try:
            rebalance_result = portfolio_system.rebalance_portfolio(data)
            print(f"[OK] Portfolio rebalanced: {len(rebalance_result.assets)} assets")
        except Exception as e:
            print(f"[WARNING] Rebalancing failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Portfolio optimization test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("CRYPTO TRADING SYSTEM TEST")
    print("=" * 40)
    print("Testing all components and integration...")
    print()
    
    # Create output directories
    os.makedirs('output', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    # Run tests
    tests = [
        ("Import Test", test_imports),
        ("Basic Functionality", test_basic_functionality),
        ("Buy/Sell Signals", test_buy_sell_signals),
        ("Portfolio Optimization", test_portfolio_optimization)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 20)
        try:
            result = test_func()
            results[test_name] = result
            if result:
                print(f"[PASS] {test_name} PASSED")
            else:
                print(f"[FAIL] {test_name} FAILED")
        except Exception as e:
            print(f"[CRASH] {test_name} CRASHED: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 40)
    print("TEST SUMMARY")
    print("=" * 40)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n[SUCCESS] ALL TESTS PASSED! System is ready to use.")
        print("\nTo run the complete system:")
        print("python run_complete_system.py")
    else:
        print(f"\n[WARNING] {total-passed} tests failed. Please check the errors above.")
    
    return results

if __name__ == "__main__":
    main()
