from datetime import datetime
from final_complete_system import FinalCompleteSystem

def main():
    system = FinalCompleteSystem(total_capital=100000, mode='current')
    symbols = ['bitcoin', 'cardano']
    print("Running walk-forward backtest for Bitcoin and Cardano only...")
    res = system.backtest_walk_forward(
        symbols,
        lookback_days=180,
        step_days=7,
        slippage_bps=5.0,
        fee_bps=10.0,
    )
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    out_json = f"output/backtest_results_{ts}.json"
    out_csv = f"output/backtest_trades_{ts}.csv"
    import json, csv
    with open(out_json, 'w') as f:
        json.dump(res, f, indent=2)
    with open(out_csv, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['symbol','entry','exit','ret'])
        w.writeheader()
        for t in res.get('trades', []):
            w.writerow(t)
    print(f"Saved PnL summary to {out_json}")
    print(f"Saved trade list to {out_csv}")

if __name__ == '__main__':
    main()


