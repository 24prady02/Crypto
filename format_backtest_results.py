import pandas as pd
import glob
import os

def format_backtest_results():
    # Find latest CSV
    files = glob.glob('output/backtest_trades_*.csv')
    if not files:
        print("No backtest CSV found")
        return
    latest = max(files, key=os.path.getctime)
    
    df = pd.read_csv(latest)
    if df.empty:
        print("CSV is empty")
        return
    
    print(f"\n=== BACKTEST RESULTS FROM: {os.path.basename(latest)} ===\n")
    
    # Format returns as percentages
    df['ret_pct'] = df['ret'] * 100
    
    print("ALL TRADES (with returns as percentages):")
    print("=" * 80)
    
    for idx, row in df.iterrows():
        ret_pct = row['ret_pct']
        ret_str = f"+{ret_pct:.2f}%" if ret_pct >= 0 else f"{ret_pct:.2f}%"
        print(f"{idx+1:3d}. {row['symbol']:12s} | Entry: {row['entry'][:10]} | Exit: {row['exit'][:10]} | Return: {ret_str:>8s}")
    
    print("\n" + "=" * 80)
    print("\nSUMMARY BY ASSET:")
    print("-" * 80)
    
    for symbol in df['symbol'].unique():
        symbol_df = df[df['symbol'] == symbol]
        wins = (symbol_df['ret'] > 0).sum()
        total = len(symbol_df)
        win_rate = (wins / total) * 100
        avg_return = symbol_df['ret'].mean() * 100
        total_return = (symbol_df['ret'].sum()) * 100
        best_trade = symbol_df['ret'].max() * 100
        worst_trade = symbol_df['ret'].min() * 100
        
        print(f"\n{symbol.upper()}:")
        print(f"  Total Trades: {total}")
        print(f"  Win Rate: {win_rate:.1f}% ({wins} wins, {total-wins} losses)")
        print(f"  Average Return per Trade: {avg_return:+.2f}%")
        print(f"  Sum of All Returns: {total_return:+.2f}%")
        print(f"  Best Trade: {best_trade:+.2f}%")
        print(f"  Worst Trade: {worst_trade:+.2f}%")
    
    print("\n" + "=" * 80)

if __name__ == '__main__':
    format_backtest_results()

