"""Display trading signals from results"""
import json
from datetime import datetime

# Load results
with open('causal_predictions_results.json', 'r') as f:
    data = json.load(f)

print("\n" + "="*80)
print("TRADING SIGNALS - Buy/Sell Rates and Times")
print("="*80)

for symbol, sigs in data['trading_signals'].items():
    if not sigs:
        print(f"\n{symbol}: No signals")
        continue
    
    print(f"\n{symbol}: {len(sigs)} Trading Signal(s)")
    print("-" * 80)
    
    for i, s in enumerate(sigs, 1):
        # Parse timestamps
        buy_t = datetime.fromisoformat(s['buy_time'])
        sell_t = datetime.fromisoformat(s['sell_time'])
        
        print(f"\nSignal #{i} - {s['time_horizon']} Horizon:")
        print(f"  Action: {s['action']}")
        print(f"  Buy Rate: ${s['buy_rate']:.4f}")
        print(f"  Buy Time: {buy_t.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Sell Rate: ${s['sell_rate']:.4f}")
        print(f"  Sell Time: {sell_t.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Stop Loss: ${s['stop_loss']:.4f}")
        print(f"  Expected Return: {s['expected_return_pct']:.2f}%")
        print(f"  Confidence: {s['confidence']:.2%}")
        print(f"  Risk/Reward: {s['risk_reward_ratio']:.2f}")
        print(f"  Position Size: {s['position_size']:.2%}")
        
        if s.get('causal_factors'):
            print(f"  Top Causal Factors:")
            for factor in s['causal_factors'][:3]:
                print(f"    - {factor.get('feature', 'N/A')}: {factor.get('effect', 0)*100:+.2f}% impact")

print("\n" + "="*80)
print("Complete results saved to: causal_predictions_results.json")
print("="*80 + "\n")



