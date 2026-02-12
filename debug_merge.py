"""Debug the merge issue"""
from causal_realtime_predictor import RealTimeCausalPredictor
import pandas as pd

pred = RealTimeCausalPredictor(['BTC'])

# Fetch separately
print("Fetching price data...")
price_data = pred.fetch_realtime_price_data('BTC')
print(f"Price data shape: {price_data.shape}")
print(f"Price index type: {type(price_data.index)}")
print(f"Price index tz: {price_data.index.tz}")
print(f"Price index sample: {price_data.index[:3]}")

print("\nFetching onchain data...")
onchain_data = pred.fetch_realtime_onchain_data('BTC')
print(f"Onchain data shape: {onchain_data.shape}")
print(f"Onchain columns: {list(onchain_data.columns)}")
print(f"Onchain index type: {type(onchain_data.index)}")
print(f"Onchain index tz: {onchain_data.index.tz}")
print(f"Onchain index sample: {onchain_data.index[:3]}")

# Try merge
print("\nAttempting merge...")
combined = pred.combine_realtime_data('BTC')
print(f"Combined shape: {combined.shape}")
print(f"Combined columns: {list(combined.columns)}")
print(f"\nOnchain columns present: {[c for c in combined.columns if c in ['hash_rate', 'difficulty']]}")


