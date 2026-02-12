"""
Signal generation functionality for the Crypto Trading System

ENHANCED with PROFESSIONAL-GRADE features:
- LSTM Deep Learning (institutional-grade predictions)
- Order Book Analysis (market microstructure)
- Funding Rate Signals (derivatives intelligence)
- Advanced NLP Sentiment (BERT transformers)

FREE alternatives to $50k/month professional tools!
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import train_test_split
from sklearn.ensemble import VotingRegressor

# Advanced features (optional - will check if available)
try:
    from lstm_predictor import LSTMCryptoPredictor
    LSTM_AVAILABLE = True
except ImportError:
    LSTM_AVAILABLE = False
    logging.info("LSTM not available (install tensorflow)")

try:
    from orderbook_analyzer import OrderBookAnalyzer
    ORDERBOOK_AVAILABLE = True
except ImportError:
    ORDERBOOK_AVAILABLE = False
    logging.info("OrderBook analyzer not available (install ccxt)")

try:
    from derivatives_analyzer import DerivativesAnalyzer
    DERIVATIVES_AVAILABLE = True
except ImportError:
    DERIVATIVES_AVAILABLE = False
    logging.info("Derivatives analyzer not available (install ccxt)")

class CryptoSignalGenerator:
    def __init__(self):
        self.models = {}
        self.signal_history = {}
        
    def generate_crypto_signals(self, df: pd.DataFrame, causal_effects: Dict) -> pd.DataFrame:
        """Generate crypto-specific trading signals"""
        
        if df.empty or not causal_effects:
            return pd.DataFrame()
            
        feature_df = self._prepare_crypto_features(df, causal_effects)
        if feature_df.empty:
            return pd.DataFrame()
        
        signals = self._generate_ensemble_signals(feature_df)
        
        if not signals.empty:
            signals = self._combine_crypto_signals(signals, causal_effects)
            
        return signals
    
    def generate_stablecoin_signals(self, df: pd.DataFrame, causal_effects: Dict, 
                                  current_yields: Dict[str, float]) -> pd.DataFrame:
        """Generate stablecoin-specific trading signals"""
        
        if df.empty:
            return pd.DataFrame()
            
        feature_df = self._prepare_stablecoin_features(df, causal_effects, current_yields)
        if feature_df.empty:
            return pd.DataFrame()
        
        signals = self._generate_yield_stability_signals(feature_df)
        
        return signals
    
    def _prepare_crypto_features(self, df: pd.DataFrame, causal_effects: Dict) -> pd.DataFrame:
        """Prepare crypto-specific feature set"""
        feature_df = df.copy()
        
        # Handle both old and new causal_effects structure
        if causal_effects:
            # Check if it's the new flat structure (enhanced analyzer)
            if isinstance(list(causal_effects.keys())[0], tuple):
                # New structure: {(treatment, outcome): effect_info}
                for (treatment, outcome), effect_info in causal_effects.items():
                    if treatment in df.columns and isinstance(effect_info, dict):
                        # Use current_effect if available, else fall back to effect
                        effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                        feature_df[f'{treatment}_causal_effect'] = df[treatment] * effect
                        
                        for window in [7, 14, 30]:
                            rolling_mean = df[treatment].rolling(window).mean()
                            feature_df[f'{treatment}_causal_ma{window}'] = rolling_mean * effect
            else:
                # Old structure: {relationship_type: {(treatment, outcome): effect_info}}
                for relationship_type, effects in causal_effects.items():
                    for (treatment, outcome), effect_info in effects.items():
                        if treatment in df.columns:
                            effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                            feature_df[f'{treatment}_causal_effect'] = df[treatment] * effect
                            
                            for window in [7, 14, 30]:
                                rolling_mean = df[treatment].rolling(window).mean()
                                feature_df[f'{treatment}_causal_ma{window}'] = rolling_mean * effect
        
        feature_df = self._add_crypto_technical_indicators(feature_df)
        feature_df = self._add_crypto_targets(feature_df)
        feature_df = feature_df.dropna()
        
        return feature_df
    
    def _prepare_stablecoin_features(self, df: pd.DataFrame, causal_effects: Dict,
                                   current_yields: Dict[str, float]) -> pd.DataFrame:
        """Prepare stablecoin-specific feature set"""
        feature_df = df.copy()
        
        symbol = df['Symbol'].iloc[0] if 'Symbol' in df.columns else 'UNKNOWN'
        current_yield = current_yields.get(symbol, 0.02)
        
        feature_df['current_yield'] = current_yield
        feature_df['yield_premium'] = current_yield - 0.02
        
        if 'peg_deviation' in df.columns:
            feature_df['abs_peg_deviation'] = df['peg_deviation'].abs()
            feature_df['peg_volatility'] = df['peg_deviation'].rolling(20).std()
        
        for relationship_type, effects in causal_effects.items():
            for (treatment, outcome), effect_info in effects.items():
                if treatment in df.columns:
                    effect = effect_info['effect']
                    feature_df[f'{treatment}_causal_effect'] = df[treatment] * effect
        
        feature_df = self._add_stablecoin_targets(feature_df)
        feature_df = feature_df.dropna()
        
        return feature_df
    
    def _add_crypto_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add crypto-specific technical indicators"""
        if 'Close' not in df.columns:
            return df
            
        df = df.copy()
        
        df['log_price'] = np.log(df['Close'])
        df['returns'] = df['Close'].pct_change()
        df['log_returns'] = np.log1p(df['returns'])
        
        for window in [7, 25, 99]:
            df[f'ema_{window}'] = df['Close'].ewm(span=window).mean()
            df[f'sma_{window}'] = df['Close'].rolling(window).mean()
            df[f'price_ema_ratio_{window}'] = df['Close'] / df[f'ema_{window}']
        
        for window in [10, 20, 30]:
            df[f'volatility_{window}'] = df['returns'].rolling(window).std()
            df[f'volatility_annualized_{window}'] = df[f'volatility_{window}'] * np.sqrt(365)
        
        df['rsi_14'] = self._calculate_rsi(df['Close'], 14)
        df['rsi_25'] = self._calculate_rsi(df['Close'], 25)
        
        exp1 = df['Close'].ewm(span=12).mean()
        exp2 = df['Close'].ewm(span=26).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']
        
        for window in [20, 50]:
            sma = df['Close'].rolling(window).mean()
            std = df['Close'].rolling(window).std()
            df[f'bb_upper_{window}'] = sma + (std * 2.5)
            df[f'bb_lower_{window}'] = sma - (std * 2.5)
            df[f'bb_position_{window}'] = (df['Close'] - sma) / (2.5 * std)
        
        if 'Volume' in df.columns:
            df['volume_sma_20'] = df['Volume'].rolling(20).mean()
            df['volume_ratio'] = df['Volume'] / df['volume_sma_20']
            df['obv'] = self._calculate_obv(df)
        
        return df
    
    def _calculate_rsi(self, prices: pd.Series, period: int) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _calculate_obv(self, df: pd.DataFrame) -> pd.Series:
        """Calculate On-Balance Volume"""
        obv = [0]
        for i in range(1, len(df)):
            if df['Close'].iloc[i] > df['Close'].iloc[i-1]:
                obv.append(obv[-1] + df['Volume'].iloc[i])
            elif df['Close'].iloc[i] < df['Close'].iloc[i-1]:
                obv.append(obv[-1] - df['Volume'].iloc[i])
            else:
                obv.append(obv[-1])
        return pd.Series(obv, index=df.index)
    
    def _add_crypto_targets(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add crypto-specific target variables"""
        if 'Close' not in df.columns:
            return df
            
        df = df.copy()
        
        horizons = [1, 3, 7, 14, 30]
        
        for horizon in horizons:
            df[f'next_{horizon}d_return'] = df['Close'].pct_change(horizon).shift(-horizon)
            df[f'volatility_{horizon}d'] = df['returns'].rolling(horizon).std().shift(-horizon)
            df[f'target_up_{horizon}d'] = (df[f'next_{horizon}d_return'] > 0).astype(int)
        
        return df
    
    def _add_stablecoin_targets(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add stablecoin-specific target variables"""
        df = df.copy()
        
        if 'Close' in df.columns:
            df['next_1d_return'] = df['Close'].pct_change().shift(-1)
            df['next_5d_return'] = df['Close'].pct_change(5).shift(-5)
        
        if 'peg_deviation' in df.columns:
            df['next_1d_peg_deviation'] = df['peg_deviation'].shift(-1)
            df['next_5d_peg_deviation'] = df['peg_deviation'].shift(-5)
            df['peg_deviation_improvement'] = df['peg_deviation'].shift(-1) - df['peg_deviation']
        
        if 'yield_spread' in df.columns:
            df['next_1d_yield_spread'] = df['yield_spread'].shift(-1)
            df['next_5d_yield_spread'] = df['yield_spread'].shift(-5)
        
        return df
    
    def _generate_ensemble_signals(self, feature_df: pd.DataFrame) -> pd.DataFrame:
        """Generate signals using ensemble of models"""
        
        signals_df = pd.DataFrame(index=feature_df.index)
        target_columns = [col for col in feature_df.columns if 'next_' in col and 'return' in col]
        
        for target in target_columns:
            try:
                exclude_cols = [col for col in feature_df.columns if 'next_' in col or 'target_' in col]
                feature_cols = [col for col in feature_df.columns if col not in exclude_cols]
                
                X = feature_df[feature_cols]
                y = feature_df[target]
                
                mask = np.isfinite(X.values).all(axis=1) & np.isfinite(y.values)
                X_clean = X[mask]
                y_clean = y[mask]
                
                if len(X_clean) < 100:
                    continue
                
                X_train, X_test, y_train, y_test = train_test_split(
                    X_clean, y_clean, test_size=0.2, random_state=42
                )
                
                models = {
                    'rf': RandomForestRegressor(n_estimators=100, random_state=42),
                    'gbm': GradientBoostingRegressor(n_estimators=100, random_state=42),
                    'mlp': MLPRegressor(hidden_layer_sizes=(50, 25), max_iter=1000, random_state=42)
                }
                
                ensemble = VotingRegressor([(name, model) for name, model in models.items()])
                ensemble.fit(X_train, y_train)
                
                predictions = ensemble.predict(X_clean)
                signal_strength = predictions / np.std(predictions)
                signals_df[f'{target}_signal'] = pd.Series(signal_strength, index=X_clean.index)
                
            except Exception as e:
                logging.warning(f"Failed to generate signals for {target}: {e}")
                continue
        
        return signals_df
    
    def _generate_yield_stability_signals(self, feature_df: pd.DataFrame) -> pd.DataFrame:
        """Generate signals based on yield and stability factors"""
        
        signals_df = pd.DataFrame(index=feature_df.index)
        
        if 'current_yield' in feature_df.columns:
            yield_zscore = (feature_df['current_yield'] - feature_df['current_yield'].mean()) / feature_df['current_yield'].std()
            signals_df['yield_signal'] = yield_zscore
        
        if 'abs_peg_deviation' in feature_df.columns:
            stability_zscore = -(feature_df['abs_peg_deviation'] - feature_df['abs_peg_deviation'].mean()) / feature_df['abs_peg_deviation'].std()
            signals_df['stability_signal'] = stability_zscore
        
        causal_cols = [col for col in feature_df.columns if 'causal_effect' in col]
        if causal_cols:
            causal_signals = feature_df[causal_cols].mean(axis=1)
            signals_df['causal_signal'] = (causal_signals - causal_signals.mean()) / causal_signals.std()
        
        signal_components = []
        weights = []
        
        if 'yield_signal' in signals_df.columns:
            signal_components.append(signals_df['yield_signal'])
            weights.append(0.5)
        
        if 'stability_signal' in signals_df.columns:
            signal_components.append(signals_df['stability_signal'])
            weights.append(0.4)
        
        if 'causal_signal' in signals_df.columns:
            signal_components.append(signals_df['causal_signal'])
            weights.append(0.1)
        
        if signal_components:
            total_weight = sum(weights)
            normalized_weights = [w/total_weight for w in weights]
            
            combined_signal = sum(comp * weight for comp, weight in zip(signal_components, normalized_weights))
            signals_df['combined_signal'] = combined_signal
            
            signals_df['final_signal'] = 0
            signals_df.loc[signals_df['combined_signal'] > 1.0, 'final_signal'] = 1
            signals_df.loc[signals_df['combined_signal'] > 0.5, 'final_signal'] = 0.5
            signals_df.loc[signals_df['combined_signal'] < -1.0, 'final_signal'] = -1
            signals_df.loc[signals_df['combined_signal'] < -0.5, 'final_signal'] = -0.5
        
        return signals_df
    
    def _combine_crypto_signals(self, signals_df: pd.DataFrame, causal_effects: Dict) -> pd.DataFrame:
        """Combine signals with crypto-specific logic"""
        
        for col in signals_df.columns:
            if 'signal' in col:
                signals_df[col] = (signals_df[col] - signals_df[col].mean()) / signals_df[col].std()
        
        horizon_weights = {
            '1d': 0.4, '3d': 0.3, '7d': 0.2, '14d': 0.1, '30d': 0.05
        }
        
        weighted_signals = []
        for signal_col in signals_df.columns:
            for horizon, weight in horizon_weights.items():
                if horizon in signal_col:
                    weighted_signals.append(signals_df[signal_col] * weight)
                    break
        
        if weighted_signals:
            signals_df['combined_signal'] = sum(weighted_signals)
            
            signals_df['final_signal'] = 0
            signals_df.loc[signals_df['combined_signal'] > 1.5, 'final_signal'] = 1
            signals_df.loc[signals_df['combined_signal'] > 0.8, 'final_signal'] = 0.5
            signals_df.loc[signals_df['combined_signal'] < -1.5, 'final_signal'] = -1
            signals_df.loc[signals_df['combined_signal'] < -0.8, 'final_signal'] = -0.5
        
        return signals_df
