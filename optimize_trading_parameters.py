"""
Optimize buy/sell thresholds and timing parameters for maximum portfolio performance.
Tests different combinations of:
- Buy rate (entry threshold)
- Sell rate (profit target/stop loss)
- Buy time (check interval)
- Sell time (hold duration)
"""

import numpy as np
import pandas as pd
from final_complete_system import FinalCompleteSystem
from datetime import datetime
import itertools
import json

def calculate_performance_metrics(trades_df):
    """Calculate performance metrics from trades DataFrame."""
    if trades_df.empty:
        return {
            'total_return': -999,
            'sharpe_ratio': -999,
            'win_rate': 0,
            'max_drawdown': -999,
            'total_trades': 0
        }
    
    rets = trades_df['ret'].values
    total_trades = len(rets)
    wins = (rets > 0).sum()
    win_rate = wins / total_trades if total_trades > 0 else 0
    
    # Cumulative return
    cumulative_return = (1 + rets).prod() - 1
    
    # Sharpe ratio (annualized, assuming weekly trades)
    mean_return = np.mean(rets)
    std_return = np.std(rets) if len(rets) > 1 else 0
    sharpe_ratio = (mean_return / std_return * np.sqrt(52)) if std_return > 0 else 0
    
    # Max drawdown
    equity_curve = (1 + rets).cumprod()
    peak = equity_curve.expanding().max()
    drawdown = (equity_curve - peak) / peak
    max_drawdown = drawdown.min()
    
    return {
        'total_return': float(cumulative_return),
        'sharpe_ratio': float(sharpe_ratio),
        'win_rate': float(win_rate),
        'max_drawdown': float(max_drawdown),
        'total_trades': int(total_trades)
    }

def run_optimization():
    """Run grid search optimization over trading parameters."""
    
    system = FinalCompleteSystem(total_capital=100000, mode='current')
    symbols = ['bitcoin', 'cardano']
    
    # Parameter ranges to test (reduced for faster optimization)
    buy_thresholds = [0.0005, 0.001, 0.0015, 0.002]  # Entry thresholds
    profit_targets = [None, 0.05, 0.08, 0.10]  # Exit at +5%, +8%, +10%
    stop_losses = [None, -0.02, -0.03, -0.05]  # Exit at -2%, -3%, -5%
    buy_check_intervals = [3, 7, 14]  # Check for buys every N days
    hold_durations = [3, 7, 14, 21]  # Hold for N days if no exit signal
    
    best_result = None
    best_score = -999999
    all_results = []
    
    print("Starting parameter optimization...")
    print(f"Total combinations to test: {len(buy_thresholds) * len(profit_targets) * len(stop_losses) * len(buy_check_intervals) * len(hold_durations)}")
    
    total_combos = len(buy_thresholds) * len(profit_targets) * len(stop_losses) * len(buy_check_intervals) * len(hold_durations)
    combo_count = 0
    
    for buy_thresh, profit_target, stop_loss, check_interval, hold_days in itertools.product(
        buy_thresholds, profit_targets, stop_losses, buy_check_intervals, hold_durations
    ):
        combo_count += 1
        if combo_count % 10 == 0:
            print(f"Progress: {combo_count}/{total_combos} ({100*combo_count/total_combos:.1f}%)")
        
        try:
            # Run backtest with these parameters
            results = system.backtest_walk_forward_enhanced(
                symbols=symbols,
                lookback_days=180,
                buy_check_interval_days=check_interval,
                hold_days=hold_days,
                buy_threshold=buy_thresh,
                sell_profit_target=profit_target,
                sell_stop_loss=stop_loss,
                slippage_bps=5.0,
                fee_bps=10.0
            )
            
            if not results.get('trades'):
                continue
            
            trades_df = pd.DataFrame(results['trades'])
            metrics = calculate_performance_metrics(trades_df)
            
            # Composite score: weighted combination of metrics
            # Prioritize Sharpe ratio, then total return, penalize low win rate and high drawdown
            score = (
                metrics['sharpe_ratio'] * 2.0 +
                metrics['total_return'] * 100.0 +
                metrics['win_rate'] * 50.0 -
                abs(metrics['max_drawdown']) * 100.0
            )
            
            result_entry = {
                'buy_threshold': buy_thresh,
                'profit_target': profit_target,
                'stop_loss': stop_loss,
                'buy_check_interval_days': check_interval,
                'hold_days': hold_days,
                'score': score,
                **metrics
            }
            
            all_results.append(result_entry)
            
            if score > best_score:
                best_score = score
                best_result = result_entry
                print(f"\n*** New best found! Score: {score:.2f} ***")
                print(f"  Buy threshold: {buy_thresh:.4f}")
                print(f"  Profit target: {profit_target}")
                print(f"  Stop loss: {stop_loss}")
                print(f"  Buy check interval: {check_interval} days")
                print(f"  Hold duration: {hold_days} days")
                print(f"  Total return: {metrics['total_return']*100:.2f}%")
                print(f"  Sharpe ratio: {metrics['sharpe_ratio']:.2f}")
                print(f"  Win rate: {metrics['win_rate']*100:.1f}%")
                
        except Exception as e:
            print(f"Error testing params: {e}")
            continue
    
    # Save results
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    results_file = f'output/optimization_results_{ts}.json'
    
    output = {
        'best_parameters': best_result,
        'all_results': sorted(all_results, key=lambda x: x['score'], reverse=True)[:50]  # Top 50
    }
    
    with open(results_file, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\n{'='*80}")
    print("OPTIMIZATION COMPLETE")
    print(f"{'='*80}")
    print(f"\nBest Parameters Found:")
    print(f"  Buy Threshold (Buy Rate): {best_result['buy_threshold']:.4f} ({best_result['buy_threshold']*100:.2f}%)")
    print(f"  Profit Target (Sell Rate): {best_result['profit_target']} ({best_result['profit_target']*100 if best_result['profit_target'] else 'None'}%)")
    print(f"  Stop Loss (Sell Rate): {best_result['stop_loss']} ({best_result['stop_loss']*100 if best_result['stop_loss'] else 'None'}%)")
    print(f"  Buy Check Interval (Buy Time): Every {best_result['buy_check_interval_days']} days")
    print(f"  Hold Duration (Sell Time): {best_result['hold_days']} days")
    print(f"\nPerformance with these parameters:")
    print(f"  Total Return: {best_result['total_return']*100:.2f}%")
    print(f"  Sharpe Ratio: {best_result['sharpe_ratio']:.2f}")
    print(f"  Win Rate: {best_result['win_rate']*100:.1f}%")
    print(f"  Max Drawdown: {best_result['max_drawdown']*100:.2f}%")
    print(f"  Total Trades: {best_result['total_trades']}")
    print(f"\nFull results saved to: {results_file}")
    
    return best_result

if __name__ == '__main__':
    best = run_optimization()

