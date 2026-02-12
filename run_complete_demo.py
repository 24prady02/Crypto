"""
Complete Demo Script for Integrated Crypto Trading System
Demonstrates both futures options trading and hedge fund portfolio optimization
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import time
import os

# Import all system components
from integrated_trading_system import IntegratedTradingSystem
from data_collector import DataCollector
from causal_dag_system import CausalDAGSystem
from lstm_prediction_system import LSTMPredictionSystem
from futures_options_trading_system import FuturesOptionsTradingSystem
from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass
from causal_explanation_engine import CausalExplanationEngine

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/demo.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def create_sample_data(symbols: list, days: int = 30) -> pd.DataFrame:
    """Create realistic sample data for demonstration"""
    logger.info(f"Creating sample data for {len(symbols)} symbols over {days} days")
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Create date range
    dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                         end=datetime.now(), freq='H')
    
    data = {}
    
    # Base prices for different cryptocurrencies
    base_prices = {
        'bitcoin': 50000,
        'ethereum': 3000,
        'binancecoin': 300,
        'cardano': 0.5,
        'solana': 100
    }
    
    for symbol in symbols:
        base_price = base_prices.get(symbol, 100)
        
        # Generate realistic price movements
        returns = np.random.normal(0, 0.02, len(dates))  # 2% hourly volatility
        prices = base_price * np.exp(np.cumsum(returns))
        
        # Add some trend and volatility clustering
        trend = np.sin(np.arange(len(dates)) * 2 * np.pi / (24 * 7)) * 0.01  # Weekly cycle
        volatility_cluster = np.random.exponential(1, len(dates))
        returns = returns + trend + volatility_cluster * 0.01
        
        prices = base_price * np.exp(np.cumsum(returns))
        
        data[symbol] = prices
        data[f'{symbol}_volume'] = np.random.exponential(1000000, len(dates))
    
    # Add macro variables
    data['fed_funds_rate'] = np.random.normal(0.05, 0.01, len(dates))
    data['dxy'] = np.random.normal(100, 5, len(dates))
    data['vix'] = np.random.exponential(20, len(dates))
    data['treasury_10y'] = np.random.normal(0.04, 0.005, len(dates))
    data['gold_price'] = np.random.normal(2000, 50, len(dates))
    
    # Add sentiment variables
    data['fear_greed_index'] = np.random.uniform(0, 100, len(dates))
    data['social_sentiment'] = np.random.normal(0, 0.1, len(dates))
    
    # Add technical indicators
    for symbol in symbols:
        prices = data[symbol]
        
        # RSI
        delta = pd.Series(prices).pct_change()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = -delta.where(delta < 0, 0).rolling(14).mean()
        rs = gain / loss
        data[f'{symbol}_rsi'] = 100 - (100 / (1 + rs))
        
        # Moving averages
        data[f'{symbol}_ma_20'] = pd.Series(prices).rolling(20).mean()
        data[f'{symbol}_ma_50'] = pd.Series(prices).rolling(50).mean()
        
        # MACD
        ema_12 = pd.Series(prices).ewm(span=12).mean()
        ema_26 = pd.Series(prices).ewm(span=26).mean()
        data[f'{symbol}_macd'] = ema_12 - ema_26
    
    # Create DataFrame
    df = pd.DataFrame(data, index=dates)
    df.index.name = 'timestamp'
    
    # Add close price column (using bitcoin as reference)
    df['close'] = df['bitcoin']
    
    logger.info(f"Created sample data with {len(df)} rows and {len(df.columns)} columns")
    return df

def demo_causal_analysis():
    """Demonstrate causal analysis system"""
    print("\n" + "="*60)
    print("DEMONSTRATING CAUSAL ANALYSIS SYSTEM")
    print("="*60)
    
    # Create sample data
    data = create_sample_data(['bitcoin'], days=30)
    
    # Initialize causal system
    causal_system = CausalDAGSystem()
    
    # Discover causal relationships
    print("Discovering causal relationships...")
    causal_graph = causal_system.discover_causal_graph(data)
    
    # Display results
    summary = causal_system.get_graph_summary()
    print(f"\nCausal Graph Summary:")
    print(f"Total Relationships: {summary['total_relationships']}")
    print(f"Stability Score: {summary['stability_score']:.2f}")
    print(f"Average Strength: {summary['average_strength']:.2f}")
    print(f"Average Confidence: {summary['average_confidence']:.2f}")
    
    # Show top relationships
    print(f"\nTop Causal Relationships:")
    relationships = sorted(causal_graph.relationships, 
                         key=lambda x: x.strength * x.confidence, reverse=True)
    
    for i, rel in enumerate(relationships[:5]):
        print(f"{i+1}. {rel.cause} -> {rel.effect} "
              f"(strength: {rel.strength:.2f}, confidence: {rel.confidence:.2f})")
    
    # Visualize graph
    try:
        causal_system.visualize_causal_graph('output/causal_graph_demo.png')
        print(f"\nCausal graph saved to output/causal_graph_demo.png")
    except Exception as e:
        print(f"Could not save causal graph: {e}")

def demo_lstm_prediction():
    """Demonstrate LSTM prediction system"""
    print("\n" + "="*60)
    print("DEMONSTRATING LSTM PREDICTION SYSTEM")
    print("="*60)
    
    # Create sample data
    data = create_sample_data(['bitcoin'], days=60)
    
    # Initialize LSTM system
    lstm_system = LSTMPredictionSystem()
    
    # Train models for different timeframes
    for model_type in ['short_term', 'medium_term', 'long_term']:
        print(f"\nTraining {model_type} model...")
        try:
            X, y, features = lstm_system.prepare_data(data, model_type)
            model = lstm_system.train_model(model_type, X, y, features)
            print(f"✓ {model_type} model trained successfully")
        except Exception as e:
            print(f"✗ Failed to train {model_type} model: {e}")
    
    # Make predictions
    print(f"\nMaking predictions...")
    recent_data = data.tail(200)
    predictions = lstm_system.predict_ensemble(recent_data)
    
    for model_type, pred in predictions.items():
        print(f"{model_type}: {pred.direction} (confidence: {pred.confidence:.2f})")
    
    # Show performance metrics
    performance = lstm_system.get_performance_summary()
    print(f"\nModel Performance:")
    for model_type, perf in performance.items():
        print(f"{model_type}: Accuracy={perf['accuracy']:.2f}, F1={perf['f1_score']:.2f}")

def demo_futures_trading():
    """Demonstrate futures options trading system"""
    print("\n" + "="*60)
    print("DEMONSTRATING FUTURES OPTIONS TRADING SYSTEM")
    print("="*60)
    
    # Create sample data
    data = create_sample_data(['bitcoin'], days=30)
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    lstm_system = LSTMPredictionSystem(causal_system)
    
    # Train LSTM models
    for model_type in ['short_term', 'medium_term', 'long_term']:
        try:
            X, y, features = lstm_system.prepare_data(data, model_type)
            lstm_system.train_model(model_type, X, y, features)
        except:
            pass  # Continue even if training fails
    
    # Initialize trading system
    trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)
    
    # Run trading session
    print("Running trading session...")
    session_result = trading_system.run_trading_session(data)
    
    # Display results
    print(f"\nTrading Session Results:")
    print(f"Signals Generated: {session_result['signals_generated']}")
    print(f"Trades Executed: {session_result['trades_executed']}")
    print(f"Trades Closed: {session_result['trades_closed']}")
    
    portfolio = session_result['portfolio_summary']
    print(f"\nPortfolio Performance:")
    print(f"Total Value: ${portfolio['total_value']:.2f}")
    print(f"Total P&L: ${portfolio['total_pnl']:.2f}")
    print(f"Win Rate: {portfolio['win_rate']:.1%}")
    print(f"Sharpe Ratio: {portfolio['sharpe_ratio']:.2f}")
    
    # Show trade analysis
    trade_analysis = session_result['trade_analysis']
    if trade_analysis:
        print(f"\nTrade Analysis:")
        print(f"Total Trades: {trade_analysis['total_trades']}")
        print(f"Win Rate: {trade_analysis['win_rate']:.1%}")
        print(f"Average P&L: ${trade_analysis['avg_pnl']:.2f}")
        print(f"Profit Factor: {trade_analysis['profit_factor']:.2f}")

def demo_portfolio_optimization():
    """Demonstrate hedge fund portfolio optimization"""
    print("\n" + "="*60)
    print("DEMONSTRATING HEDGE FUND PORTFOLIO OPTIMIZATION")
    print("="*60)
    
    # Create sample data for multiple assets
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    data = create_sample_data(symbols, days=60)
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    lstm_system = LSTMPredictionSystem(causal_system)
    portfolio_system = HedgeFundPortfolioSystem(causal_system, lstm_system)
    
    # Add assets to portfolio
    crypto_assets = {
        'bitcoin': ('Bitcoin', 1000000000000, 0.9),
        'ethereum': ('Ethereum', 400000000000, 0.8),
        'binancecoin': ('Binance Coin', 50000000000, 0.7),
        'cardano': ('Cardano', 20000000000, 0.6),
        'solana': ('Solana', 30000000000, 0.7)
    }
    
    for symbol, (name, market_cap, liquidity) in crypto_assets.items():
        portfolio_system.add_asset(symbol, name, AssetClass.CRYPTO, market_cap, liquidity)
    
    # Update market data
    print("Updating market data...")
    portfolio_system.update_market_data(data)
    
    # Generate views and optimize portfolio
    print("Generating portfolio views...")
    views = portfolio_system.generate_portfolio_views(data)
    print(f"Generated {len(views)} portfolio views")
    
    print("Optimizing portfolio...")
    allocation = portfolio_system.optimize_portfolio(views)
    
    # Display results
    print(f"\nPortfolio Allocation:")
    for symbol, weight in allocation.assets.items():
        print(f"{symbol}: {weight:.1%}")
    
    print(f"\nPortfolio Metrics:")
    print(f"Expected Return: {allocation.expected_return:.2%}")
    print(f"Expected Volatility: {allocation.expected_volatility:.2%}")
    print(f"Sharpe Ratio: {allocation.sharpe_ratio:.2f}")
    print(f"Diversification Ratio: {allocation.diversification_ratio:.2f}")
    
    # Calculate performance
    performance = portfolio_system.calculate_portfolio_performance(data)
    if performance:
        print(f"\nPerformance Metrics:")
        print(f"Total Return: {performance['total_return']:.2%}")
        print(f"Annualized Return: {performance['annualized_return']:.2%}")
        print(f"Volatility: {performance['volatility']:.2%}")
        print(f"Max Drawdown: {performance['max_drawdown']:.2%}")

def demo_causal_explanations():
    """Demonstrate causal explanation capabilities"""
    print("\n" + "="*60)
    print("DEMONSTRATING CAUSAL EXPLANATION ENGINE")
    print("="*60)
    
    # Create sample data
    data = create_sample_data(['bitcoin'], days=30)
    
    # Initialize causal system
    causal_system = CausalDAGSystem()
    causal_graph = causal_system.discover_causal_graph(data)
    
    # Initialize explanation engine
    explanation_engine = CausalExplanationEngine(causal_system)
    
    # Demonstrate market movement explanation
    print("Generating market movement explanation...")
    price_change = 0.05  # 5% increase
    explanation = explanation_engine.explain_market_movement(data, price_change)
    
    print(f"\n📊 MARKET MOVEMENT EXPLANATION:")
    print(f"Title: {explanation.title}")
    print(f"Confidence: {explanation.confidence_score:.1%}")
    print(f"Key Drivers: {', '.join(explanation.key_drivers)}")
    print(f"\nSummary: {explanation.summary}")
    print(f"\nDetailed Explanation:\n{explanation.detailed_explanation}")
    
    # Demonstrate trading signal explanation
    print(f"\n📈 TRADING SIGNAL EXPLANATION:")
    signal_data = {
        'direction': 'long',
        'confidence': 0.85,
        'causal_strength': 0.75,
        'symbol': 'BTC',
        'time_horizon': 'medium'
    }
    
    causal_features = causal_system.get_causal_features('close')
    signal_explanation = explanation_engine.explain_trading_signal(signal_data, causal_features)
    
    print(f"Title: {signal_explanation.title}")
    print(f"Confidence: {signal_explanation.confidence_score:.1%}")
    print(f"Summary: {signal_explanation.summary}")

def demo_integrated_system():
    """Demonstrate the complete integrated system"""
    print("\n" + "="*60)
    print("DEMONSTRATING INTEGRATED TRADING SYSTEM")
    print("="*60)
    
    # Initialize integrated system
    system = IntegratedTradingSystem()
    
    # Initialize system
    print("Initializing integrated system...")
    if not system.initialize_system():
        print("✗ System initialization failed")
        return
    
    print("✓ System initialized successfully")
    
    # Run trading sessions for different symbols
    symbols = ['bitcoin', 'ethereum']
    
    for symbol in symbols:
        print(f"\nRunning trading session for {symbol}...")
        session = system.run_trading_session(symbol)
        
        print(f"Session Results for {symbol}:")
        print(f"  Duration: {session.duration_minutes:.1f} minutes")
        print(f"  Signals Generated: {session.signals_generated}")
        print(f"  Trades Executed: {session.trades_executed}")
        print(f"  Trades Closed: {session.trades_closed}")
        
        if session.portfolio_performance:
            perf = session.portfolio_performance
            print(f"  Portfolio Return: {perf.get('total_return', 0):.2%}")
            print(f"  Sharpe Ratio: {perf.get('sharpe_ratio', 0):.2f}")
    
    # Get system status
    status = system.get_system_status()
    print(f"\nSystem Status:")
    print(f"Overall Health: {status['overall_health']}")
    print(f"Data Collector: {status['data_collector']}")
    print(f"Causal System: {status['causal_system']}")
    print(f"LSTM System: {status['lstm_system']}")
    print(f"Trading System: {status['trading_system']}")
    print(f"Portfolio System: {status['portfolio_system']}")
    
    # Generate comprehensive report
    report = system.generate_report()
    print(f"\n{report}")
    
    # Save report to file
    with open('output/system_report.txt', 'w') as f:
        f.write(report)
    print(f"\nSystem report saved to output/system_report.txt")

def main():
    """Main demo function"""
    print("CRYPTO TRADING SYSTEM DEMONSTRATION")
    print("=" * 60)
    print("This demo showcases both futures options trading and hedge fund portfolio optimization")
    print("systems with integrated causal analysis and LSTM predictions.")
    print()
    
    # Create output directories
    os.makedirs('output', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    try:
        # Run individual component demos
        demo_causal_analysis()
        time.sleep(2)
        
        demo_lstm_prediction()
        time.sleep(2)
        
        demo_futures_trading()
        time.sleep(2)
        
        demo_portfolio_optimization()
        time.sleep(2)
        
        # Run causal explanations demo
        demo_causal_explanations()
        time.sleep(2)
        
        # Run integrated system demo
        demo_integrated_system()
        
        print("\n" + "="*60)
        print("DEMO COMPLETED SUCCESSFULLY")
        print("="*60)
        print("Check the 'output' directory for generated files:")
        print("- causal_graph_demo.png: Causal relationship visualization")
        print("- system_report.txt: Comprehensive system report")
        print("- session_*.json: Individual trading session results")
        print("\nCheck the 'logs' directory for detailed logs.")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"\nDemo failed with error: {e}")
        print("Check the logs for more details.")

if __name__ == "__main__":
    main()
