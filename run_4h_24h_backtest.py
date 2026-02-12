"""
Run 4-hour and 24-hour backtests
Generates results for both horizons
"""
import sys
import logging
from pathlib import Path
from datetime import datetime
import json

# Import the backtester
from backtest_historical_causal import HistoricalCausalBacktester

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Run 4-hour and 24-hour backtests"""
    print("="*100)
    print("4-HOUR AND 24-HOUR BACKTEST")
    print("="*100)
    print("\nRunning backtests for:")
    print("  - 4-hour prediction horizon")
    print("  - 24-hour prediction horizon")
    print("\nSymbols: BTC, ETH")
    print("Period: 60 days")
    print("\nStarting backtests...\n")
    
    # Create backtester
    backtester = HistoricalCausalBacktester(symbols=['BTC', 'ETH'])
    
    all_results = {}
    
    # Run 4-hour backtest
    print("="*100)
    print("RUNNING 4-HOUR BACKTEST")
    print("="*100)
    results_4h = backtester.backtest(days=60, prediction_horizon=4)
    if results_4h:
        all_results['4h'] = results_4h
        print("\n[SUCCESS] 4-hour backtest complete!")
    else:
        print("\n[ERROR] 4-hour backtest failed")
    
    # Run 24-hour backtest
    print("\n" + "="*100)
    print("RUNNING 24-HOUR BACKTEST")
    print("="*100)
    results_24h = backtester.backtest(days=60, prediction_horizon=24)
    if results_24h:
        all_results['24h'] = results_24h
        print("\n[SUCCESS] 24-hour backtest complete!")
    else:
        print("\n[ERROR] 24-hour backtest failed")
    
    # Save combined results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = Path('output 2') / f'4H_24H_BACKTEST_{timestamp}.json'
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    print("\n" + "="*100)
    print("BACKTEST RESULTS SUMMARY")
    print("="*100)
    
    # Print 4-hour summary
    if '4h' in all_results and 'performance' in all_results['4h']:
        perf_4h = all_results['4h']['performance']
        print("\n4-HOUR BACKTEST RESULTS:")
        print(f"  Total Predictions: {perf_4h.get('total_predictions', 'N/A')}")
        accuracy_4h = perf_4h.get('direction_accuracy_percent') or (perf_4h.get('direction_accuracy', 0) * 100 if isinstance(perf_4h.get('direction_accuracy', 0), float) and perf_4h.get('direction_accuracy', 0) < 1 else perf_4h.get('direction_accuracy', 0))
        print(f"  Direction Accuracy: {accuracy_4h:.2f}%")
        error_4h = perf_4h.get('mean_return_error_percent') or (perf_4h.get('mean_return_error', 0) * 100)
        print(f"  Mean Return Error: {error_4h:.2f}%")
        rmse_4h = perf_4h.get('rmse_percent') or (perf_4h.get('rmse', 0) * 100)
        print(f"  RMSE: {rmse_4h:.2f}%")
        print(f"  Performance Rating: {perf_4h.get('performance_rating', 'N/A')}")
    
    # Print 24-hour summary
    if '24h' in all_results and 'performance' in all_results['24h']:
        perf_24h = all_results['24h']['performance']
        print("\n24-HOUR BACKTEST RESULTS:")
        print(f"  Total Predictions: {perf_24h.get('total_predictions', 'N/A')}")
        accuracy_24h = perf_24h.get('direction_accuracy_percent') or (perf_24h.get('direction_accuracy', 0) * 100 if isinstance(perf_24h.get('direction_accuracy', 0), float) and perf_24h.get('direction_accuracy', 0) < 1 else perf_24h.get('direction_accuracy', 0))
        print(f"  Direction Accuracy: {accuracy_24h:.2f}%")
        error_24h = perf_24h.get('mean_return_error_percent') or (perf_24h.get('mean_return_error', 0) * 100)
        print(f"  Mean Return Error: {error_24h:.2f}%")
        rmse_24h = perf_24h.get('rmse_percent') or (perf_24h.get('rmse', 0) * 100)
        print(f"  RMSE: {rmse_24h:.2f}%")
        print(f"  Performance Rating: {perf_24h.get('performance_rating', 'N/A')}")
    
    # Comparison
    if '4h' in all_results and '24h' in all_results:
        print("\n" + "="*100)
        print("COMPARISON")
        print("="*100)
        perf_4h = all_results['4h'].get('performance', {})
        perf_24h = all_results['24h'].get('performance', {})
        
        acc_4h = perf_4h.get('direction_accuracy_percent') or (perf_4h.get('direction_accuracy', 0) * 100 if isinstance(perf_4h.get('direction_accuracy', 0), float) and perf_4h.get('direction_accuracy', 0) < 1 else perf_4h.get('direction_accuracy', 0))
        acc_24h = perf_24h.get('direction_accuracy_percent') or (perf_24h.get('direction_accuracy', 0) * 100 if isinstance(perf_24h.get('direction_accuracy', 0), float) and perf_24h.get('direction_accuracy', 0) < 1 else perf_24h.get('direction_accuracy', 0))
        
        print(f"\nDirection Accuracy:")
        print(f"  4-hour:  {acc_4h:.2f}%")
        print(f"  24-hour: {acc_24h:.2f}%")
        print(f"  Difference: {acc_4h - acc_24h:+.2f}%")
    
    print(f"\n[SUCCESS] Combined results saved to: {output_file}")
    print("="*100)
    
    return all_results


if __name__ == "__main__":
    main()







