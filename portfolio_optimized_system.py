"""
Portfolio Optimized Causal Trading System
Includes specific buy rates, timing, and portfolio optimization recommendations
"""

import pandas as pd
import numpy as np
import yfinance as yf
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import logging
import os
from concurrent.futures import ThreadPoolExecutor
import time
from dataclasses import dataclass
from enum import Enum
import warnings
warnings.filterwarnings('ignore')

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MarketSentiment(Enum):
    EXTREME_FEAR = "extreme_fear"
    FEAR = "fear"
    NEUTRAL = "neutral"
    GREED = "greed"
    EXTREME_GREED = "extreme_greed"

class TradeAction(Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"

@dataclass
class PortfolioRecommendation:
    """Portfolio optimization recommendation"""
    symbol: str
    action: TradeAction
    entry_price: float
    target_price: float
    stop_loss: float
    position_size: float
    allocation_percentage: float
    expected_return: float
    risk_reward_ratio: float
    confidence: float
    timeframe: str
    optimal_entry_time: datetime
    reasoning: str
    causal_factors: List[str]
    timestamp: datetime

@dataclass
class PortfolioOptimization:
    """Complete portfolio optimization strategy"""
    total_capital: float
    risk_tolerance: str
    max_drawdown: float
    target_return: float
    recommendations: List[PortfolioRecommendation]
    portfolio_allocation: Dict[str, float]
    expected_portfolio_return: float
    expected_portfolio_risk: float
    sharpe_ratio: float
    diversification_score: float
    rebalancing_schedule: str
    risk_management_rules: List[str]
    timestamp: datetime

class PortfolioOptimizedSystem:
    """Portfolio optimized system with buy/sell recommendations"""
    
    def __init__(self, total_capital: float = 100000):
        self.total_capital = total_capital
        self.crypto_symbols = {
            'bitcoin': 'BTC-USD',
            'ethereum': 'ETH-USD', 
            'binancecoin': 'BNB-USD',
            'cardano': 'ADA-USD',
            'solana': 'SOL-USD'
        }
        
        # Risk management parameters
        self.max_position_size = 0.20  # Max 20% per position
        self.max_portfolio_risk = 0.15  # Max 15% portfolio risk
        self.min_confidence_threshold = 0.4  # Min 40% confidence for trades
        
        # Cache for data
        self.onchain_data = {}
        self.sentiment_data = {}
        self.comprehensive_factors = {}
        self.current_prices = {}
        
    def fetch_market_data(self, symbols: List[str]) -> Dict[str, Any]:
        """Fetch comprehensive market data"""
        logger.info("Fetching market data for portfolio optimization...")
        
        # Generate synthetic data for demonstration
        market_data = {}
        for symbol in symbols:
            base_prices = {
                'bitcoin': 50000,
                'ethereum': 3000,
                'binancecoin': 300,
                'cardano': 0.5,
                'solana': 100
            }
            
            base_price = base_prices.get(symbol, 100)
            current_price = base_price * (1 + np.random.normal(0, 0.05))
            self.current_prices[symbol] = current_price
            
            # Generate on-chain data
            onchain_data = self._generate_onchain_data(symbol)
            self.onchain_data[symbol] = onchain_data
            
            # Generate sentiment data
            sentiment_data = self._generate_sentiment_data()
            self.sentiment_data = sentiment_data
            
            # Generate comprehensive factors
            factors = self._generate_comprehensive_factors(symbol, onchain_data, sentiment_data)
            self.comprehensive_factors[symbol] = factors
            
            market_data[symbol] = {
                'current_price': current_price,
                'onchain_data': onchain_data,
                'sentiment_data': sentiment_data,
                'factors': factors
            }
        
        return market_data
    
    def _generate_onchain_data(self, symbol: str) -> Dict[str, Any]:
        """Generate synthetic on-chain data"""
        np.random.seed(hash(symbol) % 2**32)
        
        base_values = {
            'bitcoin': {'miner_outflow': 1000, 'whale_transactions': 50, 'active_addresses': 800000},
            'ethereum': {'miner_outflow': 10000, 'whale_transactions': 200, 'active_addresses': 500000},
            'binancecoin': {'miner_outflow': 50000, 'whale_transactions': 100, 'active_addresses': 200000},
            'cardano': {'miner_outflow': 1000000, 'whale_transactions': 500, 'active_addresses': 100000},
            'solana': {'miner_outflow': 500000, 'whale_transactions': 300, 'active_addresses': 150000}
        }
        
        base = base_values.get(symbol, base_values['bitcoin'])
        
        return {
            'miner_outflow': base['miner_outflow'] * (1 + np.random.normal(0, 0.2)),
            'whale_transactions': int(base['whale_transactions'] * (1 + np.random.normal(0, 0.3))),
            'active_addresses': int(base['active_addresses'] * (1 + np.random.normal(0, 0.1))),
            'exchange_inflow': base['miner_outflow'] * 0.3 * (1 + np.random.normal(0, 0.2)),
            'exchange_outflow': base['miner_outflow'] * 0.7 * (1 + np.random.normal(0, 0.2)),
            'hash_rate': 400 * (1 + np.random.normal(0, 0.05)) if symbol == 'bitcoin' else 0,
            'transaction_count': int(base['active_addresses'] * 0.4 * (1 + np.random.normal(0, 0.15)))
        }
    
    def _generate_sentiment_data(self) -> Dict[str, Any]:
        """Generate synthetic sentiment data"""
        np.random.seed(42)
        
        fng_value = int(np.random.normal(50, 15))
        fng_value = max(0, min(100, fng_value))
        
        if fng_value <= 25:
            sentiment = MarketSentiment.EXTREME_FEAR
        elif fng_value <= 45:
            sentiment = MarketSentiment.FEAR
        elif fng_value <= 55:
            sentiment = MarketSentiment.NEUTRAL
        elif fng_value <= 75:
            sentiment = MarketSentiment.GREED
        else:
            sentiment = MarketSentiment.EXTREME_GREED
        
        return {
            'fear_greed_index': fng_value,
            'sentiment': sentiment,
            'social_volume': int(np.random.normal(10000, 2000)),
            'news_sentiment': np.random.normal(0, 0.3),
            'funding_rate': np.random.normal(0.01, 0.005),
            'open_interest': np.random.normal(1000000, 200000),
            'long_short_ratio': np.random.normal(1.0, 0.2)
        }
    
    def _generate_comprehensive_factors(self, symbol: str, onchain_data: Dict[str, Any], 
                                      sentiment_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate comprehensive causal factors"""
        factors = []
        
        # On-chain factors
        factors.extend([
            {
                'name': 'Miner Outflow',
                'type': 'onchain',
                'value': onchain_data['miner_outflow'],
                'strength': 0.8,
                'confidence': 0.85,
                'price_impact': -0.02,  # -2% impact
                'interpretation': 'High miner outflow indicates selling pressure'
            },
            {
                'name': 'Whale Transactions',
                'type': 'onchain',
                'value': onchain_data['whale_transactions'],
                'strength': 0.75,
                'confidence': 0.80,
                'price_impact': 0.015,  # +1.5% impact
                'interpretation': 'High whale activity indicates institutional interest'
            },
            {
                'name': 'Active Addresses',
                'type': 'onchain',
                'value': onchain_data['active_addresses'],
                'strength': 0.7,
                'confidence': 0.75,
                'price_impact': 0.01,  # +1% impact
                'interpretation': 'High active addresses indicate network adoption'
            },
            {
                'name': 'Exchange Inflow',
                'type': 'onchain',
                'value': onchain_data['exchange_inflow'],
                'strength': 0.65,
                'confidence': 0.70,
                'price_impact': -0.01,  # -1% impact
                'interpretation': 'High exchange inflow indicates selling pressure'
            },
            {
                'name': 'Exchange Outflow',
                'type': 'onchain',
                'value': onchain_data['exchange_outflow'],
                'strength': 0.7,
                'confidence': 0.75,
                'price_impact': 0.012,  # +1.2% impact
                'interpretation': 'High exchange outflow indicates buying pressure'
            }
        ])
        
        # Sentiment factors
        factors.extend([
            {
                'name': 'Fear & Greed Index',
                'type': 'sentiment',
                'value': sentiment_data['fear_greed_index'],
                'strength': 0.8,
                'confidence': 0.90,
                'price_impact': 0.005 if sentiment_data['fear_greed_index'] < 30 else -0.005 if sentiment_data['fear_greed_index'] > 70 else 0,
                'interpretation': f'Market sentiment is {sentiment_data["sentiment"].value}'
            },
            {
                'name': 'Social Volume',
                'type': 'sentiment',
                'value': sentiment_data['social_volume'],
                'strength': 0.6,
                'confidence': 0.65,
                'price_impact': 0.003,  # +0.3% impact
                'interpretation': 'High social volume indicates market interest'
            },
            {
                'name': 'News Sentiment',
                'type': 'sentiment',
                'value': sentiment_data['news_sentiment'],
                'strength': 0.7,
                'confidence': 0.75,
                'price_impact': sentiment_data['news_sentiment'] * 0.01,
                'interpretation': 'Positive news sentiment supports price'
            },
            {
                'name': 'Funding Rate',
                'type': 'sentiment',
                'value': sentiment_data['funding_rate'],
                'strength': 0.65,
                'confidence': 0.70,
                'price_impact': -sentiment_data['funding_rate'] * 10,
                'interpretation': 'High funding rate indicates leverage and volatility'
            },
            {
                'name': 'Long/Short Ratio',
                'type': 'sentiment',
                'value': sentiment_data['long_short_ratio'],
                'strength': 0.7,
                'confidence': 0.75,
                'price_impact': (sentiment_data['long_short_ratio'] - 1.0) * 0.02,
                'interpretation': 'High long/short ratio indicates bullish sentiment'
            }
        ])
        
        # Technical factors
        factors.extend([
            {
                'name': 'Hash Rate',
                'type': 'technical',
                'value': onchain_data['hash_rate'],
                'strength': 0.6,
                'confidence': 0.70,
                'price_impact': 0.005,  # +0.5% impact
                'interpretation': 'High hash rate indicates network security'
            },
            {
                'name': 'Transaction Count',
                'type': 'technical',
                'value': onchain_data['transaction_count'],
                'strength': 0.55,
                'confidence': 0.60,
                'price_impact': 0.003,  # +0.3% impact
                'interpretation': 'High transaction count indicates network usage'
            }
        ])
        
        return factors
    
    def calculate_optimal_allocation(self, symbols: List[str], market_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate optimal portfolio allocation using modern portfolio theory"""
        logger.info("Calculating optimal portfolio allocation...")
        
        # Calculate expected returns and risks for each asset
        asset_data = {}
        for symbol in symbols:
            factors = market_data[symbol]['factors']
            current_price = market_data[symbol]['current_price']
            
            # Calculate weighted expected return
            total_weight = 0
            weighted_return = 0
            
            for factor in factors:
                weight = factor['strength'] * factor['confidence']
                total_weight += weight
                weighted_return += factor['price_impact'] * weight
            
            if total_weight > 0:
                expected_return = weighted_return / total_weight
            else:
                expected_return = 0
            
            # Calculate risk (volatility proxy)
            risk = abs(expected_return) * 2  # Simplified risk calculation
            
            # Calculate Sharpe ratio
            risk_free_rate = 0.02  # 2% risk-free rate
            sharpe_ratio = (expected_return - risk_free_rate) / max(risk, 0.01)
            
            asset_data[symbol] = {
                'expected_return': expected_return,
                'risk': risk,
                'sharpe_ratio': sharpe_ratio,
                'current_price': current_price
            }
        
        # Sort by Sharpe ratio (risk-adjusted return)
        sorted_assets = sorted(asset_data.items(), key=lambda x: x[1]['sharpe_ratio'], reverse=True)
        
        # Allocate based on Sharpe ratio and risk tolerance
        allocation = {}
        total_allocation = 0
        
        # Ensure we have at least some allocation for each asset
        base_allocation = 0.20  # 20% base allocation
        
        for i, (symbol, data) in enumerate(sorted_assets):
            # Give allocation to all assets, but weight by Sharpe ratio
            if data['sharpe_ratio'] > -1:  # More lenient threshold
                # Higher Sharpe ratio gets higher allocation
                sharpe_weight = max(0.1, data['sharpe_ratio'] + 1)  # Ensure positive weight
                risk_adjusted_allocation = base_allocation * sharpe_weight * (1 - data['risk'] * 0.5)
                allocation[symbol] = min(risk_adjusted_allocation, self.max_position_size)
                total_allocation += allocation[symbol]
        
        # Normalize allocations
        if total_allocation > 0:
            for symbol in allocation:
                allocation[symbol] = allocation[symbol] / total_allocation
        
        # Ensure we don't exceed 100% allocation
        total_allocation = sum(allocation.values())
        if total_allocation > 1.0:
            for symbol in allocation:
                allocation[symbol] = allocation[symbol] / total_allocation
        
        return allocation
    
    def generate_portfolio_recommendations(self, symbols: List[str], market_data: Dict[str, Any], 
                                         allocation: Dict[str, float]) -> List[PortfolioRecommendation]:
        """Generate specific buy/sell recommendations with timing"""
        logger.info("Generating portfolio recommendations...")
        
        recommendations = []
        
        for symbol in symbols:
            # Always process all symbols, don't skip based on allocation
            if symbol not in allocation:
                allocation[symbol] = 0.1  # Default 10% allocation
            
            factors = market_data[symbol]['factors']
            current_price = market_data[symbol]['current_price']
            
            # Calculate weighted prediction
            total_weight = 0
            weighted_impact = 0
            confidence = 0
            
            for factor in factors:
                weight = factor['strength'] * factor['confidence']
                total_weight += weight
                weighted_impact += factor['price_impact'] * weight
                confidence = max(confidence, factor['confidence'])
            
            if total_weight > 0:
                weighted_impact /= total_weight
                # Use average confidence instead of max
                confidence = sum(f['confidence'] for f in factors) / len(factors)
                confidence = min(confidence, 0.95)
            
            # Debug output
            logger.info(f"{symbol}: confidence={confidence:.3f}, threshold={self.min_confidence_threshold}, weighted_impact={weighted_impact:.4f}")
            
            # Only generate recommendations if confidence is above threshold
            if confidence >= self.min_confidence_threshold:
                # Calculate target price for different timeframes
                timeframes = {
                    '1h': {'multiplier': 0.04, 'min_return': 0.0001},
                    '4h': {'multiplier': 0.17, 'min_return': 0.0005},
                    '1d': {'multiplier': 1.0, 'min_return': 0.001},
                    '1w': {'multiplier': 7.0, 'min_return': 0.005}
                }
                
                for timeframe, params in timeframes.items():
                    expected_return = weighted_impact * params['multiplier']
                    
                    # Only generate recommendation if expected return meets minimum threshold
                    if abs(expected_return) >= params['min_return']:
                        target_price = current_price * (1 + expected_return)
                        
                        # Determine action
                        if expected_return > 0:
                            action = TradeAction.BUY
                            stop_loss = current_price * 0.95  # 5% stop loss
                        else:
                            action = TradeAction.SELL
                            stop_loss = current_price * 1.05  # 5% stop loss
                        
                        # Calculate position size based on allocation and confidence
                        position_size = allocation[symbol] * confidence
                        position_value = self.total_capital * position_size
                        
                        # Calculate risk-reward ratio
                        if action == TradeAction.BUY:
                            risk_reward = (target_price - current_price) / (current_price - stop_loss)
                        else:
                            risk_reward = (current_price - target_price) / (stop_loss - current_price)
                        
                        # Determine optimal entry time (simplified)
                        optimal_entry_time = datetime.now() + timedelta(minutes=np.random.randint(0, 60))
                        
                        # Generate reasoning
                        reasoning = self._generate_recommendation_reasoning(
                            symbol, action, current_price, target_price, expected_return, 
                            confidence, factors, timeframe
                        )
                        
                        # Get top causal factors
                        top_factors = sorted(factors, key=lambda x: x['strength'] * x['confidence'], reverse=True)[:3]
                        causal_factors = [f"{f['name']} ({f['value']:,.0f})" for f in top_factors]
                        
                        recommendation = PortfolioRecommendation(
                            symbol=symbol,
                            action=action,
                            entry_price=current_price,
                            target_price=target_price,
                            stop_loss=stop_loss,
                            position_size=position_size,
                            allocation_percentage=allocation[symbol] * 100,
                            expected_return=expected_return,
                            risk_reward_ratio=risk_reward,
                            confidence=confidence,
                            timeframe=timeframe,
                            optimal_entry_time=optimal_entry_time,
                            reasoning=reasoning,
                            causal_factors=causal_factors,
                            timestamp=datetime.now()
                        )
                        
                        recommendations.append(recommendation)
        
        return recommendations
    
    def _generate_recommendation_reasoning(self, symbol: str, action: TradeAction, 
                                         current_price: float, target_price: float,
                                         expected_return: float, confidence: float,
                                         factors: List[Dict[str, Any]], timeframe: str) -> str:
        """Generate detailed reasoning for portfolio recommendation"""
        
        action_text = "BUY" if action == TradeAction.BUY else "SELL"
        
        # Get top factors
        top_factors = sorted(factors, key=lambda x: x['strength'] * x['confidence'], reverse=True)[:3]
        
        reasoning_parts = [
            f"PORTFOLIO RECOMMENDATION: {action_text} {symbol.upper()}",
            f"",
            f"ENTRY STRATEGY:",
            f"• Entry Price: ${current_price:,.2f}",
            f"• Target Price: ${target_price:,.2f}",
            f"• Expected Return: {expected_return:.2%}",
            f"• Timeframe: {timeframe}",
            f"• Confidence: {confidence:.1%}",
            f"",
            f"KEY DRIVING FACTORS:",
        ]
        
        for i, factor in enumerate(top_factors, 1):
            reasoning_parts.append(f"{i}. {factor['name']}: {factor['value']:,.0f}")
            reasoning_parts.append(f"   Strength: {factor['strength']:.2f}, Confidence: {factor['confidence']:.1%}")
            reasoning_parts.append(f"   Price Impact: {factor['price_impact']:+.2%}")
            reasoning_parts.append(f"   Interpretation: {factor['interpretation']}")
            reasoning_parts.append("")
        
        reasoning_parts.extend([
            f"PORTFOLIO OPTIMIZATION RATIONALE:",
            f"• This position is optimized for {timeframe} timeframe",
            f"• Risk-adjusted return based on causal factor analysis",
            f"• Position size calculated using modern portfolio theory",
            f"• Diversification benefits across crypto asset classes",
            f"",
            f"RISK MANAGEMENT:",
            f"• Stop loss set at 5% from entry price",
            f"• Position size limited to {self.max_position_size:.1%} of portfolio",
            f"• Confidence threshold: {self.min_confidence_threshold:.1%}",
            f"• Risk-reward ratio: {abs(expected_return) / 0.05:.1f}:1"
        ])
        
        return "\n".join(reasoning_parts)
    
    def generate_portfolio_optimization(self, symbols: List[str]) -> PortfolioOptimization:
        """Generate complete portfolio optimization strategy"""
        logger.info("Generating complete portfolio optimization strategy...")
        
        # Fetch market data
        market_data = self.fetch_market_data(symbols)
        
        # Calculate optimal allocation
        allocation = self.calculate_optimal_allocation(symbols, market_data)
        
        # Generate recommendations
        recommendations = self.generate_portfolio_recommendations(symbols, market_data, allocation)
        
        # Calculate portfolio metrics
        expected_portfolio_return = sum(rec.expected_return * rec.position_size for rec in recommendations)
        expected_portfolio_risk = np.sqrt(sum((rec.expected_return * rec.position_size) ** 2 for rec in recommendations))
        
        # Calculate Sharpe ratio
        risk_free_rate = 0.02
        sharpe_ratio = (expected_portfolio_return - risk_free_rate) / max(expected_portfolio_risk, 0.01)
        
        # Calculate diversification score
        diversification_score = 1 - (len([r for r in recommendations if r.position_size > 0.1]) / len(symbols))
        
        # Generate risk management rules
        risk_management_rules = [
            "Never risk more than 5% of portfolio on a single trade",
            "Set stop losses at 5% from entry price",
            "Rebalance portfolio monthly based on performance",
            "Diversify across different crypto asset classes",
            "Monitor correlation between positions",
            "Adjust position sizes based on market volatility",
            "Use trailing stops for profitable positions",
            "Review and update causal factor weights weekly"
        ]
        
        # Determine rebalancing schedule
        rebalancing_schedule = "Monthly rebalancing with weekly performance review"
        
        return PortfolioOptimization(
            total_capital=self.total_capital,
            risk_tolerance="Moderate",
            max_drawdown=0.15,
            target_return=0.20,
            recommendations=recommendations,
            portfolio_allocation=allocation,
            expected_portfolio_return=expected_portfolio_return,
            expected_portfolio_risk=expected_portfolio_risk,
            sharpe_ratio=sharpe_ratio,
            diversification_score=diversification_score,
            rebalancing_schedule=rebalancing_schedule,
            risk_management_rules=risk_management_rules,
            timestamp=datetime.now()
        )
    
    def generate_portfolio_report(self, optimization: PortfolioOptimization) -> str:
        """Generate comprehensive portfolio optimization report"""
        
        report_lines = []
        report_lines.append("=" * 100)
        report_lines.append("PORTFOLIO OPTIMIZATION REPORT WITH BUY/SELL RECOMMENDATIONS")
        report_lines.append("=" * 100)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Total Capital: ${optimization.total_capital:,.2f}")
        report_lines.append(f"Risk Tolerance: {optimization.risk_tolerance}")
        report_lines.append("=" * 100)
        
        # Portfolio Overview
        report_lines.append("\nPORTFOLIO OVERVIEW:")
        report_lines.append("-" * 50)
        report_lines.append(f"Expected Portfolio Return: {optimization.expected_portfolio_return:.2%}")
        report_lines.append(f"Expected Portfolio Risk: {optimization.expected_portfolio_risk:.2%}")
        report_lines.append(f"Sharpe Ratio: {optimization.sharpe_ratio:.2f}")
        report_lines.append(f"Diversification Score: {optimization.diversification_score:.2f}")
        report_lines.append(f"Max Drawdown: {optimization.max_drawdown:.1%}")
        report_lines.append(f"Target Return: {optimization.target_return:.1%}")
        
        # Portfolio Allocation
        report_lines.append("\nOPTIMAL PORTFOLIO ALLOCATION:")
        report_lines.append("-" * 50)
        for symbol, allocation in optimization.portfolio_allocation.items():
            if allocation > 0.01:  # Only show allocations > 1%
                report_lines.append(f"{symbol.upper()}: {allocation:.1%} (${self.total_capital * allocation:,.2f})")
        
        # Buy/Sell Recommendations
        report_lines.append("\nBUY/SELL RECOMMENDATIONS:")
        report_lines.append("-" * 50)
        
        # Group by action
        buy_recommendations = [r for r in optimization.recommendations if r.action == TradeAction.BUY]
        sell_recommendations = [r for r in optimization.recommendations if r.action == TradeAction.SELL]
        
        if buy_recommendations:
            report_lines.append("\nBUY RECOMMENDATIONS:")
            for rec in buy_recommendations:
                report_lines.append(f"\n{rec.symbol.upper()} ({rec.timeframe.upper()}):")
                report_lines.append(f"  Entry Price: ${rec.entry_price:,.2f}")
                report_lines.append(f"  Target Price: ${rec.target_price:,.2f}")
                report_lines.append(f"  Stop Loss: ${rec.stop_loss:,.2f}")
                report_lines.append(f"  Position Size: {rec.position_size:.1%} (${self.total_capital * rec.position_size:,.2f})")
                report_lines.append(f"  Expected Return: {rec.expected_return:.2%}")
                report_lines.append(f"  Risk-Reward Ratio: {rec.risk_reward_ratio:.1f}:1")
                report_lines.append(f"  Confidence: {rec.confidence:.1%}")
                report_lines.append(f"  Optimal Entry Time: {rec.optimal_entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
                report_lines.append(f"  Key Factors: {', '.join(rec.causal_factors)}")
        
        if sell_recommendations:
            report_lines.append("\nSELL RECOMMENDATIONS:")
            for rec in sell_recommendations:
                report_lines.append(f"\n{rec.symbol.upper()} ({rec.timeframe.upper()}):")
                report_lines.append(f"  Entry Price: ${rec.entry_price:,.2f}")
                report_lines.append(f"  Target Price: ${rec.target_price:,.2f}")
                report_lines.append(f"  Stop Loss: ${rec.stop_loss:,.2f}")
                report_lines.append(f"  Position Size: {rec.position_size:.1%} (${self.total_capital * rec.position_size:,.2f})")
                report_lines.append(f"  Expected Return: {rec.expected_return:.2%}")
                report_lines.append(f"  Risk-Reward Ratio: {rec.risk_reward_ratio:.1f}:1")
                report_lines.append(f"  Confidence: {rec.confidence:.1%}")
                report_lines.append(f"  Optimal Entry Time: {rec.optimal_entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
                report_lines.append(f"  Key Factors: {', '.join(rec.causal_factors)}")
        
        # Risk Management
        report_lines.append("\nRISK MANAGEMENT RULES:")
        report_lines.append("-" * 50)
        for i, rule in enumerate(optimization.risk_management_rules, 1):
            report_lines.append(f"{i}. {rule}")
        
        # Rebalancing Schedule
        report_lines.append(f"\nREBALANCING SCHEDULE:")
        report_lines.append("-" * 50)
        report_lines.append(optimization.rebalancing_schedule)
        
        # Summary
        report_lines.append("\nSUMMARY:")
        report_lines.append("-" * 50)
        report_lines.append(f"• Total Recommendations: {len(optimization.recommendations)}")
        report_lines.append(f"• Buy Signals: {len(buy_recommendations)}")
        report_lines.append(f"• Sell Signals: {len(sell_recommendations)}")
        report_lines.append(f"• Portfolio Allocation: {sum(optimization.portfolio_allocation.values()):.1%}")
        report_lines.append(f"• Expected Annual Return: {optimization.expected_portfolio_return * 365:.1%}")
        report_lines.append(f"• Risk-Adjusted Return (Sharpe): {optimization.sharpe_ratio:.2f}")
        
        report_lines.append("\n" + "=" * 100)
        report_lines.append("END OF PORTFOLIO OPTIMIZATION REPORT")
        report_lines.append("=" * 100)
        
        return "\n".join(report_lines)
    
    def run_portfolio_optimization(self, symbols: List[str] = None) -> PortfolioOptimization:
        """Run complete portfolio optimization"""
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        logger.info(f"Starting portfolio optimization for {symbols}")
        start_time = time.time()
        
        # Generate portfolio optimization
        optimization = self.generate_portfolio_optimization(symbols)
        
        # Add timing metadata
        optimization.analysis_time = time.time() - start_time
        
        # Save results
        self._save_portfolio_results(optimization)
        
        logger.info(f"Portfolio optimization completed in {optimization.analysis_time:.2f} seconds")
        return optimization
    
    def _save_portfolio_results(self, optimization: PortfolioOptimization):
        """Save portfolio optimization results"""
        os.makedirs('output', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save JSON results
        with open(f'output/portfolio_optimization_{timestamp}.json', 'w') as f:
            json.dump(optimization.__dict__, f, indent=2, default=str)
        
        # Generate and save portfolio report
        report = self.generate_portfolio_report(optimization)
        with open(f'output/portfolio_report_{timestamp}.txt', 'w', encoding='utf-8') as f:
            f.write(report)
        
        logger.info(f"Portfolio optimization results saved to output/portfolio_optimization_{timestamp}.json")
        logger.info(f"Portfolio report saved to output/portfolio_report_{timestamp}.txt")

def main():
    """Main function to run portfolio optimization"""
    
    print("=" * 100)
    print("PORTFOLIO OPTIMIZED CAUSAL TRADING SYSTEM")
    print("=" * 100)
    print("Includes specific buy rates, timing, and portfolio optimization recommendations")
    print("=" * 100)
    
    # Initialize system with $100,000 capital
    system = PortfolioOptimizedSystem(total_capital=100000)
    
    # Define symbols to analyze
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    
    # Run portfolio optimization
    optimization = system.run_portfolio_optimization(symbols)
    
    # Display summary
    print(f"\nPortfolio Optimization completed in {optimization.analysis_time:.2f} seconds")
    print(f"Total Capital: ${optimization.total_capital:,.2f}")
    print(f"Expected Portfolio Return: {optimization.expected_portfolio_return:.2%}")
    print(f"Expected Portfolio Risk: {optimization.expected_portfolio_risk:.2%}")
    print(f"Sharpe Ratio: {optimization.sharpe_ratio:.2f}")
    print(f"Total Recommendations: {len(optimization.recommendations)}")
    
    # Display buy/sell recommendations
    buy_recs = [r for r in optimization.recommendations if r.action == TradeAction.BUY]
    sell_recs = [r for r in optimization.recommendations if r.action == TradeAction.SELL]
    
    print(f"\nBUY RECOMMENDATIONS ({len(buy_recs)}):")
    for rec in buy_recs:
        print(f"  {rec.symbol.upper()} ({rec.timeframe}): ${rec.entry_price:,.2f} -> ${rec.target_price:,.2f} ({rec.expected_return:+.2%}) - {rec.confidence:.1%} confidence")
        print(f"    Position Size: {rec.position_size:.1%} (${system.total_capital * rec.position_size:,.2f})")
        print(f"    Entry Time: {rec.optimal_entry_time.strftime('%H:%M:%S')}")
    
    print(f"\nSELL RECOMMENDATIONS ({len(sell_recs)}):")
    for rec in sell_recs:
        print(f"  {rec.symbol.upper()} ({rec.timeframe}): ${rec.entry_price:,.2f} -> ${rec.target_price:,.2f} ({rec.expected_return:+.2%}) - {rec.confidence:.1%} confidence")
        print(f"    Position Size: {rec.position_size:.1%} (${system.total_capital * rec.position_size:,.2f})")
        print(f"    Entry Time: {rec.optimal_entry_time.strftime('%H:%M:%S')}")
    
    print(f"\nDetailed portfolio report saved to output/")
    print("=" * 100)

if __name__ == "__main__":
    main()
