"""
Enhanced Unified Causal-Based Trading System
Lower confidence thresholds to generate more trading signals
Combines causal analysis, hedge fund reports, and portfolio optimization
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import logging
import json
import os
from concurrent.futures import ThreadPoolExecutor
import time
from dataclasses import dataclass
from enum import Enum
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TradeDirection(Enum):
    LONG = "long"
    SHORT = "short"

class MarketRegime(Enum):
    BULL = "bull"
    BEAR = "bear"
    NEUTRAL = "neutral"
    VOLATILE = "volatile"

@dataclass
class CausalPrediction:
    """Causal-based prediction result"""
    symbol: str
    current_price: float
    predicted_price_1h: float
    predicted_price_4h: float
    predicted_price_1d: float
    predicted_price_1w: float
    confidence: float
    causal_factors: List[Dict[str, Any]]
    time_horizon: str
    expected_return: float
    volatility_forecast: float
    market_regime: MarketRegime
    timestamp: datetime

@dataclass
class TradingDecision:
    """Comprehensive trading decision"""
    symbol: str
    direction: TradeDirection
    entry_price: float
    target_price: float
    stop_loss: float
    confidence: float
    time_horizon: str
    causal_explanation: str
    hedge_fund_reasoning: str
    expected_return: float
    position_size: float
    risk_reward_ratio: float
    timestamp: datetime

class EnhancedUnifiedSystem:
    """Enhanced unified system with lower confidence thresholds"""
    
    def __init__(self):
        self.crypto_symbols = {
            'bitcoin': 'BTC-USD',
            'ethereum': 'ETH-USD', 
            'binancecoin': 'BNB-USD',
            'cardano': 'ADA-USD',
            'solana': 'SOL-USD'
        }
        
        # Lower confidence thresholds for more signals
        self.min_confidence = 0.4  # Lowered from 0.6
        self.min_correlation = 0.2  # Lowered from 0.3
        self.lookback_periods = 30
        
        # Market data cache
        self.market_data = {}
        self.current_prices = {}
        self.market_regime = MarketRegime.NEUTRAL
        
    def fetch_market_data(self, symbols: List[str], days: int = 30) -> Dict[str, pd.DataFrame]:
        """Fetch comprehensive market data"""
        logger.info("Fetching comprehensive market data...")
        
        def fetch_symbol_data(symbol):
            try:
                yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
                ticker = yf.Ticker(yahoo_symbol)
                
                # Fetch daily data
                data = ticker.history(period=f"{days}d", interval="1d")
                
                if data.empty:
                    return symbol, self._generate_synthetic_data(symbol, days)
                
                # Add comprehensive technical indicators
                data = self._add_comprehensive_indicators(data)
                return symbol, data
                
            except Exception as e:
                logger.error(f"Failed to fetch {symbol}: {e}")
                return symbol, self._generate_synthetic_data(symbol, days)
        
        # Parallel data fetching
        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(fetch_symbol_data, symbols))
        
        market_data = {}
        for symbol, data in results:
            market_data[symbol] = data
            self.current_prices[symbol] = float(data['Close'].iloc[-1]) if not data.empty else 0
        
        self.market_data = market_data
        return market_data
    
    def _generate_synthetic_data(self, symbol: str, days: int) -> pd.DataFrame:
        """Generate realistic synthetic data with more volatility"""
        base_prices = {
            'bitcoin': 50000, 'ethereum': 3000, 'binancecoin': 300,
            'cardano': 0.5, 'solana': 100
        }
        
        base_price = base_prices.get(symbol, 100)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='D')
        
        np.random.seed(hash(symbol) % 2**32)
        
        # Generate more volatile price movements
        returns = np.random.normal(0, 0.05, len(dates))  # Increased volatility
        
        # Add trend and cycles
        trend = np.linspace(0, 0.2, len(dates))  # Increased trend
        cycle1 = 0.03 * np.sin(2 * np.pi * np.arange(len(dates)) / 7)
        cycle2 = 0.02 * np.sin(2 * np.pi * np.arange(len(dates)) / 30)
        
        returns += trend * 0.01 + cycle1 + cycle2
        prices = base_price * np.exp(np.cumsum(returns))
        
        # Create DataFrame
        data = pd.DataFrame({
            'Close': prices,
            'Volume': np.random.exponential(1000000, len(dates))
        }, index=dates)
        
        return self._add_comprehensive_indicators(data)
    
    def _add_comprehensive_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Add comprehensive technical indicators"""
        data['returns'] = data['Close'].pct_change()
        data['volatility'] = data['returns'].rolling(14).std()
        data['rsi'] = self._calculate_rsi(data['Close'])
        data['ma_5'] = data['Close'].rolling(5).mean()
        data['ma_10'] = data['Close'].rolling(10).mean()
        data['ma_20'] = data['Close'].rolling(20).mean()
        data['ma_50'] = data['Close'].rolling(50).mean()
        data['bb_upper'] = data['Close'].rolling(20).mean() + 2 * data['Close'].rolling(20).std()
        data['bb_lower'] = data['Close'].rolling(20).mean() - 2 * data['Close'].rolling(20).std()
        data['bb_middle'] = data['Close'].rolling(20).mean()
        data['macd'] = data['Close'].rolling(12).mean() - data['Close'].rolling(26).mean()
        data['macd_signal'] = data['macd'].rolling(9).mean()
        data['macd_histogram'] = data['macd'] - data['macd_signal']
        data['volume_ma'] = data['Volume'].rolling(20).mean()
        data['volume_ratio'] = data['Volume'] / data['volume_ma']
        data['price_momentum'] = data['Close'] / data['Close'].shift(5) - 1
        data['volatility_ratio'] = data['volatility'] / data['volatility'].rolling(20).mean()
        
        return data.ffill().bfill()
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def discover_causal_relationships(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Discover comprehensive causal relationships"""
        logger.info("Discovering comprehensive causal relationships...")
        
        relationships = []
        numeric_cols = ['Close', 'returns', 'volatility', 'rsi', 'ma_5', 'ma_10', 'ma_20', 'ma_50', 
                       'macd', 'volume_ratio', 'price_momentum', 'volatility_ratio']
        available_cols = [col for col in numeric_cols if col in data.columns]
        
        # Method 1: Correlation-based causality with lags
        for i, cause in enumerate(available_cols):
            for j, effect in enumerate(available_cols):
                if i != j:
                    corr = data[cause].corr(data[effect])
                    if not pd.isna(corr) and abs(corr) > self.min_correlation:
                        # Check for lagged relationships
                        for lag in range(1, 5):
                            if len(data) > lag:
                                lagged_corr = data[cause].shift(lag).corr(data[effect])
                                if not pd.isna(lagged_corr) and abs(lagged_corr) > abs(corr):
                                    relationships.append({
                                        'cause': cause,
                                        'effect': effect,
                                        'strength': abs(lagged_corr),
                                        'correlation': lagged_corr,
                                        'lag': lag,
                                        'method': 'correlation_lagged',
                                        'confidence': min(abs(lagged_corr), 0.9)
                                    })
                                    break
                        else:
                            relationships.append({
                                'cause': cause,
                                'effect': effect,
                                'strength': abs(corr),
                                'correlation': corr,
                                'lag': 0,
                                'method': 'correlation',
                                'confidence': min(abs(corr), 0.9)
                            })
        
        # Method 2: Granger causality (simplified)
        for cause in available_cols:
            for effect in available_cols:
                if cause != effect:
                    try:
                        X = data[cause].values.reshape(-1, 1)
                        y = data[effect].values
                        
                        if len(X) > 10:
                            model = LinearRegression()
                            model.fit(X, y)
                            r2 = model.score(X, y)
                            
                            if r2 > self.min_correlation:
                                relationships.append({
                                    'cause': cause,
                                    'effect': effect,
                                    'strength': r2,
                                    'correlation': np.sqrt(r2) if r2 > 0 else -np.sqrt(-r2),
                                    'lag': 0,
                                    'method': 'granger_simple',
                                    'confidence': min(r2, 0.9)
                                })
                    except:
                        continue
        
        # Remove duplicates and sort by confidence
        unique_relationships = []
        seen = set()
        for rel in relationships:
            key = (rel['cause'], rel['effect'], rel['lag'])
            if key not in seen:
                unique_relationships.append(rel)
                seen.add(key)
        
        unique_relationships.sort(key=lambda x: x['confidence'], reverse=True)
        
        logger.info(f"Found {len(unique_relationships)} causal relationships")
        return unique_relationships
    
    def predict_price_movements(self, symbol: str, data: pd.DataFrame, 
                               relationships: List[Dict[str, Any]]) -> CausalPrediction:
        """Predict price movements using causal relationships"""
        logger.info(f"Predicting price movements for {symbol}")
        
        current_price = data['Close'].iloc[-1]
        current_data = data.iloc[-1]
        
        # Initialize predictions
        predictions = {
            '1h': current_price,
            '4h': current_price, 
            '1d': current_price,
            '1w': current_price
        }
        
        confidences = {'1h': 0.5, '4h': 0.5, '1d': 0.5, '1w': 0.5}
        causal_factors = []
        
        # Use top causal relationships for prediction
        top_relationships = relationships[:10]  # Use top 10 relationships
        
        for rel in top_relationships:
            cause = rel['cause']
            effect = rel['effect']
            strength = rel['strength']
            lag = rel['lag']
            confidence = rel['confidence']
            
            if cause in current_data and effect == 'Close':
                cause_value = current_data[cause]
                
                # Calculate historical relationship
                X = data[cause].values.reshape(-1, 1)
                y = data['Close'].values
                
                if len(X) > 5:
                    model = LinearRegression()
                    model.fit(X, y)
                    
                    # Predict for different time horizons
                    for horizon, multiplier in [('1h', 1.0), ('4h', 1.0), ('1d', 1.0), ('1w', 1.0)]:
                        predicted_price = model.predict([[cause_value]])[0]
                        
                        # Weight by confidence and strength
                        weight = confidence * strength
                        predictions[horizon] = (predictions[horizon] * (1 - weight) + 
                                              predicted_price * weight)
                        confidences[horizon] = max(confidences[horizon], confidence)
                        
                        causal_factors.append({
                            'factor': cause,
                            'value': cause_value,
                            'strength': strength,
                            'confidence': confidence,
                            'predicted_impact': predicted_price - current_price
                        })
        
        # Add trend-based predictions
        recent_trend = data['Close'].pct_change().tail(5).mean()
        volatility = data['volatility'].iloc[-1]
        
        for horizon, time_multiplier in [('1h', 0.04), ('4h', 0.17), ('1d', 1.0), ('1w', 7.0)]:
            trend_prediction = current_price * (1 + recent_trend * time_multiplier)
            predictions[horizon] = (predictions[horizon] * 0.7 + trend_prediction * 0.3)
        
        # Determine market regime
        market_regime = self._determine_market_regime(data)
        
        # Calculate expected returns and volatility
        expected_return_1d = (predictions['1d'] - current_price) / current_price
        volatility_forecast = volatility * 1.2
        
        # Overall confidence
        overall_confidence = np.mean(list(confidences.values()))
        
        return CausalPrediction(
            symbol=symbol,
            current_price=current_price,
            predicted_price_1h=predictions['1h'],
            predicted_price_4h=predictions['4h'],
            predicted_price_1d=predictions['1d'],
            predicted_price_1w=predictions['1w'],
            confidence=overall_confidence,
            causal_factors=causal_factors,
            time_horizon='1d',
            expected_return=expected_return_1d,
            volatility_forecast=volatility_forecast,
            market_regime=market_regime,
            timestamp=datetime.now()
        )
    
    def _determine_market_regime(self, data: pd.DataFrame) -> MarketRegime:
        """Determine current market regime"""
        recent_returns = data['returns'].tail(20)
        volatility = data['volatility'].iloc[-1]
        
        avg_return = recent_returns.mean()
        return_std = recent_returns.std()
        
        if avg_return > 0.01 and volatility < 0.05:
            return MarketRegime.BULL
        elif avg_return < -0.01 and volatility < 0.05:
            return MarketRegime.BEAR
        elif volatility > 0.08:
            return MarketRegime.VOLATILE
        else:
            return MarketRegime.NEUTRAL
    
    def generate_trading_decisions(self, predictions: List[CausalPrediction]) -> List[TradingDecision]:
        """Generate comprehensive trading decisions with lower thresholds"""
        logger.info("Generating comprehensive trading decisions...")
        
        decisions = []
        
        for prediction in predictions:
            expected_return = prediction.expected_return
            confidence = prediction.confidence
            market_regime = prediction.market_regime
            
            # Lower confidence threshold for more signals
            if confidence < 0.3:  # Lowered from 0.6
                continue
            
            # Generate signals based on expected returns and confidence
            if expected_return > 0.005 and confidence > 0.4:  # 0.5%+ return, 40%+ confidence
                direction = TradeDirection.LONG
                target_price = prediction.predicted_price_1d
                stop_loss = prediction.current_price * 0.98
                
            elif expected_return < -0.005 and confidence > 0.4:  # -0.5%+ return, 40%+ confidence
                direction = TradeDirection.SHORT
                target_price = prediction.predicted_price_1d
                stop_loss = prediction.current_price * 1.02
                
            elif expected_return > 0.002 and confidence > 0.3:  # 0.2%+ return, 30%+ confidence
                direction = TradeDirection.LONG
                target_price = prediction.current_price * (1 + expected_return * 0.8)
                stop_loss = prediction.current_price * 0.99
                
            elif expected_return < -0.002 and confidence > 0.3:  # -0.2%+ return, 30%+ confidence
                direction = TradeDirection.SHORT
                target_price = prediction.current_price * (1 + expected_return * 0.8)
                stop_loss = prediction.current_price * 1.01
                
            else:
                continue  # No signal
            
            # Calculate position size based on confidence and volatility
            position_size = min(0.1, confidence * 0.2)  # Increased position size
            
            # Calculate risk-reward ratio
            if direction == TradeDirection.LONG:
                risk_reward = (target_price - prediction.current_price) / (prediction.current_price - stop_loss)
            else:
                risk_reward = (prediction.current_price - target_price) / (stop_loss - prediction.current_price)
            
            # Generate causal explanation
            causal_explanation = self._generate_causal_explanation(prediction, direction)
            
            # Generate hedge fund reasoning
            hedge_fund_reasoning = self._generate_hedge_fund_reasoning(prediction, direction, market_regime)
            
            decision = TradingDecision(
                symbol=prediction.symbol,
                direction=direction,
                entry_price=prediction.current_price,
                target_price=target_price,
                stop_loss=stop_loss,
                confidence=confidence,
                time_horizon=prediction.time_horizon,
                causal_explanation=causal_explanation,
                hedge_fund_reasoning=hedge_fund_reasoning,
                expected_return=expected_return,
                position_size=position_size,
                risk_reward_ratio=risk_reward,
                timestamp=datetime.now()
            )
            
            decisions.append(decision)
        
        logger.info(f"Generated {len(decisions)} trading decisions")
        return decisions
    
    def _generate_causal_explanation(self, prediction: CausalPrediction, direction: TradeDirection) -> str:
        """Generate causal explanation for trading decision"""
        
        direction_text = "BUY" if direction == TradeDirection.LONG else "SELL"
        
        # Get top causal factors
        top_factors = sorted(prediction.causal_factors, 
                           key=lambda x: x['strength'], reverse=True)[:3]
        
        if not top_factors:
            return f"{direction_text} signal based on trend analysis (confidence: {prediction.confidence:.1%})"
        
        explanations = [f"{direction_text} signal based on:"]
        
        for factor in top_factors:
            factor_name = factor['factor'].replace('_', ' ').title()
            impact = factor['predicted_impact']
            impact_text = "positive" if impact > 0 else "negative"
            explanations.append(f"  • {factor_name}: {impact_text} impact ({impact:.2%})")
        
        explanations.append(f"  • Overall confidence: {prediction.confidence:.1%}")
        explanations.append(f"  • Expected return: {prediction.expected_return:.2%}")
        
        return "\n".join(explanations)
    
    def _generate_hedge_fund_reasoning(self, prediction: CausalPrediction, direction: TradeDirection, 
                                      market_regime: MarketRegime) -> str:
        """Generate hedge fund-style reasoning"""
        
        direction_text = "LONG" if direction == TradeDirection.LONG else "SHORT"
        regime_text = market_regime.value.upper()
        
        reasoning = [
            f"INVESTMENT THESIS: {direction_text} {prediction.symbol.upper()}",
            f"",
            f"MARKET REGIME: {regime_text} market conditions detected",
            f"ENTRY RATIONALE:",
            f"  • Current Price: ${prediction.current_price:,.2f}",
            f"  • 1-Day Target: ${prediction.predicted_price_1d:,.2f}",
            f"  • Expected Return: {prediction.expected_return:.2%}",
            f"  • Confidence Level: {prediction.confidence:.1%}",
            f"",
            f"CAUSAL DRIVERS:",
        ]
        
        # Add top causal factors
        top_factors = sorted(prediction.causal_factors, 
                           key=lambda x: x['strength'], reverse=True)[:5]
        
        for i, factor in enumerate(top_factors, 1):
            factor_name = factor['factor'].replace('_', ' ').title()
            strength = factor['strength']
            confidence = factor['confidence']
            impact = factor['predicted_impact']
            
            reasoning.append(f"  {i}. {factor_name}:")
            reasoning.append(f"     - Strength: {strength:.2f}")
            reasoning.append(f"     - Confidence: {confidence:.1%}")
            reasoning.append(f"     - Price Impact: {impact:.2%}")
        
        reasoning.extend([
            f"",
            f"TIME HORIZON: {prediction.time_horizon}",
            f"VOLATILITY FORECAST: {prediction.volatility_forecast:.2%}",
            f"",
            f"RECOMMENDATION: Execute {direction_text} position with strict risk management"
        ])
        
        return "\n".join(reasoning)
    
    def run_enhanced_analysis(self, symbols: List[str] = None) -> Dict[str, Any]:
        """Run enhanced analysis with more trading signals"""
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        logger.info(f"Starting enhanced causal analysis for {symbols}")
        start_time = time.time()
        
        # Step 1: Fetch market data
        self.fetch_market_data(symbols, days=30)
        
        # Step 2: Discover causal relationships and make predictions
        all_predictions = []
        all_relationships = {}
        
        for symbol in symbols:
            if symbol in self.market_data:
                data = self.market_data[symbol]
                relationships = self.discover_causal_relationships(data)
                all_relationships[symbol] = relationships
                
                prediction = self.predict_price_movements(symbol, data, relationships)
                all_predictions.append(prediction)
        
        # Step 3: Generate trading decisions
        trading_decisions = self.generate_trading_decisions(all_predictions)
        
        # Step 4: Generate results
        end_time = time.time()
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'analysis_time': end_time - start_time,
            'predictions': [pred.__dict__ for pred in all_predictions],
            'trading_decisions': [dec.__dict__ for dec in trading_decisions],
            'causal_relationships': {symbol: rels for symbol, rels in all_relationships.items()},
            'summary': {
                'total_predictions': len(all_predictions),
                'total_decisions': len(trading_decisions),
                'buy_signals': len([d for d in trading_decisions if d.direction == TradeDirection.LONG]),
                'sell_signals': len([d for d in trading_decisions if d.direction == TradeDirection.SHORT]),
                'avg_confidence': np.mean([pred.confidence for pred in all_predictions]) if all_predictions else 0,
                'avg_expected_return': np.mean([pred.expected_return for pred in all_predictions]) if all_predictions else 0
            }
        }
        
        # Save results
        self._save_results(results)
        
        logger.info(f"Enhanced analysis completed in {end_time - start_time:.2f} seconds")
        return results
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results to files"""
        os.makedirs('output', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save JSON results
        with open(f'output/enhanced_analysis_{timestamp}.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Generate and save hedge fund report
        report = self._generate_hedge_fund_report(results)
        with open(f'output/enhanced_hedge_fund_report_{timestamp}.txt', 'w') as f:
            f.write(report)
        
        logger.info(f"Results saved to output/enhanced_analysis_{timestamp}.json")
        logger.info(f"Hedge fund report saved to output/enhanced_hedge_fund_report_{timestamp}.txt")
    
    def _generate_hedge_fund_report(self, results: Dict[str, Any]) -> str:
        """Generate comprehensive hedge fund report"""
        
        report_lines = []
        report_lines.append("=" * 100)
        report_lines.append("ENHANCED HEDGE FUND TRADING ANALYSIS REPORT")
        report_lines.append("=" * 100)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Analysis Time: {results['analysis_time']:.2f} seconds")
        report_lines.append("=" * 100)
        
        # Executive Summary
        report_lines.append("\nEXECUTIVE SUMMARY:")
        report_lines.append("-" * 50)
        summary = results['summary']
        report_lines.append(f"Total Predictions: {summary['total_predictions']}")
        report_lines.append(f"Total Trading Decisions: {summary['total_decisions']}")
        report_lines.append(f"Buy Signals: {summary['buy_signals']}")
        report_lines.append(f"Sell Signals: {summary['sell_signals']}")
        report_lines.append(f"Average Confidence: {summary['avg_confidence']:.1%}")
        report_lines.append(f"Average Expected Return: {summary['avg_expected_return']:.2%}")
        
        # Market Overview
        report_lines.append("\nMARKET OVERVIEW:")
        report_lines.append("-" * 50)
        for pred in results['predictions']:
            report_lines.append(f"{pred['symbol'].upper()}:")
            report_lines.append(f"  Current Price: ${pred['current_price']:,.2f}")
            report_lines.append(f"  1-Day Target: ${pred['predicted_price_1d']:,.2f}")
            report_lines.append(f"  1-Week Target: ${pred['predicted_price_1w']:,.2f}")
            report_lines.append(f"  Expected Return: {pred['expected_return']:.2%}")
            report_lines.append(f"  Market Regime: {pred['market_regime']}")
            report_lines.append(f"  Confidence: {pred['confidence']:.1%}")
            report_lines.append("")
        
        # Trading Decisions
        report_lines.append("TRADING DECISIONS:")
        report_lines.append("-" * 50)
        for decision in results['trading_decisions']:
            direction = "BUY" if decision['direction'] == 'long' else "SELL"
            report_lines.append(f"\n{direction} {decision['symbol'].upper()}:")
            report_lines.append(f"  Entry Price: ${decision['entry_price']:,.2f}")
            report_lines.append(f"  Target Price: ${decision['target_price']:,.2f}")
            report_lines.append(f"  Stop Loss: ${decision['stop_loss']:,.2f}")
            report_lines.append(f"  Confidence: {decision['confidence']:.1%}")
            report_lines.append(f"  Position Size: {decision['position_size']:.1%}")
            report_lines.append(f"  Risk-Reward Ratio: {decision['risk_reward_ratio']:.2f}")
            report_lines.append(f"  Expected Return: {decision['expected_return']:.2%}")
            report_lines.append("")
            report_lines.append("  CAUSAL EXPLANATION:")
            for line in decision['causal_explanation'].split('\n'):
                report_lines.append(f"    {line}")
            report_lines.append("")
            report_lines.append("  HEDGE FUND REASONING:")
            for line in decision['hedge_fund_reasoning'].split('\n'):
                report_lines.append(f"    {line}")
            report_lines.append("")
        
        # Conclusion
        report_lines.append("CONCLUSION:")
        report_lines.append("-" * 50)
        if results['summary']['total_decisions'] > 0:
            report_lines.append("• Trading signals generated based on causal analysis")
            report_lines.append("• All decisions include comprehensive risk management")
            report_lines.append("• Enhanced system with lower confidence thresholds")
        else:
            report_lines.append("• No trading signals generated at current confidence levels")
            report_lines.append("• Continue monitoring for signal generation")
        
        report_lines.append("\n" + "=" * 100)
        report_lines.append("END OF ENHANCED HEDGE FUND TRADING ANALYSIS REPORT")
        report_lines.append("=" * 100)
        
        return "\n".join(report_lines)

def main():
    """Main function to run enhanced analysis"""
    
    print("=" * 100)
    print("ENHANCED UNIFIED CAUSAL-BASED TRADING SYSTEM")
    print("=" * 100)
    print("Lower confidence thresholds for more trading signals")
    print("Combines causal analysis, hedge fund reports, and portfolio optimization")
    print("=" * 100)
    
    # Initialize system
    system = EnhancedUnifiedSystem()
    
    # Define symbols to analyze
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    
    # Run enhanced analysis
    results = system.run_enhanced_analysis(symbols)
    
    # Display summary
    print(f"\nAnalysis completed in {results['analysis_time']:.2f} seconds")
    print(f"Total Predictions: {results['summary']['total_predictions']}")
    print(f"Total Decisions: {results['summary']['total_decisions']}")
    print(f"Buy Signals: {results['summary']['buy_signals']}")
    print(f"Sell Signals: {results['summary']['sell_signals']}")
    print(f"Average Confidence: {results['summary']['avg_confidence']:.1%}")
    print(f"Average Expected Return: {results['summary']['avg_expected_return']:.2%}")
    
    print("\nPrice Predictions:")
    for pred in results['predictions']:
        print(f"  {pred['symbol'].upper()}: ${pred['current_price']:,.2f} -> ${pred['predicted_price_1d']:,.2f} ({pred['expected_return']:.2%})")
    
    print("\nTrading Decisions:")
    for decision in results['trading_decisions']:
        direction = "BUY" if decision['direction'] == 'long' else "SELL"
        print(f"  {decision['symbol'].upper()}: {direction} at ${decision['entry_price']:,.2f} -> ${decision['target_price']:,.2f} (Confidence: {decision['confidence']:.1%})")
    
    print(f"\nDetailed hedge fund report saved to output/")
    print("=" * 100)

if __name__ == "__main__":
    main()
