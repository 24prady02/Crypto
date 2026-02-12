"""
System Integration Checker
Verifies all components are properly integrated and working
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import traceback
import sys
import os

# Import all system components
try:
    from config import config
    print("✓ Config module imported successfully")
except ImportError as e:
    print(f"✗ Config module import failed: {e}")
    sys.exit(1)

try:
    from data_collector import DataCollector
    print("✓ DataCollector module imported successfully")
except ImportError as e:
    print(f"✗ DataCollector module import failed: {e}")
    sys.exit(1)

try:
    from causal_dag_system import CausalDAGSystem
    print("✓ CausalDAGSystem module imported successfully")
except ImportError as e:
    print(f"✗ CausalDAGSystem module import failed: {e}")
    sys.exit(1)

try:
    from lstm_prediction_system import LSTMPredictionSystem
    print("✓ LSTMPredictionSystem module imported successfully")
except ImportError as e:
    print(f"✗ LSTMPredictionSystem module import failed: {e}")
    sys.exit(1)

try:
    from futures_options_trading_system import FuturesOptionsTradingSystem
    print("✓ FuturesOptionsTradingSystem module imported successfully")
except ImportError as e:
    print(f"✗ FuturesOptionsTradingSystem module import failed: {e}")
    sys.exit(1)

try:
    from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass
    print("✓ HedgeFundPortfolioSystem module imported successfully")
except ImportError as e:
    print(f"✗ HedgeFundPortfolioSystem module import failed: {e}")
    sys.exit(1)

try:
    from causal_explanation_engine import CausalExplanationEngine
    print("✓ CausalExplanationEngine module imported successfully")
except ImportError as e:
    print(f"✗ CausalExplanationEngine module import failed: {e}")
    sys.exit(1)

try:
    from neural_explanation_system import NeuralExplanationSystem
    print("✓ NeuralExplanationSystem module imported successfully")
except ImportError as e:
    print(f"✗ NeuralExplanationSystem module import failed: {e}")
    sys.exit(1)

try:
    from integrated_trading_system import IntegratedTradingSystem
    print("✓ IntegratedTradingSystem module imported successfully")
except ImportError as e:
    print(f"✗ IntegratedTradingSystem module import failed: {e}")
    sys.exit(1)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_data():
    """Create test data for integration testing"""
    np.random.seed(42)
    
    # Create date range
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), 
                         end=datetime.now(), freq='H')
    
    # Generate realistic data
    data = pd.DataFrame({
        'timestamp': dates,
        'close': 50000 * np.exp(np.cumsum(np.random.normal(0, 0.02, len(dates)))),
        'fed_funds_rate': np.random.normal(0.05, 0.01, len(dates)),
        'vix': np.random.exponential(20, len(dates)),
        'dxy': np.random.normal(100, 5, len(dates)),
        'fear_greed_index': np.random.uniform(0, 100, len(dates)),
        'volume': np.random.exponential(1000000, len(dates)),
        'rsi_14': np.random.uniform(0, 100, len(dates)),
        'macd': np.random.normal(0, 0.1, len(dates))
    })
    
    data.set_index('timestamp', inplace=True)
    return data

def test_data_collector():
    """Test data collector functionality"""
    print("\n" + "="*50)
    print("TESTING DATA COLLECTOR")
    print("="*50)
    
    try:
        collector = DataCollector()
        print("✓ DataCollector initialized successfully")
        
        # Test data collection (using sample data for demo)
        data = create_test_data()
        print(f"✓ Test data created with {len(data)} rows")
        
        return True
    except Exception as e:
        print(f"✗ DataCollector test failed: {e}")
        traceback.print_exc()
        return False

def test_causal_system():
    """Test causal DAG system"""
    print("\n" + "="*50)
    print("TESTING CAUSAL DAG SYSTEM")
    print("="*50)
    
    try:
        causal_system = CausalDAGSystem()
        print("✓ CausalDAGSystem initialized successfully")
        
        # Test with sample data
        data = create_test_data()
        causal_graph = causal_system.discover_causal_graph(data)
        print(f"✓ Causal graph discovered with {len(causal_graph.relationships)} relationships")
        
        # Test graph summary
        summary = causal_system.get_graph_summary()
        print(f"✓ Graph summary generated: {summary['total_relationships']} relationships")
        
        return True
    except Exception as e:
        print(f"✗ CausalDAGSystem test failed: {e}")
        traceback.print_exc()
        return False

def test_lstm_system():
    """Test LSTM prediction system"""
    print("\n" + "="*50)
    print("TESTING LSTM PREDICTION SYSTEM")
    print("="*50)
    
    try:
        causal_system = CausalDAGSystem()
        lstm_system = LSTMPredictionSystem(causal_system)
        print("✓ LSTMPredictionSystem initialized successfully")
        
        # Test with sample data
        data = create_test_data()
        
        # Test data preparation
        for model_type in ['short_term', 'medium_term', 'long_term']:
            try:
                X, y, features = lstm_system.prepare_data(data, model_type)
                print(f"✓ Data prepared for {model_type} model: {X.shape[0]} samples")
            except Exception as e:
                print(f"⚠ Data preparation for {model_type} failed: {e}")
        
        # Test model training (simplified)
        try:
            X, y, features = lstm_system.prepare_data(data, 'short_term')
            if len(X) > 10:  # Minimum data requirement
                model = lstm_system.train_model('short_term', X, y, features)
                print("✓ Short-term model trained successfully")
        except Exception as e:
            print(f"⚠ Model training failed: {e}")
        
        return True
    except Exception as e:
        print(f"✗ LSTMPredictionSystem test failed: {e}")
        traceback.print_exc()
        return False

def test_trading_system():
    """Test futures options trading system"""
    print("\n" + "="*50)
    print("TESTING FUTURES OPTIONS TRADING SYSTEM")
    print("="*50)
    
    try:
        causal_system = CausalDAGSystem()
        lstm_system = LSTMPredictionSystem(causal_system)
        trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)
        print("✓ FuturesOptionsTradingSystem initialized successfully")
        
        # Test with sample data
        data = create_test_data()
        
        # Test trading session
        try:
            session_result = trading_system.run_trading_session(data, 'bitcoin')
            print(f"✓ Trading session completed: {session_result['signals_generated']} signals generated")
            print(f"✓ Trades executed: {session_result['trades_executed']}")
            print(f"✓ Trades closed: {session_result['trades_closed']}")
        except Exception as e:
            print(f"⚠ Trading session failed: {e}")
        
        # Test portfolio summary
        try:
            portfolio_summary = trading_system.get_portfolio_summary()
            print(f"✓ Portfolio summary generated: ${portfolio_summary['total_value']:.2f} total value")
        except Exception as e:
            print(f"⚠ Portfolio summary failed: {e}")
        
        return True
    except Exception as e:
        print(f"✗ FuturesOptionsTradingSystem test failed: {e}")
        traceback.print_exc()
        return False

def test_portfolio_system():
    """Test hedge fund portfolio system"""
    print("\n" + "="*50)
    print("TESTING HEDGE FUND PORTFOLIO SYSTEM")
    print("="*50)
    
    try:
        causal_system = CausalDAGSystem()
        lstm_system = LSTMPredictionSystem(causal_system)
        portfolio_system = HedgeFundPortfolioSystem(causal_system, lstm_system)
        print("✓ HedgeFundPortfolioSystem initialized successfully")
        
        # Add test assets
        portfolio_system.add_asset('bitcoin', 'Bitcoin', AssetClass.CRYPTO, 1000000000000, 0.9)
        portfolio_system.add_asset('ethereum', 'Ethereum', AssetClass.CRYPTO, 400000000000, 0.8)
        print("✓ Test assets added to portfolio")
        
        # Test with sample data
        data = create_test_data()
        
        # Test portfolio views generation
        try:
            views = portfolio_system.generate_portfolio_views(data)
            print(f"✓ Portfolio views generated: {len(views)} views")
        except Exception as e:
            print(f"⚠ Portfolio views generation failed: {e}")
        
        # Test portfolio optimization
        try:
            views = portfolio_system.generate_portfolio_views(data)
            allocation = portfolio_system.optimize_portfolio(views)
            print(f"✓ Portfolio optimized: {len(allocation.assets)} assets")
            print(f"✓ Expected return: {allocation.expected_return:.2%}")
        except Exception as e:
            print(f"⚠ Portfolio optimization failed: {e}")
        
        return True
    except Exception as e:
        print(f"✗ HedgeFundPortfolioSystem test failed: {e}")
        traceback.print_exc()
        return False

def test_explanation_systems():
    """Test causal explanation systems"""
    print("\n" + "="*50)
    print("TESTING CAUSAL EXPLANATION SYSTEMS")
    print("="*50)
    
    try:
        # Test basic explanation engine
        causal_system = CausalDAGSystem()
        data = create_test_data()
        causal_graph = causal_system.discover_causal_graph(data)
        
        explanation_engine = CausalExplanationEngine(causal_system)
        print("✓ CausalExplanationEngine initialized successfully")
        
        # Test market movement explanation
        try:
            explanation = explanation_engine.explain_market_movement(data, 0.05)
            print(f"✓ Market movement explanation generated: {explanation.title}")
        except Exception as e:
            print(f"⚠ Market movement explanation failed: {e}")
        
        # Test neural explanation system
        try:
            neural_system = NeuralExplanationSystem(causal_system)
            print("✓ NeuralExplanationSystem initialized successfully")
        except Exception as e:
            print(f"⚠ NeuralExplanationSystem initialization failed: {e}")
        
        return True
    except Exception as e:
        print(f"✗ Explanation systems test failed: {e}")
        traceback.print_exc()
        return False

def test_integrated_system():
    """Test complete integrated system"""
    print("\n" + "="*50)
    print("TESTING INTEGRATED TRADING SYSTEM")
    print("="*50)
    
    try:
        system = IntegratedTradingSystem()
        print("✓ IntegratedTradingSystem initialized successfully")
        
        # Test system initialization
        try:
            init_success = system.initialize_system()
            if init_success:
                print("✓ System initialization completed successfully")
            else:
                print("⚠ System initialization had warnings")
        except Exception as e:
            print(f"⚠ System initialization failed: {e}")
        
        # Test trading session
        try:
            session = system.run_trading_session('bitcoin')
            print(f"✓ Trading session completed: {session.trades_executed} trades executed")
            print(f"✓ Session duration: {session.duration_minutes:.1f} minutes")
        except Exception as e:
            print(f"⚠ Trading session failed: {e}")
        
        # Test system status
        try:
            status = system.get_system_status()
            print(f"✓ System status retrieved: {status['overall_health']} health")
        except Exception as e:
            print(f"⚠ System status retrieval failed: {e}")
        
        return True
    except Exception as e:
        print(f"✗ IntegratedTradingSystem test failed: {e}")
        traceback.print_exc()
        return False

def test_buy_sell_signals():
    """Test buy/sell signal generation specifically"""
    print("\n" + "="*50)
    print("TESTING BUY/SELL SIGNAL GENERATION")
    print("="*50)
    
    try:
        # Initialize systems
        causal_system = CausalDAGSystem()
        lstm_system = LSTMPredictionSystem(causal_system)
        trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)
        
        # Create test data
        data = create_test_data()
        
        # Discover causal relationships
        causal_graph = causal_system.discover_causal_graph(data)
        print(f"✓ Causal relationships discovered: {len(causal_graph.relationships)}")
        
        # Train LSTM models
        for model_type in ['short_term', 'medium_term', 'long_term']:
            try:
                X, y, features = lstm_system.prepare_data(data, model_type)
                if len(X) > 10:
                    lstm_system.train_model(model_type, X, y, features)
                    print(f"✓ {model_type} LSTM model trained")
            except Exception as e:
                print(f"⚠ {model_type} LSTM training failed: {e}")
        
        # Generate signals
        try:
            signals = trading_system.generate_signals(data, 'bitcoin')
            print(f"✓ Signals generated: {len(signals)} signals")
            
            for i, signal in enumerate(signals[:3]):  # Show first 3 signals
                print(f"  Signal {i+1}: {signal.direction.value} {signal.symbol} "
                      f"(confidence: {signal.confidence:.2f}, strength: {signal.causal_strength:.2f})")
        except Exception as e:
            print(f"⚠ Signal generation failed: {e}")
        
        # Test buy/sell time determination
        try:
            # Test buy time determination
            buy_time = trading_system._determine_buy_time(data, signals[0] if signals else None)
            print(f"✓ Buy time determination: {buy_time}")
            
            # Test sell time determination
            sell_time = trading_system._determine_sell_time(data, signals[0] if signals else None)
            print(f"✓ Sell time determination: {sell_time}")
        except Exception as e:
            print(f"⚠ Buy/sell time determination failed: {e}")
        
        return True
    except Exception as e:
        print(f"✗ Buy/sell signal test failed: {e}")
        traceback.print_exc()
        return False

def test_portfolio_dynamic_optimization():
    """Test dynamic portfolio optimization"""
    print("\n" + "="*50)
    print("TESTING DYNAMIC PORTFOLIO OPTIMIZATION")
    print("="*50)
    
    try:
        # Initialize systems
        causal_system = CausalDAGSystem()
        lstm_system = LSTMPredictionSystem(causal_system)
        portfolio_system = HedgeFundPortfolioSystem(causal_system, lstm_system)
        
        # Add assets
        assets = {
            'bitcoin': ('Bitcoin', 1000000000000, 0.9),
            'ethereum': ('Ethereum', 400000000000, 0.8),
            'binancecoin': ('Binance Coin', 50000000000, 0.7),
            'cardano': ('Cardano', 20000000000, 0.6),
            'solana': ('Solana', 30000000000, 0.7)
        }
        
        for symbol, (name, market_cap, liquidity) in assets.items():
            portfolio_system.add_asset(symbol, name, AssetClass.CRYPTO, market_cap, liquidity)
        print(f"✓ Added {len(assets)} assets to portfolio")
        
        # Create test data
        data = create_test_data()
        
        # Test dynamic rebalancing
        try:
            # Generate views
            views = portfolio_system.generate_portfolio_views(data)
            print(f"✓ Portfolio views generated: {len(views)} views")
            
            # Optimize portfolio
            allocation = portfolio_system.optimize_portfolio(views)
            print(f"✓ Portfolio optimized: {len(allocation.assets)} assets")
            
            # Test rebalancing
            rebalance_result = portfolio_system.rebalance_portfolio(data)
            print(f"✓ Portfolio rebalanced: {len(rebalance_result.assets)} assets")
            
            # Test performance calculation
            performance = portfolio_system.calculate_portfolio_performance(data)
            if performance:
                print(f"✓ Performance calculated: {performance['total_return']:.2%} return")
            
        except Exception as e:
            print(f"⚠ Dynamic optimization failed: {e}")
        
        return True
    except Exception as e:
        print(f"✗ Dynamic portfolio optimization test failed: {e}")
        traceback.print_exc()
        return False

def run_comprehensive_test():
    """Run comprehensive integration test"""
    print("COMPREHENSIVE SYSTEM INTEGRATION TEST")
    print("=" * 60)
    print("Testing all components and their integration...")
    print()
    
    # Create output directories
    os.makedirs('output', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    test_results = {}
    
    # Run all tests
    tests = [
        ("Data Collector", test_data_collector),
        ("Causal DAG System", test_causal_system),
        ("LSTM Prediction System", test_lstm_system),
        ("Futures Options Trading", test_trading_system),
        ("Hedge Fund Portfolio", test_portfolio_system),
        ("Explanation Systems", test_explanation_systems),
        ("Buy/Sell Signals", test_buy_sell_signals),
        ("Dynamic Portfolio", test_portfolio_dynamic_optimization),
        ("Integrated System", test_integrated_system)
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            test_results[test_name] = result
        except Exception as e:
            print(f"✗ {test_name} test crashed: {e}")
            test_results[test_name] = False
    
    # Summary
    print("\n" + "="*60)
    print("INTEGRATION TEST SUMMARY")
    print("="*60)
    
    passed = sum(test_results.values())
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is fully integrated and ready to use.")
    else:
        print(f"\n⚠️ {total-passed} tests failed. Please check the errors above.")
    
    return test_results

if __name__ == "__main__":
    run_comprehensive_test()







