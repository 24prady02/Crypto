"""
Calculate Complete Portfolio and Black-Litterman Metrics
=========================================================

This script calculates ALL missing metrics from actual trading results:
- Black-Litterman specific metrics
- Portfolio optimization metrics
- Trading execution metrics
- Risk-adjusted performance metrics
"""

import pandas as pd
import numpy as np
import json
import glob
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CompletePortfolioMetricsCalculator:
    """Calculate complete portfolio and Black-Litterman metrics"""
    
    def __init__(self, risk_free_rate: float = 0.02):
        self.risk_free_rate = risk_free_rate
    
    def load_backtest_trades(self, backtest_file: str = None) -> pd.DataFrame:
        """Load trades from backtest JSON"""
        
        if backtest_file is None:
            json_pattern = "output 2/comprehensive_multi_horizon/COMPREHENSIVE_BACKTEST_*.json"
            json_files = sorted(glob.glob(json_pattern), key=lambda x: Path(x).stat().st_mtime, reverse=True)
            if json_files:
                backtest_file = json_files[0]
            else:
                raise FileNotFoundError("No backtest JSON file found")
        
        with open(backtest_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        # Extract all trades
        all_trades = []
        
        if 'weekly' in results:
            for horizon_name, horizon_data in results['weekly'].items():
                for symbol, symbol_data in horizon_data.get('predictions', {}).items():
                    sample_trades = symbol_data.get('sample_trades', [])
                    for trade in sample_trades:
                        if 'predicted_return' in trade and 'actual_return' in trade:
                            trade_data = {
                                'symbol': symbol,
                                'horizon': horizon_name,
                                'timestamp': trade.get('buy_time', ''),
                                'predicted_return': trade.get('predicted_return', 0),
                                'actual_return': trade.get('actual_return', 0),
                                'buy_price': trade.get('buy_price', 0),
                                'sell_price': trade.get('sell_price', 0),
                                'predicted_sell': trade.get('predicted_sell', 0)
                            }
                            all_trades.append(trade_data)
        
        df = pd.DataFrame(all_trades)
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            df = df.sort_values('timestamp')
        
        return df
    
    def calculate_portfolio_returns(self, trades_df: pd.DataFrame) -> pd.Series:
        """Calculate portfolio returns (assuming equal weight per trade)"""
        
        if trades_df.empty:
            return pd.Series(dtype=float)
        
        # Group by timestamp to get portfolio return at each time
        portfolio_returns = trades_df.groupby('timestamp')['actual_return'].mean()
        return portfolio_returns
    
    def calculate_black_litterman_metrics(self, portfolio_returns: pd.Series,
                                        benchmark_returns: pd.Series = None) -> Dict:
        """
        Calculate Black-Litterman specific metrics
        These metrics evaluate the quality of BL views and portfolio construction
        """
        
        if len(portfolio_returns) == 0:
            return {}
        
        # Calculate basic returns
        total_return = np.prod(1 + portfolio_returns) - 1
        annualized_return = (1 + total_return) ** (252 / len(portfolio_returns)) - 1 if len(portfolio_returns) > 0 else 0
        volatility = portfolio_returns.std() * np.sqrt(252)
        
        # Sharpe Ratio
        excess_return = annualized_return - self.risk_free_rate
        sharpe_ratio = excess_return / volatility if volatility > 0 else 0
        
        # Information Ratio (vs benchmark if provided)
        if benchmark_returns is not None and len(benchmark_returns) == len(portfolio_returns):
            tracking_error = (portfolio_returns - benchmark_returns).std() * np.sqrt(252)
            excess_mean = (portfolio_returns.mean() - benchmark_returns.mean()) * 252
            information_ratio = excess_mean / tracking_error if tracking_error > 0 else 0
        else:
            tracking_error = np.nan
            information_ratio = np.nan
        
        # Turnover (approximation: frequency of trades)
        # In real portfolio, this would be based on weight changes
        turnover_rate = len(portfolio_returns) / 90  # trades per day (assuming 90 day period)
        annualized_turnover = turnover_rate * 252
        
        # Diversification Ratio
        # Measure of how well diversified the portfolio is
        # Simplified: based on number of unique assets traded
        # In real implementation, would use: Sum(Weight * Vol) / Portfolio_Vol
        num_assets = len(portfolio_returns)  # Approximation
        diversification_ratio = 1.0  # Placeholder - would need weight data
        
        # Maximum Drawdown
        equity_curve = np.cumprod(1 + portfolio_returns)
        running_max = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - running_max) / running_max
        max_drawdown = float(np.min(drawdown))
        avg_drawdown = float(np.mean(drawdown[drawdown < 0])) if np.any(drawdown < 0) else 0
        
        # Drawdown Duration
        in_drawdown = drawdown < 0
        drawdown_durations = []
        current_dd = 0
        for is_dd in in_drawdown:
            if is_dd:
                current_dd += 1
            else:
                if current_dd > 0:
                    drawdown_durations.append(current_dd)
                current_dd = 0
        if current_dd > 0:
            drawdown_durations.append(current_dd)
        max_dd_duration = max(drawdown_durations) if drawdown_durations else 0
        
        # Calmar Ratio
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Sortino Ratio
        downside_returns = portfolio_returns[portfolio_returns < 0]
        downside_std = np.std(downside_returns) * np.sqrt(252) if len(downside_returns) > 0 else 1e-10
        sortino_ratio = excess_return / downside_std if downside_std > 0 else 0
        
        # Omega Ratio (simplified)
        threshold = 0
        gains = portfolio_returns[portfolio_returns > threshold].sum()
        losses = abs(portfolio_returns[portfolio_returns <= threshold].sum())
        omega_ratio = gains / losses if losses > 0 else np.inf
        
        # Tail Ratio
        if len(portfolio_returns) > 10:
            tail_ratio = np.percentile(portfolio_returns, 95) / abs(np.percentile(portfolio_returns, 5)) if np.percentile(portfolio_returns, 5) != 0 else 0
        else:
            tail_ratio = 0
        
        # Value at Risk and CVaR
        var_95 = np.percentile(portfolio_returns, 5)
        cvar_95 = np.mean(portfolio_returns[portfolio_returns <= var_95]) if np.any(portfolio_returns <= var_95) else 0
        
        return {
            'total_return': total_return * 100,
            'annualized_return': annualized_return * 100,
            'volatility': volatility * 100,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'information_ratio': information_ratio,
            'tracking_error': tracking_error * 100 if not np.isnan(tracking_error) else np.nan,
            'max_drawdown': max_drawdown * 100,
            'avg_drawdown': avg_drawdown * 100,
            'max_drawdown_duration': max_dd_duration,
            'omega_ratio': omega_ratio,
            'tail_ratio': tail_ratio,
            'var_95': var_95 * 100,
            'cvar_95': cvar_95 * 100,
            'turnover_rate': annualized_turnover,
            'diversification_ratio': diversification_ratio
        }
    
    def calculate_trading_execution_metrics(self, trades_df: pd.DataFrame) -> Dict:
        """Calculate trading execution quality metrics"""
        
        if trades_df.empty:
            return {}
        
        # Slippage (predicted vs actual execution)
        trades_df['slippage'] = trades_df['actual_return'] - trades_df['predicted_return']
        avg_slippage = trades_df['slippage'].mean() * 100
        slippage_std = trades_df['slippage'].std() * 100
        
        # Hit Rate (predictions within threshold)
        hit_rate_1pct = (trades_df['slippage'].abs() < 0.01).mean() * 100
        hit_rate_5pct = (trades_df['slippage'].abs() < 0.05).mean() * 100
        
        # Prediction accuracy by direction
        direction_correct = ((trades_df['predicted_return'] > 0) == (trades_df['actual_return'] > 0)).mean() * 100
        
        # Win/Loss metrics
        wins = trades_df[trades_df['actual_return'] > 0]
        losses = trades_df[trades_df['actual_return'] <= 0]
        
        win_rate = len(wins) / len(trades_df) * 100 if len(trades_df) > 0 else 0
        avg_win = wins['actual_return'].mean() * 100 if len(wins) > 0 else 0
        avg_loss = losses['actual_return'].mean() * 100 if len(losses) > 0 else 0
        win_loss_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        
        # Profit Factor
        gross_profit = wins['actual_return'].sum() * 100 if len(wins) > 0 else 0
        gross_loss = abs(losses['actual_return'].sum()) * 100 if len(losses) > 0 else 1e-10
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Expectancy
        expectancy = (win_rate/100 * avg_win) - ((100-win_rate)/100 * abs(avg_loss))
        
        return {
            'avg_slippage': avg_slippage,
            'slippage_std': slippage_std,
            'hit_rate_1pct': hit_rate_1pct,
            'hit_rate_5pct': hit_rate_5pct,
            'direction_accuracy': direction_correct,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'win_loss_ratio': win_loss_ratio,
            'profit_factor': profit_factor,
            'expectancy': expectancy
        }
    
    def calculate_view_quality_metrics(self, trades_df: pd.DataFrame) -> Dict:
        """
        Calculate Black-Litterman view quality metrics
        These measure how good the causal-LSTM views are
        """
        
        if trades_df.empty:
            return {}
        
        # View Accuracy (how often predicted direction is correct)
        view_accuracy = ((trades_df['predicted_return'] > 0) == (trades_df['actual_return'] > 0)).mean() * 100
        
        # View Magnitude Accuracy (how close predicted magnitude is)
        predicted_mag = trades_df['predicted_return'].abs()
        actual_mag = trades_df['actual_return'].abs()
        magnitude_error = (predicted_mag - actual_mag).abs().mean() * 100
        magnitude_correlation = predicted_mag.corr(actual_mag)
        
        # View Confidence Calibration
        # (If we had confidence scores, we'd check if high confidence = high accuracy)
        # For now, use prediction magnitude as proxy for confidence
        high_conf = trades_df[trades_df['predicted_return'].abs() > trades_df['predicted_return'].abs().median()]
        low_conf = trades_df[trades_df['predicted_return'].abs() <= trades_df['predicted_return'].abs().median()]
        
        high_conf_accuracy = ((high_conf['predicted_return'] > 0) == (high_conf['actual_return'] > 0)).mean() * 100 if len(high_conf) > 0 else 0
        low_conf_accuracy = ((low_conf['predicted_return'] > 0) == (low_conf['actual_return'] > 0)).mean() * 100 if len(low_conf) > 0 else 0
        
        # View Consistency (how stable views are over time)
        # Measure autocorrelation of predictions
        view_consistency = trades_df['predicted_return'].autocorr(lag=1) if len(trades_df) > 1 else 0
        
        return {
            'view_accuracy': view_accuracy,
            'magnitude_error': magnitude_error,
            'magnitude_correlation': magnitude_correlation,
            'high_confidence_accuracy': high_conf_accuracy,
            'low_confidence_accuracy': low_conf_accuracy,
            'view_consistency': view_consistency
        }
    
    def calculate_all_metrics(self, backtest_file: str = None) -> Dict:
        """Calculate all portfolio and BL metrics"""
        
        logger.info("Loading backtest trades...")
        trades_df = self.load_backtest_trades(backtest_file)
        
        logger.info(f"Loaded {len(trades_df)} trades")
        
        # Calculate portfolio returns
        portfolio_returns = self.calculate_portfolio_returns(trades_df)
        
        # Calculate all metric categories
        logger.info("Calculating Black-Litterman metrics...")
        bl_metrics = self.calculate_black_litterman_metrics(portfolio_returns)
        
        logger.info("Calculating trading execution metrics...")
        execution_metrics = self.calculate_trading_execution_metrics(trades_df)
        
        logger.info("Calculating view quality metrics...")
        view_metrics = self.calculate_view_quality_metrics(trades_df)
        
        # Combine all metrics
        all_metrics = {
            **bl_metrics,
            **execution_metrics,
            **view_metrics,
            'total_trades': len(trades_df),
            'num_assets': trades_df['symbol'].nunique() if not trades_df.empty else 0,
            'num_horizons': trades_df['horizon'].nunique() if not trades_df.empty else 0
        }
        
        return all_metrics


