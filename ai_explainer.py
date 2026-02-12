"""
AI Explanation System for Trading Decisions
Provides human-readable explanations for portfolio allocations and trading signals
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime

class AIDecisionExplainer:
    """AI-powered system to explain trading decisions in natural language"""
    
    def __init__(self):
        self.explanation_templates = self._initialize_templates()
        self.decision_history = []
        
    def _initialize_templates(self) -> Dict[str, str]:
        """Initialize explanation templates"""
        return {
            'strong_buy': "Strong buy signal detected due to {reasons}. Confidence: {confidence}%",
            'buy': "Buy signal identified based on {reasons}. Confidence: {confidence}%",
            'hold': "Hold recommendation. {reasons}. Confidence: {confidence}%",
            'sell': "Sell signal detected. {reasons}. Confidence: {confidence}%",
            'strong_sell': "Strong sell signal. {reasons}. Confidence: {confidence}%",
            
            'high_allocation': "High portfolio allocation ({weight}%) due to: {reasons}",
            'medium_allocation': "Moderate allocation ({weight}%) because: {reasons}",
            'low_allocation': "Limited allocation ({weight}%) due to: {reasons}",
            'zero_allocation': "Excluded from portfolio because: {reasons}",
            
            'causal_positive': "Causal analysis shows {treatment} positively impacts {outcome} (effect: {effect:+.2%})",
            'causal_negative': "Causal analysis shows {treatment} negatively impacts {outcome} (effect: {effect:+.2%})",
            
            'risk_high': "⚠️ High risk detected: {reasons}",
            'risk_medium': "⚖️ Moderate risk: {reasons}",
            'risk_low': "✅ Low risk: {reasons}"
        }
    
    def _get_metric_description(self, metric: str) -> str:
        """Convert technical metric names to human-readable descriptions"""
        descriptions = {
            # On-chain metrics
            'exchange_netflow': 'Exchange net flow (buy/sell pressure)',
            'miner_outflow': 'Miner selling activity',
            'hash_rate': 'Network hash rate (mining power)',
            'difficulty': 'Mining difficulty',
            'active_addresses': 'Active network addresses (adoption)',
            'sopr': 'SOPR (profit-taking indicator)',
            'mvrvt_ratio': 'MVRV ratio (valuation metric)',
            'nupl': 'NUPL (holder profitability)',
            
            # Market sentiment
            'fear_greed_index': 'Fear & Greed Index (market sentiment)',
            'social_volume': 'Social media activity',
            'weighted_sentiment': 'Social sentiment score',
            'dev_activity': 'Development activity',
            
            # DeFi metrics
            'tvl': 'Total Value Locked (DeFi usage)',
            'dex_volume': 'DEX trading volume',
            'lending_rates': 'DeFi lending rates',
            'governance_activity': 'Governance participation',
            
            # Price metrics
            'volatility_20': '20-day price volatility',
            'Volume': 'Trading volume',
            'Close': 'Price level'
        }
        return descriptions.get(metric, metric.replace('_', ' ').title())
    
    def explain_portfolio_allocation(self, 
                                    portfolio_weights: Dict[str, float],
                                    signals: Dict[str, pd.DataFrame],
                                    causal_effects: Dict[str, Dict],
                                    returns_data: pd.DataFrame,
                                    strategy_name: str,
                                    asset_type: str = "crypto",
                                    news_analysis: Dict[str, Dict] = None) -> Dict[str, Any]:
        """Generate comprehensive explanation for portfolio allocation
        
        Args:
            news_analysis: Optional dict of {coin: {'sentiment': ..., 'impact': ...}}
        """
        
        explanations = {}
        
        for asset, weight in portfolio_weights.items():
            reasons = []
            confidence_factors = []
            
            # 1. Analyze allocation level
            if weight > 0.20:
                allocation_level = "high"
            elif weight > 0.10:
                allocation_level = "medium"
            elif weight > 0.01:
                allocation_level = "low"
            else:
                allocation_level = "zero"
            
            # 2. Signal analysis
            if asset in signals and not signals[asset].empty:
                latest_signal = signals[asset].iloc[-1]
                final_signal = latest_signal.get('final_signal', 0)
                
                if final_signal > 0.5:
                    reasons.append(f"positive trading signal (strength: {final_signal:.2f})")
                    confidence_factors.append(abs(final_signal) * 100)
                elif final_signal < -0.5:
                    reasons.append(f"negative trading signal (strength: {final_signal:.2f})")
                    confidence_factors.append(abs(final_signal) * 100)
                else:
                    reasons.append("neutral trading signal")
                    confidence_factors.append(50)
            
            # 3. DETAILED Causal effects analysis with metrics
            if asset in causal_effects:
                causal_explanations = []
                
                # Handle both old and new causal_effects structure
                relationships = causal_effects[asset]
                if relationships and isinstance(list(relationships.keys())[0], tuple):
                    # New structure: {(treatment, outcome): effect_info}
                    for (treatment, outcome), effect_info in relationships.items():
                        effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                        # Ensure effect is numeric
                        try:
                            effect = float(effect)
                        except (ValueError, TypeError):
                            effect = 0.0
                        significant = effect_info.get('effect_confidence', 'medium') == 'high'
                        
                        # Only include effects on returns
                        if 'return' not in outcome:
                            continue
                            
                        # Ensure effect is numeric before using abs()
                        try:
                            effect = float(effect)
                        except (ValueError, TypeError):
                            effect = 0.0
                        
                        if abs(effect) > 0.001:  # Only significant effects (lowered threshold)
                            causal_explanations.append({
                                'relationship': f"{treatment} → {outcome}",
                                'effect': f"{effect:+.3f}",
                                'effect_pct': f"{effect*100:+.2f}%",
                                'significant': significant,
                                'confidence': effect_info.get('effect_confidence', 'medium'),
                                'trend': effect_info.get('effect_trend', 'stable')
                            })
                else:
                    # Old structure: {relationship_type: {(treatment, outcome): effect_info}}
                    for relationship, effects in relationships.items():
                        for (treatment, outcome), effect_info in effects.items():
                            effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                            # Ensure effect is numeric
                            try:
                                effect = float(effect)
                            except (ValueError, TypeError):
                                effect = 0.0
                            significant = effect_info.get('significant', False)
                            
                            # Only include effects on returns
                            if 'return' not in outcome:
                                continue
                        
                        # Get human-readable metric names
                        metric_name = self._get_metric_description(treatment)
                        outcome_name = outcome.replace('next_', '').replace('_return', '-day return')
                        
                        # Ensure effect is numeric before using abs()
                        try:
                            effect = float(effect)
                        except (ValueError, TypeError):
                            effect = 0.0
                        
                        # Create detailed explanation based on effect size
                        if abs(effect) > 0.001:  # 0.1% or more (lowered threshold)
                            direction = "increases" if effect > 0 else "decreases"
                            impact = "strongly" if significant else "moderately"
                            
                            explanation = f"{metric_name} {impact} {direction} {outcome_name} by {abs(effect):.1%}"
                            causal_explanations.append({
                                'text': explanation,
                                'effect': effect,
                                'significant': significant,
                                'metric': treatment
                            })
                
                # Sort by absolute effect size and take top 3
                causal_explanations.sort(key=lambda x: abs(float(x['effect'])) if isinstance(x['effect'], (int, float, str)) else 0, reverse=True)
                
                for causal_exp in causal_explanations[:3]:
                    # Handle different explanation formats
                    if 'text' in causal_exp:
                        reasons.append(f"📊 {causal_exp['text']}")
                    elif 'relationship' in causal_exp:
                        reasons.append(f"📊 {causal_exp['relationship']}: {causal_exp.get('effect_pct', 'N/A')}")
                    else:
                        reasons.append(f"📊 Causal effect: {causal_exp.get('effect', 'N/A')}")
                    
                    confidence_boost = 80 if causal_exp.get('significant', False) else 60
                    confidence_factors.append(confidence_boost)
            
            # 4. Risk-return analysis
            if asset in returns_data.columns:
                asset_returns = returns_data[asset]
                mean_return = asset_returns.mean() * 252  # Annualized
                volatility = asset_returns.std() * np.sqrt(252)  # Annualized
                sharpe_ratio = mean_return / volatility if volatility > 0 else 0
                
                if sharpe_ratio > 1.0:
                    reasons.append(f"excellent risk-adjusted returns (Sharpe: {sharpe_ratio:.2f})")
                    confidence_factors.append(80)
                elif sharpe_ratio > 0.5:
                    reasons.append(f"good risk-adjusted returns (Sharpe: {sharpe_ratio:.2f})")
                    confidence_factors.append(60)
                elif sharpe_ratio < 0:
                    reasons.append(f"poor risk-adjusted returns (Sharpe: {sharpe_ratio:.2f})")
                    confidence_factors.append(30)
                
                # Volatility assessment
                if asset_type == "crypto":
                    if volatility > 0.80:
                        reasons.append(f"high volatility ({volatility:.1%} annualized)")
                    elif volatility < 0.30:
                        reasons.append(f"low volatility ({volatility:.1%} annualized)")
                else:  # stablecoin
                    if volatility > 0.05:
                        reasons.append(f"⚠️ elevated volatility for stablecoin ({volatility:.1%})")
            
            # 5. News sentiment analysis
            if news_analysis and asset in news_analysis:
                news_data = news_analysis[asset]
                sentiment = news_data.get('sentiment', {})
                impact = news_data.get('impact', {})
                
                sentiment_score = sentiment.get('overall_sentiment', 0)
                impact_score = impact.get('impact_score', 0)
                
                if impact_score > 50:  # Significant news impact
                    if sentiment_score > 0.2:
                        reasons.append(f"📰 bullish news sentiment (impact: {impact_score:.0f}/100)")
                        confidence_factors.append(min(impact_score, 85))
                    elif sentiment_score < -0.2:
                        reasons.append(f"📰 bearish news sentiment (impact: {impact_score:.0f}/100)")
                        confidence_factors.append(min(impact_score, 85))
                    else:
                        reasons.append(f"📰 mixed news sentiment (impact: {impact_score:.0f}/100)")
                        confidence_factors.append(50)
            
            # 6. Strategy-specific reasoning
            strategy_reason = self._get_strategy_reasoning(strategy_name, weight, asset, returns_data)
            if strategy_reason:
                reasons.append(strategy_reason)
                confidence_factors.append(75)
            
            # Calculate overall confidence
            avg_confidence = np.mean(confidence_factors) if confidence_factors else 50
            
            # Generate explanation
            reasons_text = "; ".join(reasons) if reasons else "standard portfolio allocation"
            
            explanation = {
                'asset': asset,
                'weight': weight,
                'weight_percentage': f"{weight*100:.1f}%",
                'allocation_level': allocation_level,
                'reasons': reasons_text,
                'confidence': avg_confidence,
                'detailed_factors': reasons,
                'recommendation': self._get_recommendation(weight, final_signal if asset in signals else 0),
                'risk_level': self._assess_risk_level(asset, returns_data, asset_type)
            }
            
            explanations[asset] = explanation
        
        # Generate portfolio-level explanation
        portfolio_explanation = self._explain_overall_portfolio(
            portfolio_weights, explanations, strategy_name, asset_type
        )
        
        return {
            'asset_explanations': explanations,
            'portfolio_explanation': portfolio_explanation,
            'timestamp': datetime.now().isoformat()
        }
    
    def explain_trading_signal(self, 
                              asset: str,
                              signal_data: pd.DataFrame,
                              causal_effects: Dict,
                              technical_indicators: Dict = None) -> Dict[str, Any]:
        """Explain why a specific trading signal was generated"""
        
        if signal_data.empty:
            return {'error': 'No signal data available'}
        
        latest = signal_data.iloc[-1]
        final_signal = latest.get('final_signal', 0)
        
        # Determine signal type
        if final_signal >= 0.8:
            signal_type = 'strong_buy'
        elif final_signal >= 0.3:
            signal_type = 'buy'
        elif final_signal <= -0.8:
            signal_type = 'strong_sell'
        elif final_signal <= -0.3:
            signal_type = 'sell'
        else:
            signal_type = 'hold'
        
        # Collect reasons
        reasons = []
        
        # 1. Technical indicators
        if technical_indicators:
            for indicator, value in technical_indicators.items():
                if indicator == 'rsi_14':
                    if value > 70:
                        reasons.append(f"RSI indicates overbought conditions ({value:.1f})")
                    elif value < 30:
                        reasons.append(f"RSI indicates oversold conditions ({value:.1f})")
                elif indicator == 'macd_histogram':
                    if value > 0:
                        reasons.append(f"MACD shows bullish momentum")
                    elif value < 0:
                        reasons.append(f"MACD shows bearish momentum")
        
        # 2. Signal components
        signal_cols = [col for col in latest.index if 'signal' in col and col != 'final_signal']
        for col in signal_cols:
            signal_value = latest[col]
            if abs(signal_value) > 0.5:
                horizon = col.split('_')[1] if '_' in col else 'unknown'
                direction = "bullish" if signal_value > 0 else "bearish"
                reasons.append(f"{horizon} {direction} signal (strength: {abs(signal_value):.2f})")
        
        # 3. Causal insights
        if causal_effects:
            # Handle both old and new causal_effects structure
            for asset, relationships in causal_effects.items():
                if relationships and isinstance(list(relationships.keys())[0], tuple):
                    # New structure: {(treatment, outcome): effect_info}
                    for (treatment, outcome), effect_info in relationships.items():
                        if 'return' in outcome:
                            effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                            # Ensure effect is numeric
                            try:
                                effect = float(effect)
                            except (ValueError, TypeError):
                                effect = 0.0
                            if abs(effect) > 0.02:
                                reasons.append(f"{treatment} has {effect:+.1%} causal impact on {outcome}")
                else:
                    # Old structure: {relationship_type: {(treatment, outcome): effect_info}}
                    for relationship, effects in relationships.items():
                        for (treatment, outcome), effect_info in effects.items():
                            if 'return' in outcome:
                                effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                                # Ensure effect is numeric
                                try:
                                    effect = float(effect)
                                except (ValueError, TypeError):
                                    effect = 0.0
                                if abs(effect) > 0.02:
                                    reasons.append(f"{treatment} has {effect:+.1%} causal impact on {outcome}")
        
        reasons_text = "; ".join(reasons[:5]) if reasons else "general market conditions"
        
        return {
            'asset': asset,
            'signal_type': signal_type,
            'signal_strength': final_signal,
            'action': self._signal_to_action(signal_type),
            'reasons': reasons_text,
            'detailed_reasons': reasons,
            'confidence': min(abs(final_signal) * 100, 100),
            'timestamp': datetime.now().isoformat()
        }
    
    def explain_causal_relationships(self, 
                                    causal_effects: Dict[str, Dict],
                                    top_n: int = 10) -> List[Dict[str, Any]]:
        """Explain the most important causal relationships discovered"""
        
        all_relationships = []
        
        # Handle both old and new causal_effects structure
        for asset, relationships in causal_effects.items():
            # Check if it's the new flat structure (enhanced analyzer)
            if relationships and isinstance(list(relationships.keys())[0], tuple):
                # New structure: {(treatment, outcome): effect_info}
                for (treatment, outcome), effect_info in relationships.items():
                    effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                    # Ensure effect is numeric
                    try:
                        effect = float(effect)
                    except (ValueError, TypeError):
                        effect = 0.0
                    ci = effect_info.get('confidence_interval', (0, 0))
                    # Ensure confidence interval is numeric
                    try:
                        if isinstance(ci, (list, tuple)) and len(ci) == 2:
                            ci = (float(ci[0]), float(ci[1]))
                        else:
                            ci = (0, 0)
                    except (ValueError, TypeError):
                        ci = (0, 0)
                    
                    if abs(effect) > 0.001:  # Only significant effects (lowered threshold)
                        all_relationships.append({
                            'asset': asset,
                            'treatment': treatment,
                            'outcome': outcome,
                            'effect': effect,
                            'confidence_interval': ci,
                            'relationship_type': 'enhanced'
                        })
            else:
                # Old structure: {relationship_type: {(treatment, outcome): effect_info}}
                for relationship_type, effects in relationships.items():
                    for (treatment, outcome), effect_info in effects.items():
                        effect = effect_info.get('current_effect', effect_info.get('effect', 0))
                        # Ensure effect is numeric
                        try:
                            effect = float(effect)
                        except (ValueError, TypeError):
                            effect = 0.0
                        ci = effect_info.get('confidence_interval', (0, 0))
                        # Ensure confidence interval is numeric
                        try:
                            if isinstance(ci, (list, tuple)) and len(ci) == 2:
                                ci = (float(ci[0]), float(ci[1]))
                            else:
                                ci = (0, 0)
                        except (ValueError, TypeError):
                            ci = (0, 0)
                        
                        if abs(effect) > 0.001:  # Only significant effects (lowered threshold)
                            all_relationships.append({
                                'asset': asset,
                                'treatment': treatment,
                            'outcome': outcome,
                            'effect': effect,
                            'effect_pct': f"{effect*100:+.2f}%",
                            'confidence_interval': ci,
                            'relationship_type': relationship_type,
                            'strength': 'strong' if abs(effect) > 0.05 else 'moderate' if abs(effect) > 0.02 else 'weak',
                            'direction': 'positive' if effect > 0 else 'negative',
                            'explanation': self._explain_causal_relationship(treatment, outcome, effect, relationship_type)
                        })
        
        # Sort by effect magnitude
        all_relationships.sort(key=lambda x: abs(float(x['effect'])) if isinstance(x['effect'], (int, float, str)) else 0, reverse=True)
        
        return all_relationships[:top_n]
    
    def _explain_causal_relationship(self, treatment: str, outcome: str, 
                                    effect: float, relationship_type: str) -> str:
        """Generate natural language explanation for a causal relationship"""
        
        # Ensure effect is numeric
        try:
            effect = float(effect)
        except (ValueError, TypeError):
            effect = 0.0
        
        direction = "increases" if effect > 0 else "decreases"
        magnitude = "significantly" if abs(effect) > 0.05 else "moderately" if abs(effect) > 0.02 else "slightly"
        
        # Customize explanation based on treatment type
        explanations = {
            'miner_outflow': f"When miners sell more coins (miner outflow {direction}), it {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'exchange_netflow': f"Exchange netflow changes {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'hash_rate': f"Network hash rate {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'active_addresses': f"Network activity (active addresses) {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'fear_greed_index': f"Market sentiment (Fear & Greed) {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'social_volume': f"Social media activity {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'peg_deviation': f"Stablecoin peg deviation {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'yield_spread': f"Yield differential {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%",
            'nupl': f"Network Unrealized Profit/Loss (NUPL) {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - indicates market sentiment and potential price movements",
            'transaction_volume': f"Transaction volume {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - reflects network activity and user adoption",
            'mvrvt_ratio': f"MVRV ratio (Market Value to Realized Value) {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - shows if asset is over/undervalued",
            'market_cap': f"Market capitalization {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - reflects overall market size and investor confidence",
            'Close': f"Closing price {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - direct price impact on future returns",
            'High': f"Daily high price {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - indicates price momentum and resistance levels",
            'Low': f"Daily low price {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - shows support levels and price stability",
            'Open': f"Opening price {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - reflects market opening sentiment",
            'Volume': f"Trading volume {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - indicates market activity and liquidity"
        }
        
        # Get the explanation
        result = explanations.get(treatment, 
                              f"{treatment} {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}%")
        
        # If we have a custom explanation, use it; otherwise create a detailed one
        if treatment in explanations:
            return result
        else:
            # Create a more detailed explanation for unknown treatments
            return f"{treatment} {magnitude} {direction} {outcome} by {abs(effect)*100:.1f}% - indicates market dynamics and potential price movements"
    
    def _get_strategy_reasoning(self, strategy_name: str, weight: float, 
                               asset: str, returns_data: pd.DataFrame) -> str:
        """Get strategy-specific reasoning"""
        
        if strategy_name == "risk_parity":
            return "risk parity strategy balances risk contribution"
        elif strategy_name == "mean_variance":
            return "mean-variance optimization for optimal risk-return tradeoff"
        elif strategy_name == "hierarchical_rp":
            return "hierarchical clustering identifies correlation structure"
        elif strategy_name == "minimum_variance":
            return "minimum variance strategy prioritizes stability"
        elif strategy_name == "yield_optimization":
            return "yield optimization maximizes income generation"
        elif strategy_name == "stability_optimization":
            return "stability focus minimizes peg deviation risk"
        
        return None
    
    def _get_recommendation(self, weight: float, signal: float) -> str:
        """Get actionable recommendation"""
        
        if weight > 0.15 and signal > 0.5:
            return "HOLD/INCREASE - Strong position with positive signals"
        elif weight > 0.15 and signal < -0.5:
            return "REDUCE - Consider trimming position"
        elif weight < 0.05 and signal > 0.5:
            return "INCREASE - Underweight with positive signals"
        elif weight < 0.05 and signal < -0.5:
            return "AVOID - Underweight with negative signals"
        else:
            return "MAINTAIN - Current allocation appropriate"
    
    def _assess_risk_level(self, asset: str, returns_data: pd.DataFrame, 
                          asset_type: str) -> Dict[str, Any]:
        """Assess risk level of an asset"""
        
        if asset not in returns_data.columns:
            return {'level': 'unknown', 'description': 'Insufficient data'}
        
        volatility = returns_data[asset].std() * np.sqrt(252)
        max_drawdown = (returns_data[asset].cumsum().expanding().max() - returns_data[asset].cumsum()).max()
        
        if asset_type == "crypto":
            if volatility > 0.80 or max_drawdown > 0.50:
                level = "high"
                description = f"High volatility ({volatility:.1%}) and significant drawdown risk"
            elif volatility > 0.50 or max_drawdown > 0.30:
                level = "medium"
                description = f"Moderate volatility ({volatility:.1%}) with manageable drawdown risk"
            else:
                level = "low"
                description = f"Lower volatility ({volatility:.1%}) for crypto asset"
        else:  # stablecoin
            if volatility > 0.05:
                level = "high"
                description = f"⚠️ Elevated volatility ({volatility:.1%}) for stablecoin"
            elif volatility > 0.02:
                level = "medium"
                description = f"Moderate stability ({volatility:.1%} volatility)"
            else:
                level = "low"
                description = f"Strong stability ({volatility:.1%} volatility)"
        
        return {
            'level': level,
            'volatility': volatility,
            'max_drawdown': max_drawdown,
            'description': description
        }
    
    def _explain_overall_portfolio(self, weights: Dict[str, float],
                                   asset_explanations: Dict,
                                   strategy_name: str,
                                   asset_type: str) -> Dict[str, Any]:
        """Generate overall portfolio explanation"""
        
        total_weight = sum(weights.values())
        num_assets = len([w for w in weights.values() if w > 0.01])
        max_position = max(weights.values()) if weights else 0
        
        # Concentration analysis
        if max_position > 0.30:
            concentration = "highly concentrated"
        elif max_position > 0.20:
            concentration = "moderately concentrated"
        else:
            concentration = "well-diversified"
        
        # Risk assessment
        risk_levels = [exp['risk_level']['level'] for exp in asset_explanations.values()]
        high_risk_count = risk_levels.count('high')
        
        if high_risk_count > len(risk_levels) * 0.5:
            portfolio_risk = "high"
        elif high_risk_count > len(risk_levels) * 0.3:
            portfolio_risk = "medium"
        else:
            portfolio_risk = "low"
        
        return {
            'strategy': strategy_name,
            'asset_type': asset_type,
            'num_assets': num_assets,
            'concentration': concentration,
            'max_position': f"{max_position*100:.1f}%",
            'portfolio_risk': portfolio_risk,
            'summary': f"{concentration.capitalize()} {asset_type} portfolio with {num_assets} assets using {strategy_name} strategy. Portfolio risk level: {portfolio_risk}."
        }
    
    def _signal_to_action(self, signal_type: str) -> str:
        """Convert signal type to actionable recommendation"""
        actions = {
            'strong_buy': 'BUY - Consider opening or increasing position',
            'buy': 'BUY - Favorable entry opportunity',
            'hold': 'HOLD - Maintain current position',
            'sell': 'SELL - Consider reducing position',
            'strong_sell': 'SELL - Strong exit signal'
        }
        return actions.get(signal_type, 'HOLD')
    
    def generate_decision_report(self, 
                                portfolio_explanations: Dict,
                                signal_explanations: Dict,
                                causal_explanations: List[Dict]) -> str:
        """Generate comprehensive text report of all decisions"""
        
        report = []
        report.append("=" * 80)
        report.append("AI TRADING DECISION EXPLANATION REPORT")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        
        # Portfolio explanation
        if 'portfolio_explanation' in portfolio_explanations:
            port_exp = portfolio_explanations['portfolio_explanation']
            report.append(f"\n📊 PORTFOLIO OVERVIEW")
            report.append(f"Strategy: {port_exp['strategy']}")
            report.append(f"Asset Type: {port_exp['asset_type']}")
            report.append(f"Number of Assets: {port_exp['num_assets']}")
            report.append(f"Concentration: {port_exp['concentration']}")
            report.append(f"Risk Level: {port_exp['portfolio_risk']}")
            report.append(f"\n{port_exp['summary']}")
        
        # Asset-by-asset explanations
        if 'asset_explanations' in portfolio_explanations:
            report.append(f"\n{'='*80}")
            report.append("INDIVIDUAL ASSET EXPLANATIONS")
            report.append('='*80)
            
            for asset, exp in portfolio_explanations['asset_explanations'].items():
                report.append(f"\n🔹 {asset}")
                report.append(f"   Allocation: {exp['weight_percentage']}")
                report.append(f"   Confidence: {exp['confidence']:.1f}%")
                report.append(f"   Risk Level: {exp['risk_level']['level'].upper()}")
                report.append(f"   Recommendation: {exp['recommendation']}")
                report.append(f"   Reasoning: {exp['reasons']}")
        
        # Causal relationships
        if causal_explanations:
            report.append(f"\n{'='*80}")
            report.append("TOP CAUSAL RELATIONSHIPS DISCOVERED")
            report.append('='*80)
            
            for i, rel in enumerate(causal_explanations[:5], 1):
                asset = rel.get('asset', 'Unknown')
                treatment = rel.get('treatment', 'Unknown')
                outcome = rel.get('outcome', 'Unknown')
                effect = rel.get('effect', 0)
                strength = rel.get('strength', 'moderate').upper()
                direction = rel.get('direction', 'neutral').upper()
                
                # Create detailed explanation with percentage
                try:
                    effect_pct = float(effect) * 100
                    explanation = f"{treatment} {direction.lower()} {outcome} by {abs(effect_pct):.1f}%"
                except (ValueError, TypeError):
                    explanation = f"{treatment} → {outcome} relationship discovered"
                
                report.append(f"\n{i}. {asset} - {strength} {direction} EFFECT")
                report.append(f"   {explanation}")
        
        report.append(f"\n{'='*80}")
        report.append("END OF REPORT")
        report.append('='*80)
        
        return "\n".join(report)

