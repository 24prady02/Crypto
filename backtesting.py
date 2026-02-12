"""
Backtesting Engine for Trading System
Evaluates strategy performance on historical data with comprehensive metrics
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime

class TradingBacktester:
    """Comprehensive backtesting engine with performance metrics"""
    
    def __init__(self, initial_capital: float = 100000, commission: float = 0.001):
        self.initial_capital = initial_capital
        self.commission = commission
        self.trades = []
        self.portfolio_history = []
        
    def backtest_strategy(self,
                         portfolio_weights: Dict[str, float],
                         price_data: Dict[str, pd.DataFrame],
                         signals: Dict[str, pd.DataFrame] = None,
                         rebalance_frequency: str = 'monthly') -> Dict[str, Any]:
        """
        Backtest a portfolio strategy on historical data
        
        Args:
            portfolio_weights: Target weights for each asset
            price_data: Historical price data for each asset
            signals: Optional trading signals for tactical adjustments
            rebalance_frequency: 'daily', 'weekly', 'monthly', 'quarterly'
        
        Returns:
            Dictionary with backtest results and performance metrics
        """
        
        try:
            # Prepare aligned data
            aligned_data = self._align_price_data(price_data)
            if aligned_data.empty:
                logging.error("No aligned price data for backtesting")
                return {}
            
            # Initialize portfolio
            cash = self.initial_capital
            positions = {asset: 0 for asset in portfolio_weights.keys()}
            portfolio_values = []
            dates = aligned_data.index
            
            # Determine rebalance days
            rebalance_days = self._get_rebalance_days(dates, rebalance_frequency)
            
            # Run backtest
            for i, date in enumerate(dates):
                current_prices = aligned_data.loc[date]
                
                # Rebalance on rebalance days
                if i == 0 or date in rebalance_days:
                    cash, positions = self._rebalance_portfolio(
                        portfolio_weights, current_prices, cash, positions, signals, date
                    )
                
                # Calculate portfolio value
                portfolio_value = cash + sum(
                    positions[asset] * current_prices.get(asset, 0)
                    for asset in positions
                )
                
                portfolio_values.append({
                    'date': date,
                    'portfolio_value': portfolio_value,
                    'cash': cash,
                    **{f'{asset}_position': positions[asset] for asset in positions}
                })
            
            # Convert to DataFrame
            portfolio_df = pd.DataFrame(portfolio_values).set_index('date')
            
            # Calculate performance metrics
            metrics = self._calculate_performance_metrics(portfolio_df, aligned_data)
            
            # Calculate returns and drawdown
            returns = portfolio_df['portfolio_value'].pct_change()
            drawdown = self._calculate_drawdown(portfolio_df['portfolio_value'])
            
            return {
                'portfolio_value': portfolio_df['portfolio_value'],
                'returns': returns,
                'drawdown': drawdown,
                'positions': portfolio_df.drop(columns=['portfolio_value', 'cash']),
                'metrics': metrics,
                'trades': self.trades,
                'final_value': portfolio_df['portfolio_value'].iloc[-1],
                'total_return': (portfolio_df['portfolio_value'].iloc[-1] / self.initial_capital - 1) * 100
            }
            
        except Exception as e:
            logging.error(f"Backtesting failed: {e}")
            return {}
    
    def backtest_with_signals(self,
                             base_weights: Dict[str, float],
                             signals: Dict[str, pd.DataFrame],
                             price_data: Dict[str, pd.DataFrame],
                             signal_sensitivity: float = 0.5) -> Dict[str, Any]:
        """
        Backtest strategy with dynamic position sizing based on signals
        
        Args:
            base_weights: Base portfolio weights
            signals: Trading signals for each asset
            price_data: Historical price data
            signal_sensitivity: How much to adjust weights based on signals (0-1)
        """
        
        try:
            aligned_data = self._align_price_data(price_data)
            if aligned_data.empty:
                return {}
            
            # Align signals with price data
            aligned_signals = {}
            for asset, signal_df in signals.items():
                if not signal_df.empty and asset in aligned_data.columns:
                    aligned_signals[asset] = signal_df.reindex(aligned_data.index, method='ffill')
            
            cash = self.initial_capital
            positions = {asset: 0 for asset in base_weights.keys()}
            portfolio_values = []
            
            for date in aligned_data.index:
                current_prices = aligned_data.loc[date]
                
                # Adjust weights based on signals
                adjusted_weights = base_weights.copy()
                for asset in base_weights:
                    if asset in aligned_signals:
                        signal_row = aligned_signals[asset].loc[date] if date in aligned_signals[asset].index else None
                        if signal_row is not None and 'final_signal' in signal_row.index:
                            signal = signal_row['final_signal']
                            # Adjust weight: increase for positive signals, decrease for negative
                            adjustment = signal * signal_sensitivity
                            adjusted_weights[asset] = max(0, base_weights[asset] * (1 + adjustment))
                
                # Normalize weights
                total_weight = sum(adjusted_weights.values())
                if total_weight > 0:
                    adjusted_weights = {k: v/total_weight for k, v in adjusted_weights.items()}
                
                # Rebalance
                cash, positions = self._rebalance_portfolio(
                    adjusted_weights, current_prices, cash, positions, None, date
                )
                
                # Calculate portfolio value
                portfolio_value = cash + sum(
                    positions[asset] * current_prices.get(asset, 0)
                    for asset in positions
                )
                
                portfolio_values.append({
                    'date': date,
                    'portfolio_value': portfolio_value,
                    'cash': cash
                })
            
            portfolio_df = pd.DataFrame(portfolio_values).set_index('date')
            metrics = self._calculate_performance_metrics(portfolio_df, aligned_data)
            returns = portfolio_df['portfolio_value'].pct_change()
            drawdown = self._calculate_drawdown(portfolio_df['portfolio_value'])
            
            return {
                'portfolio_value': portfolio_df['portfolio_value'],
                'returns': returns,
                'drawdown': drawdown,
                'metrics': metrics,
                'final_value': portfolio_df['portfolio_value'].iloc[-1],
                'total_return': (portfolio_df['portfolio_value'].iloc[-1] / self.initial_capital - 1) * 100
            }
            
        except Exception as e:
            logging.error(f"Signal-based backtesting failed: {e}")
            return {}
    
    def compare_strategies(self,
                          strategies: Dict[str, Dict[str, float]],
                          price_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Compare multiple portfolio strategies"""
        
        results = []
        
        for strategy_name, weights in strategies.items():
            logging.info(f"Backtesting strategy: {strategy_name}")
            backtest_result = self.backtest_strategy(weights, price_data)
            
            if backtest_result and 'metrics' in backtest_result:
                metrics = backtest_result['metrics']
                metrics['strategy'] = strategy_name
                metrics['final_value'] = backtest_result['final_value']
                metrics['total_return_pct'] = backtest_result['total_return']
                results.append(metrics)
        
        comparison_df = pd.DataFrame(results)
        
        if not comparison_df.empty:
            comparison_df = comparison_df.set_index('strategy')
            comparison_df = comparison_df.sort_values('sharpe_ratio', ascending=False)
        
        return comparison_df
    
    def _align_price_data(self, price_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Align price data across all assets"""
        
        price_series = []
        asset_names = []
        
        for asset, df in price_data.items():
            if 'Close' in df.columns and len(df) > 0:
                price_series.append(df['Close'])
                asset_names.append(asset)
        
        if not price_series:
            return pd.DataFrame()
        
        # Concatenate and align
        aligned = pd.concat(price_series, axis=1, join='inner')
        aligned.columns = asset_names
        
        # Forward fill missing values
        aligned = aligned.ffill()
        
        return aligned.dropna()
    
    def _get_rebalance_days(self, dates: pd.DatetimeIndex, 
                           frequency: str) -> pd.DatetimeIndex:
        """Get rebalancing days based on frequency"""
        
        if frequency == 'daily':
            return dates
        elif frequency == 'weekly':
            return dates[dates.to_series().dt.dayofweek == 0]  # Mondays
        elif frequency == 'monthly':
            return dates[dates.to_series().dt.is_month_start]
        elif frequency == 'quarterly':
            return dates[dates.to_series().dt.is_quarter_start]
        else:
            return dates[dates.to_series().dt.is_month_start]  # Default to monthly
    
    def _rebalance_portfolio(self,
                            target_weights: Dict[str, float],
                            current_prices: pd.Series,
                            cash: float,
                            positions: Dict[str, float],
                            signals: Dict = None,
                            date: pd.Timestamp = None) -> Tuple[float, Dict[str, float]]:
        """Rebalance portfolio to target weights"""
        
        # Calculate current portfolio value
        current_value = cash + sum(
            positions[asset] * current_prices.get(asset, 0)
            for asset in positions
        )
        
        # Calculate target positions
        new_positions = {}
        new_cash = cash
        
        for asset, target_weight in target_weights.items():
            if asset not in current_prices or pd.isna(current_prices[asset]) or current_prices[asset] <= 0:
                new_positions[asset] = positions.get(asset, 0)
                continue
            
            target_value = current_value * target_weight
            target_shares = target_value / current_prices[asset]
            
            current_shares = positions.get(asset, 0)
            shares_to_trade = target_shares - current_shares
            
            if abs(shares_to_trade) > 0.01:  # Only trade if meaningful difference
                trade_value = shares_to_trade * current_prices[asset]
                trade_cost = abs(trade_value) * self.commission
                
                # Execute trade
                new_cash -= trade_value + trade_cost
                new_positions[asset] = target_shares
                
                # Record trade
                self.trades.append({
                    'date': date,
                    'asset': asset,
                    'shares': shares_to_trade,
                    'price': current_prices[asset],
                    'value': trade_value,
                    'commission': trade_cost
                })
            else:
                new_positions[asset] = current_shares
        
        return new_cash, new_positions
    
    def _calculate_performance_metrics(self, 
                                      portfolio_df: pd.DataFrame,
                                      price_data: pd.DataFrame) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        
        portfolio_value = portfolio_df['portfolio_value']
        returns = portfolio_value.pct_change().dropna()
        
        # Basic metrics
        total_return = (portfolio_value.iloc[-1] / self.initial_capital - 1) * 100
        
        # Annualized metrics
        num_days = len(returns)
        years = num_days / 252
        annualized_return = ((portfolio_value.iloc[-1] / self.initial_capital) ** (1/years) - 1) * 100 if years > 0 else 0
        annualized_volatility = returns.std() * np.sqrt(252) * 100
        
        # Risk-adjusted metrics
        sharpe_ratio = (annualized_return / annualized_volatility) if annualized_volatility > 0 else 0
        
        # Downside risk
        downside_returns = returns[returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252) * 100
        sortino_ratio = (annualized_return / downside_volatility) if downside_volatility > 0 else 0
        
        # Drawdown metrics
        cumulative_returns = (1 + returns).cumprod()
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = drawdown.min() * 100
        
        # Win rate
        winning_days = len(returns[returns > 0])
        total_days = len(returns)
        win_rate = (winning_days / total_days * 100) if total_days > 0 else 0
        
        # Calmar ratio
        calmar_ratio = (annualized_return / abs(max_drawdown)) if max_drawdown != 0 else 0
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'annualized_volatility': annualized_volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'max_drawdown': max_drawdown,
            'calmar_ratio': calmar_ratio,
            'win_rate': win_rate
        }
    
    def _calculate_drawdown(self, portfolio_value: pd.Series) -> pd.Series:
        """Calculate drawdown series"""
        
        running_max = portfolio_value.expanding().max()
        drawdown = (portfolio_value - running_max) / running_max
        
        return drawdown
    
    def generate_performance_report(self, backtest_results: Dict[str, Any]) -> str:
        """Generate text performance report"""
        
        if not backtest_results or 'metrics' not in backtest_results:
            return "No backtest results available"
        
        metrics = backtest_results['metrics']
        
        report = []
        report.append("=" * 80)
        report.append("BACKTESTING PERFORMANCE REPORT")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        
        report.append(f"\n💼 PORTFOLIO PERFORMANCE")
        report.append(f"Initial Capital: ${self.initial_capital:,.2f}")
        report.append(f"Final Value: ${backtest_results.get('final_value', 0):,.2f}")
        report.append(f"Total Return: {backtest_results.get('total_return', 0):.2f}%")
        
        report.append(f"\n📊 RETURN METRICS")
        report.append(f"Annualized Return: {metrics.get('annualized_return', 0):.2f}%")
        report.append(f"Annualized Volatility: {metrics.get('annualized_volatility', 0):.2f}%")
        
        report.append(f"\n⚖️  RISK-ADJUSTED METRICS")
        report.append(f"Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.2f}")
        report.append(f"Sortino Ratio: {metrics.get('sortino_ratio', 0):.2f}")
        report.append(f"Calmar Ratio: {metrics.get('calmar_ratio', 0):.2f}")
        
        report.append(f"\n📉 RISK METRICS")
        report.append(f"Maximum Drawdown: {metrics.get('max_drawdown', 0):.2f}%")
        report.append(f"Win Rate: {metrics.get('win_rate', 0):.2f}%")
        
        # Performance interpretation
        sharpe = metrics.get('sharpe_ratio', 0)
        report.append(f"\n🎯 INTERPRETATION")
        if sharpe > 2.0:
            report.append("   ⭐ Excellent risk-adjusted performance")
        elif sharpe > 1.0:
            report.append("   ✅ Good risk-adjusted performance")
        elif sharpe > 0.5:
            report.append("   ⚠️  Acceptable performance")
        else:
            report.append("   ❌ Poor risk-adjusted performance")
        
        max_dd = abs(metrics.get('max_drawdown', 0))
        if max_dd < 10:
            report.append("   ⭐ Low drawdown risk")
        elif max_dd < 25:
            report.append("   ✅ Moderate drawdown risk")
        else:
            report.append("   ⚠️  High drawdown risk")
        
        report.append(f"\n📝 TRADING ACTIVITY")
        report.append(f"Total Trades: {len(self.trades)}")
        
        report.append(f"\n{'='*80}")
        report.append("END OF REPORT")
        report.append('='*80)
        
        return "\n".join(report)

