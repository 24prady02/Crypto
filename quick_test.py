"""Quick test"""
from free_onchain_data import FreeOnChainDataFetcher

fetcher = FreeOnChainDataFetcher()

print("Testing all assets...\n")

for symbol in ['BTC', 'ETH', 'BNB', 'ADA']:
    data = fetcher.get_all_onchain_data(symbol, days=14)
    print(f"{symbol}: {len(data)} rows, {len(data.columns)} cols")
    if not data.empty:
        print(f"  Columns: {list(data.columns)}")


