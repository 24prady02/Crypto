"""
Futures Options Trading System with Causal Integration
Implements sophisticated position sizing, risk management, and execution
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from enum import Enum
import json

from config import config
from causal_dag_system import CausalDAGSystem
from lstm_prediction_system import LSTMPredictionSystem, PredictionResult
from causal_explanation_engine import CausalExplanationEngine, CausalExplanation

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradeDirection(Enum):
    LONG = "long"
    SHORT = "short"

class TradeStatus(Enum):
    PENDING = "pending"
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"

@dataclass
class TradeSignal:
    """Trading signal with causal and LSTM insights"""
    symbol: str
    direction: TradeDirection
    entry_price: float
    confidence: float
    causal_strength: float
    lstm_prediction: PredictionResult
    position_size: float
    stop_loss: float
    take_profit: float
    timestamp: datetime
    signal_id: str

@dataclass
class Trade:
    """Individual trade record"""
    trade_id: str
    signal: TradeSignal
    status: TradeStatus
    entry_time: datetime
    exit_time: Optional[datetime]
    exit_price: Optional[float]
    pnl: Optional[float]
    pnl_pct: Optional[float]
    max_drawdown: float
    max_profit: float

@dataclass
class Portfolio:
    """Portfolio state and performance"""
    total_value: float
    available_cash: float
    positions: Dict[str, float]
    total_pnl: float
    daily_pnl: float
    max_drawdown: float
    sharpe_ratio: float
    win_rate: float
    total_trades: int
    winning_trades: int

class FuturesOptionsTradingSystem:
    """Main futures options trading system"""
    
    def __init__(self, causal_system: CausalDAGSystem, lstm_system: LSTMPredictionSystem):
        self.causal_system = causal_system
        self.lstm_system = lstm_system
        self.explanation_engine = CausalExplanationEngine(causal_system)
        
        # Trading state
        self.portfolio = Portfolio(
            total_value=100000.0,  # Starting with $100k
            available_cash=100000.0,
            positions={},
            total_pnl=0.0,
            daily_pnl=0.0,
            max_drawdown=0.0,
            sharpe_ratio=0.0,
            win_rate=0.0,
            total_trades=0,
            winning_trades=0
        )
        
        # Trade management
        self.open_trades = {}
        self.closed_trades = []
        self.trade_history = []
        
        # Risk management
        self.max_position_size = config.trading.max_position_size
        self.stop_loss_pct = config.trading.stop_loss_pct
        self.take_profit_pct = config.trading.take_profit_pct
        self.kelly_fraction = config.trading.kelly_fraction
        self.min_confidence = config.trading.min_confidence
        
        # Performance tracking
        self.daily_returns = []
        self.performance_metrics = {}
        
    def generate_trading_signals(self, data: pd.DataFrame, symbol: str = 'BTC') -> List[TradeSignal]:
        """Generate trading signals using causal and LSTM analysis"""
        logger.info(f"Generating trading signals for {symbol}")
        
        signals = []
        
        # Get LSTM predictions
        try:
            predictions = self.lstm_system.predict_ensemble(data)
        except Exception as e:
            logger.error(f"LSTM prediction failed: {e}")
            return signals
        
        # Get causal insights
        causal_features = []
        causal_strength = 0.0
        
        if self.causal_system and self.causal_system.graph:
            causal_features = self.causal_system.get_causal_features('close')
            causal_strength = self._calculate_causal_strength(data, causal_features)
        
        # Generate signals for each timeframe
        for model_type, prediction in predictions.items():
            if prediction.confidence >= self.min_confidence:
                signal = self._create_trade_signal(
                    symbol, prediction, model_type, causal_strength, data
                )
                if signal:
                    signals.append(signal)
        
        # Filter and rank signals
        signals = self._filter_and_rank_signals(signals)
        
        logger.info(f"Generated {len(signals)} trading signals")
        return signals
    
    def _create_trade_signal(self, symbol: str, prediction: PredictionResult, 
                           model_type: str, causal_strength: float, 
                           data: pd.DataFrame) -> Optional[TradeSignal]:
        """Create a trade signal from prediction"""
        try:
            # Determine trade direction
            direction = TradeDirection.LONG if prediction.direction == 'up' else TradeDirection.SHORT
            
            # Get current price
            current_price = data['close'].iloc[-1]
            
            # Calculate position size using Kelly criterion
            position_size = self._calculate_position_size(prediction, causal_strength)
            
            if position_size <= 0:
                return None
            
            # Calculate stop loss and take profit
            stop_loss, take_profit = self._calculate_stop_loss_take_profit(
                current_price, direction, model_type
            )
            
            # Create signal
            signal = TradeSignal(
                symbol=symbol,
                direction=direction,
                entry_price=current_price,
                confidence=prediction.confidence,
                causal_strength=causal_strength,
                lstm_prediction=prediction,
                position_size=position_size,
                stop_loss=stop_loss,
                take_profit=take_profit,
                timestamp=datetime.now(),
                signal_id=f"{symbol}_{model_type}_{int(datetime.now().timestamp())}"
            )
            
            return signal
        
        except Exception as e:
            logger.error(f"Failed to create trade signal: {e}")
            return None
    
    def _calculate_causal_strength(self, data: pd.DataFrame, causal_features: List[str]) -> float:
        """Calculate overall causal strength from features"""
        if not causal_features or not self.causal_system.graph:
            return 0.5  # Default moderate strength
        
        total_strength = 0.0
        count = 0
        
        for feature in causal_features:
            if feature in data.columns:
                strength = self.causal_system._get_causal_strength(feature, 'close')
                total_strength += strength
                count += 1
        
        return total_strength / count if count > 0 else 0.5
    
    def _calculate_position_size(self, prediction: PredictionResult, causal_strength: float) -> float:
        """Calculate position size using Kelly criterion with causal constraints"""
        # Base Kelly calculation
        win_prob = prediction.confidence
        avg_win = self.take_profit_pct
        avg_loss = self.stop_loss_pct
        
        if avg_loss <= 0:
            return 0.0
        
        kelly_fraction = (win_prob * avg_win - (1 - win_prob) * avg_loss) / avg_win
        
        # Apply causal strength multiplier
        causal_multiplier = 0.5 + causal_strength  # Range: 0.5 to 1.5
        
        # Apply Kelly fraction limit
        kelly_fraction = min(kelly_fraction * causal_multiplier, self.kelly_fraction)
        kelly_fraction = max(kelly_fraction, 0.0)  # No negative positions
        
        # Calculate position size
        available_capital = self.portfolio.available_cash
        position_value = available_capital * kelly_fraction
        
        # Apply maximum position size limit
        max_position_value = self.portfolio.total_value * self.max_position_size
        position_value = min(position_value, max_position_value)
        
        return position_value
    
    def _calculate_stop_loss_take_profit(self, entry_price: float, direction: TradeDirection, 
                                       model_type: str) -> Tuple[float, float]:
        """Calculate stop loss and take profit levels"""
        # Adjust risk parameters based on model type
        if model_type == 'short_term':
            stop_multiplier = 0.5  # Tighter stops for short term
            profit_multiplier = 1.5  # Higher profit targets
        elif model_type == 'medium_term':
            stop_multiplier = 1.0  # Standard stops
            profit_multiplier = 2.0  # Standard profit targets
        else:  # long_term
            stop_multiplier = 1.5  # Wider stops for long term
            profit_multiplier = 3.0  # Higher profit targets
        
        stop_pct = self.stop_loss_pct * stop_multiplier
        profit_pct = self.take_profit_pct * profit_multiplier
        
        if direction == TradeDirection.LONG:
            stop_loss = entry_price * (1 - stop_pct)
            take_profit = entry_price * (1 + profit_pct)
        else:
            stop_loss = entry_price * (1 + stop_pct)
            take_profit = entry_price * (1 - profit_pct)
        
        return stop_loss, take_profit
    
    def _filter_and_rank_signals(self, signals: List[TradeSignal]) -> List[TradeSignal]:
        """Filter and rank signals by quality"""
        if not signals:
            return signals
        
        # Filter signals by minimum requirements
        filtered_signals = []
        for signal in signals:
            if (signal.confidence >= self.min_confidence and 
                signal.position_size > 0 and
                signal.causal_strength > 0.3):
                filtered_signals.append(signal)
        
        # Rank signals by combined score
        for signal in filtered_signals:
            signal.rank_score = (
                signal.confidence * 0.4 +
                signal.causal_strength * 0.3 +
                min(signal.position_size / (self.portfolio.total_value * 0.1), 1.0) * 0.3
            )
        
        # Sort by rank score
        filtered_signals.sort(key=lambda x: x.rank_score, reverse=True)
        
        # Limit to top signals
        max_signals = 3  # Maximum concurrent signals
        return filtered_signals[:max_signals]
    
    def execute_trade(self, signal: TradeSignal) -> Optional[Trade]:
        """Execute a trade based on signal"""
        try:
            # Check if we have sufficient capital
            if signal.position_size > self.portfolio.available_cash:
                logger.warning(f"Insufficient capital for trade {signal.signal_id}")
                return None
            
            # Create trade
            trade = Trade(
                trade_id=signal.signal_id,
                signal=signal,
                status=TradeStatus.OPEN,
                entry_time=datetime.now(),
                exit_time=None,
                exit_price=None,
                pnl=None,
                pnl_pct=None,
                max_drawdown=0.0,
                max_profit=0.0
            )
            
            # Update portfolio
            self.portfolio.available_cash -= signal.position_size
            self.portfolio.positions[signal.symbol] = signal.position_size
            self.portfolio.total_trades += 1
            
            # Store trade
            self.open_trades[signal.signal_id] = trade
            
            logger.info(f"Executed trade {signal.signal_id}: {signal.direction.value} {signal.symbol} "
                       f"at {signal.entry_price:.2f}, size: {signal.position_size:.2f}")
            
            return trade
        
        except Exception as e:
            logger.error(f"Failed to execute trade: {e}")
            return None
    
    def update_trades(self, current_data: pd.DataFrame) -> List[Trade]:
        """Update open trades and check exit conditions"""
        closed_trades = []
        
        for trade_id, trade in list(self.open_trades.items()):
            try:
                # Get current price
                current_price = current_data['close'].iloc[-1]
                
                # Check exit conditions
                should_exit, exit_reason = self._check_exit_conditions(trade, current_price)
                
                if should_exit:
                    # Close trade
                    closed_trade = self._close_trade(trade, current_price, exit_reason)
                    closed_trades.append(closed_trade)
                    
                    # Remove from open trades
                    del self.open_trades[trade_id]
                
                else:
                    # Update trade metrics
                    self._update_trade_metrics(trade, current_price)
            
            except Exception as e:
                logger.error(f"Failed to update trade {trade_id}: {e}")
        
        return closed_trades
    
    def _check_exit_conditions(self, trade: Trade, current_price: float) -> Tuple[bool, str]:
        """Check if trade should be exited"""
        signal = trade.signal
        
        # Calculate current P&L
        if signal.direction == TradeDirection.LONG:
            pnl_pct = (current_price - signal.entry_price) / signal.entry_price
        else:
            pnl_pct = (signal.entry_price - current_price) / signal.entry_price
        
        # Check stop loss
        if signal.direction == TradeDirection.LONG and current_price <= signal.stop_loss:
            return True, "stop_loss"
        elif signal.direction == TradeDirection.SHORT and current_price >= signal.stop_loss:
            return True, "stop_loss"
        
        # Check take profit
        if signal.direction == TradeDirection.LONG and current_price >= signal.take_profit:
            return True, "take_profit"
        elif signal.direction == TradeDirection.SHORT and current_price <= signal.take_profit:
            return True, "take_profit"
        
        # Check time-based exit (optional)
        trade_duration = datetime.now() - trade.entry_time
        max_duration = timedelta(hours=24)  # Maximum trade duration
        
        if trade_duration > max_duration:
            return True, "time_exit"
        
        return False, ""
    
    def _close_trade(self, trade: Trade, exit_price: float, exit_reason: str) -> Trade:
        """Close a trade and calculate P&L"""
        signal = trade.signal
        
        # Calculate P&L
        if signal.direction == TradeDirection.LONG:
            pnl_pct = (exit_price - signal.entry_price) / signal.entry_price
        else:
            pnl_pct = (signal.entry_price - exit_price) / signal.entry_price
        
        pnl = signal.position_size * pnl_pct
        
        # Update trade
        trade.status = TradeStatus.CLOSED
        trade.exit_time = datetime.now()
        trade.exit_price = exit_price
        trade.pnl = pnl
        trade.pnl_pct = pnl_pct
        
        # Update portfolio
        self.portfolio.available_cash += signal.position_size + pnl
        self.portfolio.total_pnl += pnl
        self.portfolio.daily_pnl += pnl
        
        if pnl > 0:
            self.portfolio.winning_trades += 1
        
        # Remove from positions
        if signal.symbol in self.portfolio.positions:
            del self.portfolio.positions[signal.symbol]
        
        # Store closed trade
        self.closed_trades.append(trade)
        self.trade_history.append(trade)
        
        logger.info(f"Closed trade {trade.trade_id}: P&L={pnl:.2f} ({pnl_pct:.2%}), "
                   f"reason={exit_reason}")
        
        return trade
    
    def _update_trade_metrics(self, trade: Trade, current_price: float):
        """Update trade performance metrics"""
        signal = trade.signal
        
        # Calculate current P&L
        if signal.direction == TradeDirection.LONG:
            pnl_pct = (current_price - signal.entry_price) / signal.entry_price
        else:
            pnl_pct = (signal.entry_price - current_price) / signal.entry_price
        
        current_pnl = signal.position_size * pnl_pct
        
        # Update max profit and max drawdown
        trade.max_profit = max(trade.max_profit, current_pnl)
        trade.max_drawdown = min(trade.max_drawdown, current_pnl)
    
    def update_portfolio_metrics(self):
        """Update portfolio performance metrics"""
        # Calculate total portfolio value
        self.portfolio.total_value = self.portfolio.available_cash + sum(self.portfolio.positions.values())
        
        # Calculate win rate
        if self.portfolio.total_trades > 0:
            self.portfolio.win_rate = self.portfolio.winning_trades / self.portfolio.total_trades
        
        # Calculate Sharpe ratio
        if len(self.daily_returns) > 1:
            returns_array = np.array(self.daily_returns)
            if np.std(returns_array) > 0:
                self.portfolio.sharpe_ratio = np.mean(returns_array) / np.std(returns_array) * np.sqrt(252)
        
        # Calculate maximum drawdown
        if self.portfolio.total_value > 0:
            current_drawdown = (100000 - self.portfolio.total_value) / 100000
            self.portfolio.max_drawdown = max(self.portfolio.max_drawdown, current_drawdown)
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get comprehensive portfolio summary"""
        self.update_portfolio_metrics()
        
        return {
            'total_value': self.portfolio.total_value,
            'available_cash': self.portfolio.available_cash,
            'total_pnl': self.portfolio.total_pnl,
            'daily_pnl': self.portfolio.daily_pnl,
            'max_drawdown': self.portfolio.max_drawdown,
            'sharpe_ratio': self.portfolio.sharpe_ratio,
            'win_rate': self.portfolio.win_rate,
            'total_trades': self.portfolio.total_trades,
            'winning_trades': self.portfolio.winning_trades,
            'open_positions': len(self.open_trades),
            'positions': self.portfolio.positions
        }
    
    def get_trade_analysis(self) -> Dict[str, Any]:
        """Get detailed trade analysis"""
        if not self.closed_trades:
            return {}
        
        # Calculate trade statistics
        pnls = [trade.pnl for trade in self.closed_trades if trade.pnl is not None]
        pnl_pcts = [trade.pnl_pct for trade in self.closed_trades if trade.pnl_pct is not None]
        
        analysis = {
            'total_trades': len(self.closed_trades),
            'winning_trades': len([p for p in pnls if p > 0]),
            'losing_trades': len([p for p in pnls if p < 0]),
            'win_rate': len([p for p in pnls if p > 0]) / len(pnls) if pnls else 0,
            'avg_pnl': np.mean(pnls) if pnls else 0,
            'avg_pnl_pct': np.mean(pnl_pcts) if pnl_pcts else 0,
            'max_profit': max(pnls) if pnls else 0,
            'max_loss': min(pnls) if pnls else 0,
            'total_pnl': sum(pnls) if pnls else 0,
            'profit_factor': abs(sum([p for p in pnls if p > 0])) / abs(sum([p for p in pnls if p < 0])) if pnls else 0
        }
        
        return analysis
    
    def _generate_session_explanations(self, data: pd.DataFrame, signals: List[TradeSignal], 
                                     executed_trades: List[Trade], closed_trades: List[Trade]) -> List[CausalExplanation]:
        """Generate explanations for trading session events"""
        explanations = []
        
        # Explain significant price movements
        if len(data) > 1:
            price_change = (data['close'].iloc[-1] - data['close'].iloc[-2]) / data['close'].iloc[-2]
            if abs(price_change) > 0.02:  # 2% threshold
                market_explanation = self.explanation_engine.explain_market_movement(data, price_change)
                explanations.append(market_explanation)
        
        # Explain trading signals
        for signal in signals:
            if signal.confidence > 0.7:  # High confidence signals
                signal_data = {
                    'direction': signal.direction.value,
                    'confidence': signal.confidence,
                    'causal_strength': signal.causal_strength,
                    'symbol': signal.symbol,
                    'time_horizon': 'medium'
                }
                causal_features = self.causal_system.get_causal_features('close') if self.causal_system.graph else []
                signal_explanation = self.explanation_engine.explain_trading_signal(signal_data, causal_features)
                explanations.append(signal_explanation)
        
        # Explain significant trades
        for trade in executed_trades:
            if trade.signal.confidence > 0.8:  # Very high confidence trades
                trade_data = {
                    'direction': trade.signal.direction.value,
                    'confidence': trade.signal.confidence,
                    'causal_strength': trade.signal.causal_strength,
                    'symbol': trade.signal.symbol,
                    'time_horizon': 'medium'
                }
                causal_features = self.causal_system.get_causal_features('close') if self.causal_system.graph else []
                trade_explanation = self.explanation_engine.explain_trading_signal(trade_data, causal_features)
                explanations.append(trade_explanation)
        
        return explanations
    
    def explain_trade_decision(self, trade: Trade) -> CausalExplanation:
        """Generate explanation for a specific trade decision"""
        signal_data = {
            'direction': trade.signal.direction.value,
            'confidence': trade.signal.confidence,
            'causal_strength': trade.signal.causal_strength,
            'symbol': trade.signal.symbol,
            'time_horizon': 'medium',
            'quantitative_evidence': {
                'entry_price': trade.signal.entry_price,
                'position_size': trade.signal.position_size,
                'stop_loss': trade.signal.stop_loss,
                'take_profit': trade.signal.take_profit
            }
        }
        
        causal_features = self.causal_system.get_causal_features('close') if self.causal_system.graph else []
        return self.explanation_engine.explain_trading_signal(signal_data, causal_features)
    
    def explain_portfolio_performance(self, data: pd.DataFrame) -> CausalExplanation:
        """Generate explanation for portfolio performance"""
        if not self.portfolio.total_pnl:
            return None
        
        # Calculate portfolio return
        portfolio_return = self.portfolio.total_pnl / (self.portfolio.total_value - self.portfolio.total_pnl)
        
        # Generate market movement explanation
        return self.explanation_engine.explain_market_movement(data, portfolio_return)
    
    def get_explanation_report(self) -> str:
        """Get comprehensive explanation report"""
        if not hasattr(self, 'explanation_engine'):
            return "Explanation engine not available"
        
        # Get recent explanations
        recent_explanations = self.explanation_engine.explanation_history[-10:]  # Last 10 explanations
        
        if not recent_explanations:
            return "No explanations available"
        
        return self.explanation_engine.generate_explanation_report(recent_explanations)
    
    def generate_signals(self, data: pd.DataFrame, symbol: str = 'BTC') -> List[TradeSignal]:
        """Generate trading signals - alias for generate_trading_signals"""
        return self.generate_trading_signals(data, symbol)
    
    def run_trading_session(self, data: pd.DataFrame, symbol: str = 'BTC') -> Dict[str, Any]:
        """Run a complete trading session"""
        logger.info(f"Starting trading session for {symbol}")
        
        # Generate signals
        signals = self.generate_trading_signals(data, symbol)
        
        # Execute trades
        executed_trades = []
        for signal in signals:
            trade = self.execute_trade(signal)
            if trade:
                executed_trades.append(trade)
        
        # Update existing trades
        closed_trades = self.update_trades(data)
        
        # Update portfolio metrics
        self.update_portfolio_metrics()
        
        # Store daily return
        if self.portfolio.total_value > 0:
            daily_return = self.portfolio.daily_pnl / (self.portfolio.total_value - self.portfolio.daily_pnl)
            self.daily_returns.append(daily_return)
        
        # Reset daily P&L
        self.portfolio.daily_pnl = 0.0
        
        # Generate explanations for significant events
        explanations = self._generate_session_explanations(data, signals, executed_trades, closed_trades)
        
        # Prepare session summary
        session_summary = {
            'timestamp': datetime.now(),
            'symbol': symbol,
            'signals_generated': len(signals),
            'trades_executed': len(executed_trades),
            'trades_closed': len(closed_trades),
            'portfolio_summary': self.get_portfolio_summary(),
            'trade_analysis': self.get_trade_analysis(),
            'explanations': explanations
        }
        
        logger.info(f"Trading session complete: {len(executed_trades)} executed, {len(closed_trades)} closed")
        
        return session_summary

