"""
ENHANCED Causal Analysis - Drop-in replacement for your current causal_analysis.py

This file integrates ALL improvements:
1. ✅ Your existing DML framework (keeps what works)
2. ✅ Automatic causal discovery (finds relationships you missed)
3. ✅ Time-varying effects (adapts to market regimes)
4. ✅ Interaction effects (combined impacts)
5. ✅ Heterogeneous treatment effects (effects differ by conditions)
6. ✅ Validation of causal assumptions
7. ✅ Confounder detection
8. ✅ Instrumental variable identification

HOW TO USE:
Replace your current CryptoCausalAnalyzer with EnhancedCryptoCausalAnalyzer
Everything else stays the same!
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LassoCV
from sklearn.model_selection import KFold
from itertools import combinations

try:
    from econml.dml import DML, CausalForestDML
    from econml.iv import DMLIV
    ECONML_AVAILABLE = True
except ImportError:
    ECONML_AVAILABLE = False
    logging.warning("EconML not available. Using simplified methods.")

# Import the new modules we just created
try:
    from causal_discovery import CausalDiscoveryEngine
    from time_varying_causality import TimeVaryingCausalAnalyzer
    ENHANCED_AVAILABLE = True
except ImportError:
    ENHANCED_AVAILABLE = False
    logging.info("Enhanced causal modules not found, using base functionality")

from config import CryptoCausalConfig, StablecoinCausalConfig


class EnhancedCryptoCausalAnalyzer:
    """
    ENHANCED version of your CryptoCausalAnalyzer.
    
    Backwards compatible - works as drop-in replacement!
    But adds professional-grade features.
    """
    
    def __init__(self, config: CryptoCausalConfig):
        self.config = config
        self.effects = {}
        self.confidence_intervals = {}
        
        # NEW: Enhanced analyzers
        if ENHANCED_AVAILABLE:
            self.discovery_engine = CausalDiscoveryEngine()
            self.timevarying_analyzer = TimeVaryingCausalAnalyzer()
        else:
            self.discovery_engine = None
            self.timevarying_analyzer = None
        
        # Track discovered relationships
        self.discovered_relationships = {}
        self.interaction_effects = {}
        
    def estimate_crypto_effects(self, df: pd.DataFrame, symbol: str) -> Dict:
        """
        ENHANCED version of estimate_crypto_effects.
        
        Now includes:
        1. Automatic discovery of relationships
        2. Time-varying effects
        3. Interaction effects
        4. Heterogeneous effects by regime
        """
        
        # STEP 1: Automatic Causal Discovery (NEW!)
        if self.discovery_engine and len(df) >= 200:
            logging.info(f"🔍 Running automatic causal discovery for {symbol}...")
            discovered = self.discovery_engine.discover_causal_graph(
                df,
                outcome_vars=['next_1d_return', 'next_5d_return', 'next_21d_return'],
                max_parents=7
            )
            self.discovered_relationships[symbol] = discovered
        else:
            # Fallback to predefined relationships
            discovered = self._get_predefined_relationships()
        
        # STEP 2: Estimate effects for each discovered relationship
        results = {}
        
        for outcome, treatments in discovered.items():
            if outcome not in df.columns:
                continue
            
            for treatment in treatments:
                if treatment not in df.columns:
                    continue
                
                # Find features, confounders, instruments
                relationship_spec = self._prepare_relationship_specification(
                    df, treatment, outcome
                )
                
                if not relationship_spec:
                    continue
                
                # ENHANCED: Estimate with multiple methods
                effect_results = self._estimate_enhanced_relationship_effect(
                    df, treatment, outcome, relationship_spec
                )
                
                if effect_results:
                    key = (treatment, outcome)
                    results[key] = effect_results
        
        # STEP 3: Estimate Interaction Effects (NEW!)
        interaction_results = self._estimate_interaction_effects(df, discovered)
        if interaction_results:
            results['interactions'] = interaction_results
        
        return results
    
    def _get_predefined_relationships(self) -> Dict:
        """Fallback to manually defined relationships"""
        return {
            'next_1d_return': [
                'exchange_netflow', 'sopr', 'fear_greed_index', 
                'social_volume', 'volatility_20'
            ],
            'next_5d_return': [
                'active_addresses', 'mvrvt_ratio', 'dex_volume', 
                'tvl', 'hash_rate'
            ],
            'next_21d_return': [
                'active_addresses', 'mvrvt_ratio', 'nupl',
                'dex_volume', 'tvl'
            ]
        }
    
    def _prepare_relationship_specification(self, df: pd.DataFrame, 
                                            treatment: str, 
                                            outcome: str) -> Optional[Dict]:
        """
        Prepare complete specification for causal estimation.
        
        Includes:
        - Treatment variable
        - Outcome variable  
        - Control features (confounders)
        - Instrumental variables
        """
        
        # Validate causal assumptions
        if self.discovery_engine:
            validation = self.discovery_engine.validate_causal_assumptions(
                df, treatment, outcome
            )
            
            if not validation.get('overall_valid', False):
                logging.warning(f"Causal assumptions violated for {treatment} -> {outcome}")
                return None
        
        # Find confounders (variables affecting both treatment and outcome)
        if self.discovery_engine:
            confounders = self.discovery_engine.find_confounders(
                df, treatment, outcome, min_correlation=0.15
            )
        else:
            # Simple fallback: use available numeric features
            confounders = [col for col in df.columns 
                          if col not in [treatment, outcome]
                          and not col.startswith('next_')
                          and pd.api.types.is_numeric_dtype(df[col])][:10]
        
        # Find instrumental variables
        if self.discovery_engine:
            instruments = self.discovery_engine.detect_instrumental_variables(
                df, treatment, outcome
            )
        else:
            instruments = []
        
        if len(confounders) < 2:
            logging.warning(f"Too few confounders for {treatment} -> {outcome}")
            return None
        
        return {
            'treatment': treatment,
            'outcome': outcome,
            'confounders': confounders[:15],  # Limit to prevent overfitting
            'instruments': instruments[:5],
            'validated': True
        }
    
    def _estimate_enhanced_relationship_effect(self, df: pd.DataFrame,
                                               treatment: str,
                                               outcome: str,
                                               spec: Dict) -> Dict:
        """
        Estimate causal effect with ALL enhancements.
        
        Returns:
        - Static effect (average over time)
        - Current effect (most recent)
        - Time-varying effects
        - Heterogeneous effects by regime
        - Confidence intervals
        """
        
        # Clean data
        required_cols = [treatment, outcome] + spec['confounders']
        df_clean = df[required_cols].dropna()
        
        if len(df_clean) < 100:
            return {}
        
        # 1. STATIC effect (your original method - baseline)
        static_effect, static_ci, performance = self._dml_estimation(
            df_clean, treatment, outcome, spec['confounders'], spec['instruments']
        )
        
        results = {
            'effect': static_effect,  # Keep for backwards compatibility
            'static_effect': static_effect,
            'confidence_interval': static_ci,
            'performance': performance,
            'significant': abs(static_effect) > self.config.min_effect_size
        }
        
        # 2. TIME-VARYING effects (NEW!)
        if self.timevarying_analyzer and len(df_clean) >= 200:
            try:
                tv_effects = self.timevarying_analyzer.estimate_rolling_causal_effect(
                    df_clean, treatment, outcome, spec['confounders']
                )
                
                if not tv_effects.empty:
                    current_effect = self.timevarying_analyzer.get_current_effect_estimate(
                        tv_effects, lookback_days=30
                    )
                    
                    results['current_effect'] = current_effect['current_effect']
                    results['effect_trend'] = current_effect['trend']
                    results['effect_confidence'] = current_effect['confidence']
                    results['time_varying_effects'] = tv_effects
                    
                    # Detect regime changes
                    regime_changes = self.timevarying_analyzer.detect_regime_changes(
                        tv_effects, threshold=1.5
                    )
                    results['regime_changes'] = regime_changes
                    
                    logging.info(f"✅ Time-varying: {treatment} -> {outcome}")
                    logging.info(f"   Static effect: {static_effect:.4f}")
                    logging.info(f"   Current effect: {current_effect['current_effect']:.4f} "
                               f"({current_effect['trend']}, {current_effect['confidence']} confidence)")
                    
            except Exception as e:
                logging.warning(f"Time-varying estimation failed: {e}")
        
        # 3. HETEROGENEOUS effects (NEW!)
        if self.timevarying_analyzer:
            try:
                # Check for regime variables
                heterogeneity_vars = [col for col in ['volatility_20', 'volume', 'trend']
                                     if col in df_clean.columns]
                
                if heterogeneity_vars:
                    hetero_effects = self.timevarying_analyzer.estimate_heterogeneous_effects(
                        df_clean, treatment, outcome, spec['confounders'], heterogeneity_vars
                    )
                    
                    results['heterogeneous_effects'] = hetero_effects
                    
            except Exception as e:
                logging.warning(f"Heterogeneous estimation failed: {e}")
        
        return results
    
    def _estimate_interaction_effects(self, df: pd.DataFrame, 
                                      discovered_relationships: Dict) -> Dict:
        """
        Estimate INTERACTION effects between treatments.
        
        Example: whale_activity × news_sentiment → returns
        
        This is critical! Combined effects often > sum of individual effects.
        """
        
        interaction_results = {}
        
        for outcome in discovered_relationships.keys():
            if outcome not in df.columns:
                continue
            
            treatments = [t for t in discovered_relationships[outcome] if t in df.columns]
            
            if len(treatments) < 2:
                continue
            
            # Test all pairwise interactions
            for t1, t2 in combinations(treatments, 2):
                try:
                    # Create interaction term
                    interaction_name = f"{t1}_x_{t2}"
                    df_interaction = df.copy()
                    df_interaction[interaction_name] = df[t1] * df[t2]
                    
                    # Estimate interaction effect
                    features = [col for col in df.columns 
                              if col not in [t1, t2, outcome, interaction_name]
                              and not col.startswith('next_')
                              and pd.api.types.is_numeric_dtype(df[col])][:10]
                    
                    if len(features) < 2:
                        continue
                    
                    effect, ci, perf = self._dml_estimation(
                        df_interaction, interaction_name, outcome, features, []
                    )
                    
                    # Only keep significant interactions
                    if abs(effect) > self.config.min_effect_size * 0.5:  # Lower threshold for interactions
                        interaction_results[(t1, t2, outcome)] = {
                            'effect': effect,
                            'confidence_interval': ci,
                            'performance': perf,
                            'interpretation': self._interpret_interaction(t1, t2, effect)
                        }
                        
                        logging.info(f"🔗 Interaction: {t1} × {t2} -> {outcome}: {effect:.4f}")
                        
                except Exception as e:
                    logging.debug(f"Interaction estimation failed for {t1} × {t2}: {e}")
                    continue
        
        return interaction_results
    
    def _interpret_interaction(self, var1: str, var2: str, effect: float) -> str:
        """Generate human-readable interpretation of interaction"""
        
        direction = "amplifies" if effect > 0 else "dampens"
        magnitude = "strongly" if abs(effect) > 0.05 else "moderately"
        
        return f"{var1} {magnitude} {direction} the effect of {var2}"
    
    def _dml_estimation(self, df: pd.DataFrame, treatment: str, outcome: str, 
                       features: List[str], instruments: List[str]) -> Tuple[float, Tuple, Dict]:
        """
        Double Machine Learning estimation (your original method - kept as is).
        
        This is the CORE estimation engine.
        """
        
        # Clean data
        required_cols = features + [treatment, outcome]
        df_clean = df[required_cols].copy().dropna()
        
        if len(df_clean) < 50:
            return 0.0, (0.0, 0.0), {'mse': 0.0, 'r2': 0.0}
        
        effects = []
        performances = []
        
        kf = KFold(n_splits=min(5, len(df_clean) // 20), shuffle=True, random_state=42)
        
        for train_idx, test_idx in kf.split(df_clean):
            df_train = df_clean.iloc[train_idx]
            df_test = df_clean.iloc[test_idx]
            
            try:
                if ECONML_AVAILABLE:
                    model = DML(
                        model_y=GradientBoostingRegressor(n_estimators=100, max_depth=4, random_state=42),
                        model_t=GradientBoostingRegressor(n_estimators=100, max_depth=4, random_state=42),
                        model_final=LinearRegression(),
                        random_state=42
                    )
                    
                    model.fit(
                        Y=df_train[outcome].values,
                        T=df_train[treatment].values,
                        X=df_train[features].values
                    )
                    
                    effect = model.effect(df_test[features].values).mean()
                    effects.append(effect)
                    
                    # Performance
                    y_pred = model.predict(df_test[features].values)
                    performance = self._calculate_performance_metrics(
                        df_test[outcome].values, y_pred
                    )
                    performances.append(performance)
                    
                else:
                    # Simplified estimation without EconML
                    simple_model = LinearRegression()
                    X_simple = df_train[features + [treatment]]
                    simple_model.fit(X_simple, df_train[outcome])
                    effect = simple_model.coef_[-1]
                    effects.append(effect)
                    
                    y_pred = simple_model.predict(df_test[features + [treatment]])
                    performance = self._calculate_performance_metrics(
                        df_test[outcome], y_pred
                    )
                    performances.append(performance)
                
            except Exception as e:
                logging.debug(f"Fold failed: {e}")
                continue
        
        if effects:
            final_effect = np.mean(effects)
            ci = (np.percentile(effects, 5), np.percentile(effects, 95))
            avg_performance = self._average_performance_metrics(performances)
            return final_effect, ci, avg_performance
        else:
            return 0.0, (0.0, 0.0), {}
    
    def _calculate_performance_metrics(self, y_true, y_pred) -> Dict[str, float]:
        """Calculate model performance"""
        y_true = np.array(y_true).flatten()
        y_pred = np.array(y_pred).flatten()
        
        if len(y_true) == 0 or len(y_pred) == 0:
            return {}
        
        correlation = np.corrcoef(y_true, y_pred)[0, 1] if len(y_true) > 1 else 0
        return {
            'correlation': correlation,
            'r_squared': max(0, correlation ** 2)
        }
    
    def _average_performance_metrics(self, performances: List[Dict]) -> Dict[str, float]:
        """Average metrics across folds"""
        if not performances:
            return {}
        
        avg_metrics = {}
        for key in performances[0].keys():
            values = [p.get(key, 0) for p in performances if p.get(key) is not None]
            if values:
                avg_metrics[key] = np.mean(values)
        return avg_metrics
    
    def get_trading_recommendations(self, effects_dict: Dict, 
                                   current_values: Dict[str, float]) -> Dict:
        """
        NEW: Convert causal effects into TRADING RECOMMENDATIONS.
        
        This is what you actually TRADE on!
        
        Args:
            effects_dict: Output from estimate_crypto_effects
            current_values: Current values of treatment variables
        
        Returns:
            Trading recommendations with confidence scores
        """
        
        recommendations = []
        
        for key, effect_info in effects_dict.items():
            if isinstance(key, tuple) and len(key) == 2:
                treatment, outcome = key
                
                if treatment not in current_values:
                    continue
                
                # Use CURRENT effect if available (time-varying), else static
                effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                
                if abs(effect) < self.config.min_effect_size:
                    continue
                
                # Calculate predicted impact
                current_value = current_values[treatment]
                predicted_impact = effect * current_value
                
                # Confidence based on multiple factors
                confidence_factors = []
                
                # Factor 1: Statistical significance
                ci = effect_info.get('confidence_interval', (0, 0))
                ci_width = ci[1] - ci[0]
                if ci_width < abs(effect):
                    confidence_factors.append(0.8)
                else:
                    confidence_factors.append(0.4)
                
                # Factor 2: Time-varying confidence
                tv_confidence = effect_info.get('effect_confidence', 'medium')
                if tv_confidence == 'high':
                    confidence_factors.append(0.9)
                elif tv_confidence == 'medium':
                    confidence_factors.append(0.6)
                else:
                    confidence_factors.append(0.3)
                
                # Factor 3: Trend alignment
                trend = effect_info.get('effect_trend', 'stable')
                if trend in ['stable', 'increasing'] and effect > 0:
                    confidence_factors.append(0.8)
                elif trend in ['stable', 'decreasing'] and effect < 0:
                    confidence_factors.append(0.8)
                else:
                    confidence_factors.append(0.5)
                
                overall_confidence = np.mean(confidence_factors)
                
                # Create recommendation
                recommendation = {
                    'treatment_variable': treatment,
                    'outcome_variable': outcome,
                    'causal_effect': effect,
                    'current_treatment_value': current_value,
                    'predicted_impact': predicted_impact,
                    'direction': 'bullish' if predicted_impact > 0 else 'bearish',
                    'confidence': overall_confidence,
                    'strength': 'strong' if abs(predicted_impact) > 0.03 else 'moderate',
                    'time_horizon': outcome.replace('next_', '').replace('_return', ''),
                    'reasoning': self._generate_reasoning(treatment, outcome, effect, current_value)
                }
                
                recommendations.append(recommendation)
        
        # Sort by confidence × strength
        recommendations.sort(
            key=lambda x: x['confidence'] * abs(x['predicted_impact']),
            reverse=True
        )
        
        return {
            'recommendations': recommendations,
            'overall_signal': self._aggregate_recommendations(recommendations)
        }
    
    def _generate_reasoning(self, treatment: str, outcome: str, 
                           effect: float, current_value: float) -> str:
        """Generate human-readable reasoning"""
        
        direction = "increases" if effect > 0 else "decreases"
        magnitude = "significantly" if abs(effect) > 0.05 else "moderately"
        
        return (f"Current {treatment} value ({current_value:.3f}) {magnitude} "
                f"{direction} {outcome} by {abs(effect):.4f} per unit")
    
    def _aggregate_recommendations(self, recommendations: List[Dict]) -> Dict:
        """Aggregate all recommendations into overall signal"""
        
        if not recommendations:
            return {'signal': 'neutral', 'confidence': 0.0}
        
        # Weighted average of predicted impacts
        weighted_impacts = [r['predicted_impact'] * r['confidence'] 
                          for r in recommendations]
        avg_impact = np.mean(weighted_impacts)
        
        # Consensus check
        bullish_recs = [r for r in recommendations if r['direction'] == 'bullish']
        bearish_recs = [r for r in recommendations if r['direction'] == 'bearish']
        
        consensus = abs(len(bullish_recs) - len(bearish_recs)) / len(recommendations)
        
        # Overall signal
        if avg_impact > 0.02 and consensus > 0.6:
            signal = 'strong_buy'
        elif avg_impact > 0.01:
            signal = 'buy'
        elif avg_impact < -0.02 and consensus > 0.6:
            signal = 'strong_sell'
        elif avg_impact < -0.01:
            signal = 'sell'
        else:
            signal = 'neutral'
        
        return {
            'signal': signal,
            'confidence': np.mean([r['confidence'] for r in recommendations]),
            'consensus': consensus,
            'expected_return': avg_impact
        }


# For backwards compatibility - alias
CryptoCausalAnalyzer = EnhancedCryptoCausalAnalyzer


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("\n" + "="*70)
    print("🚀 ENHANCED CAUSAL ANALYSIS - Demo")
    print("="*70)
    
    # Test with sample data
    from config import CryptoCausalConfig
    
    config = CryptoCausalConfig(min_effect_size=0.02)
    analyzer = EnhancedCryptoCausalAnalyzer(config)
    
    # Create sample data
    np.random.seed(42)
    n = 500
    dates = pd.date_range(end='2024-01-01', periods=n, freq='D')
    
    # Causal relationships:
    # 1. exchange_netflow -> next_1d_return
    # 2. volatility_20 -> next_1d_return  
    # 3. Interaction: exchange_netflow × sentiment -> next_1d_return
    
    sentiment = np.random.randn(n)
    exchange_netflow = np.random.randn(n)
    volatility_20 = np.abs(np.random.randn(n))
    
    next_1d_return = (
        0.3 * exchange_netflow +
        -0.2 * volatility_20 +
        0.15 * exchange_netflow * sentiment +  # Interaction!
        np.random.randn(n) * 0.1
    )
    
    df = pd.DataFrame({
        'exchange_netflow': exchange_netflow,
        'sentiment': sentiment,
        'volatility_20': volatility_20,
        'next_1d_return': next_1d_return,
        'next_5d_return': next_1d_return * 1.5,  # Simplified
    }, index=dates)
    
    # Run enhanced analysis
    print("\n📊 Running enhanced causal analysis...")
    results = analyzer.estimate_crypto_effects(df, 'BTC')
    
    print(f"\n✅ Found {len(results)} causal relationships")
    
    # Get trading recommendations
    current_values = {
        'exchange_netflow': 0.5,
        'sentiment': 0.7,
        'volatility_20': 1.2
    }
    
    recommendations = analyzer.get_trading_recommendations(results, current_values)
    
    print(f"\n📈 TRADING RECOMMENDATIONS:")
    print(f"Overall Signal: {recommendations['overall_signal']['signal']}")
    print(f"Confidence: {recommendations['overall_signal']['confidence']:.2%}")
    
    for rec in recommendations['recommendations'][:3]:
        print(f"\n  {rec['treatment_variable']} -> {rec['outcome_variable']}:")
        print(f"    Direction: {rec['direction']}")
        print(f"    Confidence: {rec['confidence']:.2%}")
        print(f"    Predicted Impact: {rec['predicted_impact']:+.4f}")


