"""Test direct function calls"""
from free_onchain_data import FreeOnChainDataFetcher
import logging
logging.basicConfig(level=logging.DEBUG)

fetcher = FreeOnChainDataFetcher()

print("\nTesting direct function calls...\n")

for symbol, func in [
    ('ETH', fetcher.fetch_ethereum_onchain_metrics),
    ('BNB', fetcher.fetch_bnb_onchain_metrics),
    ('ADA', fetcher.fetch_cardano_onchain_metrics)
]:
    print(f"{symbol}:")
    data = func(days=14)
    print(f"  Result: {len(data)} rows")
    if not data.empty:
        print(f"  Columns: {list(data.columns)}")


