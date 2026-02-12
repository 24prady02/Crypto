"""Check onchain data dates"""
from free_onchain_data import FreeOnChainDataFetcher
from causal_realtime_predictor import RealTimeCausalPredictor

print("Fetching onchain data...")
fetcher = FreeOnChainDataFetcher()
onchain_data = fetcher.fetch_btc_onchain_metrics(days=14)

print(f"\nShape: {onchain_data.shape}")
print(f"Columns: {list(onchain_data.columns)}")
print(f"\nDate range:")
print(f"  Start: {onchain_data.index.min()}")
print(f"  End: {onchain_data.index.max()}")
print(f"\nFirst 3 rows:")
print(onchain_data.head(3))
print(f"\nLast 3 rows:")
print(onchain_data.tail(3))

# Now check price data
print("\n" + "="*80)
print("Fetching price data...")
pred = RealTimeCausalPredictor(['BTC'])
price_data = pred.fetch_realtime_price_data('BTC')
print(f"\nPrice date range:")
print(f"  Start: {price_data.index.min()}")
print(f"  End: {price_data.index.max()}")


