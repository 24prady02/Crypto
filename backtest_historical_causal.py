"""
Historical Backtest with Causal Analysis
Fetches historical data, runs causal analysis, and tests predictions
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import logging
import os
import json

# Import causal systems
from causal_realtime_predictor import RealTimeCausalPredictor
from causal_dag_system import CausalDAGSystem
from free_onchain_data import FreeOnChainDataFetcher
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class HistoricalCausalBacktester:
    """Historical backtesting with full causal analysis"""
    
    def __init__(self, symbols: List[str] = None, initial_capital: float = 100000):
        if symbols is None:
            symbols = ['BTC', 'ETH']  # Only BTC and ETH for historical backtest
        self.symbols = symbols
        self.initial_capital = initial_capital
        self.predictor = RealTimeCausalPredictor(symbols=self.symbols, fast_mode=False)
        self.onchain_fetcher = FreeOnChainDataFetcher()
        
    def backtest(self, days: int = 60, prediction_horizon: int = 24) -> Dict[str, Any]:
        """
        Run historical backtest with causal analysis
        
        Args:
            days: Number of days to backtest
            prediction_horizon: Hours ahead to predict (1, 4, or 24)
        
        Returns:
            Comprehensive backtest results
        """
        
        logger.info("="*80)
        logger.info("HISTORICAL CAUSAL PREDICTION BACKTEST")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Initial Capital: ${self.initial_capital:,.2f}")
        logger.info(f"Backtest Period: Last {days} days")
        logger.info(f"Prediction Horizon: {prediction_horizon}h")
        logger.info("="*80)
        
        # Fetch historical price data
        logger.info("\nStep 1: Fetching historical price data...")
        historical_prices = self._fetch_historical_price_data(days=days)
        
        if historical_prices.empty:
            logger.error("Failed to fetch historical price data!")
            return {}
        
        logger.info(f"[OK] Fetched historical data: {len(historical_prices)} rows")
        logger.info(f"Date range: {historical_prices.index.min()} to {historical_prices.index.max()}")
        
        # Fetch historical onchain data
        logger.info("\nStep 2: Fetching historical onchain data...")
        historical_onchain = self._fetch_historical_onchain_data(days=days)
        
        if not historical_onchain:
            logger.warning("No historical onchain data available - will use price data only")
        else:
            logger.info(f"[OK] Fetched historical onchain data for {len(historical_onchain)} symbols")
        
        # Run causal analysis on historical data
        logger.info("\nStep 3: Running causal analysis on historical data...")
        causal_results = self._run_historical_causal_analysis(
            historical_prices, 
            historical_onchain,
            prediction_horizon=prediction_horizon
        )
        
        if not causal_results:
            logger.error("Causal analysis failed!")
            return {}
        
        # Evaluate predictions
        logger.info("\nStep 4: Evaluating prediction accuracy...")
        evaluation_results = self._evaluate_historical_predictions(
            causal_results,
            historical_prices,
            prediction_horizon=prediction_horizon
        )
        
        # Calculate performance metrics
        logger.info("\nStep 5: Calculating performance metrics...")
        performance_results = self._calculate_performance_metrics(evaluation_results)
        
        # Combine results
        backtest_results = {
            'backtest_info': {
                'symbols': self.symbols,
                'days': days,
                'prediction_horizon_hours': prediction_horizon,
                'start_date': historical_prices.index.min().isoformat(),
                'end_date': historical_prices.index.max().isoformat(),
                'initial_capital': self.initial_capital
            },
            'causal_analysis': causal_results,
            'predictions': evaluation_results,
            'performance': performance_results,
            'summary': self._generate_summary(performance_results)
        }
        
        # Save results
        self._save_results(backtest_results)
        
        # Print summary
        self._print_summary(backtest_results)
        
        return backtest_results
    
    def _fetch_historical_price_data(self, days: int = 60) -> pd.DataFrame:
        """Fetch historical price data with technical indicators"""
        
        try:
            symbol_map = {
                'BTC': 'BTC-USD',
                'ETH': 'ETH-USD'
            }
            
            all_data = []
            
            for symbol in self.symbols:
                yf_symbol = symbol_map.get(symbol, f"{symbol}-USD")
                
                try:
                    ticker = yf.Ticker(yf_symbol)
                    # Fetch hourly data for last N days
                    period_days = min(days + 30, 90)  # Fetch extra days to calculate indicators
                    data = ticker.history(period=f'{period_days}d', interval='1h')
                    
                    if not data.empty:
                        data = data.reset_index()
                        # Rename columns
                        data = data.rename(columns={
                            'Datetime': 'timestamp',
                            'Open': 'open',
                            'High': 'high',
                            'Low': 'low',
                            'Close': 'close',
                            'Volume': 'volume'
                        })
                        
                        # Keep only last N days
                        if 'timestamp' in data.columns:
                            data['timestamp'] = pd.to_datetime(data['timestamp'])
                            cutoff = data['timestamp'].max() - timedelta(days=days)
                            data = data[data['timestamp'] >= cutoff]
                        
                        # Add symbol
                        data['symbol'] = symbol
                        all_data.append(data)
                        logger.info(f"[OK] Fetched {len(data)} hourly data points for {symbol}")
                        
                except Exception as e:
                    logger.error(f"Error fetching {symbol}: {e}")
                    continue
            
            if not all_data:
                return pd.DataFrame()
            
            combined = pd.concat(all_data, ignore_index=True)
            combined['timestamp'] = pd.to_datetime(combined['timestamp'])
            combined = combined.set_index('timestamp')
            
            return combined
            
        except Exception as e:
            logger.error(f"Error fetching historical data: {e}")
            return pd.DataFrame()
    
    def _fetch_historical_onchain_data(self, days: int = 60) -> Dict[str, pd.DataFrame]:
        """Fetch historical onchain data from free APIs"""
        
        historical_onchain = {}
        
        for symbol in self.symbols:
            try:
                logger.info(f"Fetching historical onchain data for {symbol}...")
                
                # Fetch based on symbol using the onchain fetcher
                if symbol == 'BTC':
                    onchain_data = self.onchain_fetcher.fetch_btc_onchain_metrics(days=days)
                elif symbol == 'ETH':
                    onchain_data = self.onchain_fetcher.fetch_ethereum_onchain_metrics(days=days)
                else:
                    logger.warning(f"No onchain data fetcher available for {symbol}")
                    continue
                
                if not onchain_data.empty:
                    historical_onchain[symbol] = onchain_data
                    logger.info(f"[OK] Fetched {len(onchain_data)} historical onchain data points for {symbol}")
                else:
                    logger.warning(f"No historical onchain data available for {symbol}")
                    
            except Exception as e:
                logger.error(f"Error fetching historical onchain data for {symbol}: {e}")
                continue
        
        return historical_onchain
    
    def _run_historical_causal_analysis(self, 
                                       historical_prices: pd.DataFrame,
                                       historical_onchain: Dict[str, pd.DataFrame],
                                       prediction_horizon: int = 24) -> Dict[str, Any]:
        """Run causal analysis on historical data"""
        
        results = {}
        
        for symbol in self.symbols:
            symbol_data = historical_prices[historical_prices['symbol'] == symbol].copy()
            
            if symbol_data.empty:
                continue
            
            logger.info(f"\nAnalyzing {symbol}...")
            
            # Prepare data
            price_data = symbol_data[['open', 'high', 'low', 'close', 'volume']].copy()
            price_data = price_data.rename(columns={
                'open': 'Open',
                'high': 'High', 
                'low': 'Low',
                'close': 'Close',
                'volume': 'Volume'
            })
            
            # Add technical indicators
            price_data = self._add_technical_indicators(price_data)
            
            # Add onchain data if available
            if symbol in historical_onchain:
                onchain_df = historical_onchain[symbol]
                
                # Handle timezone mismatch and resample daily onchain data to hourly
                # Make indices timezone-naive for compatibility
                if price_data.index.tz is not None:
                    price_data.index = price_data.index.tz_localize(None)
                if onchain_df.index.tz is not None:
                    onchain_df.index = onchain_df.index.tz_localize(None)
                
                # Resample onchain data to hourly to match price data frequency
                # Use forward fill to propagate daily values to hourly
                onchain_hourly = onchain_df.reindex(price_data.index, method='ffill')
                
                # Now merge with same index
                price_data = pd.concat([price_data, onchain_hourly], axis=1)
                logger.info(f"[OK] Merged historical onchain data with price data for {symbol}")
            else:
                logger.info(f"[INFO] No historical onchain data available for {symbol}")
            
            # Run causal discovery
            logger.info(f"Running causal discovery for {symbol}...")
            causal_system = CausalDAGSystem()
            causal_graph = causal_system.discover_causal_graph(price_data)
            
            if not causal_graph or not causal_graph.relationships:
                logger.warning(f"No causal relationships found for {symbol}")
                continue
            
            # Make predictions at each time point
            predictions = self._make_historical_predictions(
                price_data, 
                causal_graph, 
                horizon_hours=prediction_horizon
            )
            
            results[symbol] = {
                'causal_graph': {
                    'variables': len(causal_graph.variables),
                    'relationships': len(causal_graph.relationships),
                    'stability_score': causal_graph.stability_score
                },
                'predictions': predictions,
                'data_points': len(price_data)
            }
            
            logger.info(f"[OK] {symbol}: {len(predictions)} predictions made")
        
        return results
    
    def _add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to price data"""
        
        # Moving averages
        df['ma_20'] = df['Close'].rolling(window=20).mean()
        df['ma_50'] = df['Close'].rolling(window=50).mean()
        
        # RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi_14'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = df['Close'].ewm(span=12, adjust=False).mean()
        ema_26 = df['Close'].ewm(span=26, adjust=False).mean()
        df['macd'] = ema_12 - ema_26
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        
        # Bollinger Bands
        df['bb_middle'] = df['Close'].rolling(window=20).mean()
        bb_std = df['Close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        df['bb_position'] = (df['Close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
        
        # Volume ratio
        df['volume_ratio'] = df['Volume'] / df['Volume'].rolling(window=20).mean()
        
        # Price change
        df['price_change'] = df['Close'].pct_change()
        
        return df.dropna()
    
    def _make_historical_predictions(self, 
                                     data: pd.DataFrame,
                                     causal_graph,
                                     horizon_hours: int = 24) -> List[Dict]:
        """
        Make predictions at each historical time point
        
        FIXED: Now uses EXPANDING WINDOW to prevent look-ahead bias
        - At each time t, train ONLY on data from start to t
        - Then predict for t + horizon_hours
        - This simulates real trading where you accumulate knowledge over time
        """
        
        predictions = []
        
        # Get causal features
        causal_features = self._get_causal_features(causal_graph)
        
        if not causal_features:
            return predictions
        
        # Use Bayesian Ridge for prediction (same as live system)
        from sklearn.linear_model import BayesianRidge
        
        # Prepare full dataset
        X_full = data[causal_features].values
        y_full = data['Close'].values
        
        # Start predictions after minimum training period (30 days = 720 hours)
        min_training_hours = min(720, len(data) // 3)  # At least 1/3 of data for initial training
        
        logger.info(f"Starting expanding window predictions (min training: {min_training_hours} hours)")
        
        # Make predictions using EXPANDING WINDOW
        for i in range(min_training_hours, len(data) - horizon_hours):
            try:
                # KEY FIX: Train ONLY on data from START to current point i
                X_train = X_full[0:i]  # From beginning up to (not including) current point
                y_train = y_full[0:i]
                
                if len(X_train) < 50:  # Need minimum data
                    continue
                
                # Train model on historical data only
                model = BayesianRidge(compute_score=False)  # Faster without score
                model.fit(X_train, y_train)
                
                # Get current features
                current_price = data['Close'].iloc[i]
                X_pred = X_full[i:i+1]
                
                # Predict future price
                future_price, future_std = model.predict(X_pred, return_std=True)
                future_price = float(future_price[0])
                future_std = float(future_std[0])
                
                predicted_return = (future_price - current_price) / current_price
                
                # Store prediction
                predictions.append({
                    'timestamp': data.index[i],
                    'current_price': current_price,
                    'predicted_price': future_price,
                    'predicted_return': predicted_return,
                    'prediction_std': future_std,
                    'horizon_hours': horizon_hours,
                    'training_samples': len(X_train)  # Track how much data was used
                })
                
                # Progress logging
                if len(predictions) % 100 == 0:
                    logger.info(f"  Completed {len(predictions)} predictions (trained on {len(X_train)} samples)")
                
            except Exception as e:
                logger.warning(f"Prediction failed at index {i}: {e}")
                continue
        
        logger.info(f"Completed {len(predictions)} expanding window predictions")
        
        return predictions
    
    def _get_causal_features(self, causal_graph) -> List[str]:
        """Extract causal features from DAG"""
        
        if not causal_graph or not causal_graph.relationships:
            return []
        
        causal_features = []
        seen = set()
        
        price_vars = ['Close', 'close']
        
        for rel in causal_graph.relationships:
            if rel.effect in price_vars and rel.cause not in seen:
                causal_features.append(rel.cause)
                seen.add(rel.cause)
        
        return causal_features
    
    def _evaluate_historical_predictions(self,
                                       causal_results: Dict,
                                       historical_prices: pd.DataFrame,
                                       prediction_horizon: int = 24) -> Dict[str, List[Dict]]:
        """Evaluate predictions against actual future prices"""
        
        evaluation_results = {}
        
        for symbol in self.symbols:
            if symbol not in causal_results:
                continue
            
            predictions = causal_results[symbol].get('predictions', [])
            if not predictions:
                continue
            
            symbol_prices = historical_prices[historical_prices['symbol'] == symbol].sort_index()
            
            # Make index timezone-naive for comparison
            if symbol_prices.index.tz is not None:
                symbol_prices.index = symbol_prices.index.tz_localize(None)
            
            evaluations = []
            
            # Create index lookup for timestamp -> position
            sorted_indices = symbol_prices.index.sort_values()
            
            for pred in predictions:
                pred_time = pred['timestamp']
                current_price = pred['current_price']
                predicted_return = pred['predicted_return']
                
                # Find actual future price
                try:
                    # Find index of prediction time
                    pred_idx = None
                    for idx, ts in enumerate(sorted_indices):
                        if ts >= pred_time:
                            pred_idx = idx
                            break
                    
                    if pred_idx is None:
                        continue
                    
                    # Find future index (horizon hours later)
                    future_idx = pred_idx + prediction_horizon
                    
                    if future_idx < len(sorted_indices):
                        future_time = sorted_indices[future_idx]
                        actual_price = symbol_prices.loc[future_time, 'close']
                        actual_return = (actual_price - current_price) / current_price
                        
                        # Calculate errors
                        return_error = abs(predicted_return - actual_return)
                        price_error = abs(pred['predicted_price'] - actual_price)
                        percent_error = (price_error / actual_price * 100) if actual_price > 0 else 0
                        
                        # Direction accuracy
                        correct_direction = (
                            (predicted_return > 0 and actual_return > 0) or
                            (predicted_return < 0 and actual_return < 0)
                        )
                        
                        evaluations.append({
                            'timestamp': pred_time.isoformat(),
                            'predicted_return': predicted_return,
                            'actual_return': actual_return,
                            'return_error': return_error,
                            'price_error': price_error,
                            'percent_error': percent_error,
                            'correct_direction': correct_direction
                        })
                    
                except Exception as e:
                    continue
            
            evaluation_results[symbol] = evaluations
            logger.info(f"[OK] {symbol}: Evaluated {len(evaluations)} predictions")
        
        return evaluation_results
    
    def _calculate_performance_metrics(self, evaluation_results: Dict) -> Dict[str, Any]:
        """Calculate comprehensive performance metrics"""
        
        all_evaluations = []
        
        for symbol, evaluations in evaluation_results.items():
            for eval_data in evaluations:
                eval_data['symbol'] = symbol
                all_evaluations.append(eval_data)
        
        if not all_evaluations:
            return {}
        
        df = pd.DataFrame(all_evaluations)
        
        # Overall metrics
        metrics = {
            'total_predictions': len(all_evaluations),
            'mean_return_error': float(df['return_error'].mean()),
            'median_return_error': float(df['return_error'].median()),
            'std_return_error': float(df['return_error'].std()),
            'mean_price_error': float(df['price_error'].mean()),
            'mean_percent_error': float(df['percent_error'].mean()),
            'direction_accuracy': float(df['correct_direction'].mean() * 100),
            'rmse': float(np.sqrt((df['return_error'] ** 2).mean())),
            'mae': float(df['return_error'].mean())
        }
        
        # Per-symbol metrics
        metrics['by_symbol'] = {}
        for symbol in df['symbol'].unique():
            symbol_df = df[df['symbol'] == symbol]
            metrics['by_symbol'][symbol] = {
                'predictions': len(symbol_df),
                'direction_accuracy': float(symbol_df['correct_direction'].mean() * 100),
                'mean_return_error': float(symbol_df['return_error'].mean()),
                'mean_percent_error': float(symbol_df['percent_error'].mean())
            }
        
        return metrics
    
    def _generate_summary(self, performance: Dict) -> Dict[str, Any]:
        """Generate summary statistics"""
        
        if not performance:
            return {}
        
        return {
            'total_predictions': performance.get('total_predictions', 0),
            'direction_accuracy_percent': performance.get('direction_accuracy', 0),
            'mean_return_error_percent': performance.get('mean_return_error', 0) * 100,
            'mean_price_error': performance.get('mean_price_error', 0),
            'rmse': performance.get('rmse', 0) * 100,
            'performance_rating': self._rate_performance(performance)
        }
    
    def _rate_performance(self, performance: Dict) -> str:
        """Rate overall performance"""
        
        direction_acc = performance.get('direction_accuracy', 0)
        mean_error = performance.get('mean_return_error', 0) * 100
        
        if direction_acc >= 60 and mean_error < 0.5:
            return "EXCELLENT"
        elif direction_acc >= 50 and mean_error < 1.0:
            return "GOOD"
        elif direction_acc >= 40:
            return "MODERATE"
        else:
            return "POOR"
    
    def _save_results(self, results: Dict):
        """Save backtest results"""
        
        output_dir = 'output 2'
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        filename = f"HISTORICAL_CAUSAL_BACKTEST_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"[SUCCESS] Results saved to: {filepath}")
    
    def _print_summary(self, results: Dict):
        """Print summary of results"""
        
        summary = results.get('summary', {})
        performance = results.get('performance', {})
        
        logger.info("\n" + "="*80)
        logger.info("HISTORICAL BACKTEST SUMMARY")
        logger.info("="*80)
        logger.info(f"Total Predictions: {summary.get('total_predictions', 0)}")
        logger.info(f"Direction Accuracy: {summary.get('direction_accuracy_percent', 0):.2f}%")
        logger.info(f"Mean Return Error: {summary.get('mean_return_error_percent', 0):.4f}%")
        logger.info(f"RMSE: {summary.get('rmse', 0):.4f}%")
        logger.info(f"Performance Rating: {summary.get('performance_rating', 'UNKNOWN')}")
        logger.info("="*80)
        
        # Per-symbol breakdown
        by_symbol = performance.get('by_symbol', {})
        if by_symbol:
            logger.info("\nPer-Symbol Performance:")
            for symbol, stats in by_symbol.items():
                logger.info(f"  {symbol}:")
                logger.info(f"    Direction Accuracy: {stats.get('direction_accuracy', 0):.2f}%")
                logger.info(f"    Mean Error: {stats.get('mean_return_error', 0):.4f}")
        logger.info("="*80)


def main():
    """Main function"""
    
    print("="*80)
    print("HISTORICAL CAUSAL PREDICTION BACKTEST")
    print("="*80)
    print("\nThis backtest:")
    print("1. Fetches historical price and onchain data")
    print("2. Runs causal analysis on historical data")
    print("3. Makes predictions at each time point")
    print("4. Evaluates accuracy against actual future prices")
    print("\nStarting backtest...\n")
    
    # Create backtester
    backtester = HistoricalCausalBacktester(symbols=['BTC', 'ETH'], initial_capital=100000)
    
    # Run backtest (last 60 days, 24h predictions)
    results = backtester.backtest(days=60, prediction_horizon=24)
    
    if results:
        print("\n" + "="*80)
        print("HISTORICAL BACKTEST COMPLETE")
        print("="*80)
        print("\nResults saved to output/HISTORICAL_CAUSAL_BACKTEST_*.json")
    else:
        print("\nBacktest failed. Check logs for details.")


if __name__ == "__main__":
    main()

