"""Validate backtest data accuracy"""

import json

# Load the comprehensive backtest
with open('output/comprehensive_multi_horizon/COMPREHENSIVE_BACKTEST_20251031_125259.json', 'r') as f:
    data = json.load(f)

# Check weekly BTC trades
weekly_1w = data['weekly']['1week']['predictions']['BTC']
sample_trades = weekly_1w['sample_trades']

print("="*80)
print("VALIDATING BACKTEST DATA ACCURACY")
print("="*80)
print(f"\nSample Trades: {len(sample_trades)}")
print(f"\nFirst 10 trades validation:\n")

for i, trade in enumerate(sample_trades[:10]):
    buy_rate = trade['buy_rate']
    sell_rate = trade['sell_rate']
    actual_return = trade['actual_return']
    predicted_return = trade['predicted_return']
    correct_direction = trade['correct_direction']
    result = trade['result']
    
    # Recalculate to verify
    calc_actual_return = (sell_rate - buy_rate) / buy_rate
    calc_direction = (predicted_return > 0 and calc_actual_return > 0) or (predicted_return < 0 and calc_actual_return < 0)
    
    print(f"Trade {i+1}:")
    print(f"  Buy: ${buy_rate:,.2f}, Sell: ${sell_rate:,.2f}")
    print(f"  Predicted Return: {predicted_return*100:+.2f}%")
    print(f"  Actual Return: {actual_return*100:+.2f}% (calc: {calc_actual_return*100:+.2f}%)")
    print(f"  Direction Match: {calc_direction}")
    print(f"  Marked as: {result}")
    
    if abs(calc_actual_return - actual_return) > 0.0001:
        print(f"  [WARNING] MISMATCH in return calculation!")
    # Handle both bool and string types
    correct_direction_bool = correct_direction if isinstance(correct_direction, bool) else (correct_direction in ['True', 'true', True])
    
    if calc_direction != correct_direction_bool:
        print(f"  [WARNING] MISMATCH in direction logic! Expected {correct_direction_bool}, got {calc_direction}")
    if (result == 'WIN') != calc_direction:
        print(f"  [WARNING] MISMATCH in WIN/LOSS assignment!")
    
    print()

print("\n" + "="*80)
print("OVERALL METRICS VALIDATION")
print("="*80)

# Check metrics
metrics = weekly_1w['metrics']
print(f"\nTotal Predictions: {metrics['total_predictions']}")
print(f"Direction Accuracy: {metrics['direction_accuracy']:.2f}%")
print(f"Mean Return Error: {metrics['mean_return_error']*100:.2f}%")
print(f"RMSE: {metrics['rmse']*100:.2f}%")

# Recalculate direction accuracy (handle both bool and string types)
wins = sum(1 for t in sample_trades if t.get('correct_direction') in [True, 'True', 'true'])
losses = sum(1 for t in sample_trades if t.get('correct_direction') in [False, 'False', 'false'])
calc_accuracy = (wins / len(sample_trades) * 100) if sample_trades else 0

print(f"\nSample Trades - Wins: {wins}, Losses: {losses}")
print(f"Calculated Accuracy: {calc_accuracy:.2f}%")

if abs(calc_accuracy - metrics['direction_accuracy']) < 1.0:
    print("[SUCCESS] Direction accuracy matches!")
else:
    print("[WARNING] Direction accuracy mismatch!")

print("\n" + "="*80)

