"""
Real-Time Causal Prediction System (Optimized for Speed)
- Fetches real-time on-chain metrics and prices
- Creates individual causal DAGs for each coin
- Makes causal predictions for 1h, 4h, 1d horizons
- NO SYNTHETIC DATA - Only real data from free APIs

OPTIMIZATION CHANGES:
- Reduced data period: 5 days instead of 7 days (price data)
- Reduced onchain lookback: 14 days instead of 30 days
- Parallel data fetching for multiple symbols
- Optimized causal discovery: only PC and LiNGAM algorithms
- Parallelized correlation calculations
- Limited variable analysis: top 15 variables only
- Simplified technical indicators
- Fast mode: only 1h and 4h predictions (skips 24h)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import os
from typing import Dict, List, Tuple, Optional, Any
import yfinance as yf
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from causal_dag_system import CausalDAGSystem
from free_onchain_data import FreeOnChainDataFetcher

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RealTimeCausalPredictor:
    """Real-time causal prediction system with individual DAGs per coin"""
    
    def __init__(self, symbols: List[str] = None, fast_mode: bool = True):
        if symbols is None:
            symbols = ['BTC', 'ETH', 'BNB', 'ADA']
        
        self.symbols = symbols
        self.fast_mode = fast_mode  # Enable fast mode for reduced execution time
        self.onchain_fetcher = FreeOnChainDataFetcher()
        self.causal_systems = {}  # One DAG system per coin
        self.causal_graphs = {}   # Store discovered graphs
        
        # Symbol mappings
        self.symbol_map = {
            'BTC': {'yahoo': 'BTC-USD', 'onchain': 'BTC'},
            'ETH': {'yahoo': 'ETH-USD', 'onchain': 'ETH'},
            'BNB': {'yahoo': 'BNB-USD', 'onchain': 'BNB'},
            'ADA': {'yahoo': 'ADA-USD', 'onchain': 'ADA'},
            'SOL': {'yahoo': 'SOL-USD', 'onchain': None},  # SOL removed
            'USDT': {'yahoo': 'USDT-USD', 'onchain': None}  # USDT is stablecoin
        }
        
        # Initialize causal systems for each symbol
        for symbol in symbols:
            self.causal_systems[symbol] = CausalDAGSystem()
    
    def fetch_realtime_price_data(self, symbol: str, hours: int = 720) -> pd.DataFrame:
        """Fetch real-time price data from Yahoo Finance"""
        logger.info(f"Fetching real-time price data for {symbol}...")
        
        try:
            yahoo_symbol = self.symbol_map[symbol]['yahoo']
            ticker = yf.Ticker(yahoo_symbol)
            
            # Fetch hourly data - reduced period for faster execution
            period = "5d"  # Reduced to 5 days for faster processing
            price_data = ticker.history(period=period, interval="1h")
            
            if price_data.empty:
                logger.warning(f"⚠️ No price data for {symbol}")
                return pd.DataFrame()
            
            # Add technical indicators
            price_data = self._add_technical_indicators(price_data)
            
            logger.info(f"✅ Fetched {len(price_data)} hourly data points for {symbol}")
            return price_data
            
        except Exception as e:
            logger.error(f"❌ Error fetching price data for {symbol}: {e}")
            return pd.DataFrame()
    
    def fetch_realtime_onchain_data(self, symbol: str) -> pd.DataFrame:
        """Fetch real-time on-chain metrics (NO SYNTHETIC DATA)"""
        logger.info(f"Fetching real-time on-chain data for {symbol}...")
        
        try:
            # Fetch based on symbol
            if symbol == 'BTC':
                onchain_data = self.onchain_fetcher.fetch_btc_onchain_metrics(days=14)
            elif symbol == 'ETH':
                onchain_data = self.onchain_fetcher.fetch_ethereum_onchain_metrics(days=14)
            elif symbol == 'BNB':
                onchain_data = self.onchain_fetcher.fetch_bnb_onchain_metrics(days=14)
            elif symbol == 'ADA':
                onchain_data = self.onchain_fetcher.fetch_cardano_onchain_metrics(days=14)
            else:
                # SOL, USDT and others - limited onchain data available from free APIs
                logger.info(f"Limited onchain data available for {symbol} from free APIs")
                return pd.DataFrame()
            
            if onchain_data.empty:
                logger.warning(f"No on-chain data for {symbol} (NO SYNTHETIC DATA - returning empty)")
                return pd.DataFrame()
            
            logger.info(f"Fetched {len(onchain_data)} on-chain data points for {symbol}")
            return onchain_data
            
        except Exception as e:
            logger.error(f"Error fetching on-chain data for {symbol}: {e}")
            return pd.DataFrame()
    
    def _add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to price data"""
        df = df.copy()
        
        # Ensure Close column exists
        if 'Close' not in df.columns and 'close' in df.columns:
            df['Close'] = df['close']
        elif 'close' not in df.columns and 'Close' in df.columns:
            df['close'] = df['Close']
        
        close = df['Close'] if 'Close' in df.columns else df['close']
        
        # Moving averages
        df['ma_20'] = close.rolling(window=20).mean()
        df['ma_50'] = close.rolling(window=50).mean()
        df['ma_200'] = close.rolling(window=200).mean()
        
        # RSI
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi_14'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = close.ewm(span=12, adjust=False).mean()
        ema_26 = close.ewm(span=26, adjust=False).mean()
        df['macd'] = ema_12 - ema_26
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        
        # Bollinger Bands (simplified for speed)
        df['bb_middle'] = close.rolling(window=10).mean()
        bb_std = close.rolling(window=10).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        df['bb_position'] = (close - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'] + 1e-10)
        
        # Volume indicators (simplified)
        if 'Volume' in df.columns or 'volume' in df.columns:
            volume = df['Volume'] if 'Volume' in df.columns else df['volume']
            df['volume_ratio'] = volume / (volume.rolling(window=10).mean() + 1e-10)
        
        # Price changes
        df['price_change'] = close.pct_change()
        
        return df
    
    def combine_realtime_data(self, symbol: str) -> pd.DataFrame:
        """Combine real-time price and on-chain data (NO SYNTHETIC DATA)"""
        logger.info(f"Combining real-time data for {symbol}...")
        
        # Fetch price data
        price_data = self.fetch_realtime_price_data(symbol)
        if price_data.empty:
            logger.error(f"❌ No price data for {symbol} - cannot proceed (NO SYNTHETIC DATA)")
            return pd.DataFrame()
        
        # Fetch on-chain data
        onchain_data = self.fetch_realtime_onchain_data(symbol)
        
        # Merge data
        combined = price_data.copy()
        
        if not onchain_data.empty:
            # Merge on-chain data (daily frequency) with hourly price data
            # Handle timezone mismatch by converting to naive timestamps
            if combined.index.tz is not None:
                combined.index = combined.index.tz_localize(None)
            if onchain_data.index.tz is not None:
                onchain_data.index = onchain_data.index.tz_localize(None)
            
            # Resample onchain data to hourly to match price data frequency
            # Use forward fill to propagate daily values to hourly
            onchain_hourly = onchain_data.reindex(combined.index, method='ffill')
                
            # Now merge with same index
            combined = pd.concat([combined, onchain_hourly], axis=1)
            logger.info(f"✅ Merged on-chain data with price data for {symbol}")
        else:
            logger.info(f"⚠️ Using price data only for {symbol} (no onchain data available)")
        
        # Clean up: remove any remaining NaN columns that are all NaN
        combined = combined.dropna(axis=1, how='all')
        
        # Fill remaining NaN values with forward/backward fill (realistic interpolation)
        combined = combined.fillna(method='ffill').fillna(method='bfill')
        
        # Remove any infinite values
        combined = combined.replace([np.inf, -np.inf], np.nan)
        combined = combined.fillna(method='ffill').fillna(method='bfill')
        
        logger.info(f"✅ Combined data for {symbol}: {len(combined)} rows, {len(combined.columns)} columns")
        
        return combined
    
    def create_causal_dag(self, symbol: str, data: pd.DataFrame) -> bool:
        """Create causal DAG for specific symbol"""
        if data.empty:
            logger.error(f"❌ Cannot create DAG for {symbol}: No data")
            return False
        
        logger.info(f"\n{'='*80}")
        logger.info(f"Creating Causal DAG for {symbol}")
        logger.info(f"{'='*80}")
        
        try:
            # Prepare data for causal discovery
            numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()
            
            # Remove columns with too many NaN values (>50%)
            valid_cols = [col for col in numeric_cols if data[col].notna().sum() > len(data) * 0.5]
            
            if len(valid_cols) < 5:
                logger.warning(f"⚠️ Insufficient valid columns for {symbol} causal DAG ({len(valid_cols)} columns)")
                return False
            
            # Create subset with valid columns
            causal_data = data[valid_cols].copy()
            causal_data = causal_data.fillna(method='ffill').fillna(method='bfill').fillna(0)
            
            # Remove infinite values
            causal_data = causal_data.replace([np.inf, -np.inf], np.nan)
            causal_data = causal_data.fillna(0)
            
            # Discover causal graph
            causal_system = self.causal_systems[symbol]
            causal_graph = causal_system.discover_causal_graph(causal_data)
            
            # Store the graph
            self.causal_graphs[symbol] = causal_graph
            
            logger.info(f"✅ Created causal DAG for {symbol}")
            logger.info(f"   - Variables: {len(causal_graph.variables)}")
            logger.info(f"   - Relationships: {len(causal_graph.relationships)}")
            logger.info(f"   - Stability Score: {causal_graph.stability_score:.3f}")
            
            # Log key relationships
            price_vars = ['Close', 'close', 'price', 'Price']
            for rel in causal_graph.relationships[:10]:  # Show top 10
                if rel.effect in price_vars or rel.cause in price_vars:
                    logger.info(f"   - {rel.cause} → {rel.effect} (strength: {rel.strength:.3f}, confidence: {rel.confidence:.3f})")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error creating causal DAG for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_causal_features(self, symbol: str) -> List[str]:
        """Get causal features from the DAG - include all variables for richer predictions"""
        if symbol not in self.causal_graphs:
            return []
        
        graph = self.causal_graphs[symbol]
        
        # Get all unique causal features from relationships
        causal_features = []
        seen_causes = set()
        
        # First, get direct causes of price variables
        price_vars = ['Close', 'close', 'price', 'Price']
        for rel in graph.relationships:
            if rel.effect in price_vars and rel.cause not in seen_causes:
                causal_features.append(rel.cause)
                seen_causes.add(rel.cause)
        
        # If we have very few features, expand to include more variables from the DAG
        if len(causal_features) < 5:
            # Add other important variables from the graph
            for var in graph.variables:
                if var not in seen_causes and var not in price_vars:
                    # Prioritize onchain and technical indicator variables
                    if any(keyword in var.lower() for keyword in ['active', 'transaction', 'market', 'volume', 'ma_', 'rsi', 'macd', 'bb_', 'hash', 'difficulty', 'miner']):
                        causal_features.append(var)
                        seen_causes.add(var)
                    elif len(causal_features) < 10:  # Add any other variable if we still need more
                        causal_features.append(var)
                        seen_causes.add(var)
        
        # Limit to top 20 to avoid overfitting
        return causal_features[:20]
    
    def predict_causal_bayesian(self, symbol: str, data: pd.DataFrame, horizon_hours: int = 1) -> Dict[str, Any]:
        """Make causal prediction using Bayesian networks based on causal DAG"""
        if symbol not in self.causal_graphs:
            logger.error(f"❌ No causal DAG found for {symbol}")
            return {}
        
        try:
            # Try to use Bayesian networks (pgmpy) if available
            try:
                from pgmpy.models import BayesianNetwork
                from pgmpy.inference import VariableElimination
                from sklearn.linear_model import BayesianRidge
                BAYESIAN_AVAILABLE = True
            except ImportError:
                BAYESIAN_AVAILABLE = False
                logger.info(f"⚠️ pgmpy not available, using Bayesian Ridge Regression instead")
            
            # Get causal features from DAG
            causal_features = self.get_causal_features(symbol)
            
            if not causal_features:
                logger.warning(f"⚠️ No causal features found for {symbol}")
                return {}
            
            # Get current values
            if data.empty:
                return {}
            
            # Ensure we have price column (prefer 'close' over 'Close')
            price_cols = [col for col in data.columns if col.lower() in ['close', 'price']]
            if not price_cols:
                return {}
            
            # Prefer 'close' over 'Close' to avoid duplicates
            if 'close' in price_cols:
                price_col = 'close'
            else:
                price_col = price_cols[0]
            
            current_price = data[price_col].iloc[-1]
            
            # Prepare feature data
            feature_data = data[causal_features + [price_col]].copy()
            feature_data = feature_data.fillna(method='ffill').fillna(method='bfill').fillna(0)
            feature_data = feature_data.replace([np.inf, -np.inf], np.nan).fillna(0)
            
            if feature_data.empty or len(feature_data) < 20:
                return {}
            
            # Calculate returns as target
            feature_data['returns'] = feature_data[price_col].pct_change()
            feature_data = feature_data.dropna()
            
            if len(feature_data) < 10:
                return {}
            
            # Get latest feature values for prediction
            latest_features = feature_data[causal_features].iloc[-1].values
            latest_features_scaled = latest_features.reshape(1, -1)
            
            # Use Bayesian Ridge Regression for prediction (Bayesian approach)
            from sklearn.preprocessing import StandardScaler
            from sklearn.linear_model import BayesianRidge
            
            # Prepare training data
            X_train = feature_data[causal_features].values
            y_train = feature_data['returns'].values
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_latest_scaled = scaler.transform(latest_features_scaled)
            
            # Fit Bayesian Ridge Regression (Bayesian approach to linear regression)
            bayesian_model = BayesianRidge(compute_score=True, max_iter=300)
            bayesian_model.fit(X_train_scaled, y_train)
            
            # Predict return (mean prediction)
            predicted_return_mean, predicted_return_std = bayesian_model.predict(X_latest_scaled, return_std=True)
            predicted_return_mean = predicted_return_mean[0]
            predicted_return_std = predicted_return_std[0]
            
            # Adjust for time horizon
            horizon_adjustment = {
                1: 1.0,
                4: 0.9,
                24: 0.8
            }
            adjustment = horizon_adjustment.get(horizon_hours, 0.7)
            
            # Scale prediction by horizon
            predicted_return = predicted_return_mean * adjustment
            
            # Calculate confidence based on prediction uncertainty (Bayesian)
            # Lower std = higher confidence
            confidence = 1.0 / (1.0 + abs(predicted_return_std) * 10)
            confidence = np.clip(confidence, 0.1, 0.95)
            
            predicted_price = current_price * (1 + predicted_return)
            
            # Get causal contributions (feature importance from Bayesian model)
            causal_contributions = []
            feature_importance = np.abs(bayesian_model.coef_)
            
            for i, feature_name in enumerate(causal_features):
                # Include all features, regardless of importance
                contribution = bayesian_model.coef_[i] * (latest_features[i] / feature_data[feature_name].std() if feature_data[feature_name].std() > 0 else 1)
                causal_contributions.append({
                    'feature': feature_name,
                    'value': float(latest_features[i]),
                    'coefficient': float(bayesian_model.coef_[i]),
                    'importance': float(feature_importance[i]),
                    'effect': float(contribution)
                })
            
            # Sort by absolute effect
            causal_contributions = sorted(causal_contributions, key=lambda x: abs(x['effect']), reverse=True)
            
            return {
                'symbol': symbol,
                'current_price': float(current_price),
                'predicted_price': float(predicted_price),
                'predicted_return': float(predicted_return),
                'prediction_std': float(predicted_return_std),
                'confidence': float(confidence),
                'horizon_hours': horizon_hours,
                'causal_features_used': len(causal_features),
                'causal_contributions': causal_contributions,  # All causal features
                'method': 'Bayesian_Ridge_Regression',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Error making Bayesian causal prediction for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def predict_causal(self, symbol: str, data: pd.DataFrame, horizon_hours: int = 1) -> Dict[str, Any]:
        """Wrapper: Make causal prediction using Bayesian networks"""
        return self.predict_causal_bayesian(symbol, data, horizon_hours)
    
    def run_full_analysis(self) -> Dict[str, Any]:
        """Run full analysis: fetch data, create DAGs, make predictions"""
        logger.info("\n" + "="*80)
        logger.info("REAL-TIME CAUSAL PREDICTION SYSTEM")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Fast Mode: {self.fast_mode}")
        logger.info(f"NO SYNTHETIC DATA - Real data only")
        logger.info("="*80)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'symbols': self.symbols,
            'data_status': {},
            'causal_dags': {},
            'predictions': {}
        }
        
        # Step 1: Fetch and combine data for each symbol
        logger.info("\n" + "-"*80)
        logger.info("STEP 1: Fetching Real-Time Data")
        logger.info("-"*80)
        
        all_data = {}
        # Parallelize data fetching for speed
        with ThreadPoolExecutor(max_workers=3) as executor:
            future_to_symbol = {executor.submit(self.combine_realtime_data, symbol): symbol 
                               for symbol in self.symbols}
            
            for future in as_completed(future_to_symbol):
                symbol = future_to_symbol[future]
                try:
                    combined_data = future.result()
                    if not combined_data.empty:
                        all_data[symbol] = combined_data
                        results['data_status'][symbol] = {
                            'success': True,
                            'rows': len(combined_data),
                            'columns': len(combined_data.columns),
                            'has_onchain': len([col for col in combined_data.columns if 'onchain' in col.lower() or col in ['hash_rate', 'active_addresses', 'exchange_netflow']]) > 0
                        }
                    else:
                        results['data_status'][symbol] = {
                            'success': False,
                            'error': 'No data fetched (NO SYNTHETIC DATA)'
                        }
                        logger.warning(f"⚠️ Skipping {symbol} - no data available")
                except Exception as e:
                    logger.error(f"Error fetching data for {symbol}: {e}")
                    results['data_status'][symbol] = {'success': False, 'error': str(e)}
        
        # Step 2: Create causal DAGs for each symbol
        logger.info("\n" + "-"*80)
        logger.info("STEP 2: Creating Causal DAGs")
        logger.info("-"*80)
        
        for symbol, data in all_data.items():
            success = self.create_causal_dag(symbol, data)
            results['causal_dags'][symbol] = {
                'success': success,
                'relationships': len(self.causal_graphs[symbol].relationships) if success else 0,
                'variables': len(self.causal_graphs[symbol].variables) if success else 0
            }
        
        # Step 3: Make predictions for each time horizon
        logger.info("\n" + "-"*80)
        logger.info("STEP 3: Making Causal Predictions")
        logger.info("-"*80)
        
        # Use only 1h and 4h in fast mode, otherwise use all horizons
        horizons = [1, 4] if self.fast_mode else [1, 4, 24]  # 1 hour, 4 hours, 1 day
        
        for symbol, data in all_data.items():
            if symbol not in self.causal_graphs:
                continue
            
            symbol_predictions = {}
            for horizon in horizons:
                prediction = self.predict_causal(symbol, data, horizon)
                if prediction:
                    horizon_key = f"{horizon}h"
                    symbol_predictions[horizon_key] = prediction
                    
                    logger.info(f"\n{symbol} - {horizon}h Prediction:")
                    logger.info(f"  Current Price: ${prediction['current_price']:,.2f}")
                    logger.info(f"  Predicted Price: ${prediction['predicted_price']:,.2f}")
                    logger.info(f"  Expected Return: {prediction['predicted_return']*100:+.2f}%")
                    logger.info(f"  Confidence: {prediction['confidence']:.2%}")
                    logger.info(f"  Causal Features Used: {prediction['causal_features_used']}")
                    
                    if prediction['causal_contributions']:
                        logger.info(f"  Top Causal Factors:")
                        for contrib in prediction['causal_contributions'][:3]:
                            logger.info(f"    - {contrib['feature']}: {contrib['effect']*100:+.2f}% impact")
            
            results['predictions'][symbol] = symbol_predictions
        
        logger.info("\n" + "="*80)
        logger.info("ANALYSIS COMPLETE")
        logger.info("="*80)
        
        # Step 4: Generate trading signals with buy/sell rates and times
        logger.info("\n" + "-"*80)
        logger.info("STEP 4: Generating Trading Signals")
        logger.info("-"*80)
        
        results['trading_signals'] = self.generate_trading_signals(results['predictions'])
        
        return results
    
    def generate_trading_signals(self, predictions: Dict[str, Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Generate buy/sell signals with rates and times for each time horizon"""
        signals = {}
        
        for symbol, symbol_preds in predictions.items():
            symbol_signals = []
            
            for horizon_key, prediction in symbol_preds.items():
                if not prediction:
                    continue
                
                horizon_hours = prediction['horizon_hours']
                current_price = prediction['current_price']
                predicted_price = prediction['predicted_price']
                predicted_return = prediction['predicted_return']
                confidence = prediction['confidence']
                
                # Only generate signal if confidence is high enough and return is significant
                # Lowered threshold to 0.01% to capture more signals including ADA
                if confidence < 0.5 or abs(predicted_return) < 0.0001:  # 0.01% minimum return
                    continue
                
                # Determine direction
                direction = 'BUY' if predicted_return > 0 else 'SELL'
                
                # Calculate buy/sell rates and times
                now = datetime.now()
                
                if direction == 'BUY':
                    buy_rate = current_price
                    buy_time = now
                    sell_rate = predicted_price
                    sell_time = now + timedelta(hours=horizon_hours)
                    stop_loss = current_price * (1 - abs(predicted_return) * 0.5)  # 50% of expected move
                else:  # SELL/SHORT
                    # For SELL/SHORT signals:
                    # We short at current_price and cover at predicted_price (which is lower)
                    buy_rate = current_price  # Short entry price (we "buy" to exit short)
                    buy_time = now
                    sell_rate = predicted_price  # Short exit price (we "sell" to enter short)
                    sell_time = now + timedelta(hours=horizon_hours)
                    stop_loss = current_price * (1 + abs(predicted_return) * 0.5)  # Stop loss above entry for shorts
                
                # Calculate expected profit (always as decimal: 0.13 = 13%)
                if direction == 'BUY':
                    # Profit = (sell - buy) / buy
                    expected_profit_pct = ((sell_rate - buy_rate) / buy_rate)
                else:  # SELL/SHORT
                    # Profit = (entry_short - exit_short) / entry_short
                    # Entry short price (current) > Exit short price (predicted) = profit
                    expected_profit_pct = ((buy_rate - sell_rate) / buy_rate)
                
                # Risk/reward ratio
                if direction == 'BUY':
                    risk = abs(buy_rate - stop_loss)
                    reward = abs(sell_rate - buy_rate)
                else:
                    risk = abs(stop_loss - buy_rate)
                    reward = abs(buy_rate - sell_rate)
                
                risk_reward_ratio = reward / risk if risk > 0 else 0
                
                # Position size based on confidence and expected return
                position_size = min(abs(predicted_return) * confidence * 10, 0.2)  # Max 20% position
                
                signal = {
                    'symbol': symbol,
                    'action': direction,
                    'time_horizon': horizon_key,
                    'horizon_hours': horizon_hours,
                    'buy_rate': float(buy_rate),
                    'buy_time': buy_time.isoformat(),
                    'sell_rate': float(sell_rate),
                    'sell_time': sell_time.isoformat(),
                    'stop_loss': float(stop_loss),
                    'current_price': float(current_price),
                    'predicted_price': float(predicted_price),
                    'expected_return_pct': float(expected_profit_pct),
                    'confidence': float(confidence),
                    'risk_reward_ratio': float(risk_reward_ratio),
                    'position_size': float(position_size),
                    'causal_factors': prediction.get('causal_contributions', [])[:3],
                    'timestamp': now.isoformat()
                }
                
                symbol_signals.append(signal)
                
                # Log signal
                logger.info(f"\n{symbol} - {horizon_key} Signal:")
                logger.info(f"  Action: {direction}")
                logger.info(f"  Buy Rate: ${buy_rate:,.2f} at {buy_time.strftime('%Y-%m-%d %H:%M:%S')}")
                logger.info(f"  Sell Rate: ${sell_rate:,.2f} at {sell_time.strftime('%Y-%m-%d %H:%M:%S')}")
                logger.info(f"  Stop Loss: ${stop_loss:,.2f}")
                logger.info(f"  Expected Return: {expected_profit_pct:+.2f}%")
                logger.info(f"  Confidence: {confidence:.2%}")
                logger.info(f"  Risk/Reward: {risk_reward_ratio:.2f}")
                logger.info(f"  Position Size: {position_size:.2%}")
            
            signals[symbol] = symbol_signals
        
        return signals


if __name__ == "__main__":
    # Create predictor with fast_mode=False to include 1d predictions
    predictor = RealTimeCausalPredictor(symbols=['BTC', 'ETH', 'BNB', 'ADA'], fast_mode=False)
    
    # Run full analysis
    results = predictor.run_full_analysis()
    
    # Print detailed trading signals summary
    print("\n" + "="*80)
    print("TRADING SIGNALS SUMMARY - Buy/Sell Rates and Times")
    print("="*80)
    
    for symbol, signals in results.get('trading_signals', {}).items():
        if not signals:
            print(f"\n{symbol}: No trading signals generated")
            continue
        
        print(f"\n{symbol}: {len(signals)} Trading Signal(s)")
        print("-" * 80)
        
        for i, signal in enumerate(signals, 1):
            buy_time = datetime.fromisoformat(signal['buy_time'])
            sell_time = datetime.fromisoformat(signal['sell_time'])
            
            print(f"\nSignal #{i} - {signal['time_horizon']} Horizon:")
            print(f"  Action: {signal['action']}")
            print(f"  Buy Rate: ${signal['buy_rate']:,.4f}")
            print(f"  Buy Time: {buy_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"  Sell Rate: ${signal['sell_rate']:,.4f}")
            print(f"  Sell Time: {sell_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"  Stop Loss: ${signal['stop_loss']:,.4f}")
            print(f"  Expected Return: {signal['expected_return_pct']:+.2f}%")
            print(f"  Confidence: {signal['confidence']:.2%}")
            print(f"  Risk/Reward Ratio: {signal['risk_reward_ratio']:.2f}")
            print(f"  Position Size: {signal['position_size']:.2%}")
            
            if signal.get('causal_factors'):
                print(f"  Top Causal Factors:")
                for factor in signal['causal_factors'][:3]:
                    print(f"    - {factor.get('feature', 'N/A')}: {factor.get('effect', 0)*100:+.2f}% impact")
    
    print("\n" + "="*80)
    
    # Save results
    import json
    
    # Create output directory if it doesn't exist
    output_dir = 'output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Save to output directory
    filepath = os.path.join(output_dir, 'causal_predictions_results.json')
    with open(filepath, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    logger.info(f"\n[SUCCESS] Results saved to {filepath}")
    print(f"\n[SUCCESS] Complete results saved to: {filepath}")

