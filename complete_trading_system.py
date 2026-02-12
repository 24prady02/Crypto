"""
Complete Trading System
Integrates both Futures Options Trading and Hedge Fund Portfolio systems
with real market data, buy/sell timing, and causal explanations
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

# Import our existing systems
from causal_dag_system import CausalDAGSystem, CausalRelationship
from lstm_prediction_system import LSTMPredictionSystem
from futures_options_trading_system import FuturesOptionsTradingSystem, TradeSignal, TradeDirection
from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass, PortfolioAllocation
from causal_explanation_engine import CausalExplanationEngine

logger = logging.getLogger(__name__)

class MarketRegime(Enum):
    BULL = "bull"
    BEAR = "bear"
    NEUTRAL = "neutral"
    VOLATILE = "volatile"

@dataclass
class TradingDecision:
    """Represents a trading decision with causal reasoning"""
    symbol: str
    action: TradeDirection
    entry_price: float
    target_price: float
    stop_loss: float
    confidence: float
    time_horizon: str  # "short", "medium", "long"
    causal_reasons: List[str]
    technical_reasons: List[str]
    risk_level: str
    position_size: float
    expected_return: float
    timestamp: datetime

@dataclass
class PortfolioDecision:
    """Represents a portfolio allocation decision"""
    asset: str
    target_allocation: float
    current_allocation: float
    rebalance_action: str  # "increase", "decrease", "maintain"
    causal_reasons: List[str]
    expected_contribution: float
    risk_contribution: float
    confidence: float
    timestamp: datetime

class CompleteTradingSystem:
    """Complete trading system integrating both futures options and portfolio management"""
    
    def __init__(self, api_keys: Dict[str, str] = None):
        self.api_keys = api_keys if api_keys is None else {}
        
        # Initialize core systems
        self.causal_system = CausalDAGSystem()
        self.lstm_system = LSTMPredictionSystem(self.causal_system)
        self.trading_system = FuturesOptionsTradingSystem(self.causal_system, self.lstm_system)
        self.portfolio_system = HedgeFundPortfolioSystem(self.causal_system, self.lstm_system)
        self.explanation_engine = CausalExplanationEngine(self.causal_system)
        
        # Market data cache
        self.market_data = {}
        self.current_prices = {}
        self.market_regime = MarketRegime.NEUTRAL
        
        # Trading history
        self.trading_decisions = []
        self.portfolio_decisions = []
        
        # Crypto symbols
        self.crypto_symbols = {
            'bitcoin': 'BTC-USD',
            'ethereum': 'ETH-USD', 
            'binancecoin': 'BNB-USD',
            'cardano': 'ADA-USD',
            'solana': 'SOL-USD'
        }
        
        # Add assets to portfolio system
        self._initialize_portfolio_assets()
    
    def _initialize_portfolio_assets(self):
        """Initialize portfolio assets"""
        assets = {
            'bitcoin': {'name': 'Bitcoin', 'class': AssetClass.CRYPTO, 'market_cap': 1e12, 'liquidity': 0.9},
            'ethereum': {'name': 'Ethereum', 'class': AssetClass.CRYPTO, 'market_cap': 4e11, 'liquidity': 0.8},
            'binancecoin': {'name': 'Binance Coin', 'class': AssetClass.CRYPTO, 'market_cap': 5e10, 'liquidity': 0.7},
            'cardano': {'name': 'Cardano', 'class': AssetClass.CRYPTO, 'market_cap': 1.5e10, 'liquidity': 0.6},
            'solana': {'name': 'Solana', 'class': AssetClass.CRYPTO, 'market_cap': 2e10, 'liquidity': 0.75}
        }
        
        for asset_id, details in assets.items():
            self.portfolio_system.add_asset(
                asset_id, details['name'], details['class'], 
                details['market_cap'], details['liquidity']
            )
    
    def fetch_real_market_data(self, symbols: List[str], days: int = 30) -> Dict[str, pd.DataFrame]:
        """Fetch real market data for all symbols"""
        logger.info(f"Fetching real market data for {symbols}")
        
        def fetch_symbol_data(symbol):
            try:
                yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
                ticker = yf.Ticker(yahoo_symbol)
                
                # Fetch daily data
                data = ticker.history(period=f"{days}d", interval="1d")
                
                if data.empty:
                    return symbol, self._generate_synthetic_data(symbol, days)
                
                # Add technical indicators
                data['returns'] = data['Close'].pct_change()
                data['volatility'] = data['returns'].rolling(14).std()
                data['rsi'] = self._calculate_rsi(data['Close'])
                data['ma_20'] = data['Close'].rolling(20).mean()
                data['ma_50'] = data['Close'].rolling(50).mean()
                data['bb_upper'] = data['Close'].rolling(20).mean() + 2 * data['Close'].rolling(20).std()
                data['bb_lower'] = data['Close'].rolling(20).mean() - 2 * data['Close'].rolling(20).std()
                
                # Add volume indicators
                data['volume_ma'] = data['Volume'].rolling(20).mean()
                data['volume_ratio'] = data['Volume'] / data['volume_ma']
                
                # Add momentum indicators
                data['momentum'] = data['Close'] / data['Close'].shift(10) - 1
                data['price_acceleration'] = data['returns'].diff()
                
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
        """Generate realistic synthetic data for testing"""
        base_prices = {
            'bitcoin': 50000, 'ethereum': 3000, 'binancecoin': 300,
            'cardano': 0.5, 'solana': 100
        }
        
        base_price = base_prices.get(symbol, 100)
        dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                             end=datetime.now(), freq='D')
        
        np.random.seed(hash(symbol) % 2**32)
        returns = np.random.normal(0, 0.03, len(dates))
        prices = base_price * np.exp(np.cumsum(returns))
        
        data = pd.DataFrame({
            'Open': prices * (1 + np.random.normal(0, 0.005, len(dates))),
            'High': prices * (1 + np.abs(np.random.normal(0, 0.02, len(dates)))),
            'Low': prices * (1 - np.abs(np.random.normal(0, 0.02, len(dates)))),
            'Close': prices,
            'Volume': np.random.exponential(1000000, len(dates))
        }, index=dates)
        
        # Add technical indicators
        data['returns'] = data['Close'].pct_change()
        data['volatility'] = data['returns'].rolling(14).std()
        data['rsi'] = self._calculate_rsi(data['Close'])
        data['ma_20'] = data['Close'].rolling(20).mean()
        data['ma_50'] = data['Close'].rolling(50).mean()
        
        return data
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def determine_market_regime(self, market_data: Dict[str, pd.DataFrame]) -> MarketRegime:
        """Determine current market regime based on data"""
        try:
            # Calculate market-wide metrics
            total_returns = []
            total_volatility = []
            
            for symbol, data in market_data.items():
                if not data.empty:
                    returns = data['returns'].dropna()
                    total_returns.extend(returns.tolist())
                    total_volatility.append(returns.std())
            
            if not total_returns:
                return MarketRegime.NEUTRAL
            
            avg_return = np.mean(total_returns)
            avg_volatility = np.mean(total_volatility)
            
            # Determine regime
            if avg_return > 0.02 and avg_volatility < 0.05:
                return MarketRegime.BULL
            elif avg_return < -0.02 and avg_volatility < 0.05:
                return MarketRegime.BEAR
            elif avg_volatility > 0.08:
                return MarketRegime.VOLATILE
            else:
                return MarketRegime.NEUTRAL
                
        except Exception as e:
            logger.error(f"Error determining market regime: {e}")
            return MarketRegime.NEUTRAL
    
    def run_system1_futures_options(self, symbols: List[str]) -> Dict[str, Any]:
        """Run System 1: Futures Options Trading with buy/sell timing"""
        logger.info("Running System 1: Futures Options Trading")
        
        results = {}
        
        for symbol in symbols:
            try:
                if symbol not in self.market_data:
                    logger.warning(f"No data for {symbol}")
                    continue
                
                data = self.market_data[symbol]
                if data.empty:
                    continue
                
                # Step 1: Causal Analysis
                logger.info(f"Running causal analysis for {symbol}")
                causal_graph = self.causal_system.discover_causal_graph(data)
                causal_relationships = len(causal_graph.relationships)
                
                # Step 2: Generate Trading Signals
                logger.info(f"Generating trading signals for {symbol}")
                trading_signals = self.trading_system.generate_trading_signals(data, symbol)
                
                # Step 3: Create Trading Decisions with Causal Explanations
                decisions = []
                for signal in trading_signals:
                    # Generate causal explanation for this signal
                    causal_explanation = self._generate_trading_explanation(
                        symbol, signal, causal_graph.relationships, data
                    )
                    
                    # Calculate position sizing based on confidence and causal strength
                    position_size = self._calculate_position_size(signal, causal_explanation)
                    
                    # Create trading decision
                    decision = TradingDecision(
                        symbol=symbol,
                        action=signal.direction,
                        entry_price=signal.entry_price,
                        target_price=signal.take_profit,
                        stop_loss=signal.stop_loss,
                        confidence=signal.confidence,
                        time_horizon="medium",  # Default time horizon
                        causal_reasons=causal_explanation['causal_reasons'],
                        technical_reasons=causal_explanation['technical_reasons'],
                        risk_level=causal_explanation['risk_level'],
                        position_size=position_size,
                        expected_return=(signal.take_profit - signal.entry_price) / signal.entry_price,
                        timestamp=datetime.now()
                    )
                    
                    decisions.append(decision)
                    self.trading_decisions.append(decision)
                
                # Step 4: Generate comprehensive explanation
                market_explanation = self._generate_market_explanation(
                    symbol, causal_graph.relationships, data, decisions
                )
                
                results[symbol] = {
                    'causal_relationships': causal_relationships,
                    'signals_generated': len(trading_signals),
                    'decisions': [d.__dict__ for d in decisions],
                    'market_explanation': market_explanation,
                    'current_price': self.current_prices.get(symbol, 0),
                    'market_regime': self.market_regime.value
                }
                
                logger.info(f"System 1 completed for {symbol}: {len(decisions)} decisions generated")
                
            except Exception as e:
                logger.error(f"Error in System 1 for {symbol}: {e}")
                results[symbol] = {'error': str(e)}
        
        return results
    
    def run_system2_portfolio_optimization(self, symbols: List[str]) -> Dict[str, Any]:
        """Run System 2: Hedge Fund Portfolio Optimization with personalized strategies"""
        logger.info("Running System 2: Hedge Fund Portfolio Optimization")
        
        try:
            # Step 1: Multi-asset Causal Analysis
            logger.info("Running multi-asset causal analysis")
            combined_data = self._combine_market_data(symbols)
            causal_graph = self.causal_system.discover_causal_graph(combined_data)
            
            # Step 2: Generate Portfolio Views
            logger.info("Generating portfolio views")
            portfolio_views = self.portfolio_system.generate_portfolio_views(combined_data)
            
            # Step 3: Optimize Portfolio
            logger.info("Optimizing portfolio")
            if portfolio_views:
                allocation = self.portfolio_system.optimize_portfolio(portfolio_views)
            else:
                # Default equal allocation
                allocation = PortfolioAllocation(
                    assets={symbol: 1.0/len(symbols) for symbol in symbols},
                    expected_return=0.0,
                    expected_volatility=0.0,
                    sharpe_ratio=0.0,
                    diversification_ratio=1.0,
                    max_drawdown=0.0,
                    var_95=0.0,
                    cvar_95=0.0,
                    timestamp=datetime.now()
                )
            
            # Step 4: Generate Portfolio Decisions with Causal Explanations
            portfolio_decisions = []
            for asset, target_weight in allocation.assets.items():
                current_weight = 1.0 / len(symbols)  # Assume equal current allocation
                rebalance_action = self._determine_rebalance_action(current_weight, target_weight)
                
                # Generate causal explanation for this allocation
                causal_explanation = self._generate_portfolio_explanation(
                    asset, target_weight, causal_graph.relationships, self.market_data.get(asset)
                )
                
                decision = PortfolioDecision(
                    asset=asset,
                    target_allocation=target_weight,
                    current_allocation=current_weight,
                    rebalance_action=rebalance_action,
                    causal_reasons=causal_explanation['causal_reasons'],
                    expected_contribution=causal_explanation['expected_contribution'],
                    risk_contribution=causal_explanation['risk_contribution'],
                    confidence=causal_explanation['confidence'],
                    timestamp=datetime.now()
                )
                
                portfolio_decisions.append(decision)
                self.portfolio_decisions.append(decision)
            
            # Step 5: Generate comprehensive portfolio explanation
            portfolio_explanation = self._generate_portfolio_strategy_explanation(
                allocation, portfolio_decisions, causal_graph.relationships
            )
            
            results = {
                'causal_relationships': len(causal_graph.relationships),
                'portfolio_views': len(portfolio_views),
                'allocation': allocation.__dict__,
                'decisions': [d.__dict__ for d in portfolio_decisions],
                'strategy_explanation': portfolio_explanation,
                'market_regime': self.market_regime.value
            }
            
            logger.info(f"System 2 completed: {len(portfolio_decisions)} portfolio decisions generated")
            return results
            
        except Exception as e:
            logger.error(f"Error in System 2: {e}")
            return {'error': str(e)}
    
    def _generate_trading_explanation(self, symbol: str, signal: TradeSignal, 
                                    relationships: List[CausalRelationship], 
                                    data: pd.DataFrame) -> Dict[str, Any]:
        """Generate causal explanation for trading decision"""
        
        causal_reasons = []
        technical_reasons = []
        
        # Analyze causal relationships
        for rel in relationships:
            if rel.cause in data.columns and rel.effect in data.columns:
                if rel.strength > 0.3:  # Strong relationship
                    causal_reasons.append(
                        f"{rel.cause} -> {rel.effect} (strength: {rel.strength:.2f})"
                    )
        
        # Analyze technical indicators
        if not data.empty:
            current_price = data['Close'].iloc[-1]
            rsi = data['rsi'].iloc[-1] if 'rsi' in data.columns else 50
            ma_20 = data['ma_20'].iloc[-1] if 'ma_20' in data.columns else current_price
            volatility = data['volatility'].iloc[-1] if 'volatility' in data.columns else 0.02
            
            if signal.direction == TradeDirection.LONG:
                if rsi < 30:
                    technical_reasons.append("RSI oversold - potential reversal")
                if current_price > ma_20:
                    technical_reasons.append("Price above 20-day MA - bullish trend")
                if volatility < 0.05:
                    technical_reasons.append("Low volatility - stable entry")
            else:
                if rsi > 70:
                    technical_reasons.append("RSI overbought - potential reversal")
                if current_price < ma_20:
                    technical_reasons.append("Price below 20-day MA - bearish trend")
                if volatility > 0.08:
                    technical_reasons.append("High volatility - increased risk")
        
        # Determine risk level
        risk_level = "LOW"
        if signal.confidence < 0.6:
            risk_level = "HIGH"
        elif signal.confidence < 0.8:
            risk_level = "MEDIUM"
        
        return {
            'causal_reasons': causal_reasons,
            'technical_reasons': technical_reasons,
            'risk_level': risk_level,
            'confidence': signal.confidence
        }
    
    def _generate_portfolio_explanation(self, asset: str, target_weight: float,
                                      relationships: List[CausalRelationship],
                                      data: pd.DataFrame) -> Dict[str, Any]:
        """Generate causal explanation for portfolio allocation"""
        
        causal_reasons = []
        
        # Analyze causal relationships for this asset
        for rel in relationships:
            if asset in rel.cause or asset in rel.effect:
                if rel.strength > 0.3:
                    causal_reasons.append(
                        f"{rel.cause} -> {rel.effect} (strength: {rel.strength:.2f})"
                    )
        
        # Calculate expected contribution
        if data is not None and not data.empty:
            recent_returns = data['returns'].tail(30).mean() if 'returns' in data.columns else 0
            expected_contribution = target_weight * recent_returns
        else:
            expected_contribution = 0
        
        # Calculate risk contribution
        if data is not None and not data.empty:
            volatility = data['volatility'].iloc[-1] if 'volatility' in data.columns else 0.02
            risk_contribution = target_weight * volatility
        else:
            risk_contribution = 0
        
        # Determine confidence based on data quality and relationships
        confidence = min(0.9, 0.5 + len(causal_reasons) * 0.1)
        
        return {
            'causal_reasons': causal_reasons,
            'expected_contribution': expected_contribution,
            'risk_contribution': risk_contribution,
            'confidence': confidence
        }
    
    def _generate_market_explanation(self, symbol: str, relationships: List[CausalRelationship],
                                   data: pd.DataFrame, decisions: List[TradingDecision]) -> Dict[str, Any]:
        """Generate comprehensive market explanation"""
        
        if data.empty:
            return {"summary": "No data available for analysis"}
        
        current_price = data['Close'].iloc[-1]
        price_change = ((current_price - data['Close'].iloc[0]) / data['Close'].iloc[0]) * 100
        
        # Count buy vs sell decisions
        buy_decisions = [d for d in decisions if d.action == TradeDirection.LONG]
        sell_decisions = [d for d in decisions if d.action == TradeDirection.SHORT]
        
        # Analyze market sentiment
        sentiment = "NEUTRAL"
        if len(buy_decisions) > len(sell_decisions) * 1.5:
            sentiment = "BULLISH"
        elif len(sell_decisions) > len(buy_decisions) * 1.5:
            sentiment = "BEARISH"
        
        # Key causal drivers
        key_drivers = []
        for rel in relationships[:5]:  # Top 5 relationships
            if rel.strength > 0.4:
                key_drivers.append(f"{rel.cause} -> {rel.effect}")
        
        return {
            'symbol': symbol,
            'current_price': current_price,
            'price_change_30d': price_change,
            'sentiment': sentiment,
            'buy_signals': len(buy_decisions),
            'sell_signals': len(sell_decisions),
            'key_causal_drivers': key_drivers,
            'market_regime': self.market_regime.value,
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    def _generate_portfolio_strategy_explanation(self, allocation: PortfolioAllocation,
                                               decisions: List[PortfolioDecision],
                                               relationships: List[CausalRelationship]) -> Dict[str, Any]:
        """Generate comprehensive portfolio strategy explanation"""
        
        # Analyze allocation distribution
        max_allocation = max(allocation.assets.values()) if allocation.assets else 0
        min_allocation = min(allocation.assets.values()) if allocation.assets else 0
        concentration = max_allocation - min_allocation
        
        # Count rebalance actions
        increase_actions = [d for d in decisions if d.rebalance_action == "increase"]
        decrease_actions = [d for d in decisions if d.rebalance_action == "decrease"]
        
        # Key portfolio drivers
        key_drivers = []
        for rel in relationships[:10]:  # Top 10 relationships
            if rel.strength > 0.3:
                key_drivers.append(f"{rel.cause} -> {rel.effect}")
        
        return {
            'total_assets': len(allocation.assets),
            'expected_return': allocation.expected_return,
            'expected_volatility': allocation.expected_volatility,
            'sharpe_ratio': allocation.sharpe_ratio,
            'concentration_level': concentration,
            'increase_positions': len(increase_actions),
            'decrease_positions': len(decrease_actions),
            'key_causal_drivers': key_drivers,
            'diversification_ratio': allocation.diversification_ratio,
            'risk_metrics': {
                'max_drawdown': allocation.max_drawdown,
                'var_95': allocation.var_95,
                'cvar_95': allocation.cvar_95
            }
        }
    
    def _calculate_position_size(self, signal: TradeSignal, explanation: Dict[str, Any]) -> float:
        """Calculate position size based on signal confidence and causal strength"""
        base_size = 0.1  # 10% base position
        
        # Adjust based on confidence
        confidence_multiplier = signal.confidence
        
        # Adjust based on number of causal reasons
        causal_multiplier = min(1.5, 1.0 + len(explanation['causal_reasons']) * 0.1)
        
        # Adjust based on risk level
        risk_multiplier = {
            'LOW': 1.2,
            'MEDIUM': 1.0,
            'HIGH': 0.7
        }.get(explanation['risk_level'], 1.0)
        
        position_size = base_size * confidence_multiplier * causal_multiplier * risk_multiplier
        return min(0.3, max(0.01, position_size))  # Cap between 1% and 30%
    
    def _determine_rebalance_action(self, current: float, target: float) -> str:
        """Determine rebalancing action"""
        diff = target - current
        if diff > 0.05:  # 5% threshold
            return "increase"
        elif diff < -0.05:
            return "decrease"
        else:
            return "maintain"
    
    def _combine_market_data(self, symbols: List[str]) -> pd.DataFrame:
        """Combine market data from all symbols"""
        combined_data = []
        
        for symbol in symbols:
            if symbol in self.market_data and not self.market_data[symbol].empty:
                data = self.market_data[symbol].copy()
                data['symbol'] = symbol
                combined_data.append(data)
        
        if combined_data:
            return pd.concat(combined_data, ignore_index=True)
        else:
            return pd.DataFrame()
    
    def run_complete_analysis(self, symbols: List[str] = None) -> Dict[str, Any]:
        """Run complete analysis with both systems"""
        
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        logger.info(f"Starting complete analysis for {symbols}")
        start_time = time.time()
        
        # Step 1: Fetch market data
        logger.info("Step 1: Fetching real market data")
        self.fetch_real_market_data(symbols, days=30)
        
        # Step 2: Determine market regime
        logger.info("Step 2: Determining market regime")
        self.market_regime = self.determine_market_regime(self.market_data)
        
        # Step 3: Run System 1 (Futures Options Trading)
        logger.info("Step 3: Running System 1 - Futures Options Trading")
        system1_results = self.run_system1_futures_options(symbols)
        
        # Step 4: Run System 2 (Portfolio Optimization)
        logger.info("Step 4: Running System 2 - Portfolio Optimization")
        system2_results = self.run_system2_portfolio_optimization(symbols)
        
        # Step 5: Generate comprehensive report
        logger.info("Step 5: Generating comprehensive report")
        end_time = time.time()
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'analysis_time': end_time - start_time,
            'market_regime': self.market_regime.value,
            'current_prices': self.current_prices,
            'system1_futures_options': system1_results,
            'system2_portfolio_optimization': system2_results,
            'summary': {
                'total_trading_decisions': len(self.trading_decisions),
                'total_portfolio_decisions': len(self.portfolio_decisions),
                'symbols_analyzed': len(symbols),
                'market_regime': self.market_regime.value
            }
        }
        
        # Save results
        self._save_results(results)
        
        logger.info(f"Complete analysis finished in {end_time - start_time:.2f} seconds")
        return results
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results to files"""
        os.makedirs('output', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save JSON results
        with open(f'output/complete_analysis_{timestamp}.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Generate and save text report
        report = self._generate_text_report(results)
        with open(f'output/complete_report_{timestamp}.txt', 'w') as f:
            f.write(report)
        
        logger.info(f"Results saved to output/complete_analysis_{timestamp}.json")
        logger.info(f"Report saved to output/complete_report_{timestamp}.txt")
    
    def _generate_text_report(self, results: Dict[str, Any]) -> str:
        """Generate comprehensive text report"""
        
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("COMPLETE TRADING SYSTEM ANALYSIS REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Analysis Time: {results['analysis_time']:.2f} seconds")
        report_lines.append(f"Market Regime: {results['market_regime'].upper()}")
        report_lines.append("=" * 80)
        
        # Current Prices
        report_lines.append("\nCURRENT MARKET PRICES:")
        report_lines.append("-" * 40)
        for symbol, price in results['current_prices'].items():
            report_lines.append(f"{symbol.upper()}: ${price:,.2f}")
        
        # System 1 Results
        report_lines.append("\nSYSTEM 1: FUTURES OPTIONS TRADING")
        report_lines.append("-" * 40)
        for symbol, result in results['system1_futures_options'].items():
            if 'error' not in result:
                report_lines.append(f"\n{symbol.upper()}:")
                report_lines.append(f"  Causal Relationships: {result['causal_relationships']}")
                report_lines.append(f"  Trading Signals: {result['signals_generated']}")
                report_lines.append(f"  Current Price: ${result['current_price']:,.2f}")
                report_lines.append(f"  Market Regime: {result['market_regime']}")
                
                if 'market_explanation' in result:
                    exp = result['market_explanation']
                    report_lines.append(f"  Sentiment: {exp['sentiment']}")
                    report_lines.append(f"  Buy Signals: {exp['buy_signals']}")
                    report_lines.append(f"  Sell Signals: {exp['sell_signals']}")
            else:
                report_lines.append(f"\n{symbol.upper()}: ERROR - {result['error']}")
        
        # System 2 Results
        report_lines.append("\nSYSTEM 2: PORTFOLIO OPTIMIZATION")
        report_lines.append("-" * 40)
        if 'error' not in results['system2_portfolio_optimization']:
            s2 = results['system2_portfolio_optimization']
            report_lines.append(f"Causal Relationships: {s2['causal_relationships']}")
            report_lines.append(f"Portfolio Views: {s2['portfolio_views']}")
            
            if 'allocation' in s2:
                report_lines.append("\nPortfolio Allocation:")
                for asset, weight in s2['allocation']['assets'].items():
                    report_lines.append(f"  {asset.upper()}: {weight:.1%}")
                
                report_lines.append(f"\nExpected Return: {s2['allocation']['expected_return']:.2%}")
                report_lines.append(f"Expected Volatility: {s2['allocation']['expected_volatility']:.2%}")
                report_lines.append(f"Sharpe Ratio: {s2['allocation']['sharpe_ratio']:.2f}")
        else:
            report_lines.append(f"ERROR: {results['system2_portfolio_optimization']['error']}")
        
        # Summary
        report_lines.append("\nSUMMARY")
        report_lines.append("-" * 40)
        summary = results['summary']
        report_lines.append(f"Total Trading Decisions: {summary['total_trading_decisions']}")
        report_lines.append(f"Total Portfolio Decisions: {summary['total_portfolio_decisions']}")
        report_lines.append(f"Symbols Analyzed: {summary['symbols_analyzed']}")
        report_lines.append(f"Market Regime: {summary['market_regime'].upper()}")
        
        report_lines.append("\n" + "=" * 80)
        report_lines.append("END OF REPORT")
        report_lines.append("=" * 80)
        
        return "\n".join(report_lines)

def main():
    """Main function to run complete trading system"""
    
    # Set up logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    print("=" * 80)
    print("COMPLETE TRADING SYSTEM")
    print("=" * 80)
    print("Integrating Futures Options Trading + Portfolio Optimization")
    print("With Real Market Data and Causal Explanations")
    print("=" * 80)
    
    # Initialize system
    system = CompleteTradingSystem()
    
    # Define symbols to analyze
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    
    # Run complete analysis
    results = system.run_complete_analysis(symbols)
    
    # Display summary
    print(f"\nAnalysis completed in {results['analysis_time']:.2f} seconds")
    print(f"Market Regime: {results['market_regime'].upper()}")
    print(f"Trading Decisions: {results['summary']['total_trading_decisions']}")
    print(f"Portfolio Decisions: {results['summary']['total_portfolio_decisions']}")
    
    print("\nCurrent Prices:")
    for symbol, price in results['current_prices'].items():
        print(f"  {symbol.upper()}: ${price:,.2f}")
    
    print(f"\nDetailed report saved to output/")
    print("=" * 80)

if __name__ == "__main__":
    main()
