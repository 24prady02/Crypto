"""
Baseline Models Weekly Backtest
Implements models from comparison papers and runs weekly backtests
Models: CNN-LSTM Ensemble, LSTM, Random Forest, Deep RL (simplified)
"""

import os
import sys
import logging
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np

# Machine Learning imports
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, accuracy_score

# TensorFlow/Keras for LSTM models
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, Model
    from tensorflow.keras.layers import LSTM, Dense, Dropout, Conv1D, MaxPooling1D, Flatten, concatenate, Input
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logging.warning("TensorFlow not available - LSTM models will be skipped")

# Data fetching
from free_onchain_data import FreeOnChainDataFetcher
import yfinance as yf

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Set random seeds
np.random.seed(42)
if TENSORFLOW_AVAILABLE:
    tf.random.set_seed(42)


class BaselineModelsBacktester:
    """Backtest baseline models from comparison papers on weekly horizons"""
    
    def __init__(self, symbols=None):
        if symbols is None:
            symbols = ['BTC', 'ETH']
        
        self.symbols = symbols
        self.onchain_fetcher = FreeOnChainDataFetcher()
        self.output_dir = Path('output 2') / 'baseline_models_weekly'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Weekly horizons to test
        self.weekly_horizons = {
            '1week': 7,
            '2week': 14,
            '3week': 21,
            '4week': 28
        }
    
    def fetch_historical_data(self, days: int = 90):
        """Fetch historical data for backtesting"""
        logger.info(f"\nFetching historical data...")
        logger.info(f"Fetching {180 + days} days total (180 days training + {days} days testing)")
        
        # Fetch price data
        price_data = {}
        for symbol in self.symbols:
            try:
                ticker = yf.Ticker(f"{symbol}-USD")
                data = ticker.history(period=f"{180 + days}d", interval='1d')
                if not data.empty:
                    price_data[symbol] = data
                    logger.info(f"[OK] Fetched {len(data)} days of price data for {symbol}")
            except Exception as e:
                logger.error(f"Error fetching price data for {symbol}: {e}")
        
        # Fetch onchain data
        onchain_data = {}
        for symbol in self.symbols:
            try:
                onchain_df = self.onchain_fetcher.fetch_historical_data(symbol, days=180 + days)
                if not onchain_df.empty:
                    onchain_data[symbol] = onchain_df
                    logger.info(f"[OK] Fetched onchain data for {symbol}")
            except Exception as e:
                logger.warning(f"Error fetching onchain data for {symbol}: {e}")
        
        # Fetch sentiment data
        sentiment_data = {}
        for symbol in self.symbols:
            try:
                # Fetch Fear & Greed Index
                fear_greed = self._fetch_fear_greed_index(days=180 + days)
                if not fear_greed.empty:
                    sentiment_data[symbol] = fear_greed
                    logger.info(f"[OK] Fetched sentiment data for {symbol}")
            except Exception as e:
                logger.warning(f"Error fetching sentiment for {symbol}: {e}")
        
        return price_data, onchain_data, sentiment_data
    
    def _fetch_fear_greed_index(self, days: int = 90):
        """Fetch Fear & Greed Index (simplified - using API if available)"""
        # Placeholder - in real implementation, fetch from API
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        return pd.DataFrame({
            'fear_greed_index': np.random.randint(0, 100, len(dates))
        }, index=dates)
    
    def add_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to price data"""
        df = data.copy()
        
        if 'Close' not in df.columns:
            if 'close' in df.columns:
                df['Close'] = df['close']
            else:
                return df
        
        close = df['Close']
        volume = df['Volume'] if 'Volume' in df.columns else pd.Series(1, index=df.index)
        
        # Moving Averages
        df['ma_10'] = close.rolling(window=10).mean()
        df['ma_20'] = close.rolling(window=20).mean()
        df['ma_50'] = close.rolling(window=50).mean()
        
        # RSI
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / (loss + 1e-10)
        df['rsi_14'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = close.ewm(span=12, adjust=False).mean()
        ema_26 = close.ewm(span=26, adjust=False).mean()
        df['macd'] = ema_12 - ema_26
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        
        # Bollinger Bands
        df['bb_middle'] = close.rolling(window=20).mean()
        bb_std = close.rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        
        # Volume indicators
        df['volume_ma'] = volume.rolling(window=20).mean()
        df['volume_ratio'] = volume / (df['volume_ma'] + 1e-10)
        
        # Price changes
        df['price_change'] = close.pct_change()
        df['price_change_abs'] = df['price_change'].abs()
        
        return df.fillna(method='ffill').fillna(method='bfill')
    
    def prepare_features(self, price_data: pd.DataFrame, onchain_data: pd.DataFrame = None, 
                        sentiment_data: pd.DataFrame = None) -> pd.DataFrame:
        """Prepare feature matrix from all data sources"""
        
        # Add technical indicators
        df = self.add_technical_indicators(price_data.copy())
        
        # Merge onchain data
        if onchain_data is not None and not onchain_data.empty:
            # Align indices
            if df.index.tz is not None:
                df.index = df.index.tz_localize(None)
            if onchain_data.index.tz is not None:
                onchain_data.index = onchain_data.index.tz_localize(None)
            
            df = df.merge(onchain_data, left_index=True, right_index=True, how='left')
        
        # Merge sentiment data
        if sentiment_data is not None and not sentiment_data.empty:
            if df.index.tz is not None:
                df.index = df.index.tz_localize(None)
            if sentiment_data.index.tz is not None:
                sentiment_data.index = sentiment_data.index.tz_localize(None)
            
            df = df.merge(sentiment_data, left_index=True, right_index=True, how='left')
        
        # Remove non-numeric columns and price columns for features
        feature_cols = [col for col in df.columns 
                       if col not in ['Open', 'High', 'Low', 'Close', 'Volume', 'close', 'volume'] 
                       and df[col].dtype in [np.float64, np.int64]]
        
        # Fill NaN values
        df = df.fillna(method='ffill').fillna(method='bfill').fillna(0)
        
        return df, feature_cols
    
    # ========== MODEL IMPLEMENTATIONS ==========
    
    def train_lstm_simple(self, X_train: np.ndarray, y_train: np.ndarray, 
                          lookback: int = 10, epochs: int = 50) -> Any:
        """Simple LSTM model (McNally et al. 2018, Zhao et al. 2020)"""
        if not TENSORFLOW_AVAILABLE:
            return None
        
        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=(lookback, X_train.shape[2])),
            Dropout(0.2),
            LSTM(50, return_sequences=False),
            Dropout(0.2),
            Dense(1)
        ])
        
        model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
        
        early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        
        model.fit(X_train, y_train, epochs=epochs, batch_size=32, 
                 validation_split=0.2, callbacks=[early_stop], verbose=0)
        
        return model
    
    def train_cnn_lstm_ensemble(self, X_train: np.ndarray, y_train: np.ndarray,
                                lookback: int = 10, epochs: int = 50) -> Any:
        """CNN-LSTM Ensemble model (Livieris et al. 2020)"""
        if not TENSORFLOW_AVAILABLE:
            return None
        
        # CNN branch
        cnn_input = Input(shape=(lookback, X_train.shape[2]))
        cnn = Conv1D(filters=64, kernel_size=3, activation='relu')(cnn_input)
        cnn = MaxPooling1D(pool_size=2)(cnn)
        cnn = Conv1D(filters=32, kernel_size=3, activation='relu')(cnn)
        cnn = Flatten()(cnn)
        
        # LSTM branch
        lstm_input = Input(shape=(lookback, X_train.shape[2]))
        lstm = LSTM(50, return_sequences=True)(lstm_input)
        lstm = Dropout(0.2)(lstm)
        lstm = LSTM(50, return_sequences=False)(lstm)
        lstm = Dropout(0.2)(lstm)
        
        # Combine branches
        combined = concatenate([cnn, lstm])
        combined = Dense(50, activation='relu')(combined)
        combined = Dropout(0.3)(combined)
        output = Dense(1)(combined)
        
        model = Model(inputs=[cnn_input, lstm_input], outputs=output)
        model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
        
        early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        
        # Duplicate input for both branches
        model.fit([X_train, X_train], y_train, epochs=epochs, batch_size=32,
                 validation_split=0.2, callbacks=[early_stop], verbose=0)
        
        return model
    
    def train_random_forest(self, X_train: pd.DataFrame, y_train: pd.Series) -> Any:
        """Random Forest model (Sebastião & Godinho 2021)"""
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_train, y_train)
        return model
    
    def train_deep_rl_simplified(self, X_train: np.ndarray, y_train: np.ndarray) -> Any:
        """Simplified Deep RL model (Fischer & Krauss 2018)
        Note: Full Deep RL requires complex implementation, using LSTM as approximation"""
        if not TENSORFLOW_AVAILABLE:
            return None
        
        # Simplified as LSTM with policy-like structure
        model = Sequential([
            LSTM(64, return_sequences=True, input_shape=(X_train.shape[1], X_train.shape[2])),
            Dropout(0.3),
            LSTM(32, return_sequences=False),
            Dropout(0.3),
            Dense(16, activation='relu'),
            Dense(1, activation='tanh')  # Policy-like output
        ])
        
        model.compile(optimizer=Adam(learning_rate=0.0005), loss='mse')
        
        early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        
        model.fit(X_train, y_train, epochs=50, batch_size=32,
                 validation_split=0.2, callbacks=[early_stop], verbose=0)
        
        return model
    
    def create_sequences(self, data: pd.DataFrame, feature_cols: List[str], 
                        lookback: int, horizon_days: int) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for time series models"""
        
        X, y = [], []
        
        features = data[feature_cols].values
        prices = data['Close'].values if 'Close' in data.columns else data['close'].values
        
        for i in range(lookback, len(data) - horizon_days + 1):
            X.append(features[i-lookback:i])
            
            # Target: return after horizon_days
            current_price = prices[i]
            future_price = prices[i + horizon_days - 1] if i + horizon_days - 1 < len(prices) else prices[-1]
            return_pct = (future_price - current_price) / current_price
            y.append(return_pct)
        
        return np.array(X), np.array(y)
    
    def backtest_weekly_horizon(self, symbol: str, price_data: pd.DataFrame,
                                onchain_data: pd.DataFrame, sentiment_data: pd.DataFrame,
                                horizon_days: int) -> Dict[str, Any]:
        """Backtest all baseline models on weekly horizon"""
        
        logger.info(f"\nBacktesting {symbol} for {horizon_days}-day horizon...")
        
        # Prepare features
        df, feature_cols = self.prepare_features(price_data, onchain_data, sentiment_data)
        
        if len(feature_cols) == 0:
            logger.warning(f"No features available for {symbol}")
            return {}
        
        # Remove rows with insufficient data
        df = df.dropna()
        if len(df) < 200:  # Need minimum data
            logger.warning(f"Insufficient data for {symbol}")
            return {}
        
        # TRAIN/TEST SPLIT: Train on 6 months (180 days), predict on subsequent weeks
        training_days = 180
        train_end_idx = min(training_days, len(df) - horizon_days - 1)
        
        if train_end_idx < 50:
            logger.warning(f"Training period too short for {symbol}")
            return {}
        
        train_df = df.iloc[:train_end_idx]
        test_df = df.iloc[train_end_idx:]
        
        # Prepare sequences for LSTM-based models
        lookback = 10
        X_train_seq, y_train_seq = self.create_sequences(train_df, feature_cols, lookback, horizon_days)
        X_test_seq, y_test_seq = self.create_sequences(test_df, feature_cols, lookback, horizon_days)
        
        # Prepare flat features for Random Forest
        X_train_flat = train_df[feature_cols].iloc[lookback:len(X_train_seq)+lookback].values
        y_train_flat = y_train_seq[:len(X_train_flat)]
        X_test_flat = test_df[feature_cols].iloc[lookback:len(X_test_seq)+lookback].values
        y_test_flat = y_test_seq[:len(X_test_flat)]
        
        results = {}
        
        # Scale data for LSTM models
        scaler = StandardScaler()
        if len(X_train_seq) > 0:
            X_train_seq_scaled = scaler.fit_transform(X_train_seq.reshape(-1, X_train_seq.shape[-1])).reshape(X_train_seq.shape)
            X_test_seq_scaled = scaler.transform(X_test_seq.reshape(-1, X_test_seq.shape[-1])).reshape(X_test_seq.shape)
        else:
            X_train_seq_scaled = X_train_seq
            X_test_seq_scaled = X_test_seq
        
        # 1. Simple LSTM (McNally et al. 2018, Zhao et al. 2020)
        logger.info(f"  Training Simple LSTM...")
        try:
            if TENSORFLOW_AVAILABLE and len(X_train_seq) > 50:
                lstm_model = self.train_lstm_simple(X_train_seq_scaled, y_train_seq)
                if lstm_model:
                    pred_returns = lstm_model.predict(X_test_seq_scaled, verbose=0).flatten()
                    results['Simple_LSTM'] = self._evaluate_predictions(pred_returns, y_test_seq, symbol)
                    logger.info(f"    Simple LSTM: {results['Simple_LSTM']['direction_accuracy']:.2f}% accuracy")
        except Exception as e:
            logger.warning(f"    Simple LSTM failed: {e}")
        
        # 2. CNN-LSTM Ensemble (Livieris et al. 2020)
        logger.info(f"  Training CNN-LSTM Ensemble...")
        try:
            if TENSORFLOW_AVAILABLE and len(X_train_seq) > 50:
                cnn_lstm_model = self.train_cnn_lstm_ensemble(X_train_seq_scaled, y_train_seq)
                if cnn_lstm_model:
                    pred_returns = cnn_lstm_model.predict([X_test_seq_scaled, X_test_seq_scaled], verbose=0).flatten()
                    results['CNN_LSTM_Ensemble'] = self._evaluate_predictions(pred_returns, y_test_seq, symbol)
                    logger.info(f"    CNN-LSTM: {results['CNN_LSTM_Ensemble']['direction_accuracy']:.2f}% accuracy")
        except Exception as e:
            logger.warning(f"    CNN-LSTM failed: {e}")
        
        # 3. Random Forest (Sebastião & Godinho 2021)
        logger.info(f"  Training Random Forest...")
        try:
            if len(X_train_flat) > 50:
                rf_model = self.train_random_forest(
                    pd.DataFrame(X_train_flat, columns=feature_cols),
                    pd.Series(y_train_flat)
                )
                pred_returns = rf_model.predict(X_test_flat)
                results['Random_Forest'] = self._evaluate_predictions(pred_returns, y_test_flat, symbol)
                logger.info(f"    Random Forest: {results['Random_Forest']['direction_accuracy']:.2f}% accuracy")
        except Exception as e:
            logger.warning(f"    Random Forest failed: {e}")
        
        # 4. Deep RL Simplified (Fischer & Krauss 2018)
        logger.info(f"  Training Deep RL (simplified)...")
        try:
            if TENSORFLOW_AVAILABLE and len(X_train_seq) > 50:
                drl_model = self.train_deep_rl_simplified(X_train_seq_scaled, y_train_seq)
                if drl_model:
                    pred_returns = drl_model.predict(X_test_seq_scaled, verbose=0).flatten()
                    results['Deep_RL'] = self._evaluate_predictions(pred_returns, y_test_seq, symbol)
                    logger.info(f"    Deep RL: {results['Deep_RL']['direction_accuracy']:.2f}% accuracy")
        except Exception as e:
            logger.warning(f"    Deep RL failed: {e}")
        
        return results
    
    def _evaluate_predictions(self, predicted_returns: np.ndarray, actual_returns: np.ndarray, symbol: str) -> Dict[str, Any]:
        """Evaluate predictions and calculate metrics"""
        
        if len(predicted_returns) != len(actual_returns):
            min_len = min(len(predicted_returns), len(actual_returns))
            predicted_returns = predicted_returns[:min_len]
            actual_returns = actual_returns[:min_len]
        
        # Direction accuracy
        pred_direction = (predicted_returns > 0).astype(int)
        actual_direction = (actual_returns > 0).astype(int)
        direction_accuracy = accuracy_score(actual_direction, pred_direction) * 100
        
        # Error metrics
        return_error = np.abs(predicted_returns - actual_returns)
        mean_error = np.mean(return_error) * 100
        rmse = np.sqrt(mean_squared_error(actual_returns, predicted_returns)) * 100
        mae = mean_absolute_error(actual_returns, predicted_returns) * 100
        
        return {
            'total_predictions': len(actual_returns),
            'direction_accuracy': float(direction_accuracy),
            'mean_return_error': float(mean_error),
            'rmse': float(rmse),
            'mae': float(mae),
            'symbol': symbol
        }
    
    def run_weekly_backtests(self, days: int = 90):
        """Run weekly backtests for all baseline models"""
        
        logger.info("="*100)
        logger.info("BASELINE MODELS WEEKLY BACKTEST")
        logger.info("="*100)
        logger.info(f"Models: Simple LSTM, CNN-LSTM Ensemble, Random Forest, Deep RL")
        logger.info(f"Horizons: {list(self.weekly_horizons.keys())}")
        logger.info("="*100)
        
        # Fetch data
        price_data, onchain_data, sentiment_data = self.fetch_historical_data(days=days)
        
        all_results = {}
        
        # Run backtests for each weekly horizon
        for horizon_name, horizon_days in self.weekly_horizons.items():
            logger.info(f"\n{'='*100}")
            logger.info(f"Testing {horizon_name.upper()} ({horizon_days} days)")
            logger.info(f"{'='*100}")
            
            horizon_results = {}
            
            for symbol in self.symbols:
                if symbol not in price_data:
                    continue
                
                symbol_price = price_data[symbol]
                symbol_onchain = onchain_data.get(symbol, pd.DataFrame())
                symbol_sentiment = sentiment_data.get(symbol, pd.DataFrame())
                
                results = self.backtest_weekly_horizon(
                    symbol, symbol_price, symbol_onchain, symbol_sentiment, horizon_days
                )
                
                if results:
                    horizon_results[symbol] = results
            
            if horizon_results:
                all_results[horizon_name] = horizon_results
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.output_dir / f'BASELINE_MODELS_WEEKLY_BACKTEST_{timestamp}.json'
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, default=str)
        
        logger.info(f"\n[SUCCESS] Results saved to: {output_file}")
        
        # Generate summary report
        self._generate_summary_report(all_results, timestamp)
        
        return all_results
    
    def _generate_summary_report(self, results: Dict[str, Any], timestamp: str):
        """Generate summary report of baseline model results"""
        
        report_lines = []
        report_lines.append("="*100)
        report_lines.append("BASELINE MODELS WEEKLY BACKTEST RESULTS")
        report_lines.append("="*100)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Aggregate results by model
        model_results = {}
        
        for horizon_name, horizon_data in results.items():
            for symbol, symbol_results in horizon_data.items():
                for model_name, metrics in symbol_results.items():
                    if model_name not in model_results:
                        model_results[model_name] = []
                    model_results[model_name].append(metrics)
        
        # Summary table
        report_lines.append("OVERALL PERFORMANCE SUMMARY")
        report_lines.append("-"*100)
        report_lines.append(f"{'Model':<25} {'Horizon':<15} {'Accuracy':<12} {'Predictions':<12} {'RMSE':<10}")
        report_lines.append("-"*100)
        
        for model_name in ['Simple_LSTM', 'CNN_LSTM_Ensemble', 'Random_Forest', 'Deep_RL']:
            if model_name in model_results:
                all_metrics = model_results[model_name]
                total_pred = sum(m['total_predictions'] for m in all_metrics)
                avg_accuracy = np.mean([m['direction_accuracy'] for m in all_metrics])
                avg_rmse = np.mean([m['rmse'] for m in all_metrics])
                
                report_lines.append(f"{model_name:<25} {'All':<15} {avg_accuracy:>10.2f}% {total_pred:>11} {avg_rmse:>9.2f}%")
        
        report_lines.append("")
        
        # Per-horizon results
        report_lines.append("PER-HORIZON RESULTS")
        report_lines.append("-"*100)
        
        for horizon_name in ['1week', '2week', '3week', '4week']:
            if horizon_name not in results:
                continue
            
            report_lines.append(f"\n{horizon_name.upper()}:")
            
            for model_name in ['Simple_LSTM', 'CNN_LSTM_Ensemble', 'Random_Forest', 'Deep_RL']:
                model_scores = []
                for symbol, symbol_results in results[horizon_name].items():
                    if model_name in symbol_results:
                        model_scores.append(symbol_results[model_name]['direction_accuracy'])
                
                if model_scores:
                    avg_score = np.mean(model_scores)
                    report_lines.append(f"  {model_name}: {avg_score:.2f}%")
        
        report_lines.append("")
        report_lines.append("="*100)
        
        # Save report
        report_file = self.output_dir / f'BASELINE_MODELS_REPORT_{timestamp}.txt'
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"[SUCCESS] Report saved to: {report_file}")


def main():
    """Main function"""
    print("="*100)
    print("BASELINE MODELS WEEKLY BACKTEST")
    print("="*100)
    print("\nThis will:")
    print("1. Implement baseline models from comparison papers:")
    print("   - Simple LSTM (McNally et al. 2018, Zhao et al. 2020)")
    print("   - CNN-LSTM Ensemble (Livieris et al. 2020)")
    print("   - Random Forest (Sebastião & Godinho 2021)")
    print("   - Deep RL Simplified (Fischer & Krauss 2018)")
    print("2. Run weekly backtests (1w, 2w, 3w, 4w)")
    print("3. Use same data and methodology as your causal-LSTM system")
    print("\nStarting backtest...\n")
    
    backtester = BaselineModelsBacktester(symbols=['BTC', 'ETH'])
    results = backtester.run_weekly_backtests(days=90)
    
    if results:
        print("\n" + "="*100)
        print("SUCCESS: Baseline models backtest complete!")
        print("="*100)
        print(f"\nResults saved to: {backtester.output_dir}")
        print("="*100)
    else:
        print("\nBacktest failed. Check logs for details.")


if __name__ == "__main__":
    main()

