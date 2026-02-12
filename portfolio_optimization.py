"""
Portfolio optimization strategies for the Crypto Trading System

Uses data from FREE sources (no Glassnode payment needed):
- Price data: Yahoo Finance
- On-chain metrics: CoinMetrics + Blockchain.com
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from scipy.optimize import minimize
from config import PortfolioStrategyConfig, OptimizationError

class AdvancedCryptoPortfolioOptimizer:
    """Enhanced portfolio optimizer with multiple strategies and investment objectives"""
    
    def __init__(self, config: PortfolioStrategyConfig, risk_free_rate: float = 0.02):
        self.config = config
        self.risk_free_rate = risk_free_rate
        
    def optimize_portfolio(self, returns_df: pd.DataFrame, 
                          signals: Dict[str, pd.DataFrame],
                          causal_effects: Dict,
                          yield_data: Dict[str, float] = None,
                          peg_data: Dict[str, float] = None) -> Dict[str, float]:
        """Optimize portfolio using selected strategy and objective"""
        
        try:
            # Calculate enhanced expected returns with causal insights
            expected_returns = self._calculate_enhanced_expected_returns(
                returns_df, signals, causal_effects, yield_data, peg_data
            )
            
            # Calculate covariance matrix with crypto-specific adjustments
            covariance_matrix = self._calculate_robust_covariance(returns_df)
            
            # Select optimization strategy based on config and asset type
            if self.config.asset_type == "stablecoin":
                weights = self._stablecoin_optimization(
                    expected_returns, covariance_matrix, yield_data, peg_data
                )
            else:
                weights = self._crypto_optimization(
                    expected_returns, covariance_matrix, signals, returns_df
                )
            
            # Apply investment objective constraints
            weights = self._apply_investment_objective_constraints(
                weights, returns_df.columns.tolist()
            )
            
            # Apply risk management overlays
            weights = self._apply_risk_management_overlays(weights, returns_df)
            
            return weights
            
        except Exception as e:
            logging.error(f"Advanced portfolio optimization failed: {e}")
            return self._equal_weights(returns_df)
    
    def _crypto_optimization(self, expected_returns: pd.Series,
                           covariance_matrix: pd.DataFrame,
                           signals: Dict[str, pd.DataFrame],
                           returns_df: pd.DataFrame) -> Dict[str, float]:
        """Crypto-specific optimization strategies"""
        
        if self.config.strategy_type == "mean_variance":
            return self._mean_variance_optimization(expected_returns, covariance_matrix)
        elif self.config.strategy_type == "risk_parity":
            return self._risk_parity_optimization(covariance_matrix)
        elif self.config.strategy_type == "hierarchical_rp":
            return self._hierarchical_risk_parity(returns_df)
        elif self.config.strategy_type == "minimum_variance":
            return self._minimum_variance_optimization(covariance_matrix)
        elif self.config.strategy_type == "black_litterman":
            return self._black_litterman_optimization(
                returns_df, expected_returns, covariance_matrix, signals
            )
        else:
            return self._risk_parity_optimization(covariance_matrix)
    
    def _stablecoin_optimization(self, expected_returns: pd.Series,
                               covariance_matrix: pd.DataFrame,
                               yield_data: Dict[str, float],
                               peg_data: Dict[str, float]) -> Dict[str, float]:
        """Stablecoin-specific optimization strategies"""
        
        if self.config.strategy_type == "yield_optimization" and yield_data:
            return self._yield_optimization(expected_returns, covariance_matrix, yield_data)
        elif self.config.strategy_type == "carry_trade" and yield_data:
            return self._carry_trade_optimization(yield_data, covariance_matrix)
        elif self.config.strategy_type == "stability_optimization" and peg_data:
            return self._stability_optimization(expected_returns, covariance_matrix, peg_data)
        elif self.config.strategy_type == "minimum_variance":
            return self._minimum_variance_optimization(covariance_matrix)
        else:
            return self._yield_weighted_optimization(yield_data, expected_returns.index.tolist())
    
    def _calculate_enhanced_expected_returns(self, returns_df: pd.DataFrame,
                                           signals: Dict[str, pd.DataFrame],
                                           causal_effects: Dict,
                                           yield_data: Dict[str, float],
                                           peg_data: Dict[str, float]) -> pd.Series:
        """Calculate expected returns enhanced with signals and causal insights"""
        
        base_returns = returns_df.mean()
        signal_enhanced_returns = base_returns.copy()
        
        for symbol in returns_df.columns:
            # Signal enhancement
            if symbol in signals and not signals[symbol].empty:
                latest_signal = signals[symbol].iloc[-1].get('final_signal', 0)
                signal_weight = 1 + latest_signal * 0.3
                signal_enhanced_returns[symbol] *= signal_weight
            
            # Causal effect enhancement
            symbol_effects = causal_effects.get(symbol, {})
            if symbol_effects:
                causal_boost = self._calculate_causal_boost(symbol_effects)
                signal_enhanced_returns[symbol] *= (1 + causal_boost)
            
            # Yield enhancement for stablecoins
            if yield_data and symbol in yield_data:
                symbol_yield = yield_data.get(symbol, 0)
                signal_enhanced_returns[symbol] += symbol_yield / 365
            
            # Stability adjustment for stablecoins
            if peg_data and symbol in peg_data:
                peg_deviation = abs(peg_data.get(symbol, 0))
                # Penalize peg deviations: 1% deviation = -1% return penalty
                stability_penalty = -peg_deviation * 100
                signal_enhanced_returns[symbol] += stability_penalty
        
        return signal_enhanced_returns
    
    def _calculate_causal_boost(self, causal_effects: Dict) -> float:
        """Calculate return boost based on causal effects strength"""
        total_effect = 0
        count = 0
        
        for (treatment, outcome), effect_info in causal_effects.items():
            if 'next_' in outcome and 'return' in outcome:
                effect = effect_info['effect']
                confidence = effect_info.get('confidence_interval', (0, 0))
                confidence_width = abs(confidence[1] - confidence[0])
                
                # Weight by effect strength and confidence
                if abs(effect) > 0.02 and confidence_width < 0.1:
                    total_effect += effect
                    count += 1
        
        return total_effect / max(count, 1)
    
    def _yield_optimization(self, expected_returns: pd.Series, 
                          covariance_matrix: pd.DataFrame,
                          yield_data: Dict[str, float]) -> Dict[str, float]:
        """Optimize for yield while maintaining stability"""
        
        assets = expected_returns.index.tolist()
        
        # Get current yields
        current_yields = [yield_data.get(asset, 0) for asset in assets]
        
        def objective(weights):
            portfolio_yield = np.dot(weights, current_yields)
            portfolio_risk = np.sqrt(np.dot(weights.T, np.dot(covariance_matrix, weights)))
            
            # Maximize yield with moderate risk penalty
            risk_penalty = 10
            return -(portfolio_yield - risk_penalty * portfolio_risk)
        
        constraints = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}
        
        # Bounds with concentration limits
        bounds = [(0, 0.4) for _ in range(len(assets))]
        
        # Initial guess weighted by yield
        x0 = np.array(current_yields)
        if x0.sum() > 0:
            x0 = x0 / x0.sum()
        else:
            x0 = np.array([1/len(assets)] * len(assets))
        
        try:
            result = minimize(objective, x0, method='SLSQP', 
                            bounds=bounds, constraints=constraints)
            
            if result.success:
                weights = dict(zip(assets, result.x))
                return {k: v for k, v in weights.items() if v > 0.001}
            else:
                raise OptimizationError("Yield optimization failed")
                
        except Exception as e:
            logging.warning(f"Yield optimization failed: {e}")
            return self._yield_weighted_optimization(yield_data, assets)
    
    def _stability_optimization(self, expected_returns: pd.Series,
                              covariance_matrix: pd.DataFrame,
                              peg_data: Dict[str, float]) -> Dict[str, float]:
        """Optimize for stability (minimize peg deviation risk)"""
        
        assets = expected_returns.index.tolist()
        
        # Get peg stability scores (inverse of deviation)
        stability_scores = [1 / (1 + abs(peg_data.get(asset, 0.01))) for asset in assets]
        
        def objective(weights):
            portfolio_stability = np.dot(weights, stability_scores)
            portfolio_risk = np.sqrt(np.dot(weights.T, np.dot(covariance_matrix, weights)))
            
            # Maximize stability with risk consideration
            return -(portfolio_stability - 5 * portfolio_risk)
        
        constraints = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}
        bounds = [(0, 0.4) for _ in range(len(assets))]
        
        x0 = np.array([1/len(assets)] * len(assets))
        
        try:
            result = minimize(objective, x0, method='SLSQP',
                            bounds=bounds, constraints=constraints)
            
            if result.success:
                weights = dict(zip(assets, result.x))
                return {k: v for k, v in weights.items() if v > 0.001}
            else:
                raise OptimizationError("Stability optimization failed")
                
        except Exception as e:
            logging.warning(f"Stability optimization failed: {e}")
            return self._equal_weights_dict(assets)
    
    def _yield_weighted_optimization(self, yield_data: Dict[str, float], 
                                   assets: List[str]) -> Dict[str, float]:
        """Simple yield-weighted optimization fallback"""
        yields = [max(yield_data.get(asset, 0.01), 0.01) for asset in assets]
        total_yield = sum(yields)
        
        if total_yield > 0:
            weights = {asset: yield_data.get(asset, 0.01) / total_yield for asset in assets}
        else:
            weights = {asset: 1/len(assets) for asset in assets}
        
        return weights
    
    def _carry_trade_optimization(self, yield_data: Dict[str, float],
                                covariance_matrix: pd.DataFrame) -> Dict[str, float]:
        """Carry trade optimization based on yield differentials"""
        
        # Sort by yield
        sorted_yields = sorted(yield_data.items(), key=lambda x: x[1], reverse=True)
        
        # Allocate more to higher yielding assets
        weights = {}
        total_weight = 0
        
        for i, (asset, yield_rate) in enumerate(sorted_yields):
            weight = max(0.5 - i * 0.1, 0.05)
            weights[asset] = weight
            total_weight += weight
        
        # Normalize weights
        if total_weight > 0:
            weights = {k: v/total_weight for k, v in weights.items()}
        
        return weights
    
    def _calculate_robust_covariance(self, returns_df: pd.DataFrame) -> pd.DataFrame:
        """Calculate robust covariance matrix for crypto assets"""
        # Calculate standard covariance matrix
        # Note: For exponential weighting, we'd need to manually weight observations
        # Using standard covariance for stability
        cov_matrix = returns_df.cov()
        
        # Shrink towards diagonal for stability
        return self._shrink_covariance(cov_matrix)
    
    def _shrink_covariance(self, cov_matrix: pd.DataFrame, shrinkage_intensity: float = 0.5) -> pd.DataFrame:
        """Apply shrinkage to covariance matrix for better stability"""
        n_assets = cov_matrix.shape[0]
        
        # Target: diagonal matrix with average variance
        avg_variance = np.diag(cov_matrix).mean()
        target = np.eye(n_assets) * avg_variance
        
        # Shrink towards target
        shrunk_cov = (1 - shrinkage_intensity) * cov_matrix + shrinkage_intensity * target
        
        return pd.DataFrame(shrunk_cov, index=cov_matrix.index, columns=cov_matrix.columns)
    
    def _mean_variance_optimization(self, expected_returns: pd.Series, 
                                  covariance_matrix: pd.DataFrame) -> Dict[str, float]:
        """Modern Portfolio Theory - Mean-Variance Optimization"""
        
        n_assets = len(expected_returns)
        assets = expected_returns.index.tolist()
        
        def objective(weights):
            portfolio_return = np.dot(weights, expected_returns)
            portfolio_risk = np.sqrt(np.dot(weights.T, np.dot(covariance_matrix, weights)))
            
            # Adjust risk aversion based on investment objective
            risk_aversion = self._get_risk_aversion_parameter()
            
            # Maximize: return - risk_aversion * risk^2
            return -(portfolio_return - risk_aversion * portfolio_risk**2)
        
        # Constraints: weights sum to 1
        constraints = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}
        
        # Bounds: no short selling for now
        bounds = [(0, 0.2) for _ in range(n_assets)]
        
        # Initial guess (equal weights)
        x0 = np.array([1/n_assets] * n_assets)
        
        try:
            result = minimize(objective, x0, method='SLSQP', 
                            bounds=bounds, constraints=constraints)
            
            if result.success:
                weights = dict(zip(assets, result.x))
                return {k: v for k, v in weights.items() if v > 0.001}
            else:
                raise OptimizationError("Mean-Variance optimization failed")
                
        except Exception as e:
            logging.warning(f"Mean-Variance failed: {e}")
            return self._risk_parity_optimization(covariance_matrix)
    
    def _risk_parity_optimization(self, covariance_matrix: pd.DataFrame) -> Dict[str, float]:
        """Risk Parity optimization - equal risk contribution
        
        Note: This is a simplified implementation using inverse volatility weighting.
        True risk parity would solve for: w_i * (Σw)_i = constant for all i
        This approximation works well when correlations are similar.
        """
        
        volatilities = np.sqrt(np.diag(covariance_matrix))
        
        # Adjust for crypto-specific risks
        risk_adjustments = self._get_crypto_risk_adjustments(covariance_matrix.columns)
        adjusted_volatilities = volatilities * risk_adjustments
        
        # Inverse volatility weighting (approximation of risk parity)
        inv_vol = 1 / adjusted_volatilities
        weights = inv_vol / inv_vol.sum()
        
        return dict(zip(covariance_matrix.columns, weights))
    
    def _hierarchical_risk_parity(self, returns_df: pd.DataFrame) -> Dict[str, float]:
        """Hierarchical Risk Parity for better correlation structure handling"""
        
        try:
            import scipy.cluster.hierarchy as sch
            from scipy.spatial.distance import squareform
            
            # Calculate correlation matrix
            corr_matrix = returns_df.corr()
            
            # Convert to distance matrix
            distance_matrix = np.sqrt(2 * (1 - corr_matrix))
            condensed_distance = squareform(distance_matrix)
            
            # Perform hierarchical clustering
            linkage_matrix = sch.linkage(condensed_distance, method='ward')
            
            # Quasi-diagonalization
            sort_ix = self._get_quasi_diagonal_order(linkage_matrix, len(returns_df.columns))
            ordered_assets = [returns_df.columns[i] for i in sort_ix]
            
            # Recursive bisection
            weights = self._recursive_bisection(returns_df, ordered_assets)
            
            return weights
            
        except Exception as e:
            logging.warning(f"HRP failed: {e}, falling back to risk parity")
            return self._risk_parity_optimization(returns_df.cov())
    
    def _get_quasi_diagonal_order(self, linkage_matrix: np.ndarray, n_assets: int) -> List[int]:
        """Get quasi-diagonal order from linkage matrix"""
        import scipy.cluster.hierarchy as sch
        return sch.leaves_list(linkage_matrix)
    
    def _recursive_bisection(self, returns_df: pd.DataFrame, ordered_assets: List[str]) -> Dict[str, float]:
        """Recursive bisection for HRP weights"""
        
        if len(ordered_assets) == 1:
            return {ordered_assets[0]: 1.0}
        
        # Split into two clusters
        split_point = len(ordered_assets) // 2
        cluster1 = ordered_assets[:split_point]
        cluster2 = ordered_assets[split_point:]
        
        # Calculate cluster volatilities
        vol1 = returns_df[cluster1].std().mean()
        vol2 = returns_df[cluster2].std().mean()
        
        # Weight inversely to volatility
        weight1 = vol2 / (vol1 + vol2)
        weight2 = vol1 / (vol1 + vol2)
        
        # Recursively get weights for each cluster
        weights1 = self._recursive_bisection(returns_df, cluster1)
        weights2 = self._recursive_bisection(returns_df, cluster2)
        
        # Combine weights
        combined_weights = {}
        for asset, weight in weights1.items():
            combined_weights[asset] = weight * weight1
        for asset, weight in weights2.items():
            combined_weights[asset] = weight * weight2
            
        return combined_weights
    
    def _minimum_variance_optimization(self, covariance_matrix: pd.DataFrame) -> Dict[str, float]:
        """Minimum Variance Portfolio optimization"""
        
        n_assets = len(covariance_matrix)
        assets = covariance_matrix.columns.tolist()
        
        def objective(weights):
            return np.sqrt(np.dot(weights.T, np.dot(covariance_matrix, weights)))
        
        constraints = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}
        bounds = [(0, 0.25) for _ in range(n_assets)]
        
        x0 = np.array([1/n_assets] * n_assets)
        
        try:
            result = minimize(objective, x0, method='SLSQP', 
                            bounds=bounds, constraints=constraints)
            
            if result.success:
                weights = dict(zip(assets, result.x))
                return {k: v for k, v in weights.items() if v > 0.001}
            else:
                raise OptimizationError("Minimum variance optimization failed")
                
        except Exception as e:
            logging.warning(f"Minimum variance failed: {e}")
            return self._risk_parity_optimization(covariance_matrix)
    
    def _black_litterman_optimization(self, returns_df: pd.DataFrame,
                                    expected_returns: pd.Series,
                                    covariance_matrix: pd.DataFrame,
                                    signals: Dict) -> Dict[str, float]:
        """Black-Litterman model with investor views
        
        Note: This is a simplified implementation using weighted averaging.
        Full Black-Litterman would use Bayesian updating with:
        BL = [(τΣ)^(-1) + P'Ω^(-1)P]^(-1) [(τΣ)^(-1)π + P'Ω^(-1)Q]
        This simplified version provides similar intuition with less complexity.
        """
        
        # Market equilibrium returns (CAPM based)
        market_caps = self._estimate_market_caps(returns_df.columns)
        total_market_cap = sum(market_caps.values())
        market_weights = {sym: cap/total_market_cap for sym, cap in market_caps.items()}
        
        # Implied equilibrium returns
        risk_aversion = 2.5
        implied_returns = risk_aversion * np.dot(covariance_matrix, 
                                               list(market_weights.values()))
        
        # Investor views based on signals
        views, confidence = self._generate_investor_views(expected_returns, signals)
        
        # Simplified Black-Litterman combination (weighted average approach)
        tau = 0.05  # Uncertainty in prior
        
        # Combine prior and views using confidence weighting
        if views is not None and confidence > 0:
            bl_returns = implied_returns * (1 - confidence) + views * confidence
        else:
            bl_returns = implied_returns
        
        # Now optimize with BL returns
        return self._mean_variance_optimization(
            pd.Series(bl_returns, index=expected_returns.index),
            covariance_matrix
        )
    
    def _estimate_market_caps(self, symbols: List[str]) -> Dict[str, float]:
        """Estimate market caps for crypto assets
        
        Note: These are approximate market caps (in USD) as of late 2024.
        In production, these should be fetched from live APIs like CoinGecko.
        """
        market_caps = {
            'BTC': 800e9, 'ETH': 300e9, 'ADA': 15e9, 'SOL': 40e9,
            'DOT': 10e9, 'LINK': 8e9, 'BNB': 60e9, 'XRP': 30e9,
            'USDT': 90e9, 'USDC': 25e9, 'DAI': 5e9, 'BUSD': 10e9
        }
        return {sym: market_caps.get(sym, 5e9) for sym in symbols}
    
    def _generate_investor_views(self, expected_returns: pd.Series,
                               signals: Dict) -> Tuple[np.ndarray, float]:
        """Generate investor views based on trading signals"""
        
        views = expected_returns.copy()
        confidence = 0.0
        view_count = 0
        
        for symbol, signal_df in signals.items():
            if symbol in expected_returns.index and not signal_df.empty:
                latest_signal = signal_df.iloc[-1].get('final_signal', 0)
                if abs(latest_signal) > 0.5:
                    views[symbol] *= (1 + latest_signal * 0.1)
                    confidence += 0.3
                    view_count += 1
        
        if view_count > 0:
            confidence = min(confidence / view_count, 0.8)
        
        return views.values, confidence
    
    def _get_risk_aversion_parameter(self) -> float:
        """Get risk aversion parameter based on investment objective
        
        Note: Lower values for crypto compared to traditional assets
        due to higher inherent volatility.
        """
        risk_aversion_map = {
            'conservative': 2.5,  # Adjusted for crypto volatility
            'balanced': 2.0,
            'growth': 1.2,
            'aggressive': 0.8
        }
        return risk_aversion_map.get(self.config.investment_objective, 2.0)
    
    def _get_crypto_risk_adjustments(self, symbols: List[str]) -> pd.Series:
        """Get crypto-specific risk adjustments"""
        risk_adjustments = {}
        
        for symbol in symbols:
            if symbol in ['BTC', 'ETH']:
                risk_adjustments[symbol] = 1.0
            elif symbol in ['BNB', 'SOL', 'ADA']:
                risk_adjustments[symbol] = 1.3
            elif symbol in ['USDT', 'USDC', 'DAI']:
                risk_adjustments[symbol] = 0.3  # Lower risk for stablecoins
            else:
                risk_adjustments[symbol] = 1.6
        
        return pd.Series(risk_adjustments)
    
    def _apply_investment_objective_constraints(self, weights: Dict[str, float],
                                              symbols: List[str]) -> Dict[str, float]:
        """Apply constraints based on investment objective"""
        
        objective_constraints = {
            'conservative': self._get_conservative_constraints(symbols),
            'balanced': self._get_balanced_constraints(symbols),
            'growth': self._get_growth_constraints(symbols),
            'aggressive': self._get_aggressive_constraints(symbols)
        }
        
        constraints = objective_constraints.get(self.config.investment_objective, {})
        
        # Apply constraints
        constrained_weights = weights.copy()
        
        # Max position size constraint
        max_position = constraints.get('max_position_size', 0.15)
        for symbol in constrained_weights:
            if constrained_weights[symbol] > max_position:
                constrained_weights[symbol] = max_position
        
        # Asset class constraints
        asset_classes = constraints.get('asset_class_limits', {})
        for asset_class, limit in asset_classes.items():
            class_symbols = self._get_asset_class_symbols(symbols, asset_class)
            class_weight = sum(constrained_weights.get(sym, 0) for sym in class_symbols)
            
            if class_weight > limit:
                scale_factor = limit / class_weight
                for sym in class_symbols:
                    if sym in constrained_weights:
                        constrained_weights[sym] *= scale_factor
        
        # Re-normalize weights
        total_weight = sum(constrained_weights.values())
        if total_weight > 0:
            constrained_weights = {k: v/total_weight for k, v in constrained_weights.items()}
        
        return constrained_weights
    
    def _get_conservative_constraints(self, symbols: List[str]) -> Dict:
        """Constraints for conservative investment objective"""
        return {
            'max_position_size': 0.1,
            'asset_class_limits': {
                'large_cap': 0.8,
                'mid_cap': 0.2,
                'small_cap': 0.05,
                'stablecoin': 0.4
            }
        }
    
    def _get_balanced_constraints(self, symbols: List[str]) -> Dict:
        """Constraints for balanced investment objective"""
        return {
            'max_position_size': 0.15,
            'asset_class_limits': {
                'large_cap': 0.6,
                'mid_cap': 0.3,
                'small_cap': 0.1,
                'stablecoin': 0.2
            }
        }
    
    def _get_growth_constraints(self, symbols: List[str]) -> Dict:
        """Constraints for growth investment objective"""
        return {
            'max_position_size': 0.2,
            'asset_class_limits': {
                'large_cap': 0.4,
                'mid_cap': 0.4,
                'small_cap': 0.2,
                'stablecoin': 0.1
            }
        }
    
    def _get_aggressive_constraints(self, symbols: List[str]) -> Dict:
        """Constraints for aggressive investment objective"""
        return {
            'max_position_size': 0.25,
            'asset_class_limits': {
                'large_cap': 0.3,
                'mid_cap': 0.4,
                'small_cap': 0.3,
                'stablecoin': 0.05
            }
        }
    
    def _get_asset_class_symbols(self, symbols: List[str], asset_class: str) -> List[str]:
        """Categorize symbols into asset classes"""
        large_cap = ['BTC', 'ETH', 'BNB']
        mid_cap = ['SOL', 'ADA', 'DOT', 'LINK', 'XRP']
        stablecoins = ['USDT', 'USDC', 'DAI', 'BUSD', 'FRAX']
        
        if asset_class == 'large_cap':
            return [sym for sym in symbols if sym in large_cap]
        elif asset_class == 'mid_cap':
            return [sym for sym in symbols if sym in mid_cap]
        elif asset_class == 'small_cap':
            return [sym for sym in symbols if sym not in large_cap + mid_cap + stablecoins]
        elif asset_class == 'stablecoin':
            return [sym for sym in symbols if sym in stablecoins]
        else:
            return []
    
    def _apply_risk_management_overlays(self, weights: Dict[str, float],
                                      returns_df: pd.DataFrame) -> Dict[str, float]:
        """Apply risk management overlays"""
        
        # Volatility targeting
        if self.config.target_volatility:
            weights = self._volatility_targeting(weights, returns_df)
        
        # Drawdown control
        weights = self._drawdown_control(weights, returns_df)
        
        # Liquidity constraints
        weights = self._liquidity_constraints(weights)
        
        return weights
    
    def _volatility_targeting(self, weights: Dict[str, float],
                            returns_df: pd.DataFrame) -> Dict[str, float]:
        """Adjust weights to target portfolio volatility"""
        
        portfolio_returns = self._calculate_portfolio_returns(weights, returns_df)
        current_volatility = portfolio_returns.std() * np.sqrt(252)
        
        if current_volatility > self.config.target_volatility:
            reduction_factor = self.config.target_volatility / current_volatility
            weights = {k: v * reduction_factor for k, v in weights.items()}
        
        return weights
    
    def _drawdown_control(self, weights: Dict[str, float],
                         returns_df: pd.DataFrame) -> Dict[str, float]:
        """Adjust weights based on drawdown risk"""
        
        drawdown_contributions = {}
        for symbol in weights:
            symbol_returns = returns_df[symbol].dropna()
            if len(symbol_returns) > 0:
                max_drawdown = (symbol_returns.cumsum().expanding().max() - symbol_returns.cumsum()).max()
                drawdown_contributions[symbol] = max_drawdown
        
        max_dd = max(drawdown_contributions.values()) if drawdown_contributions else 0
        if max_dd > 0:
            for symbol, dd in drawdown_contributions.items():
                if dd > max_dd * 0.7:
                    weights[symbol] *= 0.7
        
        return weights
    
    def _liquidity_constraints(self, weights: Dict[str, float]) -> Dict[str, float]:
        """Apply liquidity constraints"""
        
        liquidity_scores = {
            'BTC': 1.0, 'ETH': 0.9, 'BNB': 0.8, 'SOL': 0.7,
            'ADA': 0.6, 'DOT': 0.6, 'LINK': 0.5, 'XRP': 0.7,
            'USDT': 1.0, 'USDC': 0.9, 'DAI': 0.7, 'BUSD': 0.8
        }
        
        for symbol in weights:
            liquidity = liquidity_scores.get(symbol, 0.4)
            if liquidity < 0.5:
                weights[symbol] *= liquidity
        
        return weights
    
    def _calculate_portfolio_returns(self, weights: Dict[str, float],
                                   returns_df: pd.DataFrame) -> pd.Series:
        """Calculate portfolio returns for given weights"""
        
        portfolio_returns = pd.Series(0.0, index=returns_df.index)
        for symbol, weight in weights.items():
            if symbol in returns_df.columns:
                portfolio_returns += returns_df[symbol] * weight
        
        return portfolio_returns
    
    def _equal_weights(self, returns_df: pd.DataFrame) -> Dict[str, float]:
        """Equal weight fallback"""
        n_assets = len(returns_df.columns)
        equal_weight = 1.0 / n_assets
        return {asset: equal_weight for asset in returns_df.columns}
    
    def _equal_weights_dict(self, assets: List[str]) -> Dict[str, float]:
        """Equal weight fallback from asset list"""
        equal_weight = 1.0 / len(assets)
        return {asset: equal_weight for asset in assets}


# ======================
# PORTFOLIO STRATEGY SELECTOR
# ======================

class PortfolioStrategySelector:
    """Selects appropriate portfolio strategy based on investor profile"""
    
    def __init__(self):
        self.strategy_templates = self._initialize_strategy_templates()
    
    def _initialize_strategy_templates(self) -> Dict[str, PortfolioStrategyConfig]:
        """Initialize predefined strategy templates"""
        
        return {
            'conservative_income': PortfolioStrategyConfig(
                strategy_type='risk_parity',
                investment_objective='conservative',
                risk_tolerance='low',
                max_drawdown_target=0.15,
                target_volatility=0.10,
                rebalancing_frequency='quarterly'
            ),
            'balanced_growth': PortfolioStrategyConfig(
                strategy_type='mean_variance',
                investment_objective='balanced',
                risk_tolerance='medium',
                max_drawdown_target=0.25,
                target_volatility=0.15,
                rebalancing_frequency='monthly'
            ),
            'aggressive_growth': PortfolioStrategyConfig(
                strategy_type='hierarchical_rp',
                investment_objective='aggressive',
                risk_tolerance='high',
                max_drawdown_target=0.35,
                target_volatility=0.20,
                rebalancing_frequency='weekly'
            ),
            'market_neutral': PortfolioStrategyConfig(
                strategy_type='minimum_variance',
                investment_objective='conservative',
                risk_tolerance='low',
                max_drawdown_target=0.10,
                target_volatility=0.08,
                rebalancing_frequency='monthly'
            ),
            'smart_beta': PortfolioStrategyConfig(
                strategy_type='black_litterman',
                investment_objective='growth',
                risk_tolerance='medium',
                max_drawdown_target=0.20,
                target_volatility=0.12,
                rebalancing_frequency='monthly'
            ),
            'yield_optimization': PortfolioStrategyConfig(
                strategy_type='yield_optimization',
                investment_objective='income',
                risk_tolerance='medium',
                max_drawdown_target=0.05,
                target_volatility=0.02,
                rebalancing_frequency='weekly',
                asset_type='stablecoin'
            ),
            'capital_preservation': PortfolioStrategyConfig(
                strategy_type='minimum_variance',
                investment_objective='conservative',
                risk_tolerance='low',
                max_drawdown_target=0.02,
                target_volatility=0.01,
                rebalancing_frequency='monthly',
                asset_type='stablecoin'
            ),
            'stability_optimization': PortfolioStrategyConfig(
                strategy_type='stability_optimization',
                investment_objective='income',
                risk_tolerance='low',
                max_drawdown_target=0.03,
                target_volatility=0.015,
                rebalancing_frequency='monthly',
                asset_type='stablecoin'
            )
        }
    
    def select_strategy(self, investor_profile: Dict[str, Any]) -> PortfolioStrategyConfig:
        """Select portfolio strategy based on investor profile"""
        
        risk_tolerance = investor_profile.get('risk_tolerance', 'medium')
        investment_horizon = investor_profile.get('investment_horizon', 'medium')
        objective = investor_profile.get('investment_objective', 'growth')
        asset_type = investor_profile.get('asset_type', 'crypto')
        
        # For stablecoins
        if asset_type == 'stablecoin':
            if risk_tolerance == 'low' and objective == 'capital_preservation':
                return self.strategy_templates['capital_preservation']
            elif risk_tolerance == 'medium' and objective == 'income':
                return self.strategy_templates['yield_optimization']
            elif risk_tolerance == 'low' and objective == 'income':
                return self.strategy_templates['stability_optimization']
        
        # For crypto
        if risk_tolerance == 'low' and objective == 'income':
            return self.strategy_templates['conservative_income']
        elif risk_tolerance == 'medium' and objective == 'growth':
            return self.strategy_templates['balanced_growth']
        elif risk_tolerance == 'high' and objective == 'growth':
            return self.strategy_templates['aggressive_growth']
        elif risk_tolerance == 'low' and objective == 'capital_preservation':
            return self.strategy_templates['market_neutral']
        else:
            return self.strategy_templates['smart_beta']
