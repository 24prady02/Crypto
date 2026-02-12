"""
Complete System Runner
Integrates all components for both futures options trading and hedge fund portfolio optimization
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import time
import os
import sys
import json
from typing import Dict, List, Tuple, Optional, Any

# Import all system components
from config import config
from data_collector import DataCollector
from causal_dag_system import CausalDAGSystem
from lstm_prediction_system import LSTMPredictionSystem
from futures_options_trading_system import FuturesOptionsTradingSystem
from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass
from causal_explanation_engine import CausalExplanationEngine
from neural_explanation_system import NeuralExplanationSystem
from integrated_trading_system import IntegratedTradingSystem

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/complete_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CompleteSystemRunner:
    """Main system runner that orchestrates both trading systems"""
    
    def __init__(self):
        self.data_collector = None
        self.causal_system = None
        self.lstm_system = None
        self.trading_system = None
        self.portfolio_system = None
        self.explanation_engine = None
        self.neural_explanation_system = None
        self.integrated_system = None
        
        # System state
        self.is_initialized = False
        self.is_running = False
        
        # Configuration
        self.symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        self.data_lookback_days = 30
        self.update_frequency = 300  # 5 minutes
        
        # Create directories
        os.makedirs('output', exist_ok=True)
        os.makedirs('logs', exist_ok=True)
        os.makedirs('models', exist_ok=True)
        os.makedirs('data', exist_ok=True)
        
        logger.info("Complete System Runner initialized")
    
    def initialize_system(self) -> bool:
        """Initialize all system components"""
        logger.info("Initializing complete system...")
        
        try:
            # Initialize data collector
            logger.info("Setting up data collection...")
            self.data_collector = DataCollector()
            
            # Initialize causal system
            logger.info("Setting up causal analysis...")
            self.causal_system = CausalDAGSystem()
            
            # Initialize LSTM system
            logger.info("Setting up LSTM prediction...")
            self.lstm_system = LSTMPredictionSystem(self.causal_system)
            
            # Initialize trading system
            logger.info("Setting up futures options trading...")
            self.trading_system = FuturesOptionsTradingSystem(self.causal_system, self.lstm_system)
            
            # Initialize portfolio system
            logger.info("Setting up hedge fund portfolio optimization...")
            self.portfolio_system = HedgeFundPortfolioSystem(self.causal_system, self.lstm_system)
            
            # Add crypto assets to portfolio
            self._setup_portfolio_assets()
            
            # Initialize explanation systems
            logger.info("Setting up explanation systems...")
            self.explanation_engine = CausalExplanationEngine(self.causal_system)
            self.neural_explanation_system = NeuralExplanationSystem(self.causal_system)
            
            # Initialize integrated system
            logger.info("Setting up integrated system...")
            self.integrated_system = IntegratedTradingSystem()
            
            self.is_initialized = True
            logger.info("System initialization completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"System initialization failed: {e}")
            return False
    
    def _setup_portfolio_assets(self):
        """Setup portfolio assets"""
        crypto_assets = {
            'bitcoin': ('Bitcoin', 1000000000000, 0.9),
            'ethereum': ('Ethereum', 400000000000, 0.8),
            'binancecoin': ('Binance Coin', 50000000000, 0.7),
            'cardano': ('Cardano', 20000000000, 0.6),
            'solana': ('Solana', 30000000000, 0.7)
        }
        
        for symbol, (name, market_cap, liquidity) in crypto_assets.items():
            self.portfolio_system.add_asset(symbol, name, AssetClass.CRYPTO, market_cap, liquidity)
        
        logger.info(f"Added {len(crypto_assets)} crypto assets to portfolio")
    
    def create_sample_data(self, symbols: List[str], days: int = 30) -> pd.DataFrame:
        """Create realistic sample data for demonstration"""
        logger.info(f"Creating sample data for {len(symbols)} symbols over {days} days")
        
        np.random.seed(42)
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
            
            # Generate realistic price movements with causal relationships
            returns = np.random.normal(0, 0.02, len(dates))
            
            # Add trend and volatility clustering
            trend = np.sin(np.arange(len(dates)) * 2 * np.pi / (24 * 7)) * 0.01
            volatility_cluster = np.random.exponential(1, len(dates))
            returns = returns + trend + volatility_cluster * 0.01
            
            prices = base_price * np.exp(np.cumsum(returns))
            data[symbol] = prices
            data[f'{symbol}_volume'] = np.random.exponential(1000000, len(dates))
        
        # Add macro variables with causal relationships
        data['fed_funds_rate'] = 0.05 - 0.001 * np.arange(len(dates)) / len(dates)  # Gradual rate cut
        data['vix'] = 25 - 0.1 * np.arange(len(dates)) + np.random.normal(0, 2, len(dates))
        data['dxy'] = 102 - 0.05 * np.arange(len(dates)) + np.random.normal(0, 1, len(dates))
        data['treasury_10y'] = np.random.normal(0.04, 0.005, len(dates))
        data['gold_price'] = np.random.normal(2000, 50, len(dates))
        
        # Add sentiment variables
        data['fear_greed_index'] = 30 + 0.5 * np.arange(len(dates)) + np.random.normal(0, 5, len(dates))
        data['fear_greed_index'] = np.clip(data['fear_greed_index'], 0, 100)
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
        df['close'] = df['bitcoin']  # Use bitcoin as reference
        
        logger.info(f"Created sample data with {len(df)} rows and {len(df.columns)} columns")
        return df
    
    def run_system_1_futures_options(self, symbol: str = 'bitcoin') -> Dict[str, Any]:
        """Run System 1: Futures Options Trading System"""
        logger.info(f"Running System 1: Futures Options Trading for {symbol}")
        
        try:
            # Create sample data
            data = self.create_sample_data([symbol], days=30)
            
            # Discover causal relationships
            logger.info("Discovering causal relationships...")
            causal_graph = self.causal_system.discover_causal_graph(data)
            logger.info(f"Discovered {len(causal_graph.relationships)} causal relationships")
            
            # Train LSTM models
            logger.info("Training LSTM models...")
            for model_type in ['short_term', 'medium_term', 'long_term']:
                try:
                    X, y, features = self.lstm_system.prepare_data(data, model_type)
                    if len(X) > 100:
                        model = self.lstm_system.train_model(model_type, X, y, features)
                        logger.info(f"Trained {model_type} LSTM model")
                except Exception as e:
                    logger.warning(f"Failed to train {model_type} model: {e}")
            
            # Run trading session
            logger.info("Running trading session...")
            session_result = self.trading_system.run_trading_session(data, symbol)
            
            # Generate explanations
            logger.info("Generating causal explanations...")
            explanations = self.trading_system._generate_session_explanations(
                data, 
                session_result.get('signals', []),
                session_result.get('executed_trades', []),
                session_result.get('closed_trades', [])
            )
            
            # Compile results
            result = {
                'system_type': 'Futures Options Trading',
                'symbol': symbol,
                'causal_relationships': len(causal_graph.relationships),
                'signals_generated': session_result['signals_generated'],
                'trades_executed': session_result['trades_executed'],
                'trades_closed': session_result['trades_closed'],
                'portfolio_performance': session_result['portfolio_summary'],
                'trade_analysis': session_result['trade_analysis'],
                'explanations_generated': len(explanations),
                'causal_graph_summary': self.causal_system.get_graph_summary(),
                'lstm_performance': self.lstm_system.get_performance_summary()
            }
            
            logger.info(f"System 1 completed: {session_result['trades_executed']} trades executed")
            return result
            
        except Exception as e:
            logger.error(f"System 1 failed: {e}")
            return {'error': str(e)}
    
    def run_system_2_hedge_fund(self, symbols: List[str] = None) -> Dict[str, Any]:
        """Run System 2: Hedge Fund Portfolio Optimization"""
        logger.info(f"Running System 2: Hedge Fund Portfolio Optimization for {len(symbols or self.symbols)} assets")
        
        try:
            if symbols is None:
                symbols = self.symbols
            
            # Create sample data for multiple assets
            data = self.create_sample_data(symbols, days=60)
            
            # Discover causal relationships
            logger.info("Discovering multi-asset causal relationships...")
            causal_graph = self.causal_system.discover_causal_graph(data)
            logger.info(f"Discovered {len(causal_graph.relationships)} causal relationships")
            
            # Train LSTM models for each asset
            logger.info("Training multi-asset LSTM models...")
            for symbol in symbols:
                for model_type in ['short_term', 'medium_term', 'long_term']:
                    try:
                        X, y, features = self.lstm_system.prepare_data(data, model_type)
                        if len(X) > 100:
                            model = self.lstm_system.train_model(model_type, X, y, features)
                    except Exception as e:
                        logger.warning(f"Failed to train {model_type} model for {symbol}: {e}")
            
            # Update portfolio with market data
            logger.info("Updating portfolio with market data...")
            self.portfolio_system.update_market_data(data)
            
            # Generate portfolio views
            logger.info("Generating portfolio views...")
            views = self.portfolio_system.generate_portfolio_views(data)
            logger.info(f"Generated {len(views)} portfolio views")
            
            # Optimize portfolio
            logger.info("Optimizing portfolio...")
            allocation = self.portfolio_system.optimize_portfolio(views)
            
            # Rebalance portfolio
            logger.info("Rebalancing portfolio...")
            rebalance_result = self.portfolio_system.rebalance_portfolio(data)
            
            # Calculate performance
            logger.info("Calculating portfolio performance...")
            performance = self.portfolio_system.calculate_portfolio_performance(data)
            
            # Generate explanations
            logger.info("Generating portfolio explanations...")
            portfolio_explanations = []
            for symbol in symbols:
                try:
                    explanation = self.portfolio_system.explain_allocation(symbol, allocation)
                    if explanation:
                        portfolio_explanations.append(explanation)
                except Exception as e:
                    logger.warning(f"Failed to generate explanation for {symbol}: {e}")
            
            # Compile results
            result = {
                'system_type': 'Hedge Fund Portfolio Optimization',
                'assets': symbols,
                'causal_relationships': len(causal_graph.relationships),
                'portfolio_views': len(views),
                'allocation': {
                    'assets': allocation.assets,
                    'expected_return': allocation.expected_return,
                    'expected_volatility': allocation.expected_volatility,
                    'sharpe_ratio': allocation.sharpe_ratio,
                    'diversification_ratio': allocation.diversification_ratio
                },
                'rebalance_result': {
                    'assets': rebalance_result.assets,
                    'expected_return': rebalance_result.expected_return,
                    'expected_volatility': rebalance_result.expected_volatility
                },
                'performance': performance,
                'explanations_generated': len(portfolio_explanations),
                'causal_graph_summary': self.causal_system.get_graph_summary(),
                'lstm_performance': self.lstm_system.get_performance_summary()
            }
            
            logger.info(f"System 2 completed: {len(allocation.assets)} assets optimized")
            return result
            
        except Exception as e:
            logger.error(f"System 2 failed: {e}")
            return {'error': str(e)}
    
    def run_both_systems(self) -> Dict[str, Any]:
        """Run both systems together"""
        logger.info("Running both systems together...")
        
        try:
            # Run System 1 for each symbol
            system1_results = {}
            for symbol in self.symbols[:3]:  # Run for first 3 symbols
                logger.info(f"Running System 1 for {symbol}...")
                result = self.run_system_1_futures_options(symbol)
                system1_results[symbol] = result
                time.sleep(1)  # Brief pause between symbols
            
            # Run System 2 for all symbols
            logger.info("Running System 2 for all symbols...")
            system2_result = self.run_system_2_hedge_fund()
            
            # Compile combined results
            combined_result = {
                'timestamp': datetime.now().isoformat(),
                'system1_futures_options': system1_results,
                'system2_hedge_fund': system2_result,
                'summary': {
                    'total_symbols_traded': len(system1_results),
                    'total_assets_optimized': len(system2_result.get('assets', [])),
                    'overall_causal_relationships': self.causal_system.get_graph_summary()['total_relationships'] if self.causal_system.graph else 0
                }
            }
            
            # Save results
            self._save_results(combined_result)
            
            logger.info("Both systems completed successfully")
            return combined_result
            
        except Exception as e:
            logger.error(f"Combined system run failed: {e}")
            return {'error': str(e)}
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results to file"""
        try:
            filename = f"output/complete_system_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            logger.info(f"Results saved to {filename}")
        except Exception as e:
            logger.error(f"Failed to save results: {e}")
    
    def generate_comprehensive_report(self, results: Dict[str, Any]) -> str:
        """Generate comprehensive system report"""
        report = []
        report.append("=" * 80)
        report.append("COMPLETE CRYPTO TRADING SYSTEM REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # System 1 Results
        report.append("SYSTEM 1: FUTURES OPTIONS TRADING")
        report.append("-" * 40)
        if 'system1_futures_options' in results:
            system1 = results['system1_futures_options']
            for symbol, result in system1.items():
                if 'error' not in result:
                    report.append(f"\n{symbol.upper()}:")
                    report.append(f"  Causal Relationships: {result['causal_relationships']}")
                    report.append(f"  Signals Generated: {result['signals_generated']}")
                    report.append(f"  Trades Executed: {result['trades_executed']}")
                    report.append(f"  Trades Closed: {result['trades_closed']}")
                    if 'portfolio_performance' in result:
                        perf = result['portfolio_performance']
                        report.append(f"  Total Value: ${perf.get('total_value', 0):.2f}")
                        report.append(f"  Total P&L: ${perf.get('total_pnl', 0):.2f}")
                        report.append(f"  Win Rate: {perf.get('win_rate', 0):.1%}")
                        report.append(f"  Sharpe Ratio: {perf.get('sharpe_ratio', 0):.2f}")
                    report.append(f"  Explanations Generated: {result['explanations_generated']}")
                else:
                    report.append(f"\n{symbol.upper()}: ERROR - {result['error']}")
        
        # System 2 Results
        report.append("\nSYSTEM 2: HEDGE FUND PORTFOLIO OPTIMIZATION")
        report.append("-" * 40)
        if 'system2_hedge_fund' in results:
            system2 = results['system2_hedge_fund']
            if 'error' not in system2:
                report.append(f"Assets Optimized: {len(system2.get('assets', []))}")
                report.append(f"Causal Relationships: {system2['causal_relationships']}")
                report.append(f"Portfolio Views: {system2['portfolio_views']}")
                
                if 'allocation' in system2:
                    alloc = system2['allocation']
                    report.append(f"\nPortfolio Allocation:")
                    for asset, weight in alloc['assets'].items():
                        report.append(f"  {asset}: {weight:.1%}")
                    report.append(f"Expected Return: {alloc['expected_return']:.2%}")
                    report.append(f"Expected Volatility: {alloc['expected_volatility']:.2%}")
                    report.append(f"Sharpe Ratio: {alloc['sharpe_ratio']:.2f}")
                    report.append(f"Diversification Ratio: {alloc['diversification_ratio']:.2f}")
                
                if 'performance' in system2 and system2['performance']:
                    perf = system2['performance']
                    report.append(f"\nPerformance Metrics:")
                    report.append(f"  Total Return: {perf.get('total_return', 0):.2%}")
                    report.append(f"  Annualized Return: {perf.get('annualized_return', 0):.2%}")
                    report.append(f"  Volatility: {perf.get('volatility', 0):.2%}")
                    report.append(f"  Max Drawdown: {perf.get('max_drawdown', 0):.2%}")
                    report.append(f"  Sharpe Ratio: {perf.get('sharpe_ratio', 0):.2f}")
                
                if 'explanations_generated' in system2:
                    report.append(f"Explanations Generated: {system2['explanations_generated']}")
                else:
                    report.append(f"ERROR - {system2['error']}")
        
        # Summary
        if 'summary' in results:
            summary = results['summary']
            report.append("\nOVERALL SUMMARY")
            report.append("-" * 40)
            report.append(f"Total Symbols Traded: {summary['total_symbols_traded']}")
            report.append(f"Total Assets Optimized: {summary['total_assets_optimized']}")
            report.append(f"Overall Causal Relationships: {summary['overall_causal_relationships']}")
        
        report.append("\n" + "=" * 80)
        return "\n".join(report)

def main():
    """Main function to run the complete system"""
    print("COMPLETE CRYPTO TRADING SYSTEM")
    print("=" * 60)
    print("This system integrates both futures options trading and hedge fund portfolio optimization")
    print("with causal analysis, LSTM predictions, and explanation generation.")
    print()
    
    # Initialize system runner
    runner = CompleteSystemRunner()
    
    # Initialize system
    print("Initializing system...")
    if not runner.initialize_system():
        print("[ERROR] System initialization failed")
        return
    
    print("[SUCCESS] System initialized successfully")
    
    # Run both systems
    print("\nRunning both systems...")
    results = runner.run_both_systems()
    
    # Generate and display report
    print("\nGenerating comprehensive report...")
    report = runner.generate_comprehensive_report(results)
    print("\n" + report)
    
    # Save report
    with open('output/complete_system_report.txt', 'w') as f:
        f.write(report)
    print(f"\nReport saved to output/complete_system_report.txt")
    
    # Check for errors
    if 'error' in results:
        print(f"\n[WARNING] System completed with errors: {results['error']}")
    else:
        print("\n[SUCCESS] System completed successfully!")
        print("Check the 'output' directory for detailed results and reports.")

if __name__ == "__main__":
    main()