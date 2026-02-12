"""
Hedge Fund Style Report Generator
Creates professional investment reports with detailed analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
import json

logger = logging.getLogger(__name__)

class HedgeFundReportGenerator:
    """Generates professional hedge fund-style investment reports"""
    
    def __init__(self):
        self.report_templates = {
            'executive_summary': self._generate_executive_summary,
            'market_analysis': self._generate_market_analysis,
            'technical_analysis': self._generate_technical_analysis,
            'fundamental_analysis': self._generate_fundamental_analysis,
            'risk_assessment': self._generate_risk_assessment,
            'portfolio_recommendations': self._generate_portfolio_recommendations,
            'causal_insights': self._generate_causal_insights,
            'performance_metrics': self._generate_performance_metrics
        }
    
    def generate_comprehensive_report(self, 
                                    market_data: Dict[str, pd.DataFrame],
                                    predictions: Dict[str, Dict],
                                    causal_relationships: List[Dict],
                                    portfolio_data: Dict,
                                    current_prices: Dict[str, float]) -> str:
        """Generate comprehensive hedge fund report"""
        
        report_sections = []
        
        # Header
        report_sections.append(self._generate_header())
        
        # Executive Summary
        report_sections.append(self._generate_executive_summary(
            predictions, current_prices, portfolio_data
        ))
        
        # Market Analysis
        report_sections.append(self._generate_market_analysis(
            market_data, current_prices
        ))
        
        # Technical Analysis
        report_sections.append(self._generate_technical_analysis(
            market_data, predictions
        ))
        
        # Fundamental Analysis
        report_sections.append(self._generate_fundamental_analysis(
            market_data, causal_relationships
        ))
        
        # Risk Assessment
        report_sections.append(self._generate_risk_assessment(
            market_data, predictions, portfolio_data
        ))
        
        # Causal Insights
        report_sections.append(self._generate_causal_insights(
            causal_relationships, market_data
        ))
        
        # Portfolio Recommendations
        report_sections.append(self._generate_portfolio_recommendations(
            predictions, portfolio_data, current_prices
        ))
        
        # Performance Metrics
        report_sections.append(self._generate_performance_metrics(
            market_data, predictions, portfolio_data
        ))
        
        # Footer
        report_sections.append(self._generate_footer())
        
        return "\n\n".join(report_sections)
    
    def _generate_header(self) -> str:
        """Generate report header"""
        return f"""
================================================================================
                    CRYPTOCURRENCY INVESTMENT ANALYSIS REPORT
================================================================================
Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Analysis Period: {datetime.now().strftime('%B %Y')}
Report Type: Comprehensive Multi-Asset Analysis
================================================================================
"""
    
    def _generate_executive_summary(self, predictions: Dict, current_prices: Dict, 
                                   portfolio_data: Dict) -> str:
        """Generate executive summary"""
        
        # Calculate overall market sentiment
        total_change = 0
        bullish_assets = 0
        bearish_assets = 0
        
        for symbol, pred_data in predictions.items():
            if pred_data and 'predicted_change' in pred_data:
                change = pred_data['predicted_change']
                total_change += change
                if change > 2:
                    bullish_assets += 1
                elif change < -2:
                    bearish_assets += 1
        
        avg_change = total_change / len(predictions) if predictions else 0
        market_sentiment = "BULLISH" if avg_change > 2 else "BEARISH" if avg_change < -2 else "NEUTRAL"
        
        # Portfolio performance
        portfolio_return = portfolio_data.get('expected_return', 0) * 100
        portfolio_vol = portfolio_data.get('expected_volatility', 0) * 100
        sharpe_ratio = portfolio_data.get('sharpe_ratio', 0)
        
        return f"""
EXECUTIVE SUMMARY
================================================================================

MARKET OUTLOOK: {market_sentiment}
- Average Predicted Change: {avg_change:.2f}%
- Bullish Assets: {bullish_assets}
- Bearish Assets: {bearish_assets}
- Neutral Assets: {len(predictions) - bullish_assets - bearish_assets}

