"""Validate predicted prices in the report"""

import json

with open('output/comprehensive_multi_horizon/COMPREHENSIVE_BACKTEST_20251031_125259.json','r') as f:
    data = json.load(f)

# Get first trade
trade = data['weekly']['1week']['predictions']['BTC']['sample_trades'][0]

print("Sample Trade Validation:")
print(f"Buy Rate: ${trade['buy_rate']:,.2f}")
print(f"Predicted Return: {trade['predicted_return']*100:+.2f}%")
calc_pred_price = trade['buy_rate'] * (1 + trade['predicted_return'])
print(f"Calculated Predicted Price: ${calc_pred_price:,.2f}")
print(f"Actual Sell Price: ${trade['sell_rate']:,.2f}")
print(f"Actual Return: {trade['actual_return']*100:+.2f}%")
print()
print(f"From report: Pred Sell should be ${calc_pred_price:,.2f}")
print(f"Difference from actual: ${abs(calc_pred_price - trade['sell_rate']):,.2f} ({abs(calc_pred_price - trade['sell_rate'])/trade['sell_rate']*100:.2f}%)")

