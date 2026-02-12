"""
Integrated Trading System
Combines causal DAG, LSTM predictions, and both trading systems
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging
import json
import os
from dataclasses import dataclass, asdict

from config import config
from data_collector import DataCollector
from causal_dag_system import CausalDAGSystem
from lstm_prediction_system import LSTMPredictionSystem
from futures_options_trading_system import FuturesOptionsTradingSystem
from hedge_fund_portfolio_system import HedgeFundPortfolioSystem, AssetClass

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SystemStatus:
    """System status and health metrics"""
    timestamp: datetime
    data_collector_status: str
    causal_system_status: str
    lstm_system_status: str
    trading_system_status: str
    portfolio_system_status: str
    overall_health: str
    last_update: datetime
    errors: List[str]

@dataclass
class TradingSession:
    """Complete trading session results"""
    session_id: str
    start_time: datetime
    end_time: datetime
    duration_minutes: float
    signals_generated: int
    trades_executed: int
    trades_closed: int
    portfolio_performance: Dict[str, Any]
    trading_performance: Dict[str, Any]
    system_metrics: Dict[str, Any]

class IntegratedTradingSystem:
    """Main integrated trading system"""
    
    def __init__(self):
        # Initialize all subsystems
        self.data_collector = DataCollector()
        self.causal_system = CausalDAGSystem()
        self.lstm_system = LSTMPredictionSystem(self.causal_system)
        self.trading_system = FuturesOptionsTradingSystem(self.causal_system, self.lstm_system)
        self.portfolio_system = HedgeFundPortfolioSystem(self.causal_system, self.lstm_system)
        
        # System state
        self.is_running = False
        self.session_history = []
        self.system_status = None
        
        # Configuration
        self.update_frequency = 300  # 5 minutes
        self.data_lookback_days = 30
        self.symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        # Create output directories
        os.makedirs('output', exist_ok=True)
        os.makedirs('logs', exist_ok=True)
        os.makedirs('models', exist_ok=True)
        
        logger.info("Integrated Trading System initialized")
    
    def initialize_system(self) -> bool:
        """Initialize all system components"""
        logger.info("Initializing integrated trading system")
        
        try:
            # Initialize data collection
            logger.info("Setting up data collection...")
            self._setup_data_collection()
            
            # Initialize causal system
            logger.info("Setting up causal analysis...")
            self._setup_causal_system()
            
            # Initialize LSTM system
            logger.info("Setting up LSTM prediction system...")
            self._setup_lstm_system()
            
            # Initialize trading system
            logger.info("Setting up trading system...")
            self._setup_trading_system()
            
            # Initialize portfolio system
            logger.info("Setting up portfolio system...")
            self._setup_portfolio_system()
            
            # Update system status
            self._update_system_status()
            
            logger.info("System initialization complete")
            return True
        
        except Exception as e:
            logger.error(f"System initialization failed: {e}")
            return False
    
    def _setup_data_collection(self):
        """Setup data collection system"""
        # This would include setting up API connections, data validation, etc.
        pass
    
    def _setup_causal_system(self):
        """Setup causal analysis system"""
        # This would include initializing causal discovery algorithms
        pass
    
    def _setup_lstm_system(self):
        """Setup LSTM prediction system"""
        # This would include loading pre-trained models if available
        try:
            self.lstm_system.load_models()
            logger.info("Loaded pre-trained LSTM models")
        except:
            logger.info("No pre-trained models found, will train new ones")
    
    def _setup_trading_system(self):
        """Setup trading system"""
        # This would include setting up exchange connections, risk parameters, etc.
        pass
    
    def _setup_portfolio_system(self):
        """Setup portfolio optimization system"""
        # Add crypto assets to portfolio
        crypto_assets = {
            'bitcoin': ('Bitcoin', 1000000000000, 0.9),
            'ethereum': ('Ethereum', 400000000000, 0.8),
            'binancecoin': ('Binance Coin', 50000000000, 0.7),
            'cardano': ('Cardano', 20000000000, 0.6),
            'solana': ('Solana', 30000000000, 0.7)
        }
        
        for symbol, (name, market_cap, liquidity) in crypto_assets.items():
            self.portfolio_system.add_asset(symbol, name, AssetClass.CRYPTO, market_cap, liquidity)
    
    def run_trading_session(self, symbol: str = 'bitcoin') -> TradingSession:
        """Run a complete trading session"""
        session_id = f"session_{int(datetime.now().timestamp())}"
        start_time = datetime.now()
        
        logger.info(f"Starting trading session {session_id} for {symbol}")
        
        try:
            # Collect fresh data
            logger.info("Collecting market data...")
            end_date = datetime.now()
            start_date = end_date - timedelta(days=self.data_lookback_days)
            
            data = self.data_collector.get_combined_dataset(symbol, start_date, end_date)
            
            if data.empty:
                raise Exception("No data collected")
            
            logger.info(f"Collected {len(data)} data points")
            
            # Update causal system
            logger.info("Updating causal analysis...")
            if self.causal_system.graph is None:
                # Initial causal discovery
                causal_graph = self.causal_system.discover_causal_graph(data)
            else:
                # Update existing graph
                causal_graph = self.causal_system.update_causal_graph(data)
            
            # Train/update LSTM models
            logger.info("Training LSTM models...")
            for model_type in ['short_term', 'medium_term', 'long_term']:
                try:
                    X, y, features = self.lstm_system.prepare_data(data, model_type)
                    if len(X) > 100:  # Minimum data requirement
                        model = self.lstm_system.train_model(model_type, X, y, features)
                        logger.info(f"Trained {model_type} model")
                except Exception as e:
                    logger.warning(f"Failed to train {model_type} model: {e}")
            
            # Run trading system
            logger.info("Running trading system...")
            trading_result = self.trading_system.run_trading_session(data, symbol)
            
            # Run portfolio optimization
            logger.info("Running portfolio optimization...")
            portfolio_allocation = self.portfolio_system.rebalance_portfolio(data)
            
            # Calculate performance
            portfolio_performance = self.portfolio_system.calculate_portfolio_performance(data)
            
            # Create session result
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds() / 60
            
            session = TradingSession(
                session_id=session_id,
                start_time=start_time,
                end_time=end_time,
                duration_minutes=duration,
                signals_generated=trading_result['signals_generated'],
                trades_executed=trading_result['trades_executed'],
                trades_closed=trading_result['trades_closed'],
                portfolio_performance=portfolio_performance,
                trading_performance=trading_result['trade_analysis'],
                system_metrics=self._get_system_metrics()
            )
            
            # Store session
            self.session_history.append(session)
            
            # Update system status
            self._update_system_status()
            
            # Save session results
            self._save_session_results(session)
            
            logger.info(f"Trading session {session_id} completed in {duration:.1f} minutes")
            
            return session
        
        except Exception as e:
            logger.error(f"Trading session failed: {e}")
            # Create failed session record
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds() / 60
            
            session = TradingSession(
                session_id=session_id,
                start_time=start_time,
                end_time=end_time,
                duration_minutes=duration,
                signals_generated=0,
                trades_executed=0,
                trades_closed=0,
                portfolio_performance={},
                trading_performance={},
                system_metrics={}
            )
            
            self.session_history.append(session)
            return session
    
    def run_continuous_trading(self, duration_hours: int = 24):
        """Run continuous trading for specified duration"""
        logger.info(f"Starting continuous trading for {duration_hours} hours")
        
        self.is_running = True
        start_time = datetime.now()
        end_time = start_time + timedelta(hours=duration_hours)
        
        session_count = 0
        
        while self.is_running and datetime.now() < end_time:
            try:
                # Run trading session for each symbol
                for symbol in self.symbols:
                    if not self.is_running:
                        break
                    
                    session = self.run_trading_session(symbol)
                    session_count += 1
                    
                    logger.info(f"Completed session {session_count} for {symbol}")
                
                # Wait before next update
                if self.is_running:
                    logger.info(f"Waiting {self.update_frequency} seconds before next update...")
                    import time
                    time.sleep(self.update_frequency)
            
            except KeyboardInterrupt:
                logger.info("Trading stopped by user")
                self.is_running = False
                break
            except Exception as e:
                logger.error(f"Error in continuous trading: {e}")
                continue
        
        self.is_running = False
        logger.info(f"Continuous trading completed. Ran {session_count} sessions")
    
    def stop_trading(self):
        """Stop continuous trading"""
        self.is_running = False
        logger.info("Trading stopped")
    
    def _get_system_metrics(self) -> Dict[str, Any]:
        """Get comprehensive system metrics"""
        metrics = {
            'causal_graph_stability': 0.0,
            'lstm_model_performance': {},
            'trading_performance': {},
            'portfolio_performance': {},
            'data_quality': 0.0,
            'system_uptime': 0.0
        }
        
        # Causal system metrics
        if self.causal_system.graph:
            summary = self.causal_system.get_graph_summary()
            metrics['causal_graph_stability'] = summary.get('stability_score', 0.0)
        
        # LSTM system metrics
        lstm_performance = self.lstm_system.get_performance_summary()
        metrics['lstm_model_performance'] = lstm_performance
        
        # Trading system metrics
        trading_summary = self.trading_system.get_portfolio_summary()
        metrics['trading_performance'] = trading_summary
        
        # Portfolio system metrics
        portfolio_summary = self.portfolio_system.get_portfolio_summary()
        metrics['portfolio_performance'] = portfolio_summary
        
        return metrics
    
    def _update_system_status(self):
        """Update system status and health"""
        errors = []
        
        # Check data collector
        data_status = "healthy"
        try:
            # Test data collection
            test_data = self.data_collector.get_combined_dataset('bitcoin', 
                datetime.now() - timedelta(days=1), datetime.now())
            if test_data.empty:
                data_status = "warning"
                errors.append("Data collection returned empty dataset")
        except Exception as e:
            data_status = "error"
            errors.append(f"Data collection error: {e}")
        
        # Check causal system
        causal_status = "healthy"
        if not self.causal_system.graph:
            causal_status = "warning"
            errors.append("Causal system not initialized")
        
        # Check LSTM system
        lstm_status = "healthy"
        if not self.lstm_system.models:
            lstm_status = "warning"
            errors.append("LSTM models not trained")
        
        # Check trading system
        trading_status = "healthy"
        if not hasattr(self.trading_system, 'portfolio'):
            trading_status = "error"
            errors.append("Trading system not initialized")
        
        # Check portfolio system
        portfolio_status = "healthy"
        if not self.portfolio_system.assets:
            portfolio_status = "warning"
            errors.append("Portfolio system has no assets")
        
        # Determine overall health
        if any(status == "error" for status in [data_status, causal_status, lstm_status, trading_status, portfolio_status]):
            overall_health = "error"
        elif any(status == "warning" for status in [data_status, causal_status, lstm_status, trading_status, portfolio_status]):
            overall_health = "warning"
        else:
            overall_health = "healthy"
        
        self.system_status = SystemStatus(
            timestamp=datetime.now(),
            data_collector_status=data_status,
            causal_system_status=causal_status,
            lstm_system_status=lstm_status,
            trading_system_status=trading_status,
            portfolio_system_status=portfolio_status,
            overall_health=overall_health,
            last_update=datetime.now(),
            errors=errors
        )
    
    def _save_session_results(self, session: TradingSession):
        """Save session results to file"""
        try:
            filename = f"output/session_{session.session_id}.json"
            with open(filename, 'w') as f:
                json.dump(asdict(session), f, default=str, indent=2)
        except Exception as e:
            logger.error(f"Failed to save session results: {e}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        if self.system_status is None:
            self._update_system_status()
        
        return {
            'timestamp': self.system_status.timestamp,
            'overall_health': self.system_status.overall_health,
            'data_collector': self.system_status.data_collector_status,
            'causal_system': self.system_status.causal_system_status,
            'lstm_system': self.system_status.lstm_system_status,
            'trading_system': self.system_status.trading_system_status,
            'portfolio_system': self.system_status.portfolio_system_status,
            'errors': self.system_status.errors,
            'is_running': self.is_running
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        if not self.session_history:
            return {}
        
        # Calculate overall metrics
        total_sessions = len(self.session_history)
        successful_sessions = len([s for s in self.session_history if s.trades_executed > 0])
        
        # Trading performance
        total_signals = sum(s.signals_generated for s in self.session_history)
        total_trades = sum(s.trades_executed for s in self.session_history)
        total_closed = sum(s.trades_closed for s in self.session_history)
        
        # Portfolio performance
        portfolio_returns = [s.portfolio_performance.get('total_return', 0) for s in self.session_history]
        avg_return = np.mean(portfolio_returns) if portfolio_returns else 0
        
        # System metrics
        avg_duration = np.mean([s.duration_minutes for s in self.session_history])
        
        summary = {
            'total_sessions': total_sessions,
            'successful_sessions': successful_sessions,
            'success_rate': successful_sessions / total_sessions if total_sessions > 0 else 0,
            'total_signals': total_signals,
            'total_trades': total_trades,
            'total_closed': total_closed,
            'avg_session_duration': avg_duration,
            'avg_portfolio_return': avg_return,
            'system_uptime': self._calculate_uptime(),
            'last_session': self.session_history[-1].end_time if self.session_history else None
        }
        
        return summary
    
    def _calculate_uptime(self) -> float:
        """Calculate system uptime percentage"""
        if not self.session_history:
            return 0.0
        
        total_time = 0.0
        successful_time = 0.0
        
        for session in self.session_history:
            total_time += session.duration_minutes
            if session.trades_executed > 0:
                successful_time += session.duration_minutes
        
        return successful_time / total_time if total_time > 0 else 0.0
    
    def generate_report(self) -> str:
        """Generate comprehensive system report"""
        report = []
        report.append("=" * 80)
        report.append("INTEGRATED TRADING SYSTEM REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # System Status
        status = self.get_system_status()
        report.append("SYSTEM STATUS:")
        report.append(f"Overall Health: {status['overall_health'].upper()}")
        report.append(f"Data Collector: {status['data_collector']}")
        report.append(f"Causal System: {status['causal_system']}")
        report.append(f"LSTM System: {status['lstm_system']}")
        report.append(f"Trading System: {status['trading_system']}")
        report.append(f"Portfolio System: {status['portfolio_system']}")
        report.append("")
        
        # Performance Summary
        performance = self.get_performance_summary()
        if performance:
            report.append("PERFORMANCE SUMMARY:")
            report.append(f"Total Sessions: {performance['total_sessions']}")
            report.append(f"Success Rate: {performance['success_rate']:.1%}")
            report.append(f"Total Signals: {performance['total_signals']}")
            report.append(f"Total Trades: {performance['total_trades']}")
            report.append(f"Average Return: {performance['avg_portfolio_return']:.2%}")
            report.append(f"System Uptime: {performance['system_uptime']:.1%}")
            report.append("")
        
        # Recent Sessions
        if self.session_history:
            report.append("RECENT SESSIONS:")
            for session in self.session_history[-5:]:  # Last 5 sessions
                report.append(f"Session {session.session_id}: {session.trades_executed} trades, "
                            f"{session.duration_minutes:.1f} min")
            report.append("")
        
        # Errors
        if status['errors']:
            report.append("ERRORS:")
            for error in status['errors']:
                report.append(f"- {error}")
            report.append("")
        
        report.append("=" * 80)
        
        return "\n".join(report)

# Example usage
if __name__ == "__main__":
    # Initialize integrated system
    system = IntegratedTradingSystem()
    
    # Initialize system
    if system.initialize_system():
        print("System initialized successfully")
        
        # Run a single trading session
        session = system.run_trading_session('bitcoin')
        print(f"Session completed: {session.trades_executed} trades executed")
        
        # Get system status
        status = system.get_system_status()
        print(f"System health: {status['overall_health']}")
        
        # Generate report
        report = system.generate_report()
        print("\n" + report)
        
    else:
        print("System initialization failed")