PORTFOLIO PERFORMANCE PROJECTION:
- Expected Return: {portfolio_return:.2f}%
- Expected Volatility: {portfolio_vol:.2f}%
- Sharpe Ratio: {sharpe_ratio:.2f}

KEY RECOMMENDATIONS:
1. {'INCREASE' if avg_change > 3 else 'MAINTAIN' if avg_change > -3 else 'REDUCE'} crypto exposure
2. Focus on {'growth' if avg_change > 2 else 'value' if avg_change < -2 else 'balanced'} strategies
3. {'Aggressive' if avg_change > 5 else 'Conservative' if avg_change < -5 else 'Moderate'} risk management

CURRENT MARKET CONDITIONS:
- Total Market Cap: ${sum(current_prices.values()):,.0f}
- Leading Asset: {max(current_prices, key=current_prices.get) if current_prices else 'N/A'}
- Market Breadth: {'Positive' if bullish_assets > bearish_assets else 'Negative' if bearish_assets > bullish_assets else 'Neutral'}
"""
    
    def _generate_market_analysis(self, market_data: Dict, current_prices: Dict) -> str:
        """Generate market analysis section"""
        
        analysis = ["MARKET ANALYSIS", "=" * 80]
        
        for symbol, data in market_data.items():
            if data.empty:
                continue
                
            current_price = current_prices.get(symbol, 0)
            price_change_24h = ((data['Close'].iloc[-1] - data['Close'].iloc[-25]) / data['Close'].iloc[-25] * 100) if len(data) > 25 else 0
            volatility = data['Close'].pct_change().std() * 100
            volume_avg = data['Volume'].mean()
            
            analysis.append(f"""
{symbol.upper()} ANALYSIS:
- Current Price: ${current_price:,.2f}
- 24h Change: {price_change_24h:+.2f}%
- 30d Volatility: {volatility:.2f}%
- Avg Volume: {volume_avg:,.0f}
- Price Trend: {'UPTREND' if price_change_24h > 2 else 'DOWNTREND' if price_change_24h < -2 else 'SIDEWAYS'}
- Volume Trend: {'HIGH' if data['Volume'].iloc[-1] > volume_avg * 1.5 else 'NORMAL' if data['Volume'].iloc[-1] > volume_avg * 0.5 else 'LOW'}
""")
        
        return "\n".join(analysis)
    
    def _generate_technical_analysis(self, market_data: Dict, predictions: Dict) -> str:
        """Generate technical analysis section"""
        
        analysis = ["TECHNICAL ANALYSIS", "=" * 80]
        
        for symbol, data in market_data.items():
            if data.empty or symbol not in predictions:
                continue
                
            pred_data = predictions[symbol]
            if not pred_data:
                continue
            
            # Calculate technical indicators
            rsi = self._calculate_rsi(data['Close'])
            macd = self._calculate_macd(data['Close'])
            bb_position = self._calculate_bollinger_position(data['Close'])
            
            # Price levels
            support = data['Close'].rolling(20).min().iloc[-1]
            resistance = data['Close'].rolling(20).max().iloc[-1]
            current_price = data['Close'].iloc[-1]
            
            # Technical signals
            rsi_signal = "OVERSOLD" if rsi < 30 else "OVERBOUGHT" if rsi > 70 else "NEUTRAL"
            macd_signal = "BULLISH" if macd > 0 else "BEARISH"
            bb_signal = "UPPER" if bb_position > 0.8 else "LOWER" if bb_position < 0.2 else "MIDDLE"
            
            analysis.append(f"""
{symbol.upper()} TECHNICAL INDICATORS:
- RSI (14): {rsi:.1f} - {rsi_signal}
- MACD: {macd:.4f} - {macd_signal}
- Bollinger Position: {bb_position:.1%} - {bb_signal}
- Support Level: ${support:.2f}
- Resistance Level: ${resistance:.2f}
- Current vs Support: {((current_price - support) / support * 100):+.1f}%
- Current vs Resistance: {((current_price - resistance) / resistance * 100):+.1f}%

