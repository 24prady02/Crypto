"""
Weekly Onchain Backtest and Current Predictions
Uses only onchain metrics for 1 week, 2 week, 3 week, and 4 week horizons
"""

import os
import sys
import logging
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict
import pandas as pd
import numpy as np

# Import systems
from backtest_historical_causal import HistoricalCausalBacktester
from causal_realtime_predictor import RealTimeCausalPredictor
from free_onchain_data import FreeOnChainDataFetcher

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WeeklyOnchainBacktester:
    """Historical backtesting with weekly horizons using onchain data"""
    
    def __init__(self, symbols=None):
        if symbols is None:
            symbols = ['BTC', 'ETH']
        
        self.symbols = symbols
        self.onchain_fetcher = FreeOnChainDataFetcher()
        self.output_dir = Path('output') / 'weekly_onchain_analysis'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Weekly horizons in days
        self.horizons = {
            '1week': 7,
            '2week': 14,
            '3week': 21,
            '4week': 28
        }
    
    def fetch_historical_onchain_data(self, days: int = 90) -> Dict[str, pd.DataFrame]:
        """Fetch historical onchain data from APIs"""
        
        historical_onchain = {}
        
        for symbol in self.symbols:
            try:
                logger.info(f"Fetching historical onchain data for {symbol}...")
                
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
    
    def fetch_historical_price_data(self, days: int = 90) -> pd.DataFrame:
        """Fetch historical price data"""
        
        try:
            import yfinance as yf
            
            symbol_map = {
                'BTC': 'BTC-USD',
                'ETH': 'ETH-USD'
            }
            
            all_data = []
            
            for symbol in self.symbols:
                yf_symbol = symbol_map.get(symbol, f"{symbol}-USD")
                
                try:
                    ticker = yf.Ticker(yf_symbol)
                    # Fetch daily data for weekly predictions
                    period_days = days + 30
                    data = ticker.history(period=f'{period_days}d', interval='1d')
                    
                    if not data.empty:
                        data = data.reset_index()
                        
                        # Handle different yfinance column names
                        rename_map = {}
                        if 'Datetime' in data.columns:
                            rename_map['Datetime'] = 'timestamp'
                        elif 'Date' in data.columns:
                            rename_map['Date'] = 'timestamp'
                        
                        rename_map.update({
                            'Open': 'open',
                            'High': 'high',
                            'Low': 'low',
                            'Close': 'close',
                            'Volume': 'volume'
                        })
                        
                        data = data.rename(columns=rename_map)
                        
                        # Keep only last N days
                        if 'timestamp' in data.columns:
                            data['timestamp'] = pd.to_datetime(data['timestamp'])
                            cutoff = data['timestamp'].max() - timedelta(days=days)
                            data = data[data['timestamp'] >= cutoff]
                        
                        data['symbol'] = symbol
                        all_data.append(data)
                        logger.info(f"[OK] Fetched {len(data)} daily data points for {symbol}")
                        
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
    
    def extract_onchain_features_only(self, data: pd.DataFrame) -> pd.DataFrame:
        """Extract only onchain features from data"""
        
        # Identify onchain columns
        onchain_keywords = [
            'hash_rate', 'difficulty', 'miner_revenue', 'active_addresses',
            'transaction_count', 'market_cap', 'price_usd', 'block_count',
            'exchange_netflow', 'exchange_inflow', 'exchange_outflow', 'mvrvt_ratio'
        ]
        
        onchain_cols = []
        for col in data.columns:
            if any(keyword in col.lower() for keyword in onchain_keywords):
                onchain_cols.append(col)
        
        if not onchain_cols:
            logger.warning("No onchain features found in data")
            return data  # Return original if no onchain features
        
        # Extract onchain features plus price (for target)
        feature_cols = onchain_cols + ['close', 'Close']
        available_cols = [col for col in feature_cols if col in data.columns]
        
        logger.info(f"Extracting onchain features: {available_cols}")
        
        return data[available_cols]
    
    def run_historical_backtest(self, days: int = 90):
        """Run historical backtest for weekly horizons"""
        
        logger.info("\n" + "="*80)
        logger.info("WEEKLY ONCHAIN HISTORICAL BACKTEST")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Period: Last {days} days")
        logger.info(f"Horizons: {', '.join(self.horizons.keys())}")
        logger.info("="*80)
        
        # Fetch historical data
        logger.info("\nFetching historical data...")
        historical_prices = self.fetch_historical_price_data(days=days)
        historical_onchain = self.fetch_historical_onchain_data(days=days)
        
        if historical_prices.empty:
            logger.error("Failed to fetch historical price data")
            return None
        
        # Run backtest for each weekly horizon
        all_results = {}
        
        for horizon_name, horizon_days in self.horizons.items():
            logger.info(f"\n--- Running backtest for {horizon_name} ({horizon_days} days) ---")
            
            results = self.backtest_single_horizon(
                historical_prices,
                historical_onchain,
                horizon_days
            )
            
            if results:
                all_results[horizon_name] = results
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.output_dir / f"WEEKLY_ONCHAIN_BACKTEST_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, default=str)
        
        logger.info(f"\n[SUCCESS] Historical backtest results saved to: {output_file}")
        
        # Generate report
        self.generate_historical_report(all_results, timestamp)
        
        return all_results
    
    def backtest_single_horizon(self, historical_prices: pd.DataFrame,
                                historical_onchain: Dict[str, pd.DataFrame],
                                horizon_days: int):
        """Backtest for a single weekly horizon"""
        
        from sklearn.linear_model import BayesianRidge
        from causal_dag_system import CausalDAGSystem
        
        results = {
            'horizon_days': horizon_days,
            'symbols': self.symbols,
            'predictions': {}
        }
        
        for symbol in self.symbols:
            logger.info(f"\nAnalyzing {symbol}...")
            
            # Get symbol price data
            symbol_prices = historical_prices[historical_prices['symbol'] == symbol].copy()
            if symbol_prices.empty:
                continue
            
            # Prepare data
            price_data = symbol_prices[['open', 'high', 'low', 'close', 'volume']].copy()
            price_data = price_data.rename(columns={
                'open': 'Open',
                'high': 'High',
                'low': 'Low',
                'close': 'Close',
                'volume': 'Volume'
            })
            
            # Merge onchain data
            if symbol in historical_onchain:
                onchain_df = historical_onchain[symbol]
                
                # Handle timezone
                if price_data.index.tz is not None:
                    price_data.index = price_data.index.tz_localize(None)
                if onchain_df.index.tz is not None:
                    onchain_df.index = onchain_df.index.tz_localize(None)
                
                # Merge daily data (no forward fill needed)
                price_data = price_data.merge(onchain_df, left_index=True, right_index=True, how='left')
                logger.info(f"[OK] Merged historical onchain data with price data for {symbol}")
            
            # Extract ONLY onchain features
            feature_data = self.extract_onchain_features_only(price_data)
            
            if len(feature_data.columns) < 3:
                logger.warning(f"Insufficient onchain features for {symbol}")
                continue
            
            # Clean data
            feature_data = feature_data.fillna(method='ffill').fillna(method='bfill').fillna(0)
            feature_data = feature_data.replace([np.inf, -np.inf], np.nan).fillna(0)
            
            # Remove columns with zero variance
            feature_data = feature_data.loc[:, feature_data.var() > 0]
            
            if len(feature_data.columns) < 3:
                logger.warning(f"After cleaning, insufficient features for {symbol}")
                continue
            
            # Get onchain feature names (exclude Close/close)
            onchain_features = [col for col in feature_data.columns 
                              if col not in ['Close', 'close']]
            
            if not onchain_features:
                logger.warning(f"No onchain features available for {symbol}")
                continue
            
            logger.info(f"Using {len(onchain_features)} onchain features for {symbol}")
            logger.info(f"Features: {', '.join(onchain_features[:5])}...")
            
            # Prepare training data
            X = feature_data[onchain_features].values
            y = feature_data['Close'].values if 'Close' in feature_data.columns else feature_data['close'].values
            
            # Train model
            model = BayesianRidge(compute_score=True)
            
            # Calculate lag in days (horizon_days)
            lag = horizon_days
            
            if len(X) > lag:
                model.fit(X[:-lag], y[lag:])
                
                # Make predictions
                predictions = []
                for i in range(len(X) - lag):
                    current_price = y[i]
                    X_pred = X[i:i+1]
                    future_price, future_std = model.predict(X_pred, return_std=True)
                    future_price = future_price[0]
                    
                    predicted_return = (future_price - current_price) / current_price
                    
                    predictions.append({
                        'timestamp': feature_data.index[i],
                        'current_price': current_price,
                        'predicted_price': future_price,
                        'predicted_return': predicted_return,
                        'prediction_std': future_std[0],
                        'horizon_days': horizon_days
                    })
                
                # Evaluate predictions
                evaluations = []
                sorted_indices = feature_data.index.sort_values()
                
                for pred in predictions:
                    try:
                        # Find index
                        pred_idx = None
                        for idx, ts in enumerate(sorted_indices):
                            if ts >= pred['timestamp']:
                                pred_idx = idx
                                break
                        
                        if pred_idx is None:
                            continue
                        
                        # Find future index
                        future_idx = pred_idx + lag
                        
                        if future_idx < len(sorted_indices):
                            future_time = sorted_indices[future_idx]
                            actual_price = y[future_idx] if future_idx < len(y) else None
                            
                            if actual_price:
                                actual_return = (actual_price - pred['current_price']) / pred['current_price']
                                
                                return_error = abs(pred['predicted_return'] - actual_return)
                                price_error = abs(pred['predicted_price'] - actual_price)
                                percent_error = (price_error / actual_price * 100) if actual_price > 0 else 0
                                
                                correct_direction = (
                                    (pred['predicted_return'] > 0 and actual_return > 0) or
                                    (pred['predicted_return'] < 0 and actual_return < 0)
                                )
                                
                                evaluations.append({
                                    'timestamp': pred['timestamp'].isoformat() if hasattr(pred['timestamp'], 'isoformat') else str(pred['timestamp']),
                                    'predicted_return': pred['predicted_return'],
                                    'actual_return': actual_return,
                                    'return_error': return_error,
                                    'price_error': price_error,
                                    'percent_error': percent_error,
                                    'correct_direction': correct_direction
                                })
                    except Exception as e:
                        continue
                
                if evaluations:
                    # Calculate performance metrics
                    df_eval = pd.DataFrame(evaluations)
                    
                    metrics = {
                        'total_predictions': len(evaluations),
                        'direction_accuracy': float(df_eval['correct_direction'].mean() * 100),
                        'mean_return_error': float(df_eval['return_error'].mean()),
                        'mean_percent_error': float(df_eval['percent_error'].mean()),
                        'rmse': float(np.sqrt((df_eval['return_error'] ** 2).mean())),
                        'mae': float(df_eval['return_error'].mean())
                    }
                    
                    results['predictions'][symbol] = {
                        'metrics': metrics,
                        'num_predictions': len(predictions),
                        'num_evaluations': len(evaluations),
                        'onchain_features_used': onchain_features
                    }
                    
                    logger.info(f"[OK] {symbol}: {len(evaluations)} evaluations, {metrics['direction_accuracy']:.2f}% accuracy")
        
        return results if results['predictions'] else None
    
    def generate_historical_report(self, results, timestamp):
        """Generate report for historical backtest"""
        
        report_lines = []
        report_lines.append("="*100)
        report_lines.append("WEEKLY ONCHAIN HISTORICAL BACKTEST REPORT")
        report_lines.append("="*100)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Overall summary
        report_lines.append("OVERALL SUMMARY")
        report_lines.append("-"*100)
        
        for horizon_name, data in results.items():
            report_lines.append("")
            report_lines.append(f"{horizon_name.upper()} HORIZON:")
            
            for symbol, pred_data in data.get('predictions', {}).items():
                metrics = pred_data.get('metrics', {})
                report_lines.append(f"  {symbol}:")
                report_lines.append(f"    Total Predictions: {metrics.get('total_predictions', 0)}")
                report_lines.append(f"    Direction Accuracy: {metrics.get('direction_accuracy', 0):.2f}%")
                report_lines.append(f"    Mean Return Error: {metrics.get('mean_return_error', 0):.6f}")
                report_lines.append(f"    RMSE: {metrics.get('rmse', 0):.6f}")
                report_lines.append(f"    Onchain Features Used: {len(pred_data.get('onchain_features_used', []))}")
        
        report_lines.append("")
        report_lines.append("="*100)
        report_lines.append("END OF REPORT")
        report_lines.append("="*100)
        
        # Save report
        report_file = self.output_dir / f"WEEKLY_ONCHAIN_BACKTEST_REPORT_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"[SUCCESS] Historical report saved to: {report_file}")
    
    def run_current_predictions(self):
        """Generate current predictions using weekly horizons with onchain data"""
        
        logger.info("\n" + "="*80)
        logger.info("WEEKLY ONCHAIN CURRENT PREDICTIONS")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Horizons: {', '.join(self.horizons.keys())}")
        logger.info("="*80)
        
        # Use RealTimeCausalPredictor to get current onchain data
        predictor = RealTimeCausalPredictor(symbols=self.symbols, fast_mode=True)
        
        # Fetch data (but we'll use our own prediction logic)
        logger.info("\nFetching current data...")
        
        all_results = {}
        
        for symbol in self.symbols:
            try:
                # Fetch current data
                combined_data = predictor.combine_realtime_data(symbol)
                
                if combined_data.empty:
                    logger.warning(f"No data for {symbol}")
                    continue
                
                # Extract only onchain features
                feature_data = self.extract_onchain_features_only(combined_data)
                
                # Clean data
                feature_data = feature_data.fillna(method='ffill').fillna(method='bfill').fillna(0)
                feature_data = feature_data.replace([np.inf, -np.inf], np.nan).fillna(0)
                feature_data = feature_data.loc[:, feature_data.var() > 0]
                
                # Get onchain features
                onchain_features = [col for col in feature_data.columns 
                                  if col not in ['Close', 'close']]
                
                if not onchain_features:
                    logger.warning(f"No onchain features for {symbol}")
                    continue
                
                logger.info(f"{symbol}: Using {len(onchain_features)} onchain features")
                
                # Prepare data
                from sklearn.linear_model import BayesianRidge
                from sklearn.preprocessing import StandardScaler
                
                X = feature_data[onchain_features].values
                y = feature_data['Close'].values if 'Close' in feature_data.columns else feature_data['close'].values
                
                if len(X) < 30:
                    logger.warning(f"Insufficient data for {symbol}")
                    continue
                
                # Scale features
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(X)
                
                # Make predictions for each horizon
                symbol_predictions = {}
                current_price = float(y[-1])
                
                for horizon_name, horizon_days in self.horizons.items():
                    # Use shorter lookback for longer horizons to simulate weekly prediction
                    lookback = min(horizon_days, len(X))
                    
                    if lookback > 0:
                        # Train on recent data
                        X_train = X_scaled[-lookback:]
                        y_train = y[-lookback:]
                        
                        # Fit model
                        model = BayesianRidge(compute_score=True)
                        model.fit(X_train, y_train)
                        
                        # Predict using latest features
                        X_latest = X_scaled[-1:].reshape(1, -1)
                        predicted_price, predicted_std = model.predict(X_latest, return_std=True)
                        predicted_price = float(predicted_price[0])
                        predicted_return = (predicted_price - current_price) / current_price
                        
                        symbol_predictions[horizon_name] = {
                            'current_price': current_price,
                            'predicted_price': predicted_price,
                            'predicted_return': predicted_return,
                            'prediction_std': float(predicted_std[0]),
                            'horizon_days': horizon_days,
                            'onchain_features_used': onchain_features[:10]
                        }
                        
                        logger.info(f"  {horizon_name}: ${current_price:,.2f} -> ${predicted_price:,.2f} ({predicted_return*100:+.2f}%)")
                
                if symbol_predictions:
                    all_results[symbol] = symbol_predictions
                
            except Exception as e:
                logger.error(f"Error predicting {symbol}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.output_dir / f"CURRENT_WEEKLY_ONCHAIN_PREDICTIONS_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, default=str)
        
        logger.info(f"\n[SUCCESS] Current predictions saved to: {output_file}")
        
        # Generate report
        self.generate_current_report(all_results, timestamp)
        
        return all_results
    
    def generate_current_report(self, results, timestamp):
        """Generate report for current predictions"""
        
        report_lines = []
        report_lines.append("="*100)
        report_lines.append("CURRENT WEEKLY ONCHAIN PREDICTIONS")
        report_lines.append("="*100)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        for symbol, predictions in results.items():
            report_lines.append(f"{symbol} PREDICTIONS (ONCHAIN METRICS ONLY)")
            report_lines.append("-"*100)
            report_lines.append("")
            
            for horizon_name, pred in predictions.items():
                report_lines.append(f"{horizon_name.upper()} HORIZON:")
                report_lines.append(f"  Current Price: ${pred.get('current_price', 0):,.2f}")
                report_lines.append(f"  Predicted Price: ${pred.get('predicted_price', 0):,.2f}")
                report_lines.append(f"  Expected Return: {pred.get('predicted_return', 0)*100:+.2f}%")
                report_lines.append(f"  Horizon: {pred.get('horizon_days', 0)} days")
                report_lines.append(f"  Onchain Features: {len(pred.get('onchain_features_used', []))}")
                report_lines.append("")
            
            report_lines.append("-"*100)
            report_lines.append("")
        
        report_lines.append("="*100)
        report_lines.append("END OF REPORT")
        report_lines.append("="*100)
        
        # Save report
        report_file = self.output_dir / f"CURRENT_WEEKLY_ONCHAIN_REPORT_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"[SUCCESS] Current predictions report saved to: {report_file}")
    
    def run_complete_analysis(self):
        """Run both historical backtest and current predictions"""
        
        logger.info("\n" + "="*100)
        logger.info("COMPREHENSIVE WEEKLY ONCHAIN ANALYSIS")
        logger.info("="*100)
        logger.info("This will:")
        logger.info("1. Run historical backtest using ONLY onchain metrics")
        logger.info("2. Generate current predictions using ONLY onchain metrics")
        logger.info("3. Analyze 1 week, 2 week, 3 week, and 4 week horizons")
        logger.info("="*100)
        
        # Run historical backtest
        historical_results = self.run_historical_backtest(days=90)
        
        # Run current predictions
        current_results = self.run_current_predictions()
        
        logger.info("\n" + "="*100)
        logger.info("ANALYSIS COMPLETE")
        logger.info("="*100)
        logger.info(f"\nAll results saved in: {self.output_dir}")
        logger.info("="*100)
        
        return {
            'historical': historical_results,
            'current': current_results
        }


def main():
    """Main function"""
    print("="*100)
    print("WEEKLY ONCHAIN BACKTEST & PREDICTION SYSTEM")
    print("="*100)
    print("\nThis system will:")
    print("1. Use ONLY onchain metrics for predictions")
    print("2. Analyze 1 week, 2 week, 3 week, and 4 week horizons")
    print("3. Run historical backtests and current predictions")
    print("\nStarting analysis...\n")
    
    # Create backtester
    backtester = WeeklyOnchainBacktester(symbols=['BTC', 'ETH'])
    
    # Run complete analysis
    results = backtester.run_complete_analysis()
    
    if results:
        print("\n" + "="*100)
        print("SUCCESS: Analysis complete!")
        print("="*100)
        print(f"\nCheck the following directory for results:")
        print(f"  - {backtester.output_dir}")
        print("="*100)
    else:
        print("\nAnalysis failed. Check logs for details.")


if __name__ == "__main__":
    main()

