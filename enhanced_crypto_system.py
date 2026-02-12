"""
Enhanced Crypto Trading System with Real Market Data
Integrates actual prices, detailed predictions, and hedge fund reports
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
import json
import os

# Import our custom modules
from real_market_data_fetcher import RealMarketDataFetcher
from enhanced_time_series_predictor import EnhancedTimeSeriesPredictor
from hedge_fund_report_generator import HedgeFundReportGenerator
from causal_dag_system import CausalDAGSystem
from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass

logger = logging.getLogger(__name__)

class EnhancedCryptoSystem:
    """Enhanced crypto trading system with real market data and detailed analysis"""
    
    def __init__(self):
        self.data_fetcher = RealMarketDataFetcher()
        self.predictor = EnhancedTimeSeriesPredictor()
        self.report_generator = HedgeFundReportGenerator()
        self.causal_system = CausalDAGSystem()
        self.portfolio_system = HedgeFundPortfolioSystem(self.causal_system, None)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        
    def run_comprehensive_analysis(self, symbols: List[str] = None, days: int = 30) -> Dict[str, Any]:
        """Run comprehensive analysis with real market data"""
        
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        logger.info(f"Starting comprehensive analysis for {symbols}")
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'symbols': symbols,
            'analysis_period_days': days,
            'market_data': {},
            'predictions': {},
            'causal_relationships': [],
            'portfolio_analysis': {},
            'trading_signals': {},
            'report': ''
        }
        
        try:
            # Step 1: Fetch real market data
            logger.info("Fetching real market data...")
            market_data = self._fetch_market_data(symbols, days)
            results['market_data'] = {symbol: df.to_dict('records') for symbol, df in market_data.items()}
            
            # Step 2: Get current prices
            current_prices = self.data_fetcher.get_current_prices(symbols)
            results['current_prices'] = current_prices
            
            # Step 3: Discover causal relationships
            logger.info("Discovering causal relationships...")
            causal_relationships = self._discover_causal_relationships(market_data)
            results['causal_relationships'] = causal_relationships
            
            # Step 4: Generate time series predictions
            logger.info("Generating time series predictions...")
            predictions = self._generate_predictions(market_data, symbols)
            results['predictions'] = predictions
            
            # Step 5: Generate trading signals
            logger.info("Generating trading signals...")
            trading_signals = self._generate_trading_signals(predictions)
            results['trading_signals'] = trading_signals
            
            # Step 6: Portfolio analysis
            logger.info("Performing portfolio analysis...")
            portfolio_analysis = self._analyze_portfolio(market_data, symbols, current_prices)
            results['portfolio_analysis'] = portfolio_analysis
            
            # Step 7: Generate comprehensive report
            logger.info("Generating hedge fund report...")
            report = self.report_generator.generate_comprehensive_report(
                market_data, predictions, causal_relationships, 
                portfolio_analysis, current_prices
            )
            results['report'] = report
            
            # Step 8: Save results
            self._save_results(results)
            
            logger.info("Comprehensive analysis completed successfully")
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            results['error'] = str(e)
        
        return results
    
    def _fetch_market_data(self, symbols: List[str], days: int) -> Dict[str, pd.DataFrame]:
        """Fetch real market data for all symbols"""
        market_data = {}
        
        for symbol in symbols:
            try:
                # Fetch crypto data
                crypto_data = self.data_fetcher.fetch_crypto_data([symbol], days)
                
                if not crypto_data.empty:
                    # Filter for this symbol
                    symbol_data = crypto_data[crypto_data['symbol'] == symbol].copy()
                    symbol_data = symbol_data.set_index('timestamp')
                    market_data[symbol] = symbol_data
                    logger.info(f"Fetched {len(symbol_data)} records for {symbol}")
                else:
                    logger.warning(f"No data fetched for {symbol}")
                    
            except Exception as e:
                logger.error(f"Failed to fetch data for {symbol}: {e}")
        
        return market_data
    
    def _discover_causal_relationships(self, market_data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """Discover causal relationships across all market data"""
        
        # Combine all market data
        combined_data = pd.DataFrame()
        
        for symbol, data in market_data.items():
            if data.empty:
                continue
                
            # Add symbol prefix to columns
            symbol_data = data.copy()
            symbol_data.columns = [f"{symbol}_{col}" for col in symbol_data.columns]
            
            if combined_data.empty:
                combined_data = symbol_data
            else:
                combined_data = combined_data.join(symbol_data, how='outer')
        
        if combined_data.empty:
            return []
        
        # Fill missing values
        combined_data = combined_data.fillna(method='ffill').fillna(0)
        
        # Discover causal relationships
        try:
            causal_graph = self.causal_system.discover_causal_graph(combined_data)
            
            # Convert to dictionary format
            relationships = []
            for rel in causal_graph.relationships:
                relationships.append({
                    'cause': rel.cause,
                    'effect': rel.effect,
                    'strength': rel.strength,
                    'confidence': rel.confidence,
                    'algorithm': rel.algorithm,
                    'p_value': rel.p_value
                })
            
            return relationships
            
        except Exception as e:
            logger.error(f"Causal discovery failed: {e}")
            return []
    
    def _generate_predictions(self, market_data: Dict[str, pd.DataFrame], symbols: List[str]) -> Dict[str, Dict]:
        """Generate time series predictions for all symbols"""
        
        predictions = {}
        
        for symbol in symbols:
            if symbol not in market_data or market_data[symbol].empty:
                continue
                
            try:
                data = market_data[symbol]
                
                # Prepare data for prediction
                X, y, features = self.predictor.prepare_data(data, symbol, sequence_length=24, prediction_horizon=7)
                
                if len(X) < 50:
                    logger.warning(f"Insufficient data for {symbol}: {len(X)} samples")
                    continue
                
                # Train model
                model_info = self.predictor.train_model(symbol, X, y, features)
                
                if model_info:
                    # Generate predictions
                    pred_data = self.predictor.predict_future(model_info, data, symbol, days=7)
                    predictions[symbol] = pred_data
                    logger.info(f"Generated predictions for {symbol}")
                else:
                    logger.warning(f"Failed to train model for {symbol}")
                    
            except Exception as e:
                logger.error(f"Prediction failed for {symbol}: {e}")
        
        return predictions
    
    def _generate_trading_signals(self, predictions: Dict[str, Dict]) -> Dict[str, Dict]:
        """Generate trading signals based on predictions"""
        
        signals = {}
        
        for symbol, pred_data in predictions.items():
            if pred_data:
                try:
                    signal_data = self.predictor.generate_trading_signals(pred_data)
                    signals[symbol] = signal_data
                except Exception as e:
                    logger.error(f"Signal generation failed for {symbol}: {e}")
        
        return signals
    
    def _analyze_portfolio(self, market_data: Dict[str, pd.DataFrame], 
                          symbols: List[str], current_prices: Dict[str, float]) -> Dict[str, Any]:
        """Analyze portfolio performance and allocation"""
        
        try:
            # Add assets to portfolio
            for symbol in symbols:
                if symbol in current_prices:
                    market_cap = current_prices[symbol] * 1e9  # Estimate market cap
                    self.portfolio_system.add_asset(
                        symbol, symbol.title(), AssetClass.CRYPTO, 
                        market_cap, 0.8  # 80% liquidity
                    )
            
            # Update market data
            combined_data = self._combine_market_data(market_data)
            if not combined_data.empty:
                self.portfolio_system.update_market_data(combined_data)
            
            # Generate portfolio views
            views = self.portfolio_system.generate_portfolio_views(combined_data)
            
            # Optimize portfolio
            if views:
                allocation = self.portfolio_system.optimize_portfolio(views)
            else:
                # Use equal weights as fallback
                equal_weight = 1.0 / len(symbols)
                allocation = {
                    'assets': {symbol: equal_weight for symbol in symbols},
                    'expected_return': 0.08,
                    'expected_volatility': 0.25,
                    'sharpe_ratio': 0.32
                }
            
            return {
                'allocation': allocation.assets if hasattr(allocation, 'assets') else allocation.get('assets', {}),
                'expected_return': allocation.expected_return if hasattr(allocation, 'expected_return') else allocation.get('expected_return', 0),
                'expected_volatility': allocation.expected_volatility if hasattr(allocation, 'expected_volatility') else allocation.get('expected_volatility', 0),
                'sharpe_ratio': allocation.sharpe_ratio if hasattr(allocation, 'sharpe_ratio') else allocation.get('sharpe_ratio', 0),
                'views_generated': len(views),
                'assets_analyzed': len(symbols)
            }
            
        except Exception as e:
            logger.error(f"Portfolio analysis failed: {e}")
            return {
                'allocation': {symbol: 1.0/len(symbols) for symbol in symbols},
                'expected_return': 0.05,
                'expected_volatility': 0.20,
                'sharpe_ratio': 0.25,
                'error': str(e)
            }
    
    def _combine_market_data(self, market_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Combine market data from all symbols"""
        
        combined_data = pd.DataFrame()
        
        for symbol, data in market_data.items():
            if data.empty:
                continue
                
            # Use close prices as the main metric
            close_data = data[['Close']].copy()
            close_data.columns = [f"{symbol}_close"]
            
            if combined_data.empty:
                combined_data = close_data
            else:
                combined_data = combined_data.join(close_data, how='outer')
        
        # Fill missing values
        combined_data = combined_data.fillna(method='ffill').fillna(0)
        
        return combined_data
    
    def _save_results(self, results: Dict[str, Any]) -> None:
        """Save results to files"""
        
        # Create output directory
        os.makedirs('output', exist_ok=True)
        
        # Save JSON results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_file = f'output/enhanced_analysis_{timestamp}.json'
        
        with open(json_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Save report
        report_file = f'output/hedge_fund_report_{timestamp}.txt'
        with open(report_file, 'w') as f:
            f.write(results['report'])
        
        logger.info(f"Results saved to {json_file} and {report_file}")

def main():
    """Main function to run enhanced analysis"""
    
    # Initialize system
    system = EnhancedCryptoSystem()
    
    # Define symbols to analyze
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    
    print("=" * 80)
    print("ENHANCED CRYPTOCURRENCY ANALYSIS SYSTEM")
    print("=" * 80)
    print(f"Analyzing: {', '.join(symbols)}")
    print(f"Analysis Period: 30 days")
    print("=" * 80)
    
    # Run comprehensive analysis
    results = system.run_comprehensive_analysis(symbols, days=30)
    
    if 'error' in results:
        print(f"Analysis failed: {results['error']}")
        return
    
    # Display summary
    print("\nANALYSIS SUMMARY:")
    print(f"- Symbols Analyzed: {len(results['symbols'])}")
    print(f"- Causal Relationships: {len(results['causal_relationships'])}")
    print(f"- Predictions Generated: {len(results['predictions'])}")
    print(f"- Trading Signals: {len(results['trading_signals'])}")
    
    # Display current prices
    print("\nCURRENT PRICES:")
    for symbol, price in results['current_prices'].items():
        print(f"- {symbol.upper()}: ${price:,.2f}")
    
    # Display predictions
    print("\n7-DAY PREDICTIONS:")
    for symbol, pred_data in results['predictions'].items():
        if pred_data:
            current = results['current_prices'].get(symbol, 0)
            predicted = pred_data['predictions'][-1]
            change = pred_data['predicted_change']
            print(f"- {symbol.upper()}: ${current:,.2f} → ${predicted:,.2f} ({change:+.1f}%)")
    
    # Display portfolio allocation
    print("\nRECOMMENDED ALLOCATION:")
    allocation = results['portfolio_analysis'].get('allocation', {})
    for symbol, weight in allocation.items():
        print(f"- {symbol.upper()}: {weight:.1%}")
    
    print(f"\nReport saved to: output/hedge_fund_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    print("=" * 80)

if __name__ == "__main__":
    main()