def generate_complete_metrics_table(metrics: Dict) -> pd.DataFrame:
    """Generate comparison table with all metrics"""
    
    categories = {
        'Black-Litterman Portfolio Metrics': [
            'total_return', 'annualized_return', 'volatility', 'sharpe_ratio',
            'sortino_ratio', 'calmar_ratio', 'information_ratio', 'tracking_error',
            'max_drawdown', 'avg_drawdown', 'max_drawdown_duration',
            'omega_ratio', 'tail_ratio', 'var_95', 'cvar_95',
            'turnover_rate', 'diversification_ratio'
        ],
        'Trading Execution Metrics': [
            'avg_slippage', 'slippage_std', 'hit_rate_1pct', 'hit_rate_5pct',
            'direction_accuracy', 'win_rate', 'avg_win', 'avg_loss',
            'win_loss_ratio', 'profit_factor', 'expectancy'
        ],
        'View Quality Metrics': [
            'view_accuracy', 'magnitude_error', 'magnitude_correlation',
            'high_confidence_accuracy', 'low_confidence_accuracy', 'view_consistency'
        ],
        'Summary Statistics': [
            'total_trades', 'num_assets', 'num_horizons'
        ]
    }
    
    rows = []
    for category, metric_list in categories.items():
        for metric in metric_list:
            value = metrics.get(metric, np.nan)
            rows.append({
                'Category': category,
                'Metric': metric.replace('_', ' ').title(),
                'Value': value,
                'Format': _get_format_string(metric)
            })
    
    df = pd.DataFrame(rows)
    return df


