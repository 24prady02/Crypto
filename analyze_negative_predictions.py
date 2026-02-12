"""Analyze negative predictions in backtest data"""

import json
from pathlib import Path

# Load backtest data
backtest_file = 'output 2/comprehensive_multi_horizon/COMPREHENSIVE_BACKTEST_20251104_223144.json'

try:
    with open(backtest_file, 'r') as f:
        data = json.load(f)
    
    print("="*80)
    print("ANALYZING NEGATIVE PREDICTIONS IN BACKTEST DATA")
    print("="*80)
    
    # Check weekly 1-week predictions
    weekly = data.get('weekly', {}).get('1week', {}).get('predictions', {})
    
    for symbol in ['BTC', 'ETH']:
        if symbol not in weekly:
            continue
            
        symbol_data = weekly[symbol]
        trades = symbol_data.get('sample_trades', [])
        
        if not trades:
            continue
        
        # Analyze predictions
        total_trades = len(trades)
        negative_preds = [t for t in trades if t.get('predicted_return', 0) < 0]
        positive_preds = [t for t in trades if t.get('predicted_return', 0) >= 0]
        
        # Check accuracy for negative vs positive
        neg_correct = sum(1 for t in negative_preds if t.get('correct_direction', False))
        pos_correct = sum(1 for t in positive_preds if t.get('correct_direction', False))
        
        neg_accuracy = (neg_correct / len(negative_preds) * 100) if negative_preds else 0
        pos_accuracy = (pos_correct / len(positive_preds) * 100) if positive_preds else 0
        
        print(f"\n{symbol} - 1 Week Predictions:")
        print(f"  Total trades: {total_trades}")
        print(f"  Negative predictions: {len(negative_preds)} ({len(negative_preds)/total_trades*100:.1f}%)")
        print(f"  Positive predictions: {len(positive_preds)} ({len(positive_preds)/total_trades*100:.1f}%)")
        print(f"\n  Accuracy breakdown:")
        print(f"    Negative predictions: {neg_accuracy:.1f}% ({neg_correct}/{len(negative_preds)})")
        print(f"    Positive predictions: {pos_accuracy:.1f}% ({pos_correct}/{len(positive_preds)})")
        
        # Show examples of negative predictions
        if negative_preds:
            print(f"\n  Examples of negative predictions:")
            for i, t in enumerate(negative_preds[:5], 1):
                pred_return = t.get('predicted_return', 0) * 100
                actual_return = t.get('actual_return', 0) * 100
                correct = t.get('correct_direction', False)
                buy_date = t.get('buy_date', 'N/A')
                print(f"    {i}. Date: {buy_date}, Predicted: {pred_return:+.2f}%, Actual: {actual_return:+.2f}%, Correct: {correct}")
        
        # Check if there's a bias
        print(f"\n  Bias Analysis:")
        if len(negative_preds) < total_trades * 0.2:
            print(f"    ⚠️  WARNING: Only {len(negative_preds)/total_trades*100:.1f}% of predictions are negative")
            print(f"       This suggests the model may have difficulty predicting downturns")
        else:
            print(f"    OK: Model makes reasonable number of negative predictions")
        
        if neg_accuracy < pos_accuracy - 10:
            print(f"    WARNING: Negative prediction accuracy ({neg_accuracy:.1f}%) is significantly")
            print(f"       lower than positive accuracy ({pos_accuracy:.1f}%)")
            print(f"       This suggests the model struggles with bearish predictions")
        else:
            print(f"    OK: Model handles both positive and negative predictions similarly")
    
    print("\n" + "="*80)
    
except FileNotFoundError:
    print(f"Backtest file not found: {backtest_file}")
    print("Trying alternative files...")
    
    # Try other backtest files
    alt_files = list(Path('output 2').glob('**/COMPREHENSIVE_BACKTEST_*.json'))
    if alt_files:
        print(f"Found {len(alt_files)} alternative backtest files")
        print("Run this script after generating a new backtest to analyze negative predictions")

