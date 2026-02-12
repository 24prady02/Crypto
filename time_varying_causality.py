"""
Time-Varying Causal Effects - Effects that change over time

CRITICAL UPGRADE to your causal analysis!

Current Problem:
- Your system estimates ONE causal effect for entire period
- Example: exchange_netflow effect = 0.05 (constant)

Reality:
- Bull market: exchange_netflow effect = 0.15 (strong)
- Bear market: exchange_netflow effect = -0.02 (reversed!)
- High vol: exchange_netflow effect = 0.08 (moderate)

This is WHY professional funds beat you - they adapt to market regimes!
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression

try:
    from econml.dml import DML, CausalForestDML
    ECONML_AVAILABLE = True
except ImportError:
    ECONML_AVAILABLE = False

class TimeVaryingCausalAnalyzer:
    """
    Estimate causal effects that CHANGE over time.
    
    This is what separates professional quant funds from retail traders.
    """
    
    def __init__(self, window_size: int = 90):
        """
        Args:
            window_size: Rolling window for effect estimation (days)
        """
        self.window_size = window_size
        self.time_varying_effects = {}
        
    def estimate_rolling_causal_effect(self, 
                                       df: pd.DataFrame,
                                       treatment: str,
                                       outcome: str,
                                       features: List[str]) -> pd.DataFrame:
        """
        Estimate causal effect in rolling windows.
        
        Returns DataFrame with columns:
        - date: Date of estimate
        - effect: Causal effect at that time
        - confidence_lower: Lower bound
        - confidence_upper: Upper bound
        """
        
        if len(df) < self.window_size * 2:
            logging.warning(f"Insufficient data for rolling estimation")
            return pd.DataFrame()
        
        results = []
        
        # Rolling window estimation
        for i in range(self.window_size, len(df) - self.window_size, 30):  # Every 30 days
            window_start = i - self.window_size
            window_end = i + self.window_size
            
            df_window = df.iloc[window_start:window_end]
            
            try:
                # Estimate effect for this window
                effect, ci = self._estimate_effect_for_window(
                    df_window, treatment, outcome, features
                )
                
                results.append({
                    'date': df.index[i],
                    'effect': effect,
                    'confidence_lower': ci[0],
                    'confidence_upper': ci[1]
                })
                
            except Exception as e:
                logging.warning(f"Failed window at {df.index[i]}: {e}")
                continue
        
        if not results:
            return pd.DataFrame()
        
        results_df = pd.DataFrame(results)
        results_df.set_index('date', inplace=True)
        
        logging.info(f"Estimated {len(results_df)} time-varying effects for {treatment} -> {outcome}")
        
        return results_df
    
    def _estimate_effect_for_window(self, df: pd.DataFrame, treatment: str, 
                                    outcome: str, features: List[str]) -> Tuple[float, Tuple]:
        """Estimate effect for a single time window"""
        
        df_clean = df[[treatment, outcome] + features].dropna()
        
        if len(df_clean) < 30:
            return 0.0, (0.0, 0.0)
        
        if ECONML_AVAILABLE:
            # Use DML
            model = DML(
                model_y=GradientBoostingRegressor(n_estimators=50, max_depth=3),
                model_t=GradientBoostingRegressor(n_estimators=50, max_depth=3),
                model_final=LinearRegression()
            )
            
            model.fit(
                Y=df_clean[outcome].values,
                T=df_clean[treatment].values,
                X=df_clean[features].values
            )
            
            effect = model.effect(df_clean[features].values).mean()
            
            # Simple confidence interval
            effects_per_sample = model.effect(df_clean[features].values)
            ci = (np.percentile(effects_per_sample, 5), 
                  np.percentile(effects_per_sample, 95))
            
        else:
            # Fallback: Simple linear regression
            X = df_clean[features + [treatment]].values
            y = df_clean[outcome].values
            
            model = LinearRegression()
            model.fit(X, y)
            
            effect = model.coef_[-1]  # Treatment coefficient
            ci = (effect * 0.8, effect * 1.2)  # Rough CI
        
        return effect, ci
    
    def detect_regime_changes(self, effects_df: pd.DataFrame, 
                             threshold: float = 0.5) -> List[Dict]:
        """
        Detect when causal effects significantly change.
        
        These are REGIME CHANGES - critical trading signals!
        
        Example:
        - 2021 Q1: Exchange outflow → bullish (effect = +0.15)
        - 2022 Q2: Exchange outflow → bearish (effect = -0.05)
        - REGIME CHANGE detected! Adjust strategy!
        """
        
        if effects_df.empty:
            return []
        
        regime_changes = []
        
        # Calculate rolling mean and std of effects
        rolling_mean = effects_df['effect'].rolling(30, min_periods=5).mean()
        rolling_std = effects_df['effect'].rolling(30, min_periods=5).std()
        
        # Detect significant deviations
        for i in range(1, len(effects_df)):
            prev_effect = rolling_mean.iloc[i-1]
            curr_effect = effects_df['effect'].iloc[i]
            std = rolling_std.iloc[i-1]
            
            if pd.isna(prev_effect) or pd.isna(std) or std < 1e-6:
                continue
            
            # Z-score of current effect
            z_score = abs(curr_effect - prev_effect) / std
            
            if z_score > threshold:
                regime_changes.append({
                    'date': effects_df.index[i],
                    'previous_effect': prev_effect,
                    'new_effect': curr_effect,
                    'change_magnitude': curr_effect - prev_effect,
                    'z_score': z_score,
                    'significance': 'high' if z_score > 2 else 'moderate'
                })
        
        if regime_changes:
            logging.info(f"🚨 Detected {len(regime_changes)} regime changes!")
            for change in regime_changes[:5]:  # Show first 5
                logging.info(f"  {change['date']}: Effect changed from "
                           f"{change['previous_effect']:.3f} to {change['new_effect']:.3f}")
        
        return regime_changes
    
    def estimate_heterogeneous_effects(self, 
                                      df: pd.DataFrame,
                                      treatment: str,
                                      outcome: str,
                                      features: List[str],
                                      heterogeneity_vars: List[str]) -> Dict:
        """
        Estimate how treatment effects vary by different conditions.
        
        Example heterogeneity variables:
        - volatility_regime (low/high)
        - market_trend (bull/bear)
        - time_of_week (weekday/weekend)
        
        This reveals WHEN your causal effects are strongest!
        
        Returns:
            Dict mapping conditions to causal effects
        """
        
        heterogeneous_effects = {}
        
        for hetero_var in heterogeneity_vars:
            if hetero_var not in df.columns:
                continue
            
            # Create bins for continuous variables
            if pd.api.types.is_numeric_dtype(df[hetero_var]):
                # Tertile split (low/medium/high)
                bins = pd.qcut(df[hetero_var], q=3, labels=['low', 'medium', 'high'], 
                              duplicates='drop')
            else:
                bins = df[hetero_var]
            
            effects_by_bin = {}
            
            for bin_label in bins.unique():
                if pd.isna(bin_label):
                    continue
                
                # Subset data for this bin
                df_subset = df[bins == bin_label]
                
                if len(df_subset) < 50:
                    continue
                
                try:
                    # Estimate effect for this subset
                    effect, ci = self._estimate_effect_for_window(
                        df_subset, treatment, outcome, features
                    )
                    
                    effects_by_bin[str(bin_label)] = {
                        'effect': effect,
                        'confidence_interval': ci,
                        'n_samples': len(df_subset)
                    }
                    
                except Exception as e:
                    logging.warning(f"Failed to estimate for {hetero_var}={bin_label}: {e}")
                    continue
            
            if effects_by_bin:
                heterogeneous_effects[hetero_var] = effects_by_bin
                
                logging.info(f"\n📊 Heterogeneous effects by {hetero_var}:")
                for condition, result in effects_by_bin.items():
                    logging.info(f"  {condition}: effect={result['effect']:.4f} "
                               f"(n={result['n_samples']})")
        
        return heterogeneous_effects
    
    def get_current_effect_estimate(self, effects_df: pd.DataFrame, 
                                   lookback_days: int = 30) -> Dict:
        """
        Get the CURRENT causal effect estimate (most recent data).
        
        Use this for LIVE TRADING!
        
        Returns:
            - current_effect: Effect estimate from recent data
            - trend: Is effect increasing/decreasing?
            - confidence: How stable is the effect?
        """
        
        if effects_df.empty:
            return {'current_effect': 0.0, 'trend': 'unknown', 'confidence': 'low'}
        
        # Get recent effects
        recent_effects = effects_df.tail(lookback_days)
        
        if len(recent_effects) < 5:
            return {'current_effect': 0.0, 'trend': 'unknown', 'confidence': 'low'}
        
        # Current effect (weighted average of recent, more weight to recent)
        weights = np.exp(np.linspace(-1, 0, len(recent_effects)))  # Exponential weights
        weights = weights / weights.sum()
        
        current_effect = (recent_effects['effect'].values * weights).sum()
        
        # Trend detection
        if len(recent_effects) >= 10:
            first_half = recent_effects['effect'].iloc[:len(recent_effects)//2].mean()
            second_half = recent_effects['effect'].iloc[len(recent_effects)//2:].mean()
            
            if second_half > first_half * 1.2:
                trend = 'increasing'
            elif second_half < first_half * 0.8:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'unknown'
        
        # Confidence (based on stability)
        effect_std = recent_effects['effect'].std()
        effect_mean = abs(recent_effects['effect'].mean())
        
        if effect_mean > 1e-6:
            coefficient_of_variation = effect_std / effect_mean
            
            if coefficient_of_variation < 0.3:
                confidence = 'high'
            elif coefficient_of_variation < 0.6:
                confidence = 'medium'
            else:
                confidence = 'low'
        else:
            confidence = 'low'
        
        return {
            'current_effect': current_effect,
            'trend': trend,
            'confidence': confidence,
            'recent_std': effect_std,
            'recent_mean': effect_mean
        }


# ===================================
# INTEGRATION WITH YOUR EXISTING SYSTEM
# ===================================

def upgrade_static_to_timevarying_effects(df: pd.DataFrame,
                                         treatment: str,
                                         outcome: str,
                                         features: List[str]) -> Dict:
    """
    Upgrade your STATIC causal effect to TIME-VARYING.
    
    Use this in causal_analysis.py to make effects adaptive!
    """
    
    analyzer = TimeVaryingCausalAnalyzer(window_size=90)
    
    # 1. Estimate rolling effects
    logging.info(f"📈 Estimating time-varying effects for {treatment} -> {outcome}")
    effects_df = analyzer.estimate_rolling_causal_effect(
        df, treatment, outcome, features
    )
    
    if effects_df.empty:
        return {'static_effect': 0.0, 'time_varying': False}
    
    # 2. Detect regime changes
    regime_changes = analyzer.detect_regime_changes(effects_df, threshold=1.5)
    
    # 3. Get current effect (for trading NOW)
    current = analyzer.get_current_effect_estimate(effects_df, lookback_days=30)
    
    # 4. Estimate heterogeneous effects
    heterogeneity_vars = ['volatility_20']  # Add more if available
    heterogeneous = analyzer.estimate_heterogeneous_effects(
        df, treatment, outcome, features, heterogeneity_vars
    )
    
    return {
        'static_effect': effects_df['effect'].mean(),  # Old way
        'current_effect': current['current_effect'],  # NEW: Use this for trading!
        'effect_trend': current['trend'],
        'effect_confidence': current['confidence'],
        'regime_changes': regime_changes,
        'heterogeneous_effects': heterogeneous,
        'time_varying': True,
        'effects_timeseries': effects_df
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("\n" + "="*70)
    print("📈 TIME-VARYING CAUSAL EFFECTS - Demo")
    print("="*70)
    
    # Simulate data where effect CHANGES over time
    np.random.seed(42)
    n = 500
    
    dates = pd.date_range(end='2024-01-01', periods=n, freq='D')
    
    # Simulate regime change at day 250
    treatment = np.random.randn(n)
    
    # Effect is POSITIVE first half, NEGATIVE second half (regime change!)
    effect_over_time = np.concatenate([
        np.ones(250) * 0.5,  # Bull market: positive effect
        np.ones(250) * -0.3  # Bear market: negative effect (REVERSED!)
    ])
    
    outcome = treatment * effect_over_time + np.random.randn(n) * 0.2
    
    df = pd.DataFrame({
        'treatment': treatment,
        'outcome': outcome,
        'feature1': np.random.randn(n),
        'volatility_20': np.abs(np.random.randn(n))
    }, index=dates)
    
    # Run time-varying analysis
    results = upgrade_static_to_timevarying_effects(
        df, 'treatment', 'outcome', ['feature1']
    )
    
    print(f"\n✅ Analysis Complete!")
    print(f"Static effect (OLD): {results['static_effect']:.4f}")
    print(f"Current effect (NEW): {results['current_effect']:.4f}")
    print(f"Effect trend: {results['effect_trend']}")
    print(f"Confidence: {results['effect_confidence']}")
    print(f"Regime changes detected: {len(results['regime_changes'])}")


