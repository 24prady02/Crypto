"""
Run 4-hour backtest only
"""
import sys
import logging
from pathlib import Path

# Import the backtester
from backtest_historical_causal import HistoricalCausalBacktester

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Run 4-hour backtest"""
    print("="*100)
    print("4-HOUR BACKTEST")
    print("="*100)
    print("\nRunning backtest for 4-hour prediction horizon...")
    print("Symbols: BTC, ETH")
    print("Prediction Horizon: 4 hours")
    print("Period: 60 days")
    print("\nStarting backtest...\n")
    
    # Create backtester
    backtester = HistoricalCausalBacktester(symbols=['BTC', 'ETH'])
    
    # Run 4-hour backtest
    results = backtester.backtest(days=60, prediction_horizon=4)
    
    if results:
        print("\n" + "="*100)
        print("SUCCESS: 4-hour backtest complete!")
        print("="*100)
        print(f"\nResults saved to: output 2/")
        print("="*100)
        
        # Print summary
        if 'performance' in results:
            perf = results['performance']
            print("\n4-HOUR BACKTEST SUMMARY:")
            print(f"  Total Predictions: {perf.get('total_predictions', 'N/A')}")
            print(f"  Direction Accuracy: {perf.get('direction_accuracy_percent', perf.get('direction_accuracy', 'N/A')):.2f}%")
            print(f"  Mean Return Error: {perf.get('mean_return_error_percent', perf.get('mean_return_error', 'N/A') * 100):.2f}%")
            print(f"  RMSE: {perf.get('rmse_percent', perf.get('rmse', 'N/A') * 100):.2f}%")
            print(f"  Performance Rating: {perf.get('performance_rating', 'N/A')}")
        
        return results
    else:
        print("\nBacktest failed. Check logs for details.")
        return None


if __name__ == "__main__":
    main()







