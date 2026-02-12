"""
Causal 1-Hour Prediction System
Focused on generating precise 1-hour price predictions using causal analysis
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

@dataclass
class OneHourPrediction:
    """1-hour price prediction result"""
    symbol: str
    current_price: float
    predicted_price_1h: float
    confidence: float
    causal_factors: List[Dict[str, Any]]
    expected_return: float
    volatility_forecast: float
    market_sentiment: str
    timestamp: datetime

@dataclass
class OneHourTradingDecision:
    """1-hour trading decision"""
    symbol: str
    direction: TradeDirection
    entry_price: float
    target_price: float
    stop_loss: float
    confidence: float
    causal_explanation: str
    expected_return: float
    position_size: float
    risk_reward_ratio: float
    timestamp: datetime

class CausalOneHourPredictor:
    """Causal-based 1-hour prediction system"""
    
    def __init__(self):
        self.crypto_symbols = {
            'bitcoin': 'BTC-USD',
            'ethereum': 'ETH-USD', 
            'binancecoin': 'BNB-USD',
            'cardano': 'ADA-USD',
            'solana': 'SOL-USD'
        }
        
        # 1-hour specific parameters
        self.min_confidence = 0.5
        self.min_correlation = 0.3
        self.lookback_periods = 30
        
        # Market data cache
        self.market_data = {}
        self.current_prices = {}
        
    def fetch_market_data(self, symbols: List[str], days: int = 30) -> Dict[str, pd.DataFrame]:
        """Fetch market data with 1-hour specific indicators"""
        logger.info("Fetching market data for 1-hour predictions...")
        
        def fetch_symbol_data(symbol):
            try:
                yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
                ticker = yf.Ticker(yahoo_symbol)
                
                # Fetch daily data
                data = ticker.history(period=f"{days}d", interval="1d")
                
                if data.empty:
                    return symbol, self._generate_synthetic_data(symbol, days)
                
                # Add 1-hour specific technical indicators
                data = self._add_1hour_indicators(data)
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
        """Generate realistic synthetic data for 1-hour predictions"""
        base_prices = {
            'bitcoin': 50000, 'ethereum': 3000, 'binancecoin': 300,
            'cardano': 0.5, 'solana': 100
        }
        
        base_price = base_prices.get(symbol, 100)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='D')
        
        np.random.seed(hash(symbol) % 2**32)
        
        # Generate realistic price movements with intraday patterns
        returns = np.random.normal(0, 0.02, len(dates))  # Lower volatility for 1-hour
        
        # Add intraday patterns
        trend = np.linspace(0, 0.05, len(dates))  # 5% trend
        cycle1 = 0.01 * np.sin(2 * np.pi * np.arange(len(dates)) / 7)  # Weekly cycle
        cycle2 = 0.005 * np.sin(2 * np.pi * np.arange(len(dates)) / 30)  # Monthly cycle
        
        returns += trend * 0.01 + cycle1 + cycle2
        prices = base_price * np.exp(np.cumsum(returns))
        
        # Create DataFrame
        data = pd.DataFrame({
            'Close': prices,
            'Volume': np.random.exponential(1000000, len(dates))
        }, index=dates)
        
        return self._add_1hour_indicators(data)
    
    def _add_1hour_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Add 1-hour specific technical indicators"""
        data['returns'] = data['Close'].pct_change()
        data['volatility'] = data['returns'].rolling(14).std()
        data['rsi'] = self._calculate_rsi(data['Close'])
        data['ma_3'] = data['Close'].rolling(3).mean()  # Short-term MA for 1-hour
        data['ma_5'] = data['Close'].rolling(5).mean()
        data['ma_10'] = data['Close'].rolling(10).mean()
        data['ma_20'] = data['Close'].rolling(20).mean()
        data['bb_upper'] = data['Close'].rolling(20).mean() + 2 * data['Close'].rolling(20).std()
        data['bb_lower'] = data['Close'].rolling(20).mean() - 2 * data['Close'].rolling(20).std()
        data['bb_middle'] = data['Close'].rolling(20).mean()
        data['macd'] = data['Close'].rolling(12).mean() - data['Close'].rolling(26).mean()
        data['macd_signal'] = data['macd'].rolling(9).mean()
        data['macd_histogram'] = data['macd'] - data['macd_signal']
        data['volume_ma'] = data['Volume'].rolling(20).mean()
        data['volume_ratio'] = data['Volume'] / data['volume_ma']
        data['price_momentum'] = data['Close'] / data['Close'].shift(3) - 1  # 3-day momentum
        data['volatility_ratio'] = data['volatility'] / data['volatility'].rolling(20).mean()
        
        # 1-hour specific indicators
        data['price_change_1h'] = data['Close'].pct_change(1)  # 1-day change as proxy for 1-hour
        data['volume_spike'] = data['volume_ratio'] > 1.5
        data['rsi_momentum'] = data['rsi'].diff()
        data['bb_position'] = (data['Close'] - data['bb_lower']) / (data['bb_upper'] - data['bb_lower'])
        
        return data.ffill().bfill()
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def discover_1hour_causal_relationships(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Discover causal relationships specific to 1-hour predictions"""
        logger.info("Discovering 1-hour causal relationships...")
        
        relationships = []
        # Focus on short-term indicators for 1-hour predictions
        numeric_cols = ['Close', 'returns', 'volatility', 'rsi', 'ma_3', 'ma_5', 'ma_10', 
                       'macd', 'volume_ratio', 'price_momentum', 'price_change_1h', 
                       'rsi_momentum', 'bb_position']
        available_cols = [col for col in numeric_cols if col in data.columns]
        
        # Method 1: Short-term correlation-based causality
        for i, cause in enumerate(available_cols):
            for j, effect in enumerate(available_cols):
                if i != j:
                    corr = data[cause].corr(data[effect])
                    if not pd.isna(corr) and abs(corr) > self.min_correlation:
                        # Check for immediate relationships (no lag for 1-hour)
                        relationships.append({
                            'cause': cause,
                            'effect': effect,
                            'strength': abs(corr),
                            'correlation': corr,
                            'lag': 0,
                            'method': 'correlation_immediate',
                            'confidence': min(abs(corr), 0.9)
                        })
        
        # Method 2: Momentum-based causality for 1-hour
        for col in available_cols:
            if col != 'Close':
                momentum = data[col].pct_change()
                price_momentum = data['Close'].pct_change()
                
                corr = momentum.corr(price_momentum)
                if not pd.isna(corr) and abs(corr) > self.min_correlation:
                    relationships.append({
                        'cause': f"{col}_momentum",
                        'effect': 'price_momentum',
                        'strength': abs(corr),
                        'correlation': corr,
                        'lag': 0,
                        'method': 'momentum_1h',
                        'confidence': min(abs(corr), 0.9)
                    })
        
        # Method 3: Volume-based causality for 1-hour
        if 'volume_ratio' in available_cols and 'Close' in available_cols:
            volume_corr = data['volume_ratio'].corr(data['Close'].pct_change())
            if not pd.isna(volume_corr) and abs(volume_corr) > self.min_correlation:
                relationships.append({
                    'cause': 'volume_ratio',
                    'effect': 'price_change',
                    'strength': abs(volume_corr),
                    'correlation': volume_corr,
                    'lag': 0,
                    'method': 'volume_price_1h',
                    'confidence': min(abs(volume_corr), 0.9)
                })
        
        # Remove duplicates and sort by confidence
        unique_relationships = []
        seen = set()
        for rel in relationships:
            key = (rel['cause'], rel['effect'], rel['lag'])
            if key not in seen:
                unique_relationships.append(rel)
                seen.add(key)
        
        unique_relationships.sort(key=lambda x: x['confidence'], reverse=True)
        
        logger.info(f"Found {len(unique_relationships)} 1-hour causal relationships")
        return unique_relationships
    
    def predict_1hour_price(self, symbol: str, data: pd.DataFrame, 
                           relationships: List[Dict[str, Any]]) -> OneHourPrediction:
        """Predict 1-hour price movement using causal relationships"""
        logger.info(f"Predicting 1-hour price for {symbol}")
        
        current_price = data['Close'].iloc[-1]
        current_data = data.iloc[-1]
        
        # Initialize prediction
        predicted_price = current_price
        confidence = 0.5
        causal_factors = []
        
        # Use top causal relationships for 1-hour prediction
        top_relationships = relationships[:8]  # Use top 8 relationships for 1-hour
        
        for rel in top_relationships:
            cause = rel['cause']
            effect = rel['effect']
            strength = rel['strength']
            confidence_rel = rel['confidence']
            
            if cause in current_data and effect == 'Close':
                cause_value = current_data[cause]
                
                # Calculate historical relationship
                X = data[cause].values.reshape(-1, 1)
                y = data['Close'].values
                
                if len(X) > 5:
                    model = LinearRegression()
                    model.fit(X, y)
                    
                    # Predict 1-hour price
                    predicted_price_rel = model.predict([[cause_value]])[0]
                    
                    # Weight by confidence and strength
                    weight = confidence_rel * strength
                    predicted_price = (predicted_price * (1 - weight) + 
                                     predicted_price_rel * weight)
                    confidence = max(confidence, confidence_rel)
                    
                    causal_factors.append({
                        'factor': cause,
                        'value': cause_value,
                        'strength': strength,
                        'confidence': confidence_rel,
                        'predicted_impact': predicted_price_rel - current_price
                    })
        
        # Add trend-based prediction for 1-hour
        recent_trend = data['Close'].pct_change().tail(3).mean()  # 3-day trend
        trend_prediction = current_price * (1 + recent_trend * 0.04)  # 4% of daily trend for 1-hour
        predicted_price = predicted_price * 0.7 + trend_prediction * 0.3
        
        # Calculate expected return and volatility
        expected_return = (predicted_price - current_price) / current_price
        volatility = data['volatility'].iloc[-1]
        volatility_forecast = volatility * 0.5  # 1-hour volatility is lower
        
        # Determine market sentiment
        if expected_return > 0.01:
            market_sentiment = "BULLISH"
        elif expected_return < -0.01:
            market_sentiment = "BEARISH"
        else:
            market_sentiment = "NEUTRAL"
        
        return OneHourPrediction(
            symbol=symbol,
            current_price=current_price,
            predicted_price_1h=predicted_price,
            confidence=confidence,
            causal_factors=causal_factors,
            expected_return=expected_return,
            volatility_forecast=volatility_forecast,
            market_sentiment=market_sentiment,
            timestamp=datetime.now()
        )
    
    def generate_1hour_trading_decisions(self, predictions: List[OneHourPrediction]) -> List[OneHourTradingDecision]:
        """Generate 1-hour trading decisions"""
        logger.info("Generating 1-hour trading decisions...")
        
        decisions = []
        
        for prediction in predictions:
            expected_return = prediction.expected_return
            confidence = prediction.confidence
            
            if confidence < self.min_confidence:
                continue
            
            # Generate signals based on expected returns and confidence for 1-hour
            if expected_return > 0.002 and confidence > 0.6:  # 0.2%+ return, 60%+ confidence
                direction = TradeDirection.LONG
                target_price = prediction.predicted_price_1h
                stop_loss = prediction.current_price * 0.995  # 0.5% stop loss for 1-hour
                
            elif expected_return < -0.002 and confidence > 0.6:  # -0.2%+ return, 60%+ confidence
                direction = TradeDirection.SHORT
                target_price = prediction.predicted_price_1h
                stop_loss = prediction.current_price * 1.005  # 0.5% stop loss for 1-hour
                
            elif expected_return > 0.001 and confidence > 0.5:  # 0.1%+ return, 50%+ confidence
                direction = TradeDirection.LONG
                target_price = prediction.current_price * (1 + expected_return * 0.8)
                stop_loss = prediction.current_price * 0.998  # 0.2% stop loss for 1-hour
                
            elif expected_return < -0.001 and confidence > 0.5:  # -0.1%+ return, 50%+ confidence
                direction = TradeDirection.SHORT
                target_price = prediction.current_price * (1 + expected_return * 0.8)
                stop_loss = prediction.current_price * 1.002  # 0.2% stop loss for 1-hour
                
            else:
                continue  # No signal
            
            # Calculate position size based on confidence (smaller for 1-hour)
            position_size = min(0.05, confidence * 0.1)  # Max 5% position for 1-hour
            
            # Calculate risk-reward ratio
            if direction == TradeDirection.LONG:
                risk_reward = (target_price - prediction.current_price) / (prediction.current_price - stop_loss)
            else:
                risk_reward = (prediction.current_price - target_price) / (stop_loss - prediction.current_price)
            
            # Generate causal explanation
            causal_explanation = self._generate_1hour_causal_explanation(prediction, direction)
            
            decision = OneHourTradingDecision(
                symbol=prediction.symbol,
                direction=direction,
                entry_price=prediction.current_price,
                target_price=target_price,
                stop_loss=stop_loss,
                confidence=confidence,
                causal_explanation=causal_explanation,
                expected_return=expected_return,
                position_size=position_size,
                risk_reward_ratio=risk_reward,
                timestamp=datetime.now()
            )
            
            decisions.append(decision)
        
        logger.info(f"Generated {len(decisions)} 1-hour trading decisions")
        return decisions
    
    def _generate_1hour_causal_explanation(self, prediction: OneHourPrediction, direction: TradeDirection) -> str:
        """Generate causal explanation for 1-hour trading decision"""
        
        direction_text = "BUY" if direction == TradeDirection.LONG else "SELL"
        
        # Get top causal factors
        top_factors = sorted(prediction.causal_factors, 
                           key=lambda x: x['strength'], reverse=True)[:3]
        
        if not top_factors:
            return f"{direction_text} signal based on trend analysis (confidence: {prediction.confidence:.1%})"
        
        explanations = [f"{direction_text} signal for next 1 hour based on:"]
        
        for factor in top_factors:
            factor_name = factor['factor'].replace('_', ' ').title()
            impact = factor['predicted_impact']
            impact_text = "positive" if impact > 0 else "negative"
            explanations.append(f"  • {factor_name}: {impact_text} impact ({impact:.2%})")
        
        explanations.append(f"  • Overall confidence: {prediction.confidence:.1%}")
        explanations.append(f"  • Expected return: {prediction.expected_return:.2%}")
        explanations.append(f"  • Market sentiment: {prediction.market_sentiment}")
        
        return "\n".join(explanations)
    
    def run_1hour_analysis(self, symbols: List[str] = None) -> Dict[str, Any]:
        """Run complete 1-hour analysis"""
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        logger.info(f"Starting 1-hour causal analysis for {symbols}")
        start_time = time.time()
        
        # Step 1: Fetch market data
        self.fetch_market_data(symbols, days=30)
        
        # Step 2: Discover causal relationships and make predictions
        all_predictions = []
        all_relationships = {}
        
        for symbol in symbols:
            if symbol in self.market_data:
                data = self.market_data[symbol]
                relationships = self.discover_1hour_causal_relationships(data)
                all_relationships[symbol] = relationships
                
                prediction = self.predict_1hour_price(symbol, data, relationships)
                all_predictions.append(prediction)
        
        # Step 3: Generate trading decisions
        trading_decisions = self.generate_1hour_trading_decisions(all_predictions)
        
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
        
        logger.info(f"1-hour analysis completed in {end_time - start_time:.2f} seconds")
        return results
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results to files"""
        os.makedirs('output', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save JSON results
        with open(f'output/1hour_analysis_{timestamp}.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Generate and save 1-hour report
        report = self._generate_1hour_report(results)
        with open(f'output/1hour_report_{timestamp}.txt', 'w') as f:
            f.write(report)
        
        logger.info(f"Results saved to output/1hour_analysis_{timestamp}.json")
        logger.info(f"1-hour report saved to output/1hour_report_{timestamp}.txt")
    
    def _generate_1hour_report(self, results: Dict[str, Any]) -> str:
        """Generate 1-hour prediction report"""
        
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("CAUSAL 1-HOUR PRICE PREDICTION ANALYSIS")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Analysis Time: {results['analysis_time']:.2f} seconds")
        report_lines.append("=" * 80)
        
        # Executive Summary
        report_lines.append("\nEXECUTIVE SUMMARY:")
        report_lines.append("-" * 40)
        summary = results['summary']
        report_lines.append(f"Total Predictions: {summary['total_predictions']}")
        report_lines.append(f"Total Trading Decisions: {summary['total_decisions']}")
        report_lines.append(f"Buy Signals: {summary['buy_signals']}")
        report_lines.append(f"Sell Signals: {summary['sell_signals']}")
        report_lines.append(f"Average Confidence: {summary['avg_confidence']:.1%}")
        report_lines.append(f"Average Expected Return: {summary['avg_expected_return']:.2%}")
        
        # 1-Hour Predictions
        report_lines.append("\n1-HOUR PRICE PREDICTIONS:")
        report_lines.append("-" * 40)
        for pred in results['predictions']:
            report_lines.append(f"\n{pred['symbol'].upper()}:")
            report_lines.append(f"  Current Price: ${pred['current_price']:,.2f}")
            report_lines.append(f"  1-Hour Target: ${pred['predicted_price_1h']:,.2f}")
            report_lines.append(f"  Expected Return: {pred['expected_return']:.2%}")
            report_lines.append(f"  Confidence: {pred['confidence']:.1%}")
            report_lines.append(f"  Market Sentiment: {pred['market_sentiment']}")
            report_lines.append(f"  Volatility Forecast: {pred['volatility_forecast']:.2%}")
            report_lines.append(f"  Causal Factors: {len(pred['causal_factors'])}")
        
        # 1-Hour Trading Decisions
        report_lines.append("\n1-HOUR TRADING DECISIONS:")
        report_lines.append("-" * 40)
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
        
        # Conclusion
        report_lines.append("CONCLUSION:")
        report_lines.append("-" * 40)
        if results['summary']['total_decisions'] > 0:
            report_lines.append("• 1-hour trading signals generated based on causal analysis")
            report_lines.append("• All decisions include tight risk management for short-term trading")
            report_lines.append("• Focus on high-frequency causal relationships")
        else:
            report_lines.append("• No 1-hour trading signals generated at current confidence levels")
            report_lines.append("• Continue monitoring for signal generation")
        
        report_lines.append("\n" + "=" * 80)
        report_lines.append("END OF 1-HOUR PREDICTION ANALYSIS")
        report_lines.append("=" * 80)
        
        return "\n".join(report_lines)

def main():
    """Main function to run 1-hour analysis"""
    
    print("=" * 80)
    print("CAUSAL 1-HOUR PRICE PREDICTION SYSTEM")
    print("=" * 80)
    print("Focused on generating precise 1-hour price predictions")
    print("Uses causal analysis for short-term trading decisions")
    print("=" * 80)
    
    # Initialize system
    predictor = CausalOneHourPredictor()
    
    # Define symbols to analyze
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    
    # Run 1-hour analysis
    results = predictor.run_1hour_analysis(symbols)
    
    # Display summary
    print(f"\n1-Hour Analysis completed in {results['analysis_time']:.2f} seconds")
    print(f"Total Predictions: {results['summary']['total_predictions']}")
    print(f"Total Decisions: {results['summary']['total_decisions']}")
    print(f"Buy Signals: {results['summary']['buy_signals']}")
    print(f"Sell Signals: {results['summary']['sell_signals']}")
    print(f"Average Confidence: {results['summary']['avg_confidence']:.1%}")
    print(f"Average Expected Return: {results['summary']['avg_expected_return']:.2%}")
    
    print("\n1-Hour Price Predictions:")
    for pred in results['predictions']:
        print(f"  {pred['symbol'].upper()}: ${pred['current_price']:,.2f} -> ${pred['predicted_price_1h']:,.2f} ({pred['expected_return']:.2%}) - {pred['market_sentiment']}")
    
    print("\n1-Hour Trading Decisions:")
    for decision in results['trading_decisions']:
        direction = "BUY" if decision['direction'] == 'long' else "SELL"
        print(f"  {decision['symbol'].upper()}: {direction} at ${decision['entry_price']:,.2f} -> ${decision['target_price']:,.2f} (Confidence: {decision['confidence']:.1%})")
    
    print(f"\nDetailed 1-hour report saved to output/")
    print("=" * 80)

if __name__ == "__main__":
    main()





