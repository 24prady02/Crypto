"""
Explanation Training Data Generator
Generates realistic hedge fund manager explanations for training the BERT model
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import json
import random
from dataclasses import dataclass

@dataclass
class MarketScenario:
    """Market scenario for explanation generation"""
    price_change: float
    causal_strength: float
    market_regime: str
    time_horizon: str
    macro_factors: Dict[str, float]
    technical_factors: Dict[str, float]
    sentiment_factors: Dict[str, float]
    risk_factors: List[str]

class ExplanationTrainingDataGenerator:
    """Generates training data for the neural explanation system"""
    
    def __init__(self):
        self.explanation_templates = self._load_explanation_templates()
        self.market_scenarios = self._generate_market_scenarios()
        
    def _load_explanation_templates(self) -> Dict[str, List[str]]:
        """Load explanation templates for different scenarios"""
        return {
            'fed_rate_cut': [
                "The Federal Reserve's {rate_cut} basis point rate cut has created a dovish environment for risk assets, directly impacting Bitcoin through reduced opportunity cost of holding non-yielding assets. This macro-driven move is further amplified by institutional capital flows showing net accumulation of {btc_amount} BTC over the past 24 hours, indicating strong buying pressure from large players.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between Fed rate changes and crypto demand, with a {time_lag} lag. The VIX decline of {vix_change} points suggests risk-on sentiment is building, which historically correlates with {expected_return} crypto appreciation over the following {time_horizon}.",
                
                "The {market_regime} market regime is supporting this move through fundamental drivers including Federal Reserve policy, institutional flows, and market sentiment. However, we're monitoring regulatory developments in the EU that could create headwinds."
            ],
            
            'fed_rate_hike': [
                "The Federal Reserve's {rate_hike} basis point rate hike has created a hawkish environment for risk assets, directly impacting Bitcoin through increased opportunity cost of holding non-yielding assets. This macro-driven move is further amplified by institutional capital flows showing net distribution of {btc_amount} BTC over the past 24 hours, indicating selling pressure from large players.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between Fed rate changes and crypto demand, with a {time_lag} lag. The VIX spike of {vix_change} points suggests risk-off sentiment is building, which historically correlates with {expected_return} crypto depreciation over the following {time_horizon}.",
                
                "The {market_regime} market regime is creating headwinds through macro factors and risk-off sentiment. We're monitoring for potential regulatory headwinds that could exacerbate the selling pressure."
            ],
            
            'institutional_accumulation': [
                "Institutional capital flows are showing strong accumulation momentum, with exchange outflows of {btc_amount} BTC indicating significant buying pressure from large players. This suggests continued upward price pressure as {causal_reasoning}.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between institutional flows and price movement, with a {time_lag} lag. The accumulation pattern suggests {market_implication} as {fundamental_driver}.",
                
                "The {market_regime} market regime is supporting this institutional accumulation through {supporting_factors}. However, we're monitoring for potential profit-taking that could create selling pressure."
            ],
            
            'institutional_distribution': [
                "Institutional capital flows are showing distribution momentum, with exchange inflows of {btc_amount} BTC indicating selling pressure from large players. This suggests potential downward price pressure as {causal_reasoning}.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between institutional flows and price movement, with a {time_lag} lag. The distribution pattern suggests {market_implication} as {fundamental_driver}.",
                
                "The {market_regime} market regime is creating headwinds through {negative_factors}. We're monitoring for potential capitulation that could accelerate the selling pressure."
            ],
            
            'volatility_spike': [
                "The VIX spike of {vix_change} points reflects a significant shift in market risk appetite, directly impacting Bitcoin through the correlation between crypto markets and traditional risk assets. This {impact} impact on Bitcoin is driven by {causal_mechanism}.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between VIX and crypto volatility, with a {time_lag} lag. The volatility spike suggests {market_implication} as {risk_assessment}.",
                
                "The {market_regime} market regime is amplifying this volatility through {amplifying_factors}. We're monitoring for potential contagion effects that could spread to other risk assets."
            ],
            
            'sentiment_shift': [
                "Market sentiment has shifted from {old_sentiment} to {new_sentiment}, driven by {catalyst}. This change is meaningful because {sentiment_causality} and suggests {market_implication}.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between sentiment and price movement, with a {time_lag} lag. The sentiment shift suggests {expected_outcome} as {fundamental_driver}.",
                
                "The {market_regime} market regime is supporting this sentiment shift through {supporting_factors}. However, we're monitoring for potential sentiment reversal that could create volatility."
            ],
            
            'technical_breakout': [
                "Technical analysis shows {pattern} formation, with price breaking through {level}. This is significant because {causal_technical} and suggests {implication}.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between technical levels and price movement, with a {time_lag} lag. The breakout suggests {market_implication} as {momentum_driver}.",
                
                "The {market_regime} market regime is supporting this technical move through {fundamental_support}. We're monitoring for potential false breakout that could lead to reversal."
            ],
            
            'regulatory_impact': [
                "Regulatory developments in {jurisdiction} are creating {sentiment} for crypto markets. The {specific_news} is expected to {impact} as {causal_chain}.",
                
                "Our causal analysis shows a {causal_strength} strength relationship between regulatory events and market sentiment, with a {time_lag} lag. The regulatory impact suggests {market_implication} as {compliance_driver}.",
                
                "The {market_regime} market regime is responding to this regulatory development through {market_response}. We're monitoring for potential regulatory contagion that could affect other jurisdictions."
            ]
        }
    
    def _generate_market_scenarios(self) -> List[MarketScenario]:
        """Generate realistic market scenarios"""
        scenarios = []
        
        # Bull market scenarios
        for _ in range(50):
            scenarios.append(MarketScenario(
                price_change=random.uniform(0.02, 0.15),
                causal_strength=random.uniform(0.6, 0.9),
                market_regime='bull_market',
                time_horizon=random.choice(['short_term', 'medium_term', 'long_term']),
                macro_factors={
                    'fed_funds_rate': random.uniform(0.03, 0.07),
                    'vix': random.uniform(15, 25),
                    'dxy': random.uniform(95, 105),
                    'inflation': random.uniform(0.02, 0.04)
                },
                technical_factors={
                    'rsi': random.uniform(50, 80),
                    'macd': random.uniform(0, 0.5),
                    'bollinger_position': random.uniform(0.6, 1.0),
                    'volume_ratio': random.uniform(1.2, 2.0)
                },
                sentiment_factors={
                    'fear_greed_index': random.uniform(60, 90),
                    'social_sentiment': random.uniform(0.1, 0.8),
                    'put_call_ratio': random.uniform(0.7, 1.2)
                },
                risk_factors=random.sample(['regulatory_uncertainty', 'liquidity_risk'], random.randint(0, 1))
            ))
        
        # Bear market scenarios
        for _ in range(50):
            scenarios.append(MarketScenario(
                price_change=random.uniform(-0.15, -0.02),
                causal_strength=random.uniform(0.4, 0.8),
                market_regime='bear_market',
                time_horizon=random.choice(['short_term', 'medium_term', 'long_term']),
                macro_factors={
                    'fed_funds_rate': random.uniform(0.05, 0.08),
                    'vix': random.uniform(25, 40),
                    'dxy': random.uniform(100, 110),
                    'inflation': random.uniform(0.04, 0.08)
                },
                technical_factors={
                    'rsi': random.uniform(20, 50),
                    'macd': random.uniform(-0.5, 0),
                    'bollinger_position': random.uniform(0.0, 0.4),
                    'volume_ratio': random.uniform(0.8, 1.2)
                },
                sentiment_factors={
                    'fear_greed_index': random.uniform(10, 40),
                    'social_sentiment': random.uniform(-0.8, -0.1),
                    'put_call_ratio': random.uniform(1.2, 2.0)
                },
                risk_factors=random.sample(['regulatory_uncertainty', 'liquidity_risk', 'volatility_risk'], random.randint(1, 3))
            ))
        
        # Volatile market scenarios
        for _ in range(50):
            scenarios.append(MarketScenario(
                price_change=random.uniform(-0.08, 0.08),
                causal_strength=random.uniform(0.3, 0.7),
                market_regime='volatile',
                time_horizon=random.choice(['short_term', 'medium_term']),
                macro_factors={
                    'fed_funds_rate': random.uniform(0.04, 0.06),
                    'vix': random.uniform(20, 35),
                    'dxy': random.uniform(98, 108),
                    'inflation': random.uniform(0.03, 0.06)
                },
                technical_factors={
                    'rsi': random.uniform(30, 70),
                    'macd': random.uniform(-0.2, 0.2),
                    'bollinger_position': random.uniform(0.3, 0.7),
                    'volume_ratio': random.uniform(0.9, 1.5)
                },
                sentiment_factors={
                    'fear_greed_index': random.uniform(30, 70),
                    'social_sentiment': random.uniform(-0.3, 0.3),
                    'put_call_ratio': random.uniform(0.8, 1.5)
                },
                risk_factors=random.sample(['volatility_risk', 'correlation_risk', 'timing_risk'], random.randint(1, 2))
            ))
        
        return scenarios
    
    def generate_training_explanations(self, num_samples: int = 1000) -> List[Dict[str, Any]]:
        """Generate training explanations"""
        training_data = []
        
        for i in range(num_samples):
            scenario = random.choice(self.market_scenarios)
            explanation = self._generate_explanation_for_scenario(scenario)
            
            training_data.append({
                'scenario': scenario,
                'explanation': explanation,
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'scenario_id': i,
                    'template_used': explanation['template_type']
                }
            })
        
        return training_data
    
    def _generate_explanation_for_scenario(self, scenario: MarketScenario) -> Dict[str, Any]:
        """Generate explanation for a specific scenario"""
        # Determine which template to use based on scenario
        template_type = self._select_template_type(scenario)
        template = random.choice(self.explanation_templates[template_type])
        
        # Fill in template variables
        explanation_text = self._fill_template(template, scenario)
        
        # Generate additional components
        quantitative_evidence = self._generate_quantitative_evidence(scenario)
        market_implications = self._generate_market_implications(scenario)
        risk_assessment = self._generate_risk_assessment(scenario)
        
        return {
            'template_type': template_type,
            'explanation_text': explanation_text,
            'quantitative_evidence': quantitative_evidence,
            'market_implications': market_implications,
            'risk_assessment': risk_assessment,
            'confidence_score': self._calculate_confidence_score(scenario),
            'causal_alignment': self._calculate_causal_alignment(scenario)
        }
    
    def _select_template_type(self, scenario: MarketScenario) -> str:
        """Select appropriate template type based on scenario"""
        if scenario.macro_factors['fed_funds_rate'] < 0.05:
            return 'fed_rate_cut'
        elif scenario.macro_factors['fed_funds_rate'] > 0.06:
            return 'fed_rate_hike'
        elif scenario.macro_factors['vix'] > 30:
            return 'volatility_spike'
        elif scenario.sentiment_factors['fear_greed_index'] > 70:
            return 'sentiment_shift'
        elif scenario.technical_factors['rsi'] > 70:
            return 'technical_breakout'
        else:
            return random.choice(['institutional_accumulation', 'regulatory_impact'])
    
    def _fill_template(self, template: str, scenario: MarketScenario) -> str:
        """Fill template with scenario data"""
        # Define variable mappings
        variables = {
            'rate_cut': f"{random.randint(10, 50)}",
            'rate_hike': f"{random.randint(10, 50)}",
            'btc_amount': f"{random.randint(500, 5000)}",
            'causal_strength': f"{scenario.causal_strength:.2f}",
            'time_lag': f"{random.randint(1, 24)} hours",
            'vix_change': f"{random.uniform(2, 8):.1f}",
            'expected_return': f"{random.randint(10, 30)}-{random.randint(30, 50)}%",
            'time_horizon': scenario.time_horizon.replace('_', ' '),
            'market_regime': scenario.market_regime.replace('_', ' '),
            'causal_reasoning': self._generate_causal_reasoning(scenario),
            'market_implication': self._generate_market_implication(scenario),
            'fundamental_driver': self._generate_fundamental_driver(scenario),
            'supporting_factors': self._generate_supporting_factors(scenario),
            'negative_factors': self._generate_negative_factors(scenario),
            'amplifying_factors': self._generate_amplifying_factors(scenario),
            'old_sentiment': random.choice(['fear', 'greed', 'neutral']),
            'new_sentiment': random.choice(['fear', 'greed', 'neutral']),
            'catalyst': self._generate_catalyst(scenario),
            'sentiment_causality': self._generate_sentiment_causality(scenario),
            'pattern': random.choice(['ascending triangle', 'descending triangle', 'symmetrical triangle', 'flag pattern']),
            'level': f"${random.randint(45000, 65000)}",
            'causal_technical': self._generate_causal_technical(scenario),
            'implication': self._generate_implication(scenario),
            'momentum_driver': self._generate_momentum_driver(scenario),
            'fundamental_support': self._generate_fundamental_support(scenario),
            'jurisdiction': random.choice(['US', 'EU', 'China', 'UK', 'Japan']),
            'sentiment': random.choice(['positive', 'negative', 'neutral']),
            'specific_news': self._generate_specific_news(scenario),
            'impact': self._generate_impact(scenario),
            'causal_chain': self._generate_causal_chain(scenario),
            'compliance_driver': self._generate_compliance_driver(scenario),
            'market_response': self._generate_market_response(scenario)
        }
        
        # Fill template
        filled_template = template
        for key, value in variables.items():
            filled_template = filled_template.replace(f"{{{key}}}", str(value))
        
        return filled_template
    
    def _generate_causal_reasoning(self, scenario: MarketScenario) -> str:
        """Generate causal reasoning based on scenario"""
        if scenario.causal_strength > 0.7:
            return "strong causal relationships support continued price movement"
        elif scenario.causal_strength > 0.5:
            return "moderate causal relationships suggest mixed signals"
        else:
            return "weak causal relationships indicate uncertain price direction"
    
    def _generate_market_implication(self, scenario: MarketScenario) -> str:
        """Generate market implication based on scenario"""
        if scenario.price_change > 0.05:
            return "strong upward momentum likely to continue"
        elif scenario.price_change < -0.05:
            return "downward pressure may persist"
        else:
            return "mixed signals suggest cautious approach"
    
    def _generate_fundamental_driver(self, scenario: MarketScenario) -> str:
        """Generate fundamental driver based on scenario"""
        drivers = []
        
        if scenario.macro_factors['fed_funds_rate'] < 0.05:
            drivers.append("accommodative monetary policy")
        if scenario.macro_factors['vix'] < 25:
            drivers.append("low volatility environment")
        if scenario.sentiment_factors['fear_greed_index'] > 60:
            drivers.append("positive market sentiment")
        
        return " and ".join(drivers) if drivers else "mixed fundamental factors"
    
    def _generate_supporting_factors(self, scenario: MarketScenario) -> str:
        """Generate supporting factors based on scenario"""
        factors = []
        
        if scenario.market_regime == 'bull_market':
            factors.append("strong institutional demand")
        if scenario.technical_factors['rsi'] > 50:
            factors.append("positive technical momentum")
        if scenario.sentiment_factors['fear_greed_index'] > 50:
            factors.append("optimistic market sentiment")
        
        return ", ".join(factors) if factors else "mixed market conditions"
    
    def _generate_negative_factors(self, scenario: MarketScenario) -> str:
        """Generate negative factors based on scenario"""
        factors = []
        
        if scenario.market_regime == 'bear_market':
            factors.append("weak institutional demand")
        if scenario.technical_factors['rsi'] < 50:
            factors.append("negative technical momentum")
        if scenario.sentiment_factors['fear_greed_index'] < 50:
            factors.append("pessimistic market sentiment")
        
        return ", ".join(factors) if factors else "mixed market conditions"
    
    def _generate_amplifying_factors(self, scenario: MarketScenario) -> str:
        """Generate amplifying factors based on scenario"""
        factors = []
        
        if scenario.macro_factors['vix'] > 30:
            factors.append("high volatility environment")
        if len(scenario.risk_factors) > 1:
            factors.append("multiple risk factors")
        if scenario.causal_strength < 0.5:
            factors.append("uncertain causal relationships")
        
        return ", ".join(factors) if factors else "mixed market conditions"
    
    def _generate_catalyst(self, scenario: MarketScenario) -> str:
        """Generate catalyst based on scenario"""
        catalysts = [
            "institutional adoption",
            "regulatory clarity",
            "macroeconomic developments",
            "technical breakout",
            "sentiment shift"
        ]
        return random.choice(catalysts)
    
    def _generate_sentiment_causality(self, scenario: MarketScenario) -> str:
        """Generate sentiment causality based on scenario"""
        if scenario.sentiment_factors['fear_greed_index'] > 70:
            return "positive sentiment drives retail participation and price appreciation"
        elif scenario.sentiment_factors['fear_greed_index'] < 30:
            return "negative sentiment reduces participation and creates selling pressure"
        else:
            return "neutral sentiment suggests balanced market conditions"
    
    def _generate_causal_technical(self, scenario: MarketScenario) -> str:
        """Generate causal technical analysis based on scenario"""
        if scenario.technical_factors['rsi'] > 70:
            return "overbought conditions suggest potential reversal"
        elif scenario.technical_factors['rsi'] < 30:
            return "oversold conditions suggest potential bounce"
        else:
            return "neutral technical conditions suggest continuation"
    
    def _generate_implication(self, scenario: MarketScenario) -> str:
        """Generate implication based on scenario"""
        if scenario.price_change > 0.05:
            return "continued upward movement"
        elif scenario.price_change < -0.05:
            return "continued downward movement"
        else:
            return "sideways consolidation"
    
    def _generate_momentum_driver(self, scenario: MarketScenario) -> str:
        """Generate momentum driver based on scenario"""
        drivers = []
        
        if scenario.technical_factors['macd'] > 0:
            drivers.append("positive momentum")
        if scenario.technical_factors['volume_ratio'] > 1.2:
            drivers.append("high volume confirmation")
        if scenario.technical_factors['bollinger_position'] > 0.7:
            drivers.append("strong price action")
        
        return " and ".join(drivers) if drivers else "mixed momentum signals"
    
    def _generate_fundamental_support(self, scenario: MarketScenario) -> str:
        """Generate fundamental support based on scenario"""
        support = []
        
        if scenario.macro_factors['fed_funds_rate'] < 0.05:
            support.append("accommodative monetary policy")
        if scenario.macro_factors['vix'] < 25:
            support.append("low volatility environment")
        if scenario.sentiment_factors['fear_greed_index'] > 60:
            support.append("positive market sentiment")
        
        return ", ".join(support) if support else "mixed fundamental support"
    
    def _generate_specific_news(self, scenario: MarketScenario) -> str:
        """Generate specific news based on scenario"""
        news_items = [
            "regulatory framework announcement",
            "institutional adoption news",
            "central bank digital currency development",
            "crypto taxation policy update",
            "blockchain technology integration"
        ]
        return random.choice(news_items)
    
    def _generate_impact(self, scenario: MarketScenario) -> str:
        """Generate impact based on scenario"""
        if scenario.price_change > 0.05:
            return "increase institutional adoption and market confidence"
        elif scenario.price_change < -0.05:
            return "create uncertainty and potential capital flight"
        else:
            return "maintain current market conditions"
    
    def _generate_causal_chain(self, scenario: MarketScenario) -> str:
        """Generate causal chain based on scenario"""
        chains = [
            "regulatory clarity → institutional adoption → price appreciation",
            "monetary policy → risk appetite → crypto demand",
            "market sentiment → retail participation → price momentum",
            "technical breakout → momentum → follow-through"
        ]
        return random.choice(chains)
    
    def _generate_compliance_driver(self, scenario: MarketScenario) -> str:
        """Generate compliance driver based on scenario"""
        drivers = [
            "regulatory compliance requirements",
            "institutional adoption standards",
            "market structure improvements",
            "risk management protocols"
        ]
        return random.choice(drivers)
    
    def _generate_market_response(self, scenario: MarketScenario) -> str:
        """Generate market response based on scenario"""
        responses = [
            "positive price appreciation",
            "negative price depreciation",
            "increased volatility",
            "reduced trading activity"
        ]
        return random.choice(responses)
    
    def _generate_quantitative_evidence(self, scenario: MarketScenario) -> Dict[str, float]:
        """Generate quantitative evidence based on scenario"""
        return {
            'price_change': scenario.price_change,
            'causal_strength': scenario.causal_strength,
            'vix': scenario.macro_factors['vix'],
            'rsi': scenario.technical_factors['rsi'],
            'fear_greed_index': scenario.sentiment_factors['fear_greed_index'],
            'volume_ratio': scenario.technical_factors['volume_ratio']
        }
    
    def _generate_market_implications(self, scenario: MarketScenario) -> List[str]:
        """Generate market implications based on scenario"""
        implications = []
        
        if scenario.causal_strength > 0.7:
            implications.append("Strong causal relationships support continued trend")
        else:
            implications.append("Weak causal relationships suggest uncertain direction")
        
        if scenario.price_change > 0.05:
            implications.append("Upward momentum likely to continue")
        elif scenario.price_change < -0.05:
            implications.append("Downward pressure may persist")
        else:
            implications.append("Sideways consolidation expected")
        
        return implications
    
    def _generate_risk_assessment(self, scenario: MarketScenario) -> str:
        """Generate risk assessment based on scenario"""
        if len(scenario.risk_factors) > 2:
            return "High risk environment with multiple risk factors"
        elif len(scenario.risk_factors) > 0:
            return "Moderate risk environment with some risk factors"
        else:
            return "Low risk environment with strong causal relationships"
    
    def _calculate_confidence_score(self, scenario: MarketScenario) -> float:
        """Calculate confidence score based on scenario"""
        base_confidence = scenario.causal_strength
        
        # Adjust for market regime
        if scenario.market_regime == 'bull_market':
            base_confidence += 0.1
        elif scenario.market_regime == 'bear_market':
            base_confidence -= 0.1
        
        # Adjust for risk factors
        base_confidence -= len(scenario.risk_factors) * 0.05
        
        return max(0.0, min(1.0, base_confidence))
    
    def _calculate_causal_alignment(self, scenario: MarketScenario) -> float:
        """Calculate causal alignment based on scenario"""
        alignment = scenario.causal_strength
        
        # Adjust for time horizon
        if scenario.time_horizon == 'long_term':
            alignment += 0.1
        elif scenario.time_horizon == 'short_term':
            alignment -= 0.1
        
        return max(0.0, min(1.0, alignment))
    
    def save_training_data(self, training_data: List[Dict[str, Any]], 
                          filename: str = 'training_data.json'):
        """Save training data to file"""
        with open(filename, 'w') as f:
            json.dump(training_data, f, indent=2, default=str)
        print(f"Training data saved to {filename}")

# Example usage
if __name__ == "__main__":
    generator = ExplanationTrainingDataGenerator()
    
    # Generate training data
    print("Generating training explanations...")
    training_data = generator.generate_training_explanations(100)
    
    # Save training data
    generator.save_training_data(training_data, 'hedge_fund_explanations.json')
    
    # Show sample
    print("\nSample explanation:")
    sample = training_data[0]
    print(f"Scenario: {sample['scenario'].market_regime}, {sample['scenario'].price_change:.2%} change")
    print(f"Explanation: {sample['explanation']['explanation_text']}")
    print(f"Confidence: {sample['explanation']['confidence_score']:.2f}")
    print(f"Causal Alignment: {sample['explanation']['causal_alignment']:.2f}")