PREDICTION ANALYSIS:
- 7-Day Target: ${pred_data['predictions'][-1]:,.2f}
- Expected Change: {pred_data['predicted_change']:+.2f}%
- Confidence Level: {pred_data.get('model_accuracy', {}).get('mae', 0):.4f}
- Signal Strength: {'HIGH' if abs(pred_data['predicted_change']) > 5 else 'MEDIUM' if abs(pred_data['predicted_change']) > 2 else 'LOW'}
""")
        
        return "\n".join(analysis)
    
    def _generate_fundamental_analysis(self, market_data: Dict, causal_relationships: List[Dict]) -> str:
        """Generate fundamental analysis section"""
        
        analysis = ["FUNDAMENTAL ANALYSIS", "=" * 80]
        
        # Analyze causal relationships
        strong_relationships = [r for r in causal_relationships if r.get('strength', 0) > 0.5]
        macro_relationships = [r for r in strong_relationships if any(macro in r.get('cause', '') for macro in ['fed', 'vix', 'dxy', 'inflation'])]
        
        analysis.append(f"""
CAUSAL RELATIONSHIP ANALYSIS:
- Total Relationships Discovered: {len(causal_relationships)}
- Strong Relationships (>0.5): {len(strong_relationships)}
- Macro-Economic Drivers: {len(macro_relationships)}

KEY DRIVERS IDENTIFIED:
""")
        
        for rel in strong_relationships[:5]:  # Top 5 relationships
            analysis.append(f"- {rel.get('cause', 'Unknown')} → {rel.get('effect', 'Unknown')} (Strength: {rel.get('strength', 0):.3f})")
        
        # Market structure analysis
        analysis.append(f"""

MARKET STRUCTURE:
- Correlation Matrix: {'High' if len(strong_relationships) > 10 else 'Medium' if len(strong_relationships) > 5 else 'Low'}
- Market Efficiency: {'High' if len(macro_relationships) > 3 else 'Medium' if len(macro_relationships) > 1 else 'Low'}
- Volatility Regime: {'High' if any('vix' in str(r) for r in strong_relationships) else 'Normal'}
""")
        
        return "\n".join(analysis)
    
    def _generate_risk_assessment(self, market_data: Dict, predictions: Dict, portfolio_data: Dict) -> str:
        """Generate risk assessment section"""
        
        # Calculate portfolio risk metrics
        portfolio_vol = portfolio_data.get('expected_volatility', 0) * 100
        max_drawdown = portfolio_data.get('max_drawdown', 0) * 100
        sharpe_ratio = portfolio_data.get('sharpe_ratio', 0)
        
        # Calculate individual asset risks
        asset_risks = {}
        for symbol, data in market_data.items():
            if not data.empty:
                returns = data['Close'].pct_change().dropna()
                asset_risks[symbol] = {
                    'volatility': returns.std() * 100,
                    'max_drawdown': (returns.cumsum().cummax() - returns.cumsum()).max() * 100,
                    'var_95': np.percentile(returns, 5) * 100
                }
        
        # Risk assessment
        risk_level = "HIGH" if portfolio_vol > 30 else "MEDIUM" if portfolio_vol > 15 else "LOW"
        
        return f"""
RISK ASSESSMENT
================================================================================

PORTFOLIO RISK METRICS:
- Overall Risk Level: {risk_level}
- Portfolio Volatility: {portfolio_vol:.2f}%
- Maximum Drawdown: {max_drawdown:.2f}%
- Sharpe Ratio: {sharpe_ratio:.2f}
- Risk-Adjusted Return: {'EXCELLENT' if sharpe_ratio > 2 else 'GOOD' if sharpe_ratio > 1 else 'POOR'}

INDIVIDUAL ASSET RISKS:
"""
        
        for symbol, risk in asset_risks.items():
            risk_level = "HIGH" if risk['volatility'] > 50 else "MEDIUM" if risk['volatility'] > 25 else "LOW"
            analysis.append(f"- {symbol.upper()}: {risk_level} (Vol: {risk['volatility']:.1f}%, DD: {risk['max_drawdown']:.1f}%)")
        
        analysis.append(f"""

