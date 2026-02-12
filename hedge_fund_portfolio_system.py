"""
Hedge Fund Portfolio Optimization System
Implements Black-Litterman, Risk Parity, and advanced portfolio management
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from enum import Enum
import cvxpy as cp
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf, EmpiricalCovariance
import warnings
warnings.filterwarnings('ignore')

from config import config
from causal_dag_system import CausalDAGSystem
from lstm_prediction_system import LSTMPredictionSystem

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AssetClass(Enum):
    CRYPTO = "crypto"
    EQUITY = "equity"
    BOND = "bond"
    COMMODITY = "commodity"
    CASH = "cash"

@dataclass
class Asset:
    """Individual asset in the portfolio"""
    symbol: str
    name: str
    asset_class: AssetClass
    expected_return: float
    volatility: float
    weight: float
    market_cap: float
    liquidity_score: float

@dataclass
class PortfolioView:
    """Portfolio view for Black-Litterman model"""
    asset: str
    expected_return: float
    confidence: float
    source: str  # 'causal', 'lstm', 'fundamental'

@dataclass
class PortfolioAllocation:
    """Portfolio allocation result"""
    assets: Dict[str, float]
    expected_return: float
    expected_volatility: float
    sharpe_ratio: float
    max_drawdown: float
    var_95: float
    cvar_95: float
    diversification_ratio: float
    timestamp: datetime

class HedgeFundPortfolioSystem:
    """Main hedge fund portfolio optimization system"""
    
    def __init__(self, causal_system: CausalDAGSystem, lstm_system: LSTMPredictionSystem):
        self.causal_system = causal_system
        self.lstm_system = lstm_system
        
        # Portfolio state
        self.assets = {}
        self.current_allocation = None
        self.allocation_history = []
        self.performance_history = []
        
        # Risk parameters
        self.risk_budget = config.portfolio.risk_budget
        self.target_return = config.portfolio.target_return
        self.max_volatility = config.portfolio.max_volatility
        self.rebalance_frequency = config.portfolio.rebalance_frequency
        
        # Black-Litterman parameters
        self.tau = config.portfolio.tau
        self.risk_aversion = config.portfolio.risk_aversion
        
        # Market data
        self.market_data = {}
        self.correlation_matrix = None
        self.covariance_matrix = None
        
    def add_asset(self, symbol: str, name: str, asset_class: AssetClass, 
                  market_cap: float = 0.0, liquidity_score: float = 1.0):
        """Add an asset to the portfolio universe"""
        asset = Asset(
            symbol=symbol,
            name=name,
            asset_class=asset_class,
            expected_return=0.0,
            volatility=0.0,
            weight=0.0,
            market_cap=market_cap,
            liquidity_score=liquidity_score
        )
        
        self.assets[symbol] = asset
        logger.info(f"Added asset {symbol} ({name}) to portfolio universe")
    
    def update_market_data(self, data: pd.DataFrame):
        """Update market data for all assets"""
        logger.info("Updating market data")
        
        for symbol in self.assets.keys():
            if symbol in data.columns:
                # Calculate returns
                returns = data[symbol].pct_change().dropna()
                
                # Store market data
                self.market_data[symbol] = {
                    'returns': returns,
                    'price': data[symbol].iloc[-1],
                    'volatility': returns.std() * np.sqrt(252),
                    'last_updated': datetime.now()
                }
        
        # Update correlation and covariance matrices
        self._update_correlation_matrices()
        
        logger.info(f"Updated market data for {len(self.market_data)} assets")
    
    def _update_correlation_matrices(self):
        """Update correlation and covariance matrices"""
        if len(self.market_data) < 2:
            return
        
        # Create returns matrix
        returns_data = {}
        for symbol, data in self.market_data.items():
            returns_data[symbol] = data['returns']
        
        returns_df = pd.DataFrame(returns_data)
        returns_df = returns_df.dropna()
        
        if len(returns_df) < 10:
            logger.warning("Insufficient data for correlation calculation")
            return
        
        # Calculate correlation matrix
        self.correlation_matrix = returns_df.corr()
        
        # Calculate covariance matrix using Ledoit-Wolf shrinkage
        try:
            lw = LedoitWolf()
            self.covariance_matrix = lw.fit(returns_df).covariance_
        except:
            # Fallback to empirical covariance
            self.covariance_matrix = returns_df.cov().values * 252  # Annualized
        
        logger.info("Updated correlation and covariance matrices")
    
    def generate_portfolio_views(self, data: pd.DataFrame) -> List[PortfolioView]:
        """Generate portfolio views using causal and LSTM analysis"""
        views = []
        
        # Generate causal views
        causal_views = self._generate_causal_views(data)
        views.extend(causal_views)
        
        # Generate LSTM views
        lstm_views = self._generate_lstm_views(data)
        views.extend(lstm_views)
        
        # Generate fundamental views
        fundamental_views = self._generate_fundamental_views(data)
        views.extend(fundamental_views)
        
        logger.info(f"Generated {len(views)} portfolio views")
        return views
    
    def _generate_causal_views(self, data: pd.DataFrame) -> List[PortfolioView]:
        """Generate views based on causal analysis"""
        views = []
        
        if not self.causal_system or not self.causal_system.graph:
            return views
        
        for symbol in self.assets.keys():
            if symbol in data.columns:
                # Get causal features for this asset
                causal_features = self.causal_system.get_causal_features(symbol)
                
                if causal_features:
                    # Calculate expected return based on causal strength
                    causal_strength = self._calculate_asset_causal_strength(symbol, causal_features)
                    
                    # Estimate expected return (simplified)
                    expected_return = causal_strength * 0.1  # 10% max return
                    confidence = min(causal_strength * 2, 1.0)
                    
                    view = PortfolioView(
                        asset=symbol,
                        expected_return=expected_return,
                        confidence=confidence,
                        source='causal'
                    )
                    views.append(view)
        
        return views
    
    def _generate_lstm_views(self, data: pd.DataFrame) -> List[PortfolioView]:
        """Generate views based on LSTM predictions"""
        views = []
        
        for symbol in self.assets.keys():
            if symbol in data.columns:
                try:
                    # Get LSTM predictions
                    predictions = self.lstm_system.predict_ensemble(data)
                    
                    # Combine predictions from different timeframes
                    avg_confidence = np.mean([pred.confidence for pred in predictions.values()])
                    avg_direction = np.mean([1 if pred.direction == 'up' else -1 for pred in predictions.values()])
                    
                    # Convert to expected return
                    expected_return = avg_direction * avg_confidence * 0.05  # 5% max return
                    confidence = avg_confidence
                    
                    view = PortfolioView(
                        asset=symbol,
                        expected_return=expected_return,
                        confidence=confidence,
                        source='lstm'
                    )
                    views.append(view)
                
                except Exception as e:
                    logger.warning(f"Failed to generate LSTM view for {symbol}: {e}")
        
        return views
    
    def _generate_fundamental_views(self, data: pd.DataFrame) -> List[PortfolioView]:
        """Generate views based on fundamental analysis"""
        views = []
        
        for symbol, asset in self.assets.items():
            if symbol in data.columns and symbol in self.market_data:
                # Calculate fundamental metrics
                returns = self.market_data[symbol]['returns']
                volatility = returns.std() * np.sqrt(252)
                
                # Simple momentum-based expected return
                recent_return = returns.tail(20).mean() * 252  # Annualized
                expected_return = recent_return * 0.5  # Dampened momentum
                
                # Confidence based on volatility (lower vol = higher confidence)
                confidence = max(0.1, 1.0 - volatility / 0.5)  # Normalize by 50% vol
                
                view = PortfolioView(
                    asset=symbol,
                    expected_return=expected_return,
                    confidence=confidence,
                    source='fundamental'
                )
                views.append(view)
        
        return views
    
    def _calculate_asset_causal_strength(self, symbol: str, causal_features: List[str]) -> float:
        """Calculate causal strength for an asset"""
        if not self.causal_system.graph:
            return 0.5
        
        total_strength = 0.0
        count = 0
        
        for feature in causal_features:
            strength = self.causal_system._get_causal_strength(feature, symbol)
            total_strength += strength
            count += 1
        
        return total_strength / count if count > 0 else 0.5
    
    def optimize_portfolio(self, views: List[PortfolioView] = None) -> PortfolioAllocation:
        """Optimize portfolio using Black-Litterman model"""
        logger.info("Starting portfolio optimization")
        
        if not self.assets or not self.covariance_matrix is not None:
            raise ValueError("Insufficient data for portfolio optimization")
        
        # Get asset symbols
        symbols = list(self.assets.keys())
        n_assets = len(symbols)
        
        if n_assets == 0:
            raise ValueError("No assets in portfolio")
        
        # Calculate market equilibrium returns
        market_returns = self._calculate_market_equilibrium_returns()
        
        # Apply Black-Litterman model
        if views:
            optimized_returns, optimized_weights = self._black_litterman_optimization(
                market_returns, views, symbols
            )
        else:
            # Use market equilibrium
            optimized_returns = market_returns
            optimized_weights = self._calculate_market_cap_weights(symbols)
        
        # Apply risk parity constraints
        risk_parity_weights = self._apply_risk_parity_constraints(optimized_weights, symbols)
        
        # Calculate portfolio metrics
        portfolio_metrics = self._calculate_portfolio_metrics(risk_parity_weights, symbols)
        
        # Create allocation
        allocation = PortfolioAllocation(
            assets=dict(zip(symbols, risk_parity_weights)),
            expected_return=portfolio_metrics['expected_return'],
            expected_volatility=portfolio_metrics['expected_volatility'],
            sharpe_ratio=portfolio_metrics['sharpe_ratio'],
            max_drawdown=portfolio_metrics['max_drawdown'],
            var_95=portfolio_metrics['var_95'],
            cvar_95=portfolio_metrics['cvar_95'],
            diversification_ratio=portfolio_metrics['diversification_ratio'],
            timestamp=datetime.now()
        )
        
        # Update current allocation
        self.current_allocation = allocation
        self.allocation_history.append(allocation)
        
        # Update asset weights
        for symbol, weight in allocation.assets.items():
            self.assets[symbol].weight = weight
        
        logger.info(f"Portfolio optimization complete: {allocation.expected_return:.2%} return, "
                   f"{allocation.expected_volatility:.2%} volatility")
        
        return allocation
    
    def _calculate_market_equilibrium_returns(self) -> np.ndarray:
        """Calculate market equilibrium returns using CAPM"""
        symbols = list(self.assets.keys())
        n_assets = len(symbols)
        
        # Market cap weights
        market_caps = [self.assets[symbol].market_cap for symbol in symbols]
        total_market_cap = sum(market_caps)
        
        if total_market_cap == 0:
            # Equal weights if no market cap data
            weights = np.ones(n_assets) / n_assets
        else:
            weights = np.array(market_caps) / total_market_cap
        
        # Risk-free rate (assume 2%)
        risk_free_rate = 0.02
        
        # Market return (assume 8%)
        market_return = 0.08
        
        # Calculate equilibrium returns
        equilibrium_returns = risk_free_rate + self.risk_aversion * np.dot(self.covariance_matrix, weights)
        
        return equilibrium_returns
    
    def _black_litterman_optimization(self, market_returns: np.ndarray, 
                                    views: List[PortfolioView], symbols: List[str]) -> Tuple[np.ndarray, np.ndarray]:
        """Apply Black-Litterman model"""
        n_assets = len(symbols)
        
        # Create view matrices
        P = np.zeros((len(views), n_assets))
        Q = np.zeros(len(views))
        Omega = np.zeros((len(views), len(views)))
        
        for i, view in enumerate(views):
            if view.asset in symbols:
                asset_idx = symbols.index(view.asset)
                P[i, asset_idx] = 1.0
                Q[i] = view.expected_return
                Omega[i, i] = 1.0 / view.confidence if view.confidence > 0 else 1.0
        
        # Black-Litterman formula
        tau = self.tau
        Sigma = self.covariance_matrix
        
        # Calculate M1 and M2 matrices
        M1 = np.linalg.inv(tau * Sigma)
        M2 = np.dot(P.T, np.dot(np.linalg.inv(Omega), P))
        M3 = np.dot(P.T, np.dot(np.linalg.inv(Omega), Q))
        
        # Calculate new expected returns
        new_returns = np.dot(np.linalg.inv(M1 + M2), np.dot(M1, market_returns) + M3)
        
        # Calculate new covariance matrix
        new_covariance = np.linalg.inv(M1 + M2)
        
        # Optimize weights using mean-variance optimization
        weights = self._mean_variance_optimization(new_returns, new_covariance)
        
        return new_returns, weights
    
    def _mean_variance_optimization(self, expected_returns: np.ndarray, 
                                  covariance_matrix: np.ndarray) -> np.ndarray:
        """Mean-variance optimization"""
        n_assets = len(expected_returns)
        
        # Define optimization problem
        weights = cp.Variable(n_assets)
        
        # Objective: maximize Sharpe ratio (minimize negative Sharpe)
        portfolio_return = cp.sum(cp.multiply(expected_returns, weights))
        portfolio_variance = cp.quad_form(weights, covariance_matrix)
        
        objective = cp.Minimize(portfolio_variance - self.risk_aversion * portfolio_return)
        
        # Constraints
        constraints = [
            cp.sum(weights) == 1,  # Weights sum to 1
            weights >= 0,  # No short selling
            weights <= 0.4  # Maximum 40% in any single asset
        ]
        
        # Solve optimization
        problem = cp.Problem(objective, constraints)
        problem.solve()
        
        if problem.status == cp.OPTIMAL:
            return weights.value
        else:
            logger.warning("Optimization failed, using equal weights")
            return np.ones(n_assets) / n_assets
    
    def _apply_risk_parity_constraints(self, weights: np.ndarray, symbols: List[str]) -> np.ndarray:
        """Apply risk parity constraints"""
        if self.covariance_matrix is None:
            return weights
        
        # Calculate risk contributions
        portfolio_variance = np.dot(weights, np.dot(self.covariance_matrix, weights))
        risk_contributions = np.multiply(weights, np.dot(self.covariance_matrix, weights)) / portfolio_variance
        
        # Target risk contributions (equal risk)
        target_risk = 1.0 / len(symbols)
        
        # Adjust weights to achieve risk parity
        risk_parity_weights = weights.copy()
        
        for i in range(len(symbols)):
            if risk_contributions[i] > target_risk * 1.5:  # Reduce if too much risk
                risk_parity_weights[i] *= 0.8
            elif risk_contributions[i] < target_risk * 0.5:  # Increase if too little risk
                risk_parity_weights[i] *= 1.2
        
        # Renormalize
        risk_parity_weights = risk_parity_weights / np.sum(risk_parity_weights)
        
        return risk_parity_weights
    
    def _calculate_market_cap_weights(self, symbols: List[str]) -> np.ndarray:
        """Calculate market capitalization weights"""
        market_caps = [self.assets[symbol].market_cap for symbol in symbols]
        total_market_cap = sum(market_caps)
        
        if total_market_cap == 0:
            return np.ones(len(symbols)) / len(symbols)
        
        weights = np.array(market_caps) / total_market_cap
        return weights
    
    def _calculate_portfolio_metrics(self, weights: np.ndarray, symbols: List[str]) -> Dict[str, float]:
        """Calculate portfolio performance metrics"""
        if self.covariance_matrix is None:
            return {
                'expected_return': 0.0,
                'expected_volatility': 0.0,
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'var_95': 0.0,
                'cvar_95': 0.0,
                'diversification_ratio': 0.0
            }
        
        # Expected return
        expected_returns = np.array([self.assets[symbol].expected_return for symbol in symbols])
        portfolio_return = np.dot(weights, expected_returns)
        
        # Expected volatility
        portfolio_variance = np.dot(weights, np.dot(self.covariance_matrix, weights))
        portfolio_volatility = np.sqrt(portfolio_variance)
        
        # Sharpe ratio
        risk_free_rate = 0.02
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility if portfolio_volatility > 0 else 0
        
        # VaR and CVaR (simplified)
        var_95 = -1.645 * portfolio_volatility  # 95% VaR
        cvar_95 = -2.33 * portfolio_volatility  # 95% CVaR
        
        # Diversification ratio
        weighted_vol = np.dot(weights, np.sqrt(np.diag(self.covariance_matrix)))
        diversification_ratio = weighted_vol / portfolio_volatility if portfolio_volatility > 0 else 0
        
        return {
            'expected_return': portfolio_return,
            'expected_volatility': portfolio_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': 0.0,  # Would need historical data
            'var_95': var_95,
            'cvar_95': cvar_95,
            'diversification_ratio': diversification_ratio
        }
    
    def rebalance_portfolio(self, data: pd.DataFrame) -> PortfolioAllocation:
        """Rebalance portfolio based on current market conditions"""
        logger.info("Rebalancing portfolio")
        
        # Update market data
        self.update_market_data(data)
        
        # Generate new views
        views = self.generate_portfolio_views(data)
        
        # Optimize portfolio
        allocation = self.optimize_portfolio(views)
        
        # Check if rebalancing is needed
        if self._should_rebalance(allocation):
            logger.info("Portfolio rebalancing required")
            return allocation
        else:
            logger.info("No rebalancing needed")
            return self.current_allocation
    
    def _should_rebalance(self, new_allocation: PortfolioAllocation) -> bool:
        """Check if portfolio should be rebalanced"""
        if self.current_allocation is None:
            return True
        
        # Check if weights have changed significantly
        threshold = 0.05  # 5% threshold
        
        for symbol in new_allocation.assets:
            if symbol in self.current_allocation.assets:
                weight_change = abs(new_allocation.assets[symbol] - self.current_allocation.assets[symbol])
                if weight_change > threshold:
                    return True
        
        return False
    
    def calculate_portfolio_performance(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Calculate portfolio performance metrics"""
        if not self.current_allocation:
            return {}
        
        # Calculate returns for each asset
        asset_returns = {}
        for symbol in self.current_allocation.assets:
            if symbol in data.columns:
                returns = data[symbol].pct_change().dropna()
                asset_returns[symbol] = returns
        
        if not asset_returns:
            return {}
        
        # Calculate portfolio returns
        portfolio_returns = pd.Series(0.0, index=data.index)
        for symbol, weight in self.current_allocation.assets.items():
            if symbol in asset_returns:
                portfolio_returns += weight * asset_returns[symbol]
        
        # Calculate performance metrics
        total_return = (1 + portfolio_returns).prod() - 1
        annualized_return = (1 + total_return) ** (252 / len(portfolio_returns)) - 1
        volatility = portfolio_returns.std() * np.sqrt(252)
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        # Calculate maximum drawdown
        cumulative_returns = (1 + portfolio_returns).cumprod()
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Calculate VaR and CVaR
        var_95 = portfolio_returns.quantile(0.05)
        cvar_95 = portfolio_returns[portfolio_returns <= var_95].mean()
        
        performance = {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'var_95': var_95,
            'cvar_95': cvar_95,
            'start_date': data.index[0],
            'end_date': data.index[-1],
            'num_periods': len(portfolio_returns)
        }
        
        # Store performance history
        self.performance_history.append({
            'timestamp': datetime.now(),
            'performance': performance
        })
        
        return performance
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get comprehensive portfolio summary"""
        summary = {
            'current_allocation': self.current_allocation,
            'num_assets': len(self.assets),
            'total_allocations': len(self.allocation_history),
            'performance_history': len(self.performance_history)
        }
        
        if self.current_allocation:
            summary.update({
                'expected_return': self.current_allocation.expected_return,
                'expected_volatility': self.current_allocation.expected_volatility,
                'sharpe_ratio': self.current_allocation.sharpe_ratio,
                'diversification_ratio': self.current_allocation.diversification_ratio
            })
        
        return summary

# Example usage
if __name__ == "__main__":
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    
    data = pd.DataFrame({
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='D'),
        'BTC': np.cumsum(np.random.randn(n_samples) * 0.02) + 50000,
        'ETH': np.cumsum(np.random.randn(n_samples) * 0.025) + 3000,
        'BNB': np.cumsum(np.random.randn(n_samples) * 0.03) + 300,
        'ADA': np.cumsum(np.random.randn(n_samples) * 0.04) + 0.5,
        'SOL': np.cumsum(np.random.randn(n_samples) * 0.035) + 100
    })
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    lstm_system = LSTMPredictionSystem(causal_system)
    
    # Initialize portfolio system
    portfolio_system = HedgeFundPortfolioSystem(causal_system, lstm_system)
    
    # Add assets
    portfolio_system.add_asset('BTC', 'Bitcoin', AssetClass.CRYPTO, 1000000000000, 0.9)
    portfolio_system.add_asset('ETH', 'Ethereum', AssetClass.CRYPTO, 400000000000, 0.8)
    portfolio_system.add_asset('BNB', 'Binance Coin', AssetClass.CRYPTO, 50000000000, 0.7)
    portfolio_system.add_asset('ADA', 'Cardano', AssetClass.CRYPTO, 20000000000, 0.6)
    portfolio_system.add_asset('SOL', 'Solana', AssetClass.CRYPTO, 30000000000, 0.7)
    
    # Update market data
    portfolio_system.update_market_data(data)
    
    # Generate views and optimize
    views = portfolio_system.generate_portfolio_views(data)
    allocation = portfolio_system.optimize_portfolio(views)
    
    print("Portfolio Allocation:")
    for symbol, weight in allocation.assets.items():
        print(f"{symbol}: {weight:.2%}")
    
    print(f"\nExpected Return: {allocation.expected_return:.2%}")
    print(f"Expected Volatility: {allocation.expected_volatility:.2%}")
    print(f"Sharpe Ratio: {allocation.sharpe_ratio:.2f}")
    print(f"Diversification Ratio: {allocation.diversification_ratio:.2f}")
    
    # Calculate performance
    performance = portfolio_system.calculate_portfolio_performance(data)
    print(f"\nPerformance Metrics:")
    print(f"Total Return: {performance.get('total_return', 0):.2%}")
    print(f"Annualized Return: {performance.get('annualized_return', 0):.2%}")
    print(f"Volatility: {performance.get('volatility', 0):.2%}")
    print(f"Max Drawdown: {performance.get('max_drawdown', 0):.2%}")







