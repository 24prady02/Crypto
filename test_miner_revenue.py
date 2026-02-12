"""Test if miner revenue is in BTC data"""
from free_onchain_data import FreeOnChainDataFetcher

fetcher = FreeOnChainDataFetcher()

print("Testing BTC onchain data for miner revenue...\n")

btc_data = fetcher.fetch_btc_onchain_metrics(days=14)
print(f"BTC Shape: {btc_data.shape}")
print(f"Columns: {list(btc_data.columns)}")

if 'miner_revenue' in btc_data.columns:
    print("\n[SUCCESS] Miner revenue found!")
    print("\nSample miner revenue data:")
    print(btc_data[['miner_revenue']].tail(5))
else:
    print("\n[FAIL] Miner revenue not found")