RISK MITIGATION STRATEGIES:
1. {'Reduce' if portfolio_vol > 30 else 'Maintain' if portfolio_vol > 15 else 'Increase'} position sizes
2. Implement stop-loss at {max_drawdown * 0.8:.1f}% portfolio level
3. {'Hedge' if any(risk['volatility'] > 50 for risk in asset_risks.values()) else 'Monitor'} high-volatility positions
4. Rebalance {'weekly' if portfolio_vol > 25 else 'monthly'} to maintain target allocation
""")
        
        return "\n".join(analysis)
    
    def _generate_causal_insights(self, causal_relationships: List[Dict], market_data: Dict) -> str:
        """Generate causal insights section"""
        
        insights = ["CAUSAL INSIGHTS & MARKET DYNAMICS", "=" * 80]
        
        # Group relationships by type
        price_relationships = [r for r in causal_relationships if 'close' in r.get('effect', '').lower()]
        macro_relationships = [r for r in causal_relationships if any(macro in r.get('cause', '').lower() for macro in ['fed', 'vix', 'dxy', 'rate'])]
        sentiment_relationships = [r for r in causal_relationships if any(sent in r.get('cause', '').lower() for sent in ['fear', 'greed', 'sentiment'])]
        
        insights.append(f"""
RELATIONSHIP BREAKDOWN:
- Price-Direct Relationships: {len(price_relationships)}
- Macro-Economic Drivers: {len(macro_relationships)}
- Sentiment-Based Drivers: {len(sentiment_relationships)}

TOP CAUSAL DRIVERS:
""")
        
        # Sort by strength and show top relationships
        sorted_rels = sorted(causal_relationships, key=lambda x: x.get('strength', 0), reverse=True)
        
        for i, rel in enumerate(sorted_rels[:10]):
            cause = rel.get('cause', 'Unknown')
            effect = rel.get('effect', 'Unknown')
            strength = rel.get('strength', 0)
            confidence = rel.get('confidence', 0)
            
            insights.append(f"{i+1}. {cause} → {effect}")
            insights.append(f"   Strength: {strength:.3f} | Confidence: {confidence:.3f}")
        
        insights.append(f"""

MARKET IMPLICATIONS:
- Primary Driver: {sorted_rels[0].get('cause', 'Unknown') if sorted_rels else 'Unknown'}
- Secondary Driver: {sorted_rels[1].get('cause', 'Unknown') if len(sorted_rels) > 1 else 'Unknown'}
- Market Sensitivity: {'High' if len(macro_relationships) > 5 else 'Medium' if len(macro_relationships) > 2 else 'Low'}
- Sentiment Impact: {'Significant' if len(sentiment_relationships) > 3 else 'Moderate' if len(sentiment_relationships) > 1 else 'Minimal'}
""")
        
        return "\n".join(insights)
    
    def _generate_portfolio_recommendations(self, predictions: Dict, portfolio_data: Dict, current_prices: Dict) -> str:
        """Generate portfolio recommendations"""
        
        recommendations = ["PORTFOLIO RECOMMENDATIONS", "=" * 80]
        
        # Analyze predictions for recommendations
        buy_candidates = []
        sell_candidates = []
        hold_candidates = []
        
        for symbol, pred_data in predictions.items():
            if pred_data and 'predicted_change' in pred_data:
                change = pred_data['predicted_change']
                if change > 5:
                    buy_candidates.append((symbol, change))
                elif change < -5:
                    sell_candidates.append((symbol, change))
                else:
                    hold_candidates.append((symbol, change))
        
        recommendations.append(f"""
POSITION RECOMMENDATIONS:

STRONG BUY CANDIDATES:
""")
        
        for symbol, change in sorted(buy_candidates, key=lambda x: x[1], reverse=True):
            recommendations.append(f"- {symbol.upper()}: +{change:.1f}% expected (Current: ${current_prices.get(symbol, 0):,.2f})")
        
        recommendations.append(f"""

STRONG SELL CANDIDATES:
""")
        
        for symbol, change in sorted(sell_candidates, key=lambda x: x[1]):
            recommendations.append(f"- {symbol.upper()}: {change:.1f}% expected (Current: ${current_prices.get(symbol, 0):,.2f})")
        
        recommendations.append(f"""