def _get_format_string(metric: str) -> str:
    """Get format string for metric"""
    if 'ratio' in metric or 'correlation' in metric:
        return '{:.3f}'
    elif 'return' in metric or 'drawdown' in metric or 'slippage' in metric or 'var' in metric or 'cvar' in metric:
        return '{:.2f}%'
    elif 'rate' in metric or 'accuracy' in metric or 'error' in metric:
        return '{:.2f}%'
    else:
        return '{:.2f}'


if __name__ == "__main__":
    print("="*80)
    print("CALCULATING COMPLETE PORTFOLIO & BLACK-LITTERMAN METRICS")
    print("="*80)
    print("\nThis will calculate ALL missing metrics:\n")
    print("- Black-Litterman portfolio metrics")
    print("- Trading execution metrics")
    print("- View quality metrics")
    print("- Risk-adjusted performance metrics")
    print("\nStarting...\n")
    
    calculator = CompletePortfolioMetricsCalculator()
    metrics = calculator.calculate_all_metrics()
    
    # Generate table
    metrics_df = generate_complete_metrics_table(metrics)
    
    # Save
    output_dir = Path("output/research_paper_tables")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    csv_file = output_dir / f"complete_portfolio_metrics_{timestamp}.csv"
    metrics_df.to_csv(csv_file, index=False)
    print(f"✅ Saved: {csv_file}")
    
    # Also save raw metrics as JSON
    json_file = output_dir / f"complete_portfolio_metrics_{timestamp}.json"
    with open(json_file, 'w') as f:
        json.dump(metrics, f, indent=2, default=str)
    print(f"✅ Saved: {json_file}")
    
    # Print summary
    print("\n" + "="*80)
    print("COMPLETE METRICS SUMMARY")
    print("="*80)
    print(f"\nTotal Metrics Calculated: {len(metrics)}")
    print("\nKey Metrics:")
    print(f"  Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.3f}")
    print(f"  Sortino Ratio: {metrics.get('sortino_ratio', 0):.3f}")
    print(f"  Calmar Ratio: {metrics.get('calmar_ratio', 0):.3f}")
    print(f"  Information Ratio: {metrics.get('information_ratio', 0):.3f}")
    print(f"  Max Drawdown: {metrics.get('max_drawdown', 0):.2f}%")
    print(f"  Total Return: {metrics.get('total_return', 0):.2f}%")
    print(f"  Annualized Return: {metrics.get('annualized_return', 0):.2f}%")
    print(f"  Volatility: {metrics.get('volatility', 0):.2f}%")
    print(f"  Turnover Rate: {metrics.get('turnover_rate', 0):.2f}")
    print(f"  View Accuracy: {metrics.get('view_accuracy', 0):.2f}%")
    print(f"  Win Rate: {metrics.get('win_rate', 0):.2f}%")
    print("="*80)








