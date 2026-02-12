"""
Causal Explanation Engine
Generates hedge fund manager-style explanations for market movements and trading decisions
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from enum import Enum
import networkx as nx
from collections import defaultdict

from config import config
from causal_dag_system import CausalDAGSystem, CausalRelationship

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExplanationType(Enum):
    MARKET_MOVEMENT = "market_movement"
    TRADING_SIGNAL = "trading_signal"
    PORTFOLIO_DECISION = "portfolio_decision"
    RISK_EVENT = "risk_event"
    REGIME_CHANGE = "regime_change"

@dataclass
class CausalExplanation:
    """Comprehensive causal explanation"""
    explanation_type: ExplanationType
    title: str
    summary: str
    detailed_explanation: str
    causal_chain: List[Dict[str, Any]]
    confidence_score: float
    market_implications: List[str]
    risk_factors: List[str]
    time_horizon: str
    key_drivers: List[str]
    quantitative_evidence: Dict[str, float]
    timestamp: datetime

@dataclass
class MarketNarrative:
    """Market narrative with causal backing"""
    narrative: str
    causal_support: float
    market_impact: str
    time_frame: str
    confidence: float

class CausalExplanationEngine:
    """Main causal explanation engine"""
    
    def __init__(self, causal_system: CausalDAGSystem):
        self.causal_system = causal_system
        self.explanation_templates = self._load_explanation_templates()
        self.market_context = {}
        self.explanation_history = []
        
    def _load_explanation_templates(self) -> Dict[str, str]:
        """Load explanation templates for different scenarios"""
        return {
            'fed_rate_impact': {
                'template': "The Federal Reserve's {action} of interest rates by {amount}bps has created a {sentiment} environment for risk assets. This directly impacts Bitcoin through {mechanism}, as {explanation}.",
                'mechanisms': {
                    'dovish': "reduced opportunity cost of holding non-yielding assets",
                    'hawkish': "increased opportunity cost and potential capital outflows"
                }
            },
            'institutional_flow': {
                'template': "Institutional capital flows are showing {direction} momentum, with {metric} indicating {interpretation}. This suggests {market_implication} as {causal_reasoning}.",
                'interpretations': {
                    'accumulation': "strong buying pressure from large players",
                    'distribution': "profit-taking and risk reduction by institutions"
                }
            },
            'regulatory_impact': {
                'template': "Regulatory developments in {jurisdiction} are creating {sentiment} for crypto markets. The {specific_news} is expected to {impact} as {causal_chain}.",
                'impacts': {
                    'positive': "increase institutional adoption and market confidence",
                    'negative': "create uncertainty and potential capital flight"
                }
            },
            'technical_breakout': {
                'template': "Technical analysis shows {pattern} formation, with price breaking through {level}. This is significant because {causal_technical} and suggests {implication}.",
                'patterns': {
                    'bullish': "ascending triangle",
                    'bearish': "descending triangle",
                    'neutral': "symmetrical triangle"
                }
            },
            'sentiment_shift': {
                'template': "Market sentiment has shifted from {old_sentiment} to {new_sentiment}, driven by {catalyst}. This change is meaningful because {sentiment_causality}.",
                'catalysts': {
                    'fear_to_greed': "institutional adoption and positive regulatory developments",
                    'greed_to_fear': "regulatory uncertainty and market volatility"
                }
            }
        }
    
    def explain_market_movement(self, data: pd.DataFrame, 
                              price_change: float, 
                              time_period: str = "1h") -> CausalExplanation:
        """Generate hedge fund manager-style explanation for market movement"""
        logger.info(f"Generating market movement explanation for {price_change:.2%} change")
        
        # Analyze causal drivers
        causal_drivers = self._analyze_causal_drivers(data, price_change)
        
        # Build causal chain
        causal_chain = self._build_causal_chain(causal_drivers, data)
        
        # Generate narrative
        narrative = self._generate_market_narrative(causal_chain, price_change)
        
        # Calculate confidence
        confidence = self._calculate_explanation_confidence(causal_chain, data)
        
        # Generate explanation
        explanation = CausalExplanation(
            explanation_type=ExplanationType.MARKET_MOVEMENT,
            title=f"Bitcoin {price_change:+.2%} Movement Analysis",
            summary=self._generate_summary(narrative, causal_chain),
            detailed_explanation=self._generate_detailed_explanation(narrative, causal_chain),
            causal_chain=causal_chain,
            confidence_score=confidence,
            market_implications=self._generate_market_implications(causal_chain),
            risk_factors=self._identify_risk_factors(causal_chain),
            time_horizon=self._determine_time_horizon(causal_chain),
            key_drivers=self._extract_key_drivers(causal_chain),
            quantitative_evidence=self._calculate_quantitative_evidence(causal_chain, data),
            timestamp=datetime.now()
        )
        
        self.explanation_history.append(explanation)
        return explanation
    
    def explain_trading_signal(self, signal_data: Dict[str, Any], 
                             causal_features: List[str]) -> CausalExplanation:
        """Generate explanation for trading signal"""
        logger.info("Generating trading signal explanation")
        
        # Analyze signal components
        signal_analysis = self._analyze_signal_components(signal_data, causal_features)
        
        # Build trading narrative
        trading_narrative = self._build_trading_narrative(signal_analysis)
        
        # Generate explanation
        explanation = CausalExplanation(
            explanation_type=ExplanationType.TRADING_SIGNAL,
            title=f"Trading Signal: {signal_data['direction'].upper()} {signal_data['symbol']}",
            summary=self._generate_trading_summary(signal_analysis),
            detailed_explanation=self._generate_trading_explanation(trading_narrative, signal_analysis),
            causal_chain=signal_analysis['causal_chain'],
            confidence_score=signal_analysis['confidence'],
            market_implications=self._generate_trading_implications(signal_analysis),
            risk_factors=self._identify_trading_risks(signal_analysis),
            time_horizon=signal_analysis['time_horizon'],
            key_drivers=signal_analysis['key_drivers'],
            quantitative_evidence=signal_analysis['quantitative_evidence'],
            timestamp=datetime.now()
        )
        
        return explanation
    
    def explain_portfolio_decision(self, allocation_data: Dict[str, Any], 
                                 views: List[Dict[str, Any]]) -> CausalExplanation:
        """Generate explanation for portfolio allocation decision"""
        logger.info("Generating portfolio decision explanation")
        
        # Analyze allocation rationale
        allocation_analysis = self._analyze_allocation_rationale(allocation_data, views)
        
        # Build portfolio narrative
        portfolio_narrative = self._build_portfolio_narrative(allocation_analysis)
        
        # Generate explanation
        explanation = CausalExplanation(
            explanation_type=ExplanationType.PORTFOLIO_DECISION,
            title="Portfolio Allocation Decision",
            summary=self._generate_portfolio_summary(allocation_analysis),
            detailed_explanation=self._generate_portfolio_explanation(portfolio_narrative, allocation_analysis),
            causal_chain=allocation_analysis['causal_chain'],
            confidence_score=allocation_analysis['confidence'],
            market_implications=self._generate_portfolio_implications(allocation_analysis),
            risk_factors=self._identify_portfolio_risks(allocation_analysis),
            time_horizon=allocation_analysis['time_horizon'],
            key_drivers=allocation_analysis['key_drivers'],
            quantitative_evidence=allocation_analysis['quantitative_evidence'],
            timestamp=datetime.now()
        )
        
        return explanation
    
    def _analyze_causal_drivers(self, data: pd.DataFrame, price_change: float) -> Dict[str, Any]:
        """Analyze what caused the price movement"""
        drivers = {
            'macro_drivers': [],
            'crypto_specific': [],
            'sentiment_drivers': [],
            'technical_drivers': [],
            'onchain_drivers': []
        }
        
        # Analyze macro drivers
        if 'fed_funds_rate' in data.columns:
            rate_change = data['fed_funds_rate'].iloc[-1] - data['fed_funds_rate'].iloc[-2]
            if abs(rate_change) > 0.001:  # Significant rate change
                drivers['macro_drivers'].append({
                    'factor': 'Federal Funds Rate',
                    'change': rate_change,
                    'impact': 'positive' if rate_change < 0 else 'negative',
                    'explanation': 'Lower rates reduce opportunity cost of holding crypto'
                })
        
        # Analyze VIX impact
        if 'vix' in data.columns:
            vix_change = data['vix'].iloc[-1] - data['vix'].iloc[-2]
            if abs(vix_change) > 2:  # Significant VIX change
                drivers['macro_drivers'].append({
                    'factor': 'VIX (Fear Index)',
                    'change': vix_change,
                    'impact': 'negative' if vix_change > 0 else 'positive',
                    'explanation': 'Higher VIX indicates risk-off sentiment, negative for crypto'
                })
        
        # Analyze DXY impact
        if 'dxy' in data.columns:
            dxy_change = data['dxy'].iloc[-1] - data['dxy'].iloc[-2]
            if abs(dxy_change) > 0.5:  # Significant DXY change
                drivers['macro_drivers'].append({
                    'factor': 'Dollar Index (DXY)',
                    'change': dxy_change,
                    'impact': 'negative' if dxy_change > 0 else 'positive',
                    'explanation': 'Stronger dollar makes crypto more expensive for international buyers'
                })
        
        # Analyze crypto-specific drivers
        if 'exchange_inflows' in data.columns and 'exchange_outflows' in data.columns:
            net_flow = data['exchange_outflows'].iloc[-1] - data['exchange_inflows'].iloc[-1]
            if abs(net_flow) > data['exchange_inflows'].std():
                drivers['crypto_specific'].append({
                    'factor': 'Exchange Net Flow',
                    'change': net_flow,
                    'impact': 'positive' if net_flow > 0 else 'negative',
                    'explanation': 'Net outflows indicate accumulation, positive for price'
                })
        
        # Analyze sentiment drivers
        if 'fear_greed_index' in data.columns:
            sentiment_change = data['fear_greed_index'].iloc[-1] - data['fear_greed_index'].iloc[-2]
            if abs(sentiment_change) > 10:  # Significant sentiment change
                drivers['sentiment_drivers'].append({
                    'factor': 'Fear & Greed Index',
                    'change': sentiment_change,
                    'impact': 'positive' if sentiment_change > 0 else 'negative',
                    'explanation': 'Sentiment improvement drives retail participation'
                })
        
        return drivers
    
    def _build_causal_chain(self, drivers: Dict[str, Any], data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Build causal chain from drivers"""
        causal_chain = []
        
        # Start with macro drivers
        for driver in drivers['macro_drivers']:
            causal_chain.append({
                'level': 'Macro',
                'factor': driver['factor'],
                'change': driver['change'],
                'impact': driver['impact'],
                'mechanism': driver['explanation'],
                'strength': self._calculate_driver_strength(driver, data),
                'time_lag': self._estimate_time_lag(driver['factor'])
            })
        
        # Add crypto-specific drivers
        for driver in drivers['crypto_specific']:
            causal_chain.append({
                'level': 'Crypto-Specific',
                'factor': driver['factor'],
                'change': driver['change'],
                'impact': driver['impact'],
                'mechanism': driver['explanation'],
                'strength': self._calculate_driver_strength(driver, data),
                'time_lag': self._estimate_time_lag(driver['factor'])
            })
        
        # Add sentiment drivers
        for driver in drivers['sentiment_drivers']:
            causal_chain.append({
                'level': 'Sentiment',
                'factor': driver['factor'],
                'change': driver['change'],
                'impact': driver['impact'],
                'mechanism': driver['explanation'],
                'strength': self._calculate_driver_strength(driver, data),
                'time_lag': self._estimate_time_lag(driver['factor'])
            })
        
        # Sort by strength and time lag
        causal_chain.sort(key=lambda x: (x['strength'], -x['time_lag']), reverse=True)
        
        return causal_chain
    
    def _generate_market_narrative(self, causal_chain: List[Dict[str, Any]], 
                                 price_change: float) -> str:
        """Generate hedge fund manager-style market narrative"""
        if not causal_chain:
            return f"Bitcoin moved {price_change:+.2%} due to technical factors and market sentiment."
        
        # Identify primary driver
        primary_driver = causal_chain[0]
        
        # Build narrative based on primary driver
        if primary_driver['level'] == 'Macro':
            narrative = self._generate_macro_narrative(primary_driver, causal_chain, price_change)
        elif primary_driver['level'] == 'Crypto-Specific':
            narrative = self._generate_crypto_narrative(primary_driver, causal_chain, price_change)
        elif primary_driver['level'] == 'Sentiment':
            narrative = self._generate_sentiment_narrative(primary_driver, causal_chain, price_change)
        else:
            narrative = f"Bitcoin moved {price_change:+.2%} due to {primary_driver['factor']}."
        
        return narrative
    
    def _generate_macro_narrative(self, primary_driver: Dict[str, Any], 
                                causal_chain: List[Dict[str, Any]], 
                                price_change: float) -> str:
        """Generate macro-driven narrative"""
        factor = primary_driver['factor']
        change = primary_driver['change']
        impact = primary_driver['impact']
        
        if factor == 'Federal Funds Rate':
            action = "cut" if change < 0 else "hike"
            amount = abs(change) * 10000  # Convert to basis points
            sentiment = "dovish" if change < 0 else "hawkish"
            
            narrative = f"""
            The Federal Reserve's {action} of interest rates by {amount:.0f}bps has created a {sentiment} 
            environment for risk assets. This directly impacts Bitcoin through reduced opportunity cost 
            of holding non-yielding assets, as institutional investors reallocate capital from fixed-income 
            to higher-risk, higher-return assets including cryptocurrency.
            
            The {impact} impact on Bitcoin is further amplified by the broader risk-on sentiment, 
            with traditional safe-haven assets becoming less attractive relative to growth-oriented 
            investments. This macro-driven move suggests the current trend may persist as long as 
            monetary policy remains accommodative.
            """
        
        elif factor == 'VIX (Fear Index)':
            direction = "spike" if change > 0 else "decline"
            narrative = f"""
            The VIX {direction} by {change:.1f} points reflects a significant shift in market risk appetite. 
            This {impact} impact on Bitcoin is driven by the correlation between crypto markets and 
            traditional risk assets, as investors adjust their risk exposure based on perceived 
            market stability.
            
            The {impact} sentiment suggests that crypto markets are increasingly integrated with 
            traditional financial markets, making them more susceptible to macro-driven volatility 
            and risk-off events.
            """
        
        elif factor == 'Dollar Index (DXY)':
            direction = "strengthened" if change > 0 else "weakened"
            narrative = f"""
            The US Dollar {direction} by {change:.2f} points has created a {impact} environment for Bitcoin. 
            A stronger dollar makes Bitcoin more expensive for international investors, reducing 
            global demand, while a weaker dollar increases the relative attractiveness of 
            alternative stores of value.
            
            This currency-driven move highlights Bitcoin's role as a global asset that competes 
            with traditional fiat currencies, particularly in emerging markets where currency 
            stability is a concern.
            """
        
        return narrative.strip()
    
    def _generate_crypto_narrative(self, primary_driver: Dict[str, Any], 
                                 causal_chain: List[Dict[str, Any]], 
                                 price_change: float) -> str:
        """Generate crypto-specific narrative"""
        factor = primary_driver['factor']
        change = primary_driver['change']
        impact = primary_driver['impact']
        
        if factor == 'Exchange Net Flow':
            direction = "outflows" if change > 0 else "inflows"
            narrative = f"""
            Exchange {direction} of {abs(change):.0f} BTC indicates {impact} sentiment among market participants. 
            Net outflows suggest accumulation by long-term holders, reducing available supply 
            and creating upward price pressure, while net inflows indicate distribution and 
            potential selling pressure.
            
            This on-chain metric provides insight into actual market behavior beyond price action, 
            as it reflects the movement of Bitcoin between different types of wallets and 
            trading venues.
            """
        
        return narrative.strip()
    
    def _generate_sentiment_narrative(self, primary_driver: Dict[str, Any], 
                                    causal_chain: List[Dict[str, Any]], 
                                    price_change: float) -> str:
        """Generate sentiment-driven narrative"""
        factor = primary_driver['factor']
        change = primary_driver['change']
        impact = primary_driver['impact']
        
        if factor == 'Fear & Greed Index':
            direction = "improved" if change > 0 else "deteriorated"
            narrative = f"""
            Market sentiment has {direction} by {change:.0f} points, reflecting a shift in investor 
            psychology toward {impact} positioning. This sentiment change is often a leading 
            indicator of price movements, as it influences both retail and institutional 
            participation in the market.
            
            The {impact} sentiment suggests that market participants are becoming more 
            comfortable with crypto investments, potentially leading to increased adoption 
            and price appreciation.
            """
        
        return narrative.strip()
    
    def _calculate_driver_strength(self, driver: Dict[str, Any], data: pd.DataFrame) -> float:
        """Calculate the strength of a causal driver"""
        # This would use the causal system to calculate actual strength
        if self.causal_system and self.causal_system.graph:
            strength = self.causal_system._get_causal_strength(driver['factor'], 'close')
            return strength
        else:
            # Fallback to simple correlation
            if driver['factor'] in data.columns:
                correlation = data[driver['factor']].corr(data['close'])
                return abs(correlation) if not np.isnan(correlation) else 0.0
            return 0.5  # Default moderate strength
    
    def _estimate_time_lag(self, factor: str) -> int:
        """Estimate time lag for causal factor"""
        lag_map = {
            'Federal Funds Rate': 24,  # 24 hours
            'VIX (Fear Index)': 4,     # 4 hours
            'Dollar Index (DXY)': 12,  # 12 hours
            'Exchange Net Flow': 2,    # 2 hours
            'Fear & Greed Index': 6,   # 6 hours
        }
        return lag_map.get(factor, 8)  # Default 8 hours
    
    def _generate_summary(self, narrative: str, causal_chain: List[Dict[str, Any]]) -> str:
        """Generate executive summary"""
        if not causal_chain:
            return "Market movement driven by technical factors and general sentiment."
        
        primary_driver = causal_chain[0]
        return f"""
        {primary_driver['factor']} ({primary_driver['level']}) is the primary driver, 
        with {primary_driver['strength']:.1%} causal strength. {primary_driver['mechanism']}
        """
    
    def _generate_detailed_explanation(self, narrative: str, causal_chain: List[Dict[str, Any]]) -> str:
        """Generate detailed explanation"""
        explanation = narrative + "\n\n"
        
        if len(causal_chain) > 1:
            explanation += "Secondary factors:\n"
            for i, driver in enumerate(causal_chain[1:3], 1):  # Top 3 drivers
                explanation += f"{i}. {driver['factor']} ({driver['level']}): {driver['mechanism']}\n"
        
        return explanation.strip()
    
    def _generate_market_implications(self, causal_chain: List[Dict[str, Any]]) -> List[str]:
        """Generate market implications"""
        implications = []
        
        for driver in causal_chain[:3]:  # Top 3 drivers
            if driver['level'] == 'Macro':
                implications.append(f"Monitor {driver['factor']} for continued impact")
            elif driver['level'] == 'Crypto-Specific':
                implications.append(f"Track {driver['factor']} for trend confirmation")
            elif driver['level'] == 'Sentiment':
                implications.append(f"Watch for sentiment reversal signals")
        
        return implications
    
    def _identify_risk_factors(self, causal_chain: List[Dict[str, Any]]) -> List[str]:
        """Identify risk factors"""
        risks = []
        
        for driver in causal_chain:
            if driver['strength'] < 0.3:
                risks.append(f"Weak causal relationship with {driver['factor']}")
            if driver['time_lag'] > 24:
                risks.append(f"Delayed impact from {driver['factor']} may cause lagged effects")
        
        return risks
    
    def _determine_time_horizon(self, causal_chain: List[Dict[str, Any]]) -> str:
        """Determine time horizon for the explanation"""
        if not causal_chain:
            return "Short-term (1-4 hours)"
        
        avg_lag = np.mean([driver['time_lag'] for driver in causal_chain])
        
        if avg_lag < 4:
            return "Short-term (1-4 hours)"
        elif avg_lag < 24:
            return "Medium-term (4-24 hours)"
        else:
            return "Long-term (1+ days)"
    
    def _extract_key_drivers(self, causal_chain: List[Dict[str, Any]]) -> List[str]:
        """Extract key drivers"""
        return [driver['factor'] for driver in causal_chain[:3]]
    
    def _calculate_quantitative_evidence(self, causal_chain: List[Dict[str, Any]], 
                                       data: pd.DataFrame) -> Dict[str, float]:
        """Calculate quantitative evidence"""
        evidence = {}
        
        for driver in causal_chain:
            factor = driver['factor']
            if factor in data.columns:
                # Calculate correlation
                correlation = data[factor].corr(data['close'])
                if not np.isnan(correlation):
                    evidence[f"{factor}_correlation"] = correlation
                
                # Calculate volatility
                volatility = data[factor].std()
                evidence[f"{factor}_volatility"] = volatility
        
        return evidence
    
    def _calculate_explanation_confidence(self, causal_chain: List[Dict[str, Any]], 
                                        data: pd.DataFrame) -> float:
        """Calculate confidence in the explanation"""
        if not causal_chain:
            return 0.3  # Low confidence without causal drivers
        
        # Average strength of causal drivers
        avg_strength = np.mean([driver['strength'] for driver in causal_chain])
        
        # Consistency check
        consistency = 1.0 if len(causal_chain) > 1 else 0.5
        
        # Data quality
        data_quality = min(1.0, len(data) / 1000)  # Normalize by expected data points
        
        confidence = (avg_strength * 0.5 + consistency * 0.3 + data_quality * 0.2)
        return min(confidence, 1.0)
    
    def _analyze_signal_components(self, signal_data: Dict[str, Any], 
                                 causal_features: List[str]) -> Dict[str, Any]:
        """Analyze trading signal components"""
        return {
            'direction': signal_data['direction'],
            'confidence': signal_data['confidence'],
            'causal_strength': signal_data.get('causal_strength', 0.5),
            'causal_chain': self._build_signal_causal_chain(signal_data, causal_features),
            'time_horizon': signal_data.get('time_horizon', 'medium'),
            'key_drivers': causal_features[:3],
            'quantitative_evidence': signal_data.get('quantitative_evidence', {}),
            'risk_factors': self._identify_signal_risks(signal_data)
        }
    
    def _build_signal_causal_chain(self, signal_data: Dict[str, Any], 
                                 causal_features: List[str]) -> List[Dict[str, Any]]:
        """Build causal chain for trading signal"""
        causal_chain = []
        
        for feature in causal_features:
            if self.causal_system and self.causal_system.graph:
                strength = self.causal_system._get_causal_strength(feature, 'close')
                causal_chain.append({
                    'factor': feature,
                    'strength': strength,
                    'impact': 'positive' if strength > 0 else 'negative',
                    'mechanism': f"{feature} causally influences price movement"
                })
        
        return causal_chain
    
    def _identify_signal_risks(self, signal_data: Dict[str, Any]) -> List[str]:
        """Identify risks for trading signal"""
        risks = []
        
        if signal_data['confidence'] < 0.6:
            risks.append("Low confidence signal")
        
        if signal_data.get('causal_strength', 0) < 0.3:
            risks.append("Weak causal support")
        
        return risks
    
    def _generate_trading_summary(self, signal_analysis: Dict[str, Any]) -> str:
        """Generate trading signal summary"""
        direction = signal_analysis['direction']
        confidence = signal_analysis['confidence']
        causal_strength = signal_analysis['causal_strength']
        
        return f"""
        {direction.upper()} signal with {confidence:.1%} confidence and {causal_strength:.1%} causal support.
        Primary drivers: {', '.join(signal_analysis['key_drivers'])}
        """
    
    def _generate_trading_explanation(self, narrative: str, signal_analysis: Dict[str, Any]) -> str:
        """Generate detailed trading explanation"""
        return f"""
        {narrative}
        
        Signal Rationale:
        - Confidence: {signal_analysis['confidence']:.1%}
        - Causal Strength: {signal_analysis['causal_strength']:.1%}
        - Time Horizon: {signal_analysis['time_horizon']}
        
        Risk Factors: {', '.join(signal_analysis['risk_factors']) if signal_analysis['risk_factors'] else 'None identified'}
        """
    
    def _build_trading_narrative(self, signal_analysis: Dict[str, Any]) -> str:
        """Build trading narrative"""
        direction = signal_analysis['direction']
        causal_chain = signal_analysis['causal_chain']
        
        if not causal_chain:
            return f"Technical analysis suggests {direction} movement."
        
        primary_driver = causal_chain[0]
        return f"""
        Causal analysis indicates {direction} movement driven by {primary_driver['factor']} 
        with {primary_driver['strength']:.1%} causal strength. {primary_driver['mechanism']}
        """
    
    def _generate_trading_implications(self, signal_analysis: Dict[str, Any]) -> List[str]:
        """Generate trading implications"""
        implications = []
        
        if signal_analysis['confidence'] > 0.7:
            implications.append("High confidence signal - consider larger position size")
        
        if signal_analysis['causal_strength'] > 0.6:
            implications.append("Strong causal support - monitor for trend continuation")
        
        return implications
    
    def _identify_trading_risks(self, signal_analysis: Dict[str, Any]) -> List[str]:
        """Identify trading risks"""
        return signal_analysis['risk_factors']
    
    def _analyze_allocation_rationale(self, allocation_data: Dict[str, Any], 
                                    views: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze portfolio allocation rationale"""
        return {
            'allocation': allocation_data,
            'views': views,
            'causal_chain': self._build_allocation_causal_chain(views),
            'confidence': np.mean([view.get('confidence', 0.5) for view in views]),
            'time_horizon': 'medium',
            'key_drivers': [view['asset'] for view in views[:3]],
            'quantitative_evidence': {},
            'risk_factors': []
        }
    
    def _build_allocation_causal_chain(self, views: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Build causal chain for portfolio allocation"""
        causal_chain = []
        
        for view in views:
            causal_chain.append({
                'factor': view['asset'],
                'strength': view.get('confidence', 0.5),
                'impact': 'positive' if view.get('expected_return', 0) > 0 else 'negative',
                'mechanism': f"Active view on {view['asset']} based on causal analysis"
            })
        
        return causal_chain
    
    def _build_portfolio_narrative(self, allocation_analysis: Dict[str, Any]) -> str:
        """Build portfolio narrative"""
        views = allocation_analysis['views']
        
        if not views:
            return "Portfolio allocation based on market equilibrium."
        
        return f"""
        Portfolio allocation driven by {len(views)} active views based on causal analysis.
        Primary allocations: {', '.join(allocation_analysis['key_drivers'])}
        """
    
    def _generate_portfolio_summary(self, allocation_analysis: Dict[str, Any]) -> str:
        """Generate portfolio summary"""
        return f"""
        Portfolio allocation with {allocation_analysis['confidence']:.1%} confidence.
        {len(allocation_analysis['views'])} active views based on causal analysis.
        """
    
    def _generate_portfolio_explanation(self, narrative: str, allocation_analysis: Dict[str, Any]) -> str:
        """Generate detailed portfolio explanation"""
        return f"""
        {narrative}
        
        Allocation Rationale:
        - Confidence: {allocation_analysis['confidence']:.1%}
        - Active Views: {len(allocation_analysis['views'])}
        - Time Horizon: {allocation_analysis['time_horizon']}
        """
    
    def _generate_portfolio_implications(self, allocation_analysis: Dict[str, Any]) -> List[str]:
        """Generate portfolio implications"""
        return [
            "Monitor active views for changes",
            "Rebalance based on causal structure updates",
            "Track performance attribution to causal factors"
        ]
    
    def _identify_portfolio_risks(self, allocation_analysis: Dict[str, Any]) -> List[str]:
        """Identify portfolio risks"""
        return allocation_analysis['risk_factors']
    
    def generate_explanation_report(self, explanations: List[CausalExplanation]) -> str:
        """Generate comprehensive explanation report"""
        report = []
        report.append("=" * 80)
        report.append("CAUSAL EXPLANATION REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        for i, explanation in enumerate(explanations, 1):
            report.append(f"{i}. {explanation.title}")
            report.append("-" * 40)
            report.append(f"Type: {explanation.explanation_type.value}")
            report.append(f"Confidence: {explanation.confidence_score:.1%}")
            report.append(f"Time Horizon: {explanation.time_horizon}")
            report.append("")
            report.append("Summary:")
            report.append(explanation.summary)
            report.append("")
            report.append("Detailed Explanation:")
            report.append(explanation.detailed_explanation)
            report.append("")
            report.append("Key Drivers:")
            for driver in explanation.key_drivers:
                report.append(f"- {driver}")
            report.append("")
            report.append("Market Implications:")
            for implication in explanation.market_implications:
                report.append(f"- {implication}")
            report.append("")
            report.append("Risk Factors:")
            for risk in explanation.risk_factors:
                report.append(f"- {risk}")
            report.append("")
            report.append("=" * 80)
            report.append("")
        
        return "\n".join(report)

# Example usage
if __name__ == "__main__":
    # Create sample data
    np.random.seed(42)
    data = pd.DataFrame({
        'close': np.cumsum(np.random.randn(100) * 0.01) + 50000,
        'fed_funds_rate': np.random.normal(0.05, 0.01, 100),
        'vix': np.random.exponential(20, 100),
        'dxy': np.random.normal(100, 5, 100),
        'exchange_inflows': np.random.exponential(1000, 100),
        'exchange_outflows': np.random.exponential(1200, 100),
        'fear_greed_index': np.random.uniform(0, 100, 100)
    })
    
    # Initialize causal system
    causal_system = CausalDAGSystem()
    
    # Initialize explanation engine
    explanation_engine = CausalExplanationEngine(causal_system)
    
    # Generate market movement explanation
    price_change = 0.05  # 5% increase
    explanation = explanation_engine.explain_market_movement(data, price_change)
    
    print("Market Movement Explanation:")
    print(f"Title: {explanation.title}")
    print(f"Summary: {explanation.summary}")
    print(f"Confidence: {explanation.confidence_score:.1%}")
    print(f"Key Drivers: {explanation.key_drivers}")
    print(f"Detailed Explanation:\n{explanation.detailed_explanation}")