# Example usage
if __name__ == "__main__":
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    
    data = pd.DataFrame({
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='H'),
        'close': np.cumsum(np.random.randn(n_samples) * 0.01) + 50000,
        'volume': np.random.exponential(1000000, n_samples),
        'rsi_14': np.random.uniform(0, 100, n_samples),
        'macd': np.random.normal(0, 1, n_samples),
        'ma_20': np.random.uniform(45000, 55000, n_samples),
        'ma_50': np.random.uniform(45000, 55000, n_samples),
        'vix': np.random.exponential(20, n_samples),
        'dxy': np.random.normal(100, 5, n_samples)
    })
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    lstm_system = LSTMPredictionSystem(causal_system)
    
    # Train LSTM models (simplified for demo)
    for model_type in ['short_term', 'medium_term', 'long_term']:
        try:
            X, y, features = lstm_system.prepare_data(data, model_type)
            model = lstm_system.train_model(model_type, X, y, features)
        except Exception as e:
            print(f"Failed to train {model_type}: {e}")
    
    # Initialize trading system
    trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)
    
    # Run trading session
    session_result = trading_system.run_trading_session(data)
    
    print("Trading Session Results:")
    print(f"Signals Generated: {session_result['signals_generated']}")
    print(f"Trades Executed: {session_result['trades_executed']}")
    print(f"Trades Closed: {session_result['trades_closed']}")
    
    portfolio = session_result['portfolio_summary']
    print(f"\nPortfolio Value: ${portfolio['total_value']:.2f}")
    print(f"Total P&L: ${portfolio['total_pnl']:.2f}")
    print(f"Win Rate: {portfolio['win_rate']:.2%}")
    print(f"Sharpe Ratio: {portfolio['sharpe_ratio']:.2f}")
