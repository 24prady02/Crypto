"""
AI Causal Explanation System
Provides detailed AI explanations of how discovered causal relationships lead to predictions
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import logging
import json
import os
from dataclasses import dataclass
from enum import Enum
import warnings
warnings.filterwarnings('ignore')

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CausalStrength(Enum):
    VERY_STRONG = "very_strong"
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"

@dataclass
class CausalExplanation:
    """Detailed causal explanation for a prediction"""
    symbol: str
    current_price: float
    predicted_price: float
    timeframe: str
    primary_causal_chain: List[Dict[str, Any]]
    secondary_factors: List[Dict[str, Any]]
    causal_strength: CausalStrength
    explanation_text: str
    confidence: float
    timestamp: datetime

class AICausalExplainer:
    """AI system for explaining causal relationships and predictions"""
    
    def __init__(self):
        self.causal_interpretations = {
            'rsi': {
                'name': 'Relative Strength Index',
                'description': 'Momentum oscillator measuring speed and magnitude of price changes',
                'interpretation': {
                    'high': 'Overbought conditions suggest potential price reversal downward',
                    'low': 'Oversold conditions suggest potential price reversal upward',
                    'neutral': 'Balanced momentum with no clear directional bias'
                }
            },
            'ma_3': {
                'name': '3-Day Moving Average',
                'description': 'Short-term trend indicator showing recent price momentum',
                'interpretation': {
                    'above': 'Recent price momentum is positive, supporting upward movement',
                    'below': 'Recent price momentum is negative, supporting downward movement',
                    'crossing': 'Trend change signal with high predictive power'
                }
            },
            'ma_5': {
                'name': '5-Day Moving Average',
                'description': 'Short-term trend indicator with moderate smoothing',
                'interpretation': {
                    'above': 'Short-term trend is bullish, supporting price increases',
                    'below': 'Short-term trend is bearish, supporting price decreases',
                    'slope': 'Steep slope indicates strong momentum in trend direction'
                }
            },
            'ma_10': {
                'name': '10-Day Moving Average',
                'description': 'Medium-term trend indicator balancing noise and signal',
                'interpretation': {
                    'above': 'Medium-term trend supports upward price movement',
                    'below': 'Medium-term trend supports downward price movement',
                    'convergence': 'Convergence with price indicates trend strength'
                }
            },
            'ma_20': {
                'name': '20-Day Moving Average',
                'description': 'Key support/resistance level and trend confirmation',
                'interpretation': {
                    'above': 'Strong bullish trend with price above key support',
                    'below': 'Strong bearish trend with price below key resistance',
                    'bounce': 'Price bouncing off MA20 indicates trend continuation'
                }
            },
            'macd': {
                'name': 'MACD (Moving Average Convergence Divergence)',
                'description': 'Trend-following momentum indicator',
                'interpretation': {
                    'positive': 'Bullish momentum with MACD above zero line',
                    'negative': 'Bearish momentum with MACD below zero line',
                    'crossover': 'MACD crossover signals trend change with high reliability'
                }
            },
            'volume_ratio': {
                'name': 'Volume Ratio',
                'description': 'Current volume relative to average volume',
                'interpretation': {
                    'high': 'High volume confirms price movement strength and direction',
                    'low': 'Low volume suggests weak conviction in price movement',
                    'spike': 'Volume spike often precedes significant price moves'
                }
            },
            'bb_position': {
                'name': 'Bollinger Band Position',
                'description': 'Price position within Bollinger Bands (0-1 scale)',
                'interpretation': {
                    'high': 'Price near upper band suggests overbought conditions',
                    'low': 'Price near lower band suggests oversold conditions',
                    'middle': 'Price in middle range indicates balanced conditions'
                }
            },
            'volatility': {
                'name': 'Price Volatility',
                'description': 'Standard deviation of price returns over 14 periods',
                'interpretation': {
                    'high': 'High volatility increases uncertainty and risk',
                    'low': 'Low volatility suggests stable price environment',
                    'increasing': 'Rising volatility often precedes significant moves'
                }
            },
            'price_momentum': {
                'name': 'Price Momentum',
                'description': '5-day price momentum indicator',
                'interpretation': {
                    'positive': 'Positive momentum supports continued upward movement',
                    'negative': 'Negative momentum supports continued downward movement',
                    'acceleration': 'Momentum acceleration indicates trend strengthening'
                }
            }
        }
    
    def explain_causal_prediction(self, symbol: str, current_price: float, predicted_price: float, 
                                timeframe: str, causal_factors: List[Dict[str, Any]], 
                                confidence: float) -> CausalExplanation:
        """Generate detailed AI causal explanation for a prediction"""
        logger.info(f"Generating AI causal explanation for {symbol} {timeframe} prediction")
        
        # Sort causal factors by strength and confidence
        sorted_factors = sorted(causal_factors, 
                              key=lambda x: x['strength'] * x['confidence'], 
                              reverse=True)
        
        # Separate primary and secondary factors
        primary_factors = sorted_factors[:3]  # Top 3 factors
        secondary_factors = sorted_factors[3:6]  # Next 3 factors
        
        # Determine causal strength
        causal_strength = self._determine_causal_strength(primary_factors, confidence)
        
        # Generate explanation text
        explanation_text = self._generate_explanation_text(
            symbol, current_price, predicted_price, timeframe, 
            primary_factors, secondary_factors, causal_strength, confidence
        )
        
        return CausalExplanation(
            symbol=symbol,
            current_price=current_price,
            predicted_price=predicted_price,
            timeframe=timeframe,
            primary_causal_chain=primary_factors,
            secondary_factors=secondary_factors,
            causal_strength=causal_strength,
            explanation_text=explanation_text,
            confidence=confidence,
            timestamp=datetime.now()
        )
    
    def _determine_causal_strength(self, primary_factors: List[Dict[str, Any]], 
                                 confidence: float) -> CausalStrength:
        """Determine the overall causal strength"""
        if not primary_factors:
            return CausalStrength.WEAK
        
        avg_strength = np.mean([f['strength'] for f in primary_factors])
        avg_confidence = np.mean([f['confidence'] for f in primary_factors])
        
        combined_score = (avg_strength * 0.6 + avg_confidence * 0.4)
        
        if combined_score > 0.8:
            return CausalStrength.VERY_STRONG
        elif combined_score > 0.6:
            return CausalStrength.STRONG
        elif combined_score > 0.4:
            return CausalStrength.MODERATE
        else:
            return CausalStrength.WEAK
    
    def _generate_explanation_text(self, symbol: str, current_price: float, predicted_price: float,
                                 timeframe: str, primary_factors: List[Dict[str, Any]], 
                                 secondary_factors: List[Dict[str, Any]], 
                                 causal_strength: CausalStrength, confidence: float) -> str:
        """Generate detailed explanation text"""
        
        expected_return = (predicted_price - current_price) / current_price
        direction = "increase" if expected_return > 0 else "decrease"
        
        explanation_parts = [
            f"AI CAUSAL EXPLANATION FOR {symbol.upper()} {timeframe.upper()} PREDICTION",
            "=" * 80,
            f"",
            f"PREDICTION SUMMARY:",
            f"• Current Price: ${current_price:,.2f}",
            f"• Predicted Price: ${predicted_price:,.2f}",
            f"• Expected Return: {expected_return:.2%}",
            f"• Confidence Level: {confidence:.1%}",
            f"• Causal Strength: {causal_strength.value.upper().replace('_', ' ')}",
            f"",
            f"CAUSAL REASONING:",
            f"The AI system predicts a {direction} in {symbol.upper()} price over the next {timeframe}",
            f"based on the following causal relationships discovered in the data:",
            f""
        ]
        
        # Primary causal chain explanation
        explanation_parts.append("PRIMARY CAUSAL CHAIN:")
        explanation_parts.append("-" * 40)
        
        for i, factor in enumerate(primary_factors, 1):
            factor_name = factor['factor']
            factor_value = factor['value']
            strength = factor['strength']
            factor_confidence = factor['confidence']
            impact = factor['predicted_impact']
            
            # Get factor interpretation
            factor_info = self.causal_interpretations.get(factor_name, {
                'name': factor_name.replace('_', ' ').title(),
                'description': 'Technical indicator',
                'interpretation': {'default': 'Influences price movement'}
            })
            
            explanation_parts.extend([
                f"{i}. {factor_info['name']} ({factor_name})",
                f"   Current Value: {factor_value:.4f}",
                f"   Causal Strength: {strength:.3f}",
                f"   Confidence: {factor_confidence:.1%}",
                f"   Predicted Impact: {impact:.2%}",
                f"   Description: {factor_info['description']}",
                f"   Interpretation: {self._get_factor_interpretation(factor_info, factor_value, impact)}",
                f""
            ])
        
        # Secondary factors
        if secondary_factors:
            explanation_parts.extend([
                "SECONDARY SUPPORTING FACTORS:",
                "-" * 40
            ])
            
            for i, factor in enumerate(secondary_factors, 1):
                factor_name = factor['factor']
                factor_value = factor['value']
                strength = factor['strength']
                impact = factor['predicted_impact']
                
                factor_info = self.causal_interpretations.get(factor_name, {
                    'name': factor_name.replace('_', ' ').title(),
                    'description': 'Technical indicator'
                })
                
                explanation_parts.extend([
                    f"{i}. {factor_info['name']}: {factor_value:.4f} (Strength: {strength:.3f}, Impact: {impact:.2%})"
                ])
            
            explanation_parts.append("")
        
        # Causal chain summary
        explanation_parts.extend([
            "CAUSAL CHAIN SUMMARY:",
            "-" * 40,
            f"The AI system identified {len(primary_factors)} primary causal factors that collectively",
            f"drive the predicted price movement. The causal strength is {causal_strength.value.replace('_', ' ')},",
            f"indicating {'high' if causal_strength in [CausalStrength.VERY_STRONG, CausalStrength.STRONG] else 'moderate'}",
            f"confidence in the prediction based on historical causal relationships.",
            f"",
            f"The prediction is based on the principle that past causal relationships between",
            f"technical indicators and price movements will continue to hold, allowing the AI",
            f"to forecast future price movements with {confidence:.1%} confidence.",
            f"",
            f"RISK CONSIDERATIONS:",
            f"• Causal relationships may change over time",
            f"• Market conditions can invalidate historical patterns",
            f"• External factors not captured in technical analysis may influence prices",
            f"• Past performance does not guarantee future results",
            f"",
            "=" * 80
        ])
        
        return "\n".join(explanation_parts)
    
    def _get_factor_interpretation(self, factor_info: Dict[str, Any], 
                                 factor_value: float, impact: float) -> str:
        """Get specific interpretation for a factor based on its value and impact"""
        
        interpretations = factor_info.get('interpretation', {})
        
        # RSI interpretation
        if factor_info['name'] == 'Relative Strength Index':
            if factor_value > 70:
                return interpretations.get('high', 'Overbought conditions')
            elif factor_value < 30:
                return interpretations.get('low', 'Oversold conditions')
            else:
                return interpretations.get('neutral', 'Balanced momentum')
        
        # Moving average interpretation
        elif 'Moving Average' in factor_info['name']:
            if impact > 0:
                return interpretations.get('above', 'Supports upward movement')
            else:
                return interpretations.get('below', 'Supports downward movement')
        
        # MACD interpretation
        elif factor_info['name'] == 'MACD (Moving Average Convergence Divergence)':
            if factor_value > 0:
                return interpretations.get('positive', 'Bullish momentum')
            else:
                return interpretations.get('negative', 'Bearish momentum')
        
        # Volume ratio interpretation
        elif factor_info['name'] == 'Volume Ratio':
            if factor_value > 1.5:
                return interpretations.get('high', 'High volume confirms movement')
            elif factor_value > 1.0:
                return interpretations.get('spike', 'Above average volume')
            else:
                return interpretations.get('low', 'Low volume suggests weak conviction')
        
        # Bollinger Band position interpretation
        elif factor_info['name'] == 'Bollinger Band Position':
            if factor_value > 0.8:
                return interpretations.get('high', 'Near upper band - overbought')
            elif factor_value < 0.2:
                return interpretations.get('low', 'Near lower band - oversold')
            else:
                return interpretations.get('middle', 'Balanced position')
        
        # Volatility interpretation
        elif factor_info['name'] == 'Price Volatility':
            if factor_value > 0.05:
                return interpretations.get('high', 'High volatility increases risk')
            else:
                return interpretations.get('low', 'Low volatility suggests stability')
        
        # Momentum interpretation
        elif factor_info['name'] == 'Price Momentum':
            if impact > 0:
                return interpretations.get('positive', 'Positive momentum supports upward movement')
            else:
                return interpretations.get('negative', 'Negative momentum supports downward movement')
        
        # Default interpretation
        else:
            return interpretations.get('default', 'Influences price movement based on historical patterns')
    
    def generate_comprehensive_explanations(self, predictions: List[Dict[str, Any]]) -> List[CausalExplanation]:
        """Generate comprehensive causal explanations for all predictions"""
        logger.info("Generating comprehensive AI causal explanations...")
        
        explanations = []
        
        for pred in predictions:
            # Generate explanations for each timeframe
            timeframes = [
                ('1h', pred['predicted_price_1h'], pred['confidence_1h']),
                ('4h', pred['predicted_price_4h'], pred['confidence_4h']),
                ('1d', pred['predicted_price_1d'], pred['confidence_1d']),
                ('1w', pred['predicted_price_1w'], pred['confidence_1w'])
            ]
            
            for timeframe, predicted_price, confidence in timeframes:
                if confidence > 0.5:  # Only explain high-confidence predictions
                    explanation = self.explain_causal_prediction(
                        symbol=pred['symbol'],
                        current_price=pred['current_price'],
                        predicted_price=predicted_price,
                        timeframe=timeframe,
                        causal_factors=pred.get('causal_factors', []),
                        confidence=confidence
                    )
                    explanations.append(explanation)
        
        logger.info(f"Generated {len(explanations)} AI causal explanations")
        return explanations
    
    def save_explanations(self, explanations: List[CausalExplanation], filename: str = None):
        """Save causal explanations to file"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'output/ai_causal_explanations_{timestamp}.txt'
        
        os.makedirs('output', exist_ok=True)
        
        with open(filename, 'w') as f:
            f.write("AI CAUSAL EXPLANATIONS FOR CRYPTO PREDICTIONS\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Explanations: {len(explanations)}\n")
            f.write("=" * 80 + "\n\n")
            
            for i, explanation in enumerate(explanations, 1):
                f.write(f"EXPLANATION {i}:\n")
                f.write(explanation.explanation_text)
                f.write("\n\n" + "=" * 80 + "\n\n")
        
        logger.info(f"AI causal explanations saved to {filename}")

