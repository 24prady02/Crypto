import glob
import os
import pandas as pd
import numpy as np
from datetime import datetime

def load_latest_csv(pattern: str = 'output/backtest_trades_*.csv') -> str:
    files = glob.glob(pattern)
    if not files:
        raise FileNotFoundError('No backtest trades CSV found')
    latest = max(files, key=os.path.getctime)
    return latest

def compute_metrics(csv_path: str) -> dict:
    df = pd.read_csv(csv_path)
    if df.empty:
        return {
            'trades': 0,
            'win_rate': None,
            'cum_return': None,
            'sharpe_weekly': None,
            'max_drawdown': None,
            'by_symbol': {}
        }
    rets = df['ret'].astype(float).values
    trades = len(rets)
    wins = (rets > 0).sum()
    win_rate = wins / trades if trades else np.nan
    equity = np.cumprod(1 + rets)
    cum_return = equity[-1] - 1.0
    # Weekly Sharpe (step_days=7 assumed)
    mean_r = np.mean(rets)
    std_r = np.std(rets, ddof=1) if trades > 1 else np.nan
    sharpe_weekly = (mean_r / std_r) * np.sqrt(52) if std_r and std_r > 0 else np.nan
    # Max drawdown on equity curve
    peak = np.maximum.accumulate(equity)
    drawdown = (equity - peak) / peak
    max_dd = drawdown.min() if trades else np.nan
    # Per-symbol breakdown
    by_symbol = {}
    for sym, g in df.groupby('symbol'):
        r = g['ret'].astype(float).values
        eq = np.cumprod(1 + r)
        cum_r = eq[-1] - 1.0
        w = (r > 0).sum() / len(r) if len(r) else np.nan
        by_symbol[sym] = {
            'trades': int(len(r)),
            'win_rate': float(w) if w == w else None,
            'cum_return': float(cum_r) if cum_r == cum_r else None,
        }

    return {
        'trades': int(trades),
        'win_rate': float(win_rate) if win_rate == win_rate else None,
        'cum_return': float(cum_return) if cum_return == cum_return else None,
        'sharpe_weekly': float(sharpe_weekly) if sharpe_weekly == sharpe_weekly else None,
        'max_drawdown': float(max_dd) if max_dd == max_dd else None,
        'by_symbol': by_symbol,
    }

if __name__ == '__main__':
    path = load_latest_csv()
    metrics = compute_metrics(path)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    out = f'output/backtest_metrics_{ts}.json'
    import json
    with open(out, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f'Metrics from {path}:')
    print(metrics)

