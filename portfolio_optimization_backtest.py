"""
Real Portfolio Optimization Strategy Backtest
==============================================

This script actually backtests portfolio optimization strategies using your
real predictions and returns to produce validated results.

It tracks portfolio value over time for each strategy and calculates:
- Total Return
- Sharpe Ratio
- Max Drawdown
- Volatility
"""

import pandas as pd
import numpy as np
import json
import glob
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import logging
from scipy.optimize import minimize
import warnings
warnings.filterwarnings('ignore')

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class RealPortfolioBacktester:
    """Real portfolio optimization backtester"""
    
    def __init__(self, initial_capital: float = 100000, risk_free_rate: float = 0.02):
        self.initial_capital = initial_capital
        self.risk_free_rate = risk_free_rate
        self.output_dir = Path('output') / 'portfolio_strategy_backtests'
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def load_trades_from_backtest(self, backtest_file: str = None) -> pd.DataFrame:
        """Load trades from comprehensive backtest"""
        
        if backtest_file is None:
            json_pattern = "output 2/comprehensive_multi_horizon/COMPREHENSIVE_BACKTEST_*.json"
            json_files = sorted(glob.glob(json_pattern), key=lambda x: Path(x).stat().st_mtime, reverse=True)
            if json_files:
                backtest_file = json_files[0]
                logger.info(f"Using latest backtest: {backtest_file}")
            else:
                raise FileNotFoundError("No backtest JSON found")
        
        with open(backtest_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        all_trades = []
        if 'weekly' in results:
            for horizon_name, horizon_data in results['weekly'].items():
                for symbol, symbol_data in horizon_data.get('predictions', {}).items():
                    sample_trades = symbol_data.get('sample_trades', [])
                    for trade in sample_trades:
                        if 'predicted_return' in trade and 'actual_return' in trade:
                            all_trades.append({
                                'symbol': symbol,
                                'horizon': horizon_name,
                                'timestamp': pd.to_datetime(trade.get('buy_time', '')),
                                'predicted_return': trade.get('predicted_return', 0),
                                'actual_return': trade.get('actual_return', 0),
                                'buy_price': trade.get('buy_price', 0),
                                'sell_price': trade.get('sell_price', 0)
                            })
        
        trades_df = pd.DataFrame(all_trades)
        if not trades_df.empty:
            trades_df = trades_df.sort_values('timestamp')
        
        logger.info(f"Loaded {len(trades_df)} trades")
        return trades_df
    
    def prepare_weekly_portfolio_returns(self, trades_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Prepare weekly portfolio returns matrix"""
        
        # Group by week and symbol
        trades_df['week'] = trades_df['timestamp'].dt.to_period('W').astype(str)
        
        # Create weekly returns matrix
        weekly_returns = []
        weekly_predictions = []
        weeks = sorted(trades_df['week'].unique())
        
        for week in weeks:
            week_trades = trades_df[trades_df['week'] == week]
            week_dict = {}
            pred_dict = {}
            
            for _, trade in week_trades.iterrows():
                symbol = trade['symbol']
                # Average returns if multiple trades per symbol per week
                if symbol not in week_dict:
                    week_dict[symbol] = []
                    pred_dict[symbol] = []
                week_dict[symbol].append(trade['actual_return'])
                pred_dict[symbol].append(trade['predicted_return'])
            
            # Average multiple trades per symbol
            returns_row = {sym: np.mean(vals) for sym, vals in week_dict.items()}
            pred_row = {sym: np.mean(vals) for sym, vals in pred_dict.items()}
            
            if returns_row:
                weekly_returns.append(returns_row)
                weekly_predictions.append(pred_row)
        
        returns_df = pd.DataFrame(weekly_returns)
        predictions_df = pd.DataFrame(weekly_predictions)
        
        # Fill missing assets with 0 return
        all_assets = set(returns_df.columns) | set(predictions_df.columns)
        for asset in all_assets:
            if asset not in returns_df.columns:
                returns_df[asset] = 0
            if asset not in predictions_df.columns:
                predictions_df[asset] = 0
        
        returns_df = returns_df.fillna(0)
        predictions_df = predictions_df.fillna(0)
        
        logger.info(f"Prepared {len(returns_df)} weeks of returns for {len(returns_df.columns)} assets")
        return returns_df, predictions_df
    
    def optimize_weights_black_litterman(self, expected_returns: pd.Series, 
                                         covariance: pd.DataFrame,
                                         risk_aversion: float = 2.5) -> Dict[str, float]:
        """Black-Litterman optimization (simplified)"""
        assets = expected_returns.index.tolist()
        n = len(assets)
        
        def objective(w):
            portfolio_return = np.dot(w, expected_returns)
            portfolio_risk = np.sqrt(np.dot(w, np.dot(covariance, w)))
            return -(portfolio_return - risk_aversion * portfolio_risk**2)
        
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = [(0.1, 0.9) for _ in range(n)]  # 10-90% per asset
        x0 = np.array([1/n] * n)
        
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=constraints)
            if result.success:
                weights = dict(zip(assets, result.x))
                return {k: max(0.1, min(0.9, v)) for k, v in weights.items()}  # Enforce bounds
        except:
            pass
        
        # Fallback to equal weights
        return {asset: 1.0/n for asset in assets}
    
    def optimize_weights_risk_parity(self, covariance: pd.DataFrame) -> Dict[str, float]:
        """Risk Parity - inverse volatility weighting"""
        volatilities = np.sqrt(np.diag(covariance))
        inv_vol = 1 / (volatilities + 1e-8)  # Avoid division by zero
        weights = inv_vol / inv_vol.sum()
        return dict(zip(covariance.index, weights))
    
    def optimize_weights_mean_variance(self, expected_returns: pd.Series,
                                       covariance: pd.DataFrame,
                                       risk_aversion: float = 2.5) -> Dict[str, float]:
        """Mean-Variance optimization"""
        return self.optimize_weights_black_litterman(expected_returns, covariance, risk_aversion)
    
    def optimize_weights_min_variance(self, covariance: pd.DataFrame) -> Dict[str, float]:
        """Minimum Variance optimization"""
        assets = covariance.index.tolist()
        n = len(assets)
        
        def objective(w):
            return np.sqrt(np.dot(w, np.dot(covariance, w)))
        
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = [(0.1, 0.9) for _ in range(n)]
        x0 = np.array([1/n] * n)
        
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=constraints)
            if result.success:
                weights = dict(zip(assets, result.x))
                return {k: max(0.1, min(0.9, v)) for k, v in weights.items()}
        except:
            pass
        
        return {asset: 1.0/n for asset in assets}
    
    def optimize_weights_max_sharpe(self, expected_returns: pd.Series,
                                     covariance: pd.DataFrame) -> Dict[str, float]:
        """Maximum Sharpe Ratio optimization"""
        assets = expected_returns.index.tolist()
        n = len(assets)
        
        def objective(w):
            portfolio_return = np.dot(w, expected_returns)
            portfolio_risk = np.sqrt(np.dot(w, np.dot(covariance, w)))
            if portfolio_risk < 1e-8:
                return -1e10
            return -(portfolio_return - self.risk_free_rate/52) / portfolio_risk  # Negative Sharpe
        
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = [(0.1, 0.9) for _ in range(n)]
        x0 = np.array([1/n] * n)
        
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=constraints)
            if result.success:
                weights = dict(zip(assets, result.x))
                return {k: max(0.1, min(0.9, v)) for k, v in weights.items()}
        except:
            pass
        
        return {asset: 1.0/n for asset in assets}
    
    def optimize_weights_hierarchical_rp(self, returns: pd.DataFrame) -> Dict[str, float]:
        """Hierarchical Risk Parity (simplified - uses correlation clustering)"""
        # Simplified HRP: use correlation-based weights
        correlation = returns.corr()
        # Inverse of average correlation with other assets
        inv_corr = 1 / (1 + correlation.mean(axis=1))
        weights = inv_corr / inv_corr.sum()
        return dict(zip(returns.columns, weights))
    
    def backtest_strategy(self, strategy_name: str, returns_df: pd.DataFrame,
                         predictions_df: pd.DataFrame = None,
                         lookback_weeks: int = 12) -> Dict[str, float]:
        """Backtest a portfolio strategy"""
        
        logger.info(f"\nBacktesting: {strategy_name}")
        
        portfolio_value = self.initial_capital
        portfolio_values = [portfolio_value]
        dates = []
        
        assets = returns_df.columns.tolist()
        
        # Rebalance weekly
        for i, (week_idx, week_returns) in enumerate(returns_df.iterrows()):
            # Get historical data for optimization
            start_idx = max(0, i - lookback_weeks)
            historical_returns = returns_df.iloc[start_idx:i+1]
            
            if len(historical_returns) < 2:
                # Not enough data, use equal weights
                weights = {asset: 1.0/len(assets) for asset in assets}
            else:
                try:
                    # Calculate expected returns
                    if predictions_df is not None and week_idx in predictions_df.index:
                        expected_returns = predictions_df.loc[week_idx]
                    else:
                        expected_returns = historical_returns.mean()
                    
                    expected_returns_series = pd.Series(expected_returns, index=assets)
                    covariance = historical_returns.cov().fillna(0)
                    
                    # Add small diagonal for stability
                    covariance = covariance + np.eye(len(covariance)) * 1e-6
                    
                    # Optimize based on strategy
                    if strategy_name == 'Black-Litterman':
                        weights = self.optimize_weights_black_litterman(
                            expected_returns_series, covariance
                        )
                    elif strategy_name == 'Risk Parity':
                        weights = self.optimize_weights_risk_parity(covariance)
                    elif strategy_name == 'Mean-Variance':
                        weights = self.optimize_weights_mean_variance(
                            expected_returns_series, covariance
                        )
                    elif strategy_name == 'Min Variance':
                        weights = self.optimize_weights_min_variance(covariance)
                    elif strategy_name == 'Max Sharpe':
                        weights = self.optimize_weights_max_sharpe(
                            expected_returns_series, covariance
                        )
                    elif strategy_name == 'Hierarchical RP':
                        weights = self.optimize_weights_hierarchical_rp(historical_returns)
                    else:
                        weights = {asset: 1.0/len(assets) for asset in assets}
                    
                    # Normalize weights
                    total = sum(weights.values())
                    if total > 0:
                        weights = {k: v/total for k, v in weights.items()}
                    
                except Exception as e:
                    logger.warning(f"Optimization failed for {strategy_name} at week {i}: {e}")
                    weights = {asset: 1.0/len(assets) for asset in assets}
            
            # Calculate portfolio return
            portfolio_return = sum(weights.get(asset, 0) * week_returns.get(asset, 0) 
                                 for asset in assets)
            
            # Update portfolio value
            portfolio_value *= (1 + portfolio_return)
            portfolio_values.append(portfolio_value)
            dates.append(week_idx)
        
        # Calculate metrics
        portfolio_series = pd.Series(portfolio_values[1:], index=dates)
        portfolio_returns = portfolio_series.pct_change().dropna()
        
        # Total return
        total_return = (portfolio_value / self.initial_capital - 1) * 100
        
        # Annualized return
        num_weeks = len(portfolio_returns)
        years = num_weeks / 52.0
        if years > 0:
            annualized_return = ((1 + total_return/100) ** (1/years) - 1) * 100
        else:
            annualized_return = 0
        
        # Volatility (annualized)
        volatility = portfolio_returns.std() * np.sqrt(52) * 100
        
        # Sharpe Ratio
        if volatility > 0:
            sharpe_ratio = (annualized_return - self.risk_free_rate*100) / volatility
        else:
            sharpe_ratio = 0
        
        # Max Drawdown
        equity_curve = portfolio_series / portfolio_series.iloc[0]
        running_max = equity_curve.expanding().max()
        drawdown = (equity_curve - running_max) / running_max
        max_drawdown = drawdown.min() * 100
        
        metrics = {
            'strategy': strategy_name,
            'total_return': total_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'volatility': volatility,
            'annualized_return': annualized_return
        }
        
        logger.info(f"  Return: {total_return:.2f}%, Sharpe: {sharpe_ratio:.2f}, "
                   f"Max DD: {max_drawdown:.2f}%, Vol: {volatility:.2f}%")
        
        return metrics
    
    def backtest_all_strategies(self, backtest_file: str = None) -> pd.DataFrame:
        """Backtest all portfolio strategies"""
        
        logger.info("="*80)
        logger.info("REAL PORTFOLIO OPTIMIZATION BACKTEST")
        logger.info("="*80)
        
        # Load trades
        trades_df = self.load_trades_from_backtest(backtest_file)
        
        # Prepare returns
        returns_df, predictions_df = self.prepare_weekly_portfolio_returns(trades_df)
        
        if returns_df.empty:
            raise ValueError("No returns data prepared")
        
        # Backtest each strategy
        strategies = [
            'Black-Litterman',
            'Risk Parity',
            'Mean-Variance',
            'Hierarchical RP',
            'Min Variance',
            'Max Sharpe'
        ]
        
        results = []
        for strategy in strategies:
            try:
                metrics = self.backtest_strategy(strategy, returns_df, predictions_df)
                results.append(metrics)
            except Exception as e:
                logger.error(f"Error backtesting {strategy}: {e}")
                continue
        
        # Create DataFrame
        if results:
            df = pd.DataFrame(results)
            df = df.set_index('strategy')
            df = df.sort_values('sharpe_ratio', ascending=False)
            
            # Save results
            self._save_results(df)
            
            return df
        else:
            return pd.DataFrame()
    
    def _save_results(self, df: pd.DataFrame):
        """Save results"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # CSV
        csv_file = self.output_dir / f"REAL_PORTFOLIO_BACKTEST_{timestamp}.csv"
        df.to_csv(csv_file)
        
        # Markdown
        md_file = self.output_dir / f"REAL_PORTFOLIO_BACKTEST_{timestamp}.md"
        with open(md_file, 'w') as f:
            f.write("# Real Portfolio Optimization Strategy Backtest Results\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("## Validated Portfolio Strategy Performance\n\n")
            f.write("These results are from **actual backtesting** of portfolio strategies\n")
            f.write("using your causal-LSTM predictions and actual returns.\n\n")
            f.write("| Strategy | Total Return | Sharpe Ratio | Max Drawdown | Volatility |\n")
            f.write("|----------|-------------|--------------|--------------|------------|\n")
            
            for strategy, row in df.iterrows():
                f.write(f"| **{strategy}** | {row['total_return']:.2f}% | "
                       f"{row['sharpe_ratio']:.2f} | {row['max_drawdown']:.2f}% | "
                       f"{row['volatility']:.2f}% |\n")
            
            f.write("\n## Methodology\n\n")
            f.write("- **Initial Capital:** $100,000\n")
            f.write("- **Rebalancing:** Weekly\n")
            f.write("- **Risk-Free Rate:** 2% (annualized)\n")
            f.write("- **Lookback Period:** 12 weeks for optimization\n")
        
        logger.info(f"\nSaved results to:")
        logger.info(f"  CSV: {csv_file}")
        logger.info(f"  Markdown: {md_file}")


def main():
    """Main function"""
    print("="*80)
    print("REAL PORTFOLIO OPTIMIZATION BACKTEST")
    print("="*80)
    print("\nThis will backtest all portfolio strategies on your actual predictions")
    print("and returns to produce validated results.\n")
    
    backtester = RealPortfolioBacktester(initial_capital=100000, risk_free_rate=0.02)
    
    try:
        results_df = backtester.backtest_all_strategies()
        
        if not results_df.empty:
            print("\n" + "="*80)
            print("BACKTEST COMPLETE!")
            print("="*80)
            print("\nResults:\n")
            print(results_df[['total_return', 'sharpe_ratio', 'max_drawdown', 'volatility']].to_string())
            print("\n" + "="*80)
        else:
            print("\nError: No results generated")
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()