def main():
    """Demo function to show AI causal explanations"""
    
    print("=" * 80)
    print("AI CAUSAL EXPLANATION SYSTEM")
    print("=" * 80)
    print("Provides detailed AI explanations of causal relationships")
    print("=" * 80)
    
    # Initialize explainer
    explainer = AICausalExplainer()
    
    # Sample prediction data
    sample_predictions = [
        {
            'symbol': 'bitcoin',
            'current_price': 50000.0,
            'predicted_price_1h': 50100.0,
            'predicted_price_4h': 50200.0,
            'predicted_price_1d': 50500.0,
            'predicted_price_1w': 52000.0,
            'confidence_1h': 0.85,
            'confidence_4h': 0.80,
            'confidence_1d': 0.75,
            'confidence_1w': 0.70,
            'causal_factors': [
                {
                    'factor': 'rsi',
                    'value': 65.5,
                    'strength': 0.78,
                    'confidence': 0.85,
                    'predicted_impact': 0.002
                },
                {
                    'factor': 'ma_20',
                    'value': 49800.0,
                    'strength': 0.72,
                    'confidence': 0.80,
                    'predicted_impact': 0.0015
                },
                {
                    'factor': 'volume_ratio',
                    'value': 1.3,
                    'strength': 0.68,
                    'confidence': 0.75,
                    'predicted_impact': 0.001
                }
            ]
        }
    ]
    
    # Generate explanations
    explanations = explainer.generate_comprehensive_explanations(sample_predictions)
    
    # Save explanations
    explainer.save_explanations(explanations)
    
    # Display sample explanation
    if explanations:
        print("\nSAMPLE AI CAUSAL EXPLANATION:")
        print("-" * 40)
        print(explanations[0].explanation_text)
    
    print(f"\nTotal explanations generated: {len(explanations)}")
    print("Detailed explanations saved to output/")
    print("=" * 80)

if __name__ == "__main__":
    main()





