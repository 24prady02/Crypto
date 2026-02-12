"""
ENHANCED Portfolio Optimization - Uses Time-Varying Causal Effects

This module extends your portfolio optimization to use:
1. Current causal effects (not static averages)
2. Effect confidence scores  
3. Trend information (increasing/decreasing)
4. Price predictions based on current effects
"""

from portfolio_optimization import *

class EnhancedPortfolioOptimizer(AdvancedCryptoPortfolioOptimizer):
    """
    Enhanced optimizer that uses time-varying causal effects and generates price predictions
    """
    
    def _calculate_enhanced_expected_returns(self, returns_df: pd.DataFrame,
                                           signals: Dict[str, pd.DataFrame],
                                           causal_effects: Dict,
                                           yield_data: Dict[str, float],
                                           peg_data: Dict[str, float]) -> pd.Series:
        """
        ENHANCED: Calculate expected returns using CURRENT causal effects
        
        Changes from original:
        1. Uses 'current_effect' instead of 'effect' (time-varying!)
        2. Weights by effect_confidence
        3. Considers effect_trend (increasing effects get more weight)
        4. Generates price predictions
        """
        
        base_returns = returns_df.mean()
        signal_enhanced_returns = base_returns.copy()
        
        # Store predictions for later use
        self.price_predictions = {}
        
        for symbol in returns_df.columns:
            # Signal enhancement (same as before)
            if symbol in signals and not signals[symbol].empty:
                latest_signal = signals[symbol].iloc[-1].get('final_signal', 0)
                signal_weight = 1 + latest_signal * 0.3
                signal_enhanced_returns[symbol] *= signal_weight
            
            # ENHANCED: Causal effect enhancement with current effects
            symbol_effects = causal_effects.get(symbol, {})
            if symbol_effects:
                causal_boost, predictions = self._calculate_enhanced_causal_boost(
                    symbol_effects, symbol
                )
                signal_enhanced_returns[symbol] *= (1 + causal_boost)
                
                if predictions:
                    self.price_predictions[symbol] = predictions
            
            # Yield enhancement for stablecoins
            if yield_data and symbol in yield_data:
                symbol_yield = yield_data.get(symbol, 0)
                signal_enhanced_returns[symbol] += symbol_yield / 365
            
            # Stability adjustment for stablecoins
            if peg_data and symbol in peg_data:
                peg_deviation = abs(peg_data.get(symbol, 0))
                stability_penalty = -peg_deviation * 100
                signal_enhanced_returns[symbol] += stability_penalty
        
        return signal_enhanced_returns
    
    def _calculate_enhanced_causal_boost(self, causal_effects: Dict, symbol: str) -> Tuple[float, Dict]:
        """
        ENHANCED: Calculate return boost using CURRENT causal effects
        
        Returns:
            - causal_boost: float (multiplier for expected returns)
            - predictions: Dict (price predictions for 1d, 5d, 21d)
        """
        
        total_effect = 0
        count = 0
        predictions = {
            '1d': {'return': 0, 'confidence': 'low'},
            '5d': {'return': 0, 'confidence': 'low'},
            '21d': {'return': 0, 'confidence': 'low'}
        }
        
        # Handle both old and new causal_effects structure
        if causal_effects and isinstance(list(causal_effects.keys())[0], tuple):
            # New structure: {(treatment, outcome): effect_info}
            effects_dict = causal_effects
            for (treatment, outcome), effect_info in effects_dict.items():
                if not isinstance(effect_info, dict):
                    continue
                
                # Look for return outcomes
                if 'next_' not in outcome or 'return' not in outcome:
                    continue
                
                # ENHANCED: Use current_effect if available, else fall back to static effect
                current_effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                static_effect = effect_info.get('static_effect', effect_info.get('effect', 0))
                
                # Get effect confidence
                effect_confidence = effect_info.get('effect_confidence', 'medium')
                effect_trend = effect_info.get('effect_trend', 'stable')
                
                # Get confidence interval
                confidence = effect_info.get('confidence_interval', (0, 0))
                confidence_width = abs(confidence[1] - confidence[0])
                
                # Enhanced weighting based on multiple factors
                confidence_multiplier = {
                    'high': 1.2,
                    'medium': 1.0,
                    'low': 0.7
                }.get(effect_confidence, 1.0)
                
                trend_multiplier = {
                    'increasing': 1.1,  # Give more weight to strengthening effects
                    'stable': 1.0,
                    'decreasing': 0.9   # Reduce weight for weakening effects
                }.get(effect_trend, 1.0)
                
                # Only use significant effects
                if abs(current_effect) > 0.01 and confidence_width < 0.15:
                    weighted_effect = current_effect * confidence_multiplier * trend_multiplier
                    total_effect += weighted_effect
                    count += 1
                    
                    # Update predictions based on horizon
                    if '1d' in outcome:
                        predictions['1d']['return'] = current_effect
                        predictions['1d']['confidence'] = effect_confidence
                    elif '5d' in outcome:
                        predictions['5d']['return'] = current_effect
                        predictions['5d']['confidence'] = effect_confidence
                    elif '21d' in outcome:
                        predictions['21d']['return'] = current_effect
                        predictions['21d']['confidence'] = effect_confidence
        else:
            # Old structure: {relationship_type: {(treatment, outcome): effect_info}}
            for relationship_type, effects_dict in causal_effects.items():
                if not isinstance(effects_dict, dict):
                    continue
                
                for (treatment, outcome), effect_info in effects_dict.items():
                    if not isinstance(effect_info, dict):
                        continue
                    
                    # Look for return outcomes
                    if 'next_' not in outcome or 'return' not in outcome:
                        continue
                    
                    # ENHANCED: Use current_effect if available, else fall back to static effect
                    current_effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                    static_effect = effect_info.get('static_effect', effect_info.get('effect', 0))
                    
                    # Get effect confidence
                    effect_confidence = effect_info.get('effect_confidence', 'medium')
                    effect_trend = effect_info.get('effect_trend', 'stable')
                    
                    # Get confidence interval
                    confidence = effect_info.get('confidence_interval', (0, 0))
                    confidence_width = abs(confidence[1] - confidence[0])
                    
                    # Enhanced weighting based on multiple factors
                    confidence_multiplier = {
                        'high': 1.2,
                        'medium': 1.0,
                        'low': 0.7
                    }.get(effect_confidence, 1.0)
                    
                    trend_multiplier = {
                        'increasing': 1.1,  # Give more weight to strengthening effects
                        'stable': 1.0,
                        'decreasing': 0.9   # Reduce weight for weakening effects
                    }.get(effect_trend, 1.0)
                    
                    # Only use significant effects
                    if abs(current_effect) > 0.01 and confidence_width < 0.15:
                        weighted_effect = current_effect * confidence_multiplier * trend_multiplier
                        total_effect += weighted_effect
                        count += 1
                        
                        # Update predictions based on horizon
                        if '1d' in outcome:
                            predictions['1d']['return'] = current_effect
                            predictions['1d']['confidence'] = effect_confidence
                        elif '5d' in outcome:
                            predictions['5d']['return'] = current_effect
                            predictions['5d']['confidence'] = effect_confidence
                        elif '21d' in outcome:
                            predictions['21d']['return'] = current_effect
                            predictions['21d']['confidence'] = effect_confidence
                    
                    # Store predictions by time horizon
                    if 'next_1d' in outcome:
                        predictions['1d']['return'] += weighted_effect
                        predictions['1d']['confidence'] = effect_confidence
                        predictions['1d']['trend'] = effect_trend
                        predictions['1d']['static_vs_current'] = {
                            'static': static_effect,
                            'current': current_effect,
                            'improvement': current_effect - static_effect
                        }
                    elif 'next_5d' in outcome:
                        predictions['5d']['return'] += weighted_effect
                        predictions['5d']['confidence'] = effect_confidence
                        predictions['5d']['trend'] = effect_trend
                    elif 'next_21d' in outcome:
                        predictions['21d']['return'] += weighted_effect
                        predictions['21d']['confidence'] = effect_confidence
                        predictions['21d']['trend'] = effect_trend
        
        # Calculate average boost
        causal_boost = total_effect / max(count, 1) if count > 0 else 0
        
        # Log enhanced causal analysis
        if count > 0:
            logging.info(f"\n📊 Enhanced Causal Analysis for {symbol}:")
            logging.info(f"   Effects analyzed: {count}")
            logging.info(f"   Causal boost: {causal_boost:+.4f}")
            
            for horizon, pred in predictions.items():
                if pred['return'] != 0:
                    logging.info(f"   {horizon} prediction: {pred['return']:+.4f} ({pred['confidence']} confidence, {pred.get('trend', 'stable')})")
                    
                    if 'static_vs_current' in pred:
                        svc = pred['static_vs_current']
                        logging.info(f"      Static effect: {svc['static']:+.4f}")
                        logging.info(f"      Current effect: {svc['current']:+.4f} (improvement: {svc['improvement']:+.4f})")
        
        return causal_boost, predictions
    
    def generate_price_predictions(self, current_prices: Dict[str, float]) -> Dict:
        """
        Generate price predictions using current causal effects
        
        Args:
            current_prices: Dict of current prices for each symbol
            
        Returns:
            Dict with predictions for each symbol and time horizon
        """
        
        if not hasattr(self, 'price_predictions'):
            return {}
        
        all_predictions = {}
        
        for symbol, predictions in self.price_predictions.items():
            if symbol not in current_prices:
                continue
            
            current_price = current_prices[symbol]
            symbol_predictions = {}
            
            for horizon, pred_info in predictions.items():
                if pred_info['return'] == 0:
                    continue
                
                expected_return = pred_info['return']
                predicted_price = current_price * (1 + expected_return)
                
                symbol_predictions[horizon] = {
                    'current_price': current_price,
                    'predicted_price': predicted_price,
                    'expected_return': expected_return,
                    'expected_return_pct': expected_return * 100,
                    'confidence': pred_info['confidence'],
                    'trend': pred_info.get('trend', 'stable'),
                    'price_change': predicted_price - current_price,
                    'recommendation': self._get_recommendation(expected_return, pred_info['confidence'])
                }
            
            if symbol_predictions:
                all_predictions[symbol] = symbol_predictions
        
        return all_predictions
    
    def _get_recommendation(self, expected_return: float, confidence: str) -> str:
        """
        Generate trading recommendation based on expected return and confidence
        """
        
        confidence_threshold = {
            'high': 0.03,    # 3% for high confidence
            'medium': 0.05,  # 5% for medium confidence
            'low': 0.08      # 8% for low confidence
        }.get(confidence, 0.05)
        
        if expected_return > confidence_threshold:
            return 'STRONG BUY' if confidence == 'high' else 'BUY'
        elif expected_return > confidence_threshold / 2:
            return 'WEAK BUY'
        elif expected_return < -confidence_threshold:
            return 'STRONG SELL' if confidence == 'high' else 'SELL'
        elif expected_return < -confidence_threshold / 2:
            return 'WEAK SELL'
        else:
            return 'HOLD'


# Alias for backwards compatibility
AdvancedCryptoPortfolioOptimizer = EnhancedPortfolioOptimizer

