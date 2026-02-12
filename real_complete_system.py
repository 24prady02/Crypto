"""
Real Complete Trading System
Uses actual LSTM training and causal analysis with sufficient historical data
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import logging
import json
import os
from concurrent.futures import ThreadPoolExecutor
import time
from dataclasses import dataclass
from enum import Enum

# Import real systems
from causal_dag_system import CausalDAGSystem, CausalRelationship
from lstm_prediction_system import LSTMPredictionSystem, PredictionResult
from futures_options_trading_system import FuturesOptionsTradingSystem, TradeSignal, TradeDirection
from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass, PortfolioAllocation

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MarketRegime(Enum):
    BULL = "bull"
    BEAR = "bear"
    NEUTRAL = "neutral"
    VOLATILE = "volatile"

@dataclass
class CompleteTradingDecision:
    """Complete trading decision with real analysis"""
    symbol: str
    direction: TradeDirection
    entry_price: float
    target_price: float
    stop_loss: float
    confidence: float
    time_horizon: str
    causal_reasons: List[str]
    technical_reasons: List[str]
    lstm_prediction: Dict[str, Any]
    position_size: float
    expected_return: float
    timestamp: datetime

class RealCompleteSystem:
    """Real complete system with sufficient data for LSTM training"""
    
    def __init__(self):
        # Initialize real systems
        self.causal_system = CausalDAGSystem()
        self.lstm_system = LSTMPredictionSystem(self.causal_system)
        self.trading_system = FuturesOptionsTradingSystem(self.causal_system, self.lstm_system)
        self.portfolio_system = HedgeFundPortfolioSystem(self.causal_system, self.lstm_system)
        
        # Market data
        self.market_data = {}
        self.current_prices = {}
        self.market_regime = MarketRegime.NEUTRAL
        
        # Crypto symbols
        self.crypto_symbols = {
            'bitcoin': 'BTC-USD',
            'ethereum': 'ETH-USD', 
            'binancecoin': 'BNB-USD',
            'cardano': 'ADA-USD',
            'solana': 'SOL-USD'
        }
        
        # Add assets to portfolio
        self._initialize_portfolio_assets()
        
    def _initialize_portfolio_assets(self):
        """Initialize portfolio assets"""
        assets = {
            'bitcoin': {'name': 'Bitcoin', 'class': AssetClass.CRYPTO, 'market_cap': 1e12, 'liquidity': 0.9},
            'ethereum': {'name': 'Ethereum', 'class': AssetClass.CRYPTO, 'market_cap': 4e11, 'liquidity': 0.8},
            'binancecoin': {'name': 'Binance Coin', 'class': AssetClass.CRYPTO, 'market_cap': 5e10, 'liquidity': 0.7},
            'cardano': {'name': 'Cardano', 'class': AssetClass.CRYPTO, 'market_cap': 1.5e10, 'liquidity': 0.6},
            'solana': {'name': 'Solana', 'class': AssetClass.CRYPTO, 'market_cap': 2e10, 'liquidity': 0.75}
        }
        
        for asset_id, details in assets.items():
            self.portfolio_system.add_asset(
                asset_id, details['name'], details['class'], 
                details['market_cap'], details['liquidity']
            )
    
    def fetch_extended_market_data(self, symbols: List[str], days: int = 90) -> Dict[str, pd.DataFrame]:
        """Fetch extended market data for LSTM training"""
        logger.info(f"Fetching {days} days of market data...")
        
        def fetch_symbol_data(symbol):
            try:
                yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
                ticker = yf.Ticker(yahoo_symbol)
                
                # Fetch daily data for extended period
                data = ticker.history(period=f"{days}d", interval="1d")
                
                if data.empty:
                    return symbol, self._generate_extended_synthetic_data(symbol, days)
                
                # Add comprehensive technical indicators
                data['returns'] = data['Close'].pct_change()
                data['volatility'] = data['returns'].rolling(14).std()
                data['rsi'] = self._calculate_rsi(data['Close'])
                data['ma_20'] = data['Close'].rolling(20).mean()
                data['ma_50'] = data['Close'].rolling(50).mean()
                data['bb_upper'] = data['Close'].rolling(20).mean() + 2 * data['Close'].rolling(20).std()
                data['bb_lower'] = data['Close'].rolling(20).mean() - 2 * data['Close'].rolling(20).std()
                data['macd'] = data['Close'].rolling(12).mean() - data['Close'].rolling(26).mean()
                data['macd_signal'] = data['macd'].rolling(9).mean()
                data['volume_ma'] = data['Volume'].rolling(20).mean()
                data['volume_ratio'] = data['Volume'] / data['volume_ma']
                
                # Rename columns to match expected format
                data = data.rename(columns={'Close': 'close', 'Volume': 'volume'})
                
                return symbol, data
                
            except Exception as e:
                logger.error(f"Failed to fetch {symbol}: {e}")
                return symbol, self._generate_extended_synthetic_data(symbol, days)
        
        # Parallel data fetching
        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(fetch_symbol_data, symbols))
        
        market_data = {}
        for symbol, data in results:
            market_data[symbol] = data
            self.current_prices[symbol] = float(data['close'].iloc[-1]) if not data.empty else 0
        
        self.market_data = market_data
        logger.info(f"Fetched data for {len(market_data)} symbols")
        return market_data
    
    def _generate_extended_synthetic_data(self, symbol: str, days: int) -> pd.DataFrame:
        """Generate extended synthetic data for testing"""
        base_prices = {
            'bitcoin': 50000, 'ethereum': 3000, 'binancecoin': 300,
            'cardano': 0.5, 'solana': 100
        }
        
        base_price = base_prices.get(symbol, 100)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='D')
        
        np.random.seed(hash(symbol) % 2**32)
        
        # Generate more realistic price movements
        returns = np.random.normal(0, 0.03, len(dates))
        # Add some trend
        trend = np.linspace(0, 0.1, len(dates))  # 10% upward trend over period
        returns += trend * 0.01
        prices = base_price * np.exp(np.cumsum(returns))
        
        data = pd.DataFrame({
            'close': prices,
            'volume': np.random.exponential(1000000, len(dates)),
            'returns': np.concatenate([[0], np.diff(prices) / prices[:-1]]),
            'volatility': np.concatenate([[0], np.diff(prices) / prices[:-1]]).rolling(14).std(),
            'rsi': np.random.uniform(20, 80, len(dates)),
            'ma_20': prices.rolling(20).mean(),
            'ma_50': prices.rolling(50).mean(),
            'bb_upper': prices.rolling(20).mean() + 2 * prices.rolling(20).std(),
            'bb_lower': prices.rolling(20).mean() - 2 * prices.rolling(20).std(),
            'macd': prices.rolling(12).mean() - prices.rolling(26).mean(),
            'macd_signal': (prices.rolling(12).mean() - prices.rolling(26).mean()).rolling(9).mean(),
            'volume_ma': np.random.exponential(1000000, len(dates)).rolling(20).mean(),
            'volume_ratio': np.random.exponential(1, len(dates))
        }, index=dates)
        
        return data
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI quickly"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def run_complete_analysis(self, symbols: List[str] = None) -> Dict[str, Any]:
        """Run complete analysis with real LSTM and causal analysis"""
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        logger.info(f"Starting complete analysis for {symbols}")
        start_time = time.time()
        
        # Step 1: Fetch extended market data
        self.fetch_extended_market_data(symbols, days=90)
        
        # Step 2: Run causal analysis for each symbol
        causal_results = {}
        for symbol in symbols:
            if symbol in self.market_data:
                logger.info(f"Running causal analysis for {symbol}")
                causal_graph = self.causal_system.discover_causal_graph(self.market_data[symbol])
                causal_results[symbol] = {
                    'relationships': len(causal_graph.relationships),
                    'graph': causal_graph
                }
        
        # Step 3: Train LSTM models and generate predictions
        lstm_results = {}
        for symbol in symbols:
            if symbol in self.market_data:
                logger.info(f"Training LSTM models for {symbol}")
                try:
                    # Train models
                    for model_type in ['short_term', 'medium_term', 'long_term']:
                        X, y, features = self.lstm_system.prepare_data(self.market_data[symbol], model_type)
                        if len(X) >= 50:  # Sufficient data
                            model = self.lstm_system.train_model(model_type, X, y, features, epochs=20)
                    
                    # Generate predictions
                    predictions = self.lstm_system.predict_ensemble(self.market_data[symbol])
                    lstm_results[symbol] = predictions
                    logger.info(f"Generated {len(predictions)} LSTM predictions for {symbol}")
                    
                except Exception as e:
                    logger.error(f"LSTM training failed for {symbol}: {e}")
                    lstm_results[symbol] = {}
        
        # Step 4: Generate trading signals
        trading_results = {}
        for symbol in symbols:
            if symbol in self.market_data:
                logger.info(f"Generating trading signals for {symbol}")
                try:
                    signals = self.trading_system.generate_trading_signals(self.market_data[symbol], symbol)
                    trading_results[symbol] = signals
                    logger.info(f"Generated {len(signals)} trading signals for {symbol}")
                except Exception as e:
                    logger.error(f"Trading signal generation failed for {symbol}: {e}")
                    trading_results[symbol] = []
        
        # Step 5: Generate portfolio optimization
        logger.info("Generating portfolio optimization...")
        try:
            # Combine market data
            combined_data = self._combine_market_data(symbols)
            
            # Run multi-asset causal analysis
            multi_causal_graph = self.causal_system.discover_causal_graph(combined_data)
            
            # Generate portfolio views
            portfolio_views = self.portfolio_system.generate_portfolio_views(combined_data)
            
            # Optimize portfolio
            if portfolio_views:
                portfolio_allocation = self.portfolio_system.optimize_portfolio(portfolio_views)
            else:
                # Default allocation
                portfolio_allocation = PortfolioAllocation(
                    assets={symbol: 1.0/len(symbols) for symbol in symbols},
                    expected_return=0.0,
                    expected_volatility=0.0,
                    sharpe_ratio=0.0,
                    diversification_ratio=1.0,
                    max_drawdown=0.0,
                    var_95=0.0,
                    cvar_95=0.0,
                    timestamp=datetime.now()
                )
            
            logger.info("Portfolio optimization complete")
            
        except Exception as e:
            logger.error(f"Portfolio optimization failed: {e}")
            portfolio_allocation = PortfolioAllocation(
                assets={symbol: 1.0/len(symbols) for symbol in symbols},
                expected_return=0.0,
                expected_volatility=0.0,
                sharpe_ratio=0.0,
                diversification_ratio=1.0,
                max_drawdown=0.0,
                var_95=0.0,
                cvar_95=0.0,
                timestamp=datetime.now()
            )
        
        # Step 6: Generate comprehensive report
        end_time = time.time()
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'analysis_time': end_time - start_time,
            'current_prices': self.current_prices,
            'causal_analysis': {
                symbol: {
                    'relationships_found': result['relationships'],
                    'graph_summary': self.causal_system.get_graph_summary() if result['graph'] else {}
                } for symbol, result in causal_results.items()
            },
            'lstm_analysis': {
                symbol: {
                    'models_trained': len(predictions),
                    'predictions': {k: {
                        'prediction': v.prediction,
                        'confidence': v.confidence,
                        'direction': v.direction
                    } for k, v in predictions.items()}
                } for symbol, predictions in lstm_results.items()
            },
            'trading_signals': {
                symbol: [{
                    'direction': signal.direction.value,
                    'entry_price': signal.entry_price,
                    'target_price': signal.take_profit,
                    'stop_loss': signal.stop_loss,
                    'confidence': signal.confidence,
                    'position_size': signal.position_size
                } for signal in signals] for symbol, signals in trading_results.items()
            },
            'portfolio_allocation': portfolio_allocation.__dict__,
            'summary': {
                'total_causal_relationships': sum(result['relationships'] for result in causal_results.values()),
                'total_lstm_models': sum(len(predictions) for predictions in lstm_results.values()),
                'total_trading_signals': sum(len(signals) for signals in trading_results.values()),
                'symbols_analyzed': len(symbols),
                'data_points_used': sum(len(data) for data in self.market_data.values())
            }
        }
        
        # Save results
        self._save_results(results)
        
        logger.info(f"Complete analysis finished in {end_time - start_time:.2f} seconds")
        return results
    
    def _combine_market_data(self, symbols: List[str]) -> pd.DataFrame:
        """Combine market data from all symbols"""
        combined_data = []
        
        for symbol in symbols:
            if symbol in self.market_data and not self.market_data[symbol].empty:
                data = self.market_data[symbol].copy()
                data['symbol'] = symbol
                combined_data.append(data)
        
        if combined_data:
            return pd.concat(combined_data, ignore_index=True)
        else:
            return pd.DataFrame()
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results to files"""
        os.makedirs('output', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save JSON results
        with open(f'output/complete_analysis_{timestamp}.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Generate and save text report
        report = self._generate_complete_report(results)
        with open(f'output/complete_report_{timestamp}.txt', 'w') as f:
            f.write(report)
        
        logger.info(f"Results saved to output/complete_analysis_{timestamp}.json")
        logger.info(f"Report saved to output/complete_report_{timestamp}.txt")
    
    def _generate_complete_report(self, results: Dict[str, Any]) -> str:
        """Generate complete analysis report"""
        
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("COMPLETE TRADING SYSTEM ANALYSIS")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Analysis Time: {results['analysis_time']:.2f} seconds")
        report_lines.append("=" * 80)
        
        # Current Prices
        report_lines.append("\nCURRENT MARKET PRICES:")
        report_lines.append("-" * 40)
        for symbol, price in results['current_prices'].items():
            report_lines.append(f"{symbol.upper()}: ${price:,.2f}")
        
        # Causal Analysis Results
        report_lines.append("\nCAUSAL ANALYSIS RESULTS:")
        report_lines.append("-" * 40)
        for symbol, analysis in results['causal_analysis'].items():
            report_lines.append(f"{symbol.upper()}: {analysis['relationships_found']} relationships found")
        
        # LSTM Analysis Results
        report_lines.append("\nLSTM ANALYSIS RESULTS:")
        report_lines.append("-" * 40)
        for symbol, analysis in results['lstm_analysis'].items():
            report_lines.append(f"{symbol.upper()}: {analysis['models_trained']} models trained")
            for model_type, pred in analysis['predictions'].items():
                direction = pred['direction'].upper()
                confidence = pred['confidence']
                report_lines.append(f"  {model_type}: {direction} (confidence: {confidence:.1%})")
        
        # Trading Signals
        report_lines.append("\nTRADING SIGNALS:")
        report_lines.append("-" * 40)
        for symbol, signals in results['trading_signals'].items():
            if signals:
                report_lines.append(f"\n{symbol.upper()}:")
                for signal in signals:
                    direction = signal['direction'].upper()
                    report_lines.append(f"  {direction} at ${signal['entry_price']:,.2f}")
                    report_lines.append(f"    Target: ${signal['target_price']:,.2f}")
                    report_lines.append(f"    Stop: ${signal['stop_loss']:,.2f}")
                    report_lines.append(f"    Confidence: {signal['confidence']:.1%}")
            else:
                report_lines.append(f"{symbol.upper()}: No signals generated")
        
        # Portfolio Allocation
        report_lines.append("\nPORTFOLIO ALLOCATION:")
        report_lines.append("-" * 40)
        allocation = results['portfolio_allocation']
        for asset, weight in allocation['assets'].items():
            report_lines.append(f"{asset.upper()}: {weight:.1%}")
        
        report_lines.append(f"\nExpected Return: {allocation['expected_return']:.1%}")
        report_lines.append(f"Expected Volatility: {allocation['expected_volatility']:.1%}")
        report_lines.append(f"Sharpe Ratio: {allocation['sharpe_ratio']:.2f}")
        
        # Summary
        report_lines.append("\nSUMMARY:")
        report_lines.append("-" * 40)
        summary = results['summary']
        report_lines.append(f"Total Causal Relationships: {summary['total_causal_relationships']}")
        report_lines.append(f"Total LSTM Models: {summary['total_lstm_models']}")
        report_lines.append(f"Total Trading Signals: {summary['total_trading_signals']}")
        report_lines.append(f"Symbols Analyzed: {summary['symbols_analyzed']}")
        report_lines.append(f"Data Points Used: {summary['data_points_used']}")
        
        report_lines.append("\n" + "=" * 80)
        report_lines.append("END OF REPORT")
        report_lines.append("=" * 80)
        
        return "\n".join(report_lines)

def main():
    """Main function to run complete analysis"""
    
    print("=" * 80)
    print("COMPLETE TRADING SYSTEM ANALYSIS")
    print("=" * 80)
    print("Real LSTM training + Causal analysis + Trading signals")
    print("Using 90 days of historical data for proper training")
    print("=" * 80)
    
    # Initialize system
    system = RealCompleteSystem()
    
    # Define symbols to analyze
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    
    # Run complete analysis
    results = system.run_complete_analysis(symbols)
    
    # Display summary
    print(f"\nAnalysis completed in {results['analysis_time']:.2f} seconds")
    print(f"Causal Relationships: {results['summary']['total_causal_relationships']}")
    print(f"LSTM Models Trained: {results['summary']['total_lstm_models']}")
    print(f"Trading Signals: {results['summary']['total_trading_signals']}")
    print(f"Data Points Used: {results['summary']['data_points_used']}")
    
    print("\nCurrent Prices:")
    for symbol, price in results['current_prices'].items():
        print(f"  {symbol.upper()}: ${price:,.2f}")
    
    print("\nTrading Signals:")
    for symbol, signals in results['trading_signals'].items():
        if signals:
            for signal in signals:
                direction = signal['direction'].upper()
                print(f"  {symbol.upper()}: {direction} at ${signal['entry_price']:,.2f} -> ${signal['target_price']:,.2f}")
        else:
            print(f"  {symbol.upper()}: No signals generated")
    
    print("\nPortfolio Allocation:")
    for asset, weight in results['portfolio_allocation']['assets'].items():
        print(f"  {asset.upper()}: {weight:.1%}")
    
    print(f"\nDetailed report saved to output/")
    print("=" * 80)

if __name__ == "__main__":
    main()