HOLD POSITIONS:
""")
        
        for symbol, change in hold_candidates:
            recommendations.append(f"- {symbol.upper()}: {change:+.1f}% expected (Current: ${current_prices.get(symbol, 0):,.2f})")
        
        # Portfolio allocation recommendations
        current_allocation = portfolio_data.get('allocation', {})
        recommendations.append(f"""

ALLOCATION STRATEGY:
- Current Portfolio: {len(current_allocation)} assets
- Recommended Rebalancing: {'Yes' if len(buy_candidates) > 2 or len(sell_candidates) > 2 else 'No'}
- Target Allocation: {'Growth-focused' if len(buy_candidates) > len(sell_candidates) else 'Value-focused' if len(sell_candidates) > len(buy_candidates) else 'Balanced'}

RISK MANAGEMENT:
- Stop Loss: 15% portfolio level
- Take Profit: 25% portfolio level
- Rebalancing: {'Weekly' if len(buy_candidates) + len(sell_candidates) > 4 else 'Monthly'}
""")
        
        return "\n".join(recommendations)
    
    def _generate_performance_metrics(self, market_data: Dict, predictions: Dict, portfolio_data: Dict) -> str:
        """Generate performance metrics section"""
        
        metrics = ["PERFORMANCE METRICS & PROJECTIONS", "=" * 80]
        
        # Calculate portfolio metrics
        portfolio_return = portfolio_data.get('expected_return', 0) * 100
        portfolio_vol = portfolio_data.get('expected_volatility', 0) * 100
        sharpe_ratio = portfolio_data.get('sharpe_ratio', 0)
        
        # Calculate prediction accuracy metrics
        total_predictions = len(predictions)
        accurate_predictions = sum(1 for p in predictions.values() if p and abs(p.get('predicted_change', 0)) > 2)
        avg_confidence = np.mean([p.get('model_accuracy', {}).get('mae', 0) for p in predictions.values() if p])
        
        metrics.append(f"""
PORTFOLIO PERFORMANCE:
- Expected Annual Return: {portfolio_return:.2f}%
- Expected Volatility: {portfolio_vol:.2f}%
- Sharpe Ratio: {sharpe_ratio:.2f}
- Risk-Adjusted Performance: {'EXCELLENT' if sharpe_ratio > 2 else 'GOOD' if sharpe_ratio > 1 else 'POOR'}

PREDICTION ACCURACY:
- Total Predictions: {total_predictions}
- High-Confidence Predictions: {accurate_predictions}
- Average Model Accuracy: {avg_confidence:.4f}
- Prediction Reliability: {'HIGH' if avg_confidence < 0.1 else 'MEDIUM' if avg_confidence < 0.2 else 'LOW'}

MARKET COVERAGE:
- Assets Analyzed: {len(market_data)}
- Data Points: {sum(len(df) for df in market_data.values()):,}
- Time Horizon: 30 days
- Update Frequency: Hourly
""")
        
        return "\n".join(metrics)
    
    def _generate_footer(self) -> str:
        """Generate report footer"""
        return f"""
================================================================================
DISCLAIMER: This report is for informational purposes only and does not constitute
investment advice. Past performance does not guarantee future results. Please
consult with a qualified financial advisor before making investment decisions.

Report Generated by: AI-Powered Crypto Trading System
Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
================================================================================
"""
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1] if not rsi.empty else 50
    
    def _calculate_macd(self, prices: pd.Series) -> float:
        """Calculate MACD"""
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd = ema_12 - ema_26
        return macd.iloc[-1] if not macd.empty else 0
    
    def _calculate_bollinger_position(self, prices: pd.Series, period: int = 20) -> float:
        """Calculate Bollinger Bands position"""
        sma = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper = sma + (std * 2)
        lower = sma - (std * 2)
        current = prices.iloc[-1]
        return (current - lower.iloc[-1]) / (upper.iloc[-1] - lower.iloc[-1]) if not upper.empty else 0.5







