"""
Hedge Fund Style Causal Explanation
Generates professional, concise explanations of causal relationships
"""

from typing import Dict, List, Any
import pandas as pd


class HedgeFundCausalExplanation:
    """Generate hedge fund manager-style causal explanations"""
    
    @staticmethod
    def generate_hedge_fund_explanation(
        symbol: str,
        action: str,
        horizon: str,
        causal_factors: List[Dict],
        expected_return: float,
        confidence: float
    ) -> str:
        """
        Generate hedge fund-style causal explanation
        
        Returns concise, professional explanation that sounds like it comes from
        an elite fund manager at a top-tier hedge fund
        """
        
        explanation = []
        
        # Start with investment thesis
        direction = "LONG" if action == "BUY" else "SHORT"
        return_pct = expected_return * 100
        
        explanation.append(f"⚡ {symbol} - {direction} POSITION")
        explanation.append(f"Time Horizon: {horizon}")
        explanation.append("")
        
        # Investment thesis
        if abs(return_pct) >= 1.0:
            conviction = "HIGH CONVICTION"
        elif abs(return_pct) >= 0.5:
            conviction = "CONVICTION"
        else:
            conviction = "OPPORTUNISTIC"
        
        explanation.append(f"THESIS: {conviction} {direction} with {abs(return_pct):.2f}% expected return")
        explanation.append(f"Confidence: {confidence:.1%}")
        explanation.append("")
        explanation.append("CATALYSTS & DRIVERS:")
        explanation.append("-" * 70)
        
        # Categorize factors
        onchain_factors = [f for f in causal_factors if any(kw in f.get('feature', '').lower() 
                          for kw in ['active', 'transaction', 'market_cap', 'block', 'hash', 'miner', 'difficulty', 'exchange'])]
        technical_factors = [f for f in causal_factors if any(kw in f.get('feature', '').lower() 
                            for kw in ['ma_', 'rsi', 'macd', 'bb_', 'volume'])]
        price_factors = [f for f in causal_factors if f.get('feature', '').lower() in ['open', 'high', 'low', 'close']]
        
        # Onchain catalysts
        if onchain_factors:
            explanation.append("")
            explanation.append("🔗 ONCHAIN FUNDAMENTALS:")
            for factor in onchain_factors[:5]:  # Top 5
                feature = factor.get('feature', 'Unknown')
                effect = factor.get('effect', 0) * 100
                coeff = factor.get('coefficient', 0)
                
                direction_text = "supportive of" if effect > 0 else "weighing on"
                magnitude = "strongly" if abs(effect) > 5 else "moderately" if abs(effect) > 1 else "marginally"
                
                explanation.append(f"• {feature.replace('_', ' ').title()}: {magnitude} {direction_text} price")
        
        # Technical setup
        if technical_factors:
            explanation.append("")
            explanation.append("📈 TECHNICAL SETUP:")
            for factor in technical_factors[:3]:  # Top 3
                feature = factor.get('feature', 'Unknown')
                effect = factor.get('effect', 0) * 100
                
                direction_text = "bullish" if effect > 0 else "bearish"
                strength = "strong" if abs(effect) > 5 else "moderate" if abs(effect) > 1 else "weak"
                
                feature_name = feature.replace('_', ' ').replace('ma ', 'MA').replace('bb ', 'BB').replace('rsi', 'RSI').replace('macd', 'MACD')
                explanation.append(f"• {feature_name}: {strength} {direction_text} signal")
        
        # Price action summary
        if price_factors:
            explanation.append("")
            explanation.append("💰 PRICE ACTION:")
            explanation.append("• Recent price action showing " + ("momentum" if action == "BUY" else "weakness"))
        
        # Risk/opportunity summary
        explanation.append("")
        explanation.append("-" * 70)
        explanation.append(f"SUMMARY: {direction} {symbol} based on {'onchain fundamentals' if onchain_factors else 'technical indicators'} with {conviction.lower()} conviction.")
        explanation.append(f"Expected alpha: {return_pct:+.2f}% over {horizon}")
        
        return "\n".join(explanation)
    
    @staticmethod
    def generate_concise_explanation(causal_factors: List[Dict]) -> str:
        """
        Generate ultra-concise hedge fund style explanation
        
        One-liner style like: "Long BTC on network strength + technical setup"
        """
        
        onchain = [f for f in causal_factors if any(kw in f.get('feature', '').lower() 
                  for kw in ['active', 'transaction', 'market_cap', 'block', 'hash', 'miner'])]
        technical = [f for f in causal_factors if any(kw in f.get('feature', '').lower() 
                    for kw in ['ma_', 'rsi', 'macd', 'bb_'])]
        
        catalysts = []
        
        if onchain:
            catalysts.append(f"{len(onchain)} onchain factor{'s' if len(onchain) > 1 else ''}")
        if technical:
            catalysts.append(f"{len(technical)} technical indicator{'s' if len(technical) > 1 else ''}")
        
        return " | ".join(catalysts) if catalysts else "causal analysis"

