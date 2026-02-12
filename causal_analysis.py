"""
Causal analysis functionality for the Crypto Trading System

NOTE: On-chain metrics now sourced from FREE APIs:
- Exchange flows, MVRV → CoinMetrics Community API (FREE)
- Hash rate, Difficulty → Blockchain.com API (FREE)
- Active addresses → CoinMetrics (FREE)
- SOPR → Approximated from price data
- No Glassnode subscription needed!
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.linear_model import LinearRegression, LassoCV
from sklearn.model_selection import KFold
try:
    from econml.dml import DML
    from econml.iv import DMLIV
    ECONML_AVAILABLE = True
except ImportError:
    ECONML_AVAILABLE = False
    logging.warning("EconML not available. Causal analysis will use simplified methods.")
from config import CryptoCausalConfig, StablecoinCausalConfig

class CryptoCausalAnalyzer:
    def __init__(self, config: CryptoCausalConfig):
        self.config = config
        self.effects = {}
        self.confidence_intervals = {}
        
    def estimate_crypto_effects(self, df: pd.DataFrame, symbol: str) -> Dict:
        """Estimate crypto-specific causal relationships
        
        Uses on-chain metrics from FREE sources:
        - exchange_netflow: CoinMetrics API (FREE)
        - mvrvt_ratio: CoinMetrics API (FREE)
        - hash_rate: Blockchain.com API (FREE)
        - active_addresses: CoinMetrics API (FREE)
        - difficulty: Blockchain.com API (FREE)
        - sopr: Approximated from price data
        - miner_outflow: Proxy from transaction data
        """
        
        crypto_relationships = {
            'exchange_flows': {
                'treatments': ['exchange_netflow', 'sopr'],
                'outcomes': ['next_1d_return', 'volatility_20'],
                'instruments': ['mvrvt_ratio', 'nupl']
            },
            'network_health': {
                'treatments': ['active_addresses'],
                'outcomes': ['next_5d_return', 'next_21d_return'],
                'instruments': ['transaction_volume', 'volatility_20']
            },
            'market_sentiment': {
                'treatments': ['fear_greed_index', 'social_volume'],
                'outcomes': ['next_1d_return', 'next_5d_return'],
                'instruments': ['weighted_sentiment', 'volatility_20']
            },
            'defi_metrics': {
                'treatments': ['tvl', 'dex_volume'],
                'outcomes': ['next_5d_return', 'next_21d_return'],
                'instruments': ['lending_rates', 'governance_activity']
            },
            'onchain_valuation': {
                'treatments': ['mvrvt_ratio', 'sopr', 'nupl'],
                'outcomes': ['next_1d_return', 'next_5d_return', 'next_21d_return'],
                'instruments': ['volatility_20', 'price_zscore_20']
            }
        }
        
        results = {}
        for relationship, config_rel in crypto_relationships.items():
            try:
                treatments = [t for t in config_rel['treatments'] if t in df.columns]
                outcomes = [o for o in config_rel['outcomes'] if o in df.columns]
                instruments = [i for i in config_rel['instruments'] if i in df.columns]
                
                if treatments and outcomes:
                    relationship_results = self._estimate_relationship_effects(
                        df, treatments, outcomes, instruments
                    )
                    results[relationship] = relationship_results
                    
            except Exception as e:
                logging.warning(f"Failed {relationship} analysis: {e}")
        
        return results
    
    def estimate_stablecoin_effects(self, df: pd.DataFrame, symbol: str) -> Dict:
        """Estimate stablecoin-specific causal relationships"""
        
        stablecoin_relationships = {
            'peg_stability': {
                'treatments': ['reserve_assets', 'redemption_volume', 'supply_growth'],
                'outcomes': ['next_1d_peg_deviation', 'next_5d_peg_deviation'],
                'instruments': ['collateral_ratio', 'liquidity_depth']
            },
            'yield_dynamics': {
                'treatments': ['lending_rates', 'borrowing_rates', 'tvl'],
                'outcomes': ['next_1d_yield_spread', 'next_5d_yield_spread'],
                'instruments': ['protocol_revenue', 'market_share']
            },
            'adoption_effects': {
                'treatments': ['mint_volume', 'supply_growth'],
                'outcomes': ['next_1d_return', 'next_5d_yield_spread'],
                'instruments': ['regulatory_risk_score', 'liquidity_depth']
            },
            'risk_factors': {
                'treatments': ['regulatory_risk_score', 'collateral_ratio'],
                'outcomes': ['next_1d_peg_deviation', 'volatility_20'],
                'instruments': ['reserve_assets', 'redemption_volume']
            }
        }
        
        results = {}
        for relationship, config_rel in stablecoin_relationships.items():
            try:
                treatments = [t for t in config_rel['treatments'] if t in df.columns]
                outcomes = [o for o in config_rel['outcomes'] if o in df.columns]
                instruments = [i for i in config_rel['instruments'] if i in df.columns]
                
                if treatments and outcomes:
                    relationship_results = self._estimate_stablecoin_relationship_effects(
                        df, treatments, outcomes, instruments
                    )
                    results[relationship] = relationship_results
                    
            except Exception as e:
                logging.warning(f"Failed {relationship} analysis: {e}")
        
        return results
    
    def _estimate_relationship_effects(self, df: pd.DataFrame, treatments: List[str], 
                                     outcomes: List[str], instruments: List[str]) -> Dict:
        """Estimate effects for a specific relationship"""
        
        relationship_results = {}
        
        for treatment in treatments:
            for outcome in outcomes:
                if treatment == outcome:
                    continue
                    
                try:
                    # Filter features - use only relevant numeric columns, exclude identifiers
                    exclude_cols = [treatment, outcome, 'Symbol'] + [col for col in df.columns if col.endswith('_index')]
                    features = [col for col in df.columns 
                               if col not in exclude_cols
                               and pd.api.types.is_numeric_dtype(df[col])
                               and not df[col].isna().all()]  # Exclude columns that are all NaN
                    
                    # Limit features to reasonable number to avoid overfitting
                    if len(features) > 15:
                        # Prioritize important features
                        priority_features = ['Close', 'Volume', 'volatility_20', 'hash_rate', 'active_addresses', 
                                           'exchange_netflow', 'mvrvt_ratio', 'fear_greed_index', 'social_volume']
                        features = [f for f in priority_features if f in features][:15]
                    
                    if len(features) < 2:
                        continue
                        
                    effect, ci, performance = self._dml_estimation(
                        df, treatment, outcome, features, instruments
                    )
                    
                    # Store ALL effects (not just large ones) for explanations
                    key = (treatment, outcome)
                    relationship_results[key] = {
                        'effect': effect,
                        'confidence_interval': ci,
                        'performance': performance,
                        'significant': abs(effect) > self.config.min_effect_size and ci[1] - ci[0] < abs(effect) * 3
                    }
                    
                    if relationship_results[key]['significant']:
                        logging.info(f"✓ Significant crypto effect {treatment} -> {outcome}: {effect:.4f}")
                    else:
                        logging.debug(f"  Small effect {treatment} -> {outcome}: {effect:.4f}")
                        
                except Exception as e:
                    logging.warning(f"Failed to estimate {treatment}->{outcome}: {e}")
                    
        return relationship_results
    
    def _estimate_stablecoin_relationship_effects(self, df: pd.DataFrame, treatments: List[str], 
                                                outcomes: List[str], instruments: List[str]) -> Dict:
        """Estimate effects for stablecoin relationships"""
        
        relationship_results = {}
        
        for treatment in treatments:
            for outcome in outcomes:
                if treatment == outcome:
                    continue
                    
                try:
                    features = [col for col in df.columns 
                               if col not in [treatment, outcome] 
                               and pd.api.types.is_numeric_dtype(df[col])]
                    
                    if len(features) < 2:
                        continue
                        
                    effect, ci, performance = self._dml_estimation(
                        df, treatment, outcome, features, instruments
                    )
                    
                    if (abs(effect) > self.config.min_effect_size and 
                        ci[1] - ci[0] < abs(effect) * 5):
                        
                        key = (treatment, outcome)
                        relationship_results[key] = {
                            'effect': effect,
                            'confidence_interval': ci,
                            'performance': performance
                        }
                        
                        logging.info(f"Stablecoin effect {treatment} -> {outcome}: {effect:.6f}")
                        
                except Exception as e:
                    logging.warning(f"Failed to estimate {treatment}->{outcome}: {e}")
                    
        return relationship_results
    
    def _dml_estimation(self, df: pd.DataFrame, treatment: str, outcome: str, 
                       features: List[str], instruments: List[str]) -> Tuple[float, Tuple, Dict]:
        """Double Machine Learning estimation"""
        
        # ========================================
        # CRITICAL: Remove NaN values before estimation
        # ========================================
        required_cols = features + [treatment, outcome]
        df_clean = df[required_cols].copy()
        
        # Drop rows with NaN in required columns
        initial_len = len(df_clean)
        df_clean = df_clean.dropna()
        
        # If too few samples remain, return zero effect
        if len(df_clean) < 50:  # Reduced from 100 to 50
            if initial_len > 0:
                logging.warning(f"Too few samples after NaN removal ({len(df_clean)}/{initial_len})")
            return 0.0, (0.0, 0.0), {'mse': 0.0, 'r2': 0.0}
        
        if len(df_clean) < initial_len * 0.5:
            logging.warning(f"Lost >50% of data to NaN ({len(df_clean)}/{initial_len}), results may be unreliable")
        
        effects = []
        performances = []
        
        kf = KFold(n_splits=self.config.cross_validation_folds, shuffle=True, random_state=42)
        
        for train_idx, test_idx in kf.split(df_clean):
            df_train = df_clean.iloc[train_idx]
            df_test = df_clean.iloc[test_idx]
            
            try:
                if ECONML_AVAILABLE:
                    model = DML(
                        model_y=GradientBoostingRegressor(n_estimators=100, random_state=42),
                        model_t=GradientBoostingRegressor(n_estimators=100, random_state=42),
                        model_final=GradientBoostingRegressor(n_estimators=100, random_state=42),
                        random_state=42
                    )
                    
                    model.fit(Y=df_train[outcome], T=df_train[treatment], X=df_train[features])
                    effect = model.effect(df_test[features]).mean()
                    effects.append(effect)
                    
                    y_pred = model.predict(df_test[features])
                    performance = self._calculate_performance_metrics(df_test[outcome], y_pred)
                    performances.append(performance)
                else:
                    # Simplified causal effect estimation without EconML
                    simple_model = LinearRegression()
                    X_simple = df_train[features + [treatment]]
                    simple_model.fit(X_simple, df_train[outcome])
                    effect = simple_model.coef_[len(features)]  # Treatment coefficient
                    effects.append(effect)
                    
                    y_pred = simple_model.predict(df_test[features + [treatment]])
                    performance = self._calculate_performance_metrics(df_test[outcome], y_pred)
                    performances.append(performance)
                
            except Exception as e:
                logging.warning(f"Causal estimation fold failed: {e}")
                continue
        
        if effects:
            final_effect = np.mean(effects)
            ci = self._calculate_bootstrap_ci(df, treatment, outcome, features, final_effect)
            avg_performance = self._average_performance_metrics(performances)
            return final_effect, ci, avg_performance
        else:
            return 0.0, (0.0, 0.0), {}
    
    def _calculate_bootstrap_ci(self, df: pd.DataFrame, treatment: str, outcome: str, 
                              features: List[str], point_estimate: float) -> Tuple[float, float]:
        """Calculate bootstrap confidence intervals"""
        effects = []
        n_samples = len(df)
        
        for _ in range(self.config.bootstrap_iterations):
            try:
                sample_indices = np.random.choice(n_samples, n_samples, replace=True)
                df_sample = df.iloc[sample_indices]
                
                simple_model = LinearRegression()
                X_bootstrap = df_sample[features + [treatment]]
                simple_model.fit(X_bootstrap, df_sample[outcome])
                effect = simple_model.coef_[features.index(treatment)] if treatment in features else 0
                effects.append(effect)
            except:
                continue
        
        if len(effects) > 0:
            alpha = 1 - self.config.confidence_threshold
            lower = np.percentile(effects, 100 * alpha / 2)
            upper = np.percentile(effects, 100 * (1 - alpha / 2))
            return (lower, upper)
        else:
            return (point_estimate * 0.5, point_estimate * 1.5)
    
    def _calculate_performance_metrics(self, y_true: pd.Series, y_pred: pd.Series) -> Dict[str, float]:
        """Calculate model performance metrics"""
        if len(y_true) == 0 or len(y_pred) == 0:
            return {}
            
        correlation = np.corrcoef(y_true, y_pred)[0, 1] if len(y_true) > 1 else 0
        return {
            'correlation': correlation,
            'r_squared': max(0, correlation ** 2)
        }
    
    def _average_performance_metrics(self, performances: List[Dict]) -> Dict[str, float]:
        """Average performance metrics across folds"""
        if not performances:
            return {}
            
        avg_metrics = {}
        for key in performances[0].keys():
            values = [p.get(key, 0) for p in performances if p.get(key) is not None]
            if values:
                avg_metrics[key] = np.mean(values)
        return avg_metrics
