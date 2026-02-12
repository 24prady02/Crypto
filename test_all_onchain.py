"""Test all onchain metrics"""
from free_onchain_data import FreeOnChainDataFetcher

print("\n" + "="*80)
print("Testing Enhanced Onchain Data Fetcher - All Assets")
print("="*80)

fetcher = FreeOnChainDataFetcher()

for symbol in ['BTC', 'ETH', 'SOL', 'BNB', 'ADA']:
    print(f"\n{symbol}:")
    data = fetcher.get_all_onchain_data(symbol, days=30)
    if not data.empty:
        print(f"  [OK] Fetched {len(data)} rows")
        print(f"  Columns ({len(data.columns)}): {', '.join(data.columns)}")
    else:
        print("  [FAIL] No data")

print("\n" + "="*80 + "\n")


