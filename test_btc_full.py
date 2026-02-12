"""Full test of BTC onchain data"""
from free_onchain_data import FreeOnChainDataFetcher

fetcher = FreeOnChainDataFetcher()

print("\n" + "="*80)
print("ALL AVAILABLE ONCHAIN METRICS - FREE TIER")
print("="*80)

symbols = ['BTC', 'ETH', 'BNB', 'ADA']

for symbol in symbols:
    print(f"\n{symbol}:")
    data = fetcher.get_all_onchain_data(symbol, days=14)
    
    if not data.empty:
        print(f"  [SUCCESS] {len(data)} rows")
        print(f"  Metrics available ({len(data.columns)}):")
        for col in data.columns:
            print(f"    - {col}")
    else:
        print("  [FAIL] No data")

print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print("\nFREE TIER ONCHAIN METRICS:")
print("  - BTC: Blockchain.com (hash_rate, difficulty, miner_revenue)")
print("  - ETH, BNB, ADA: CoinMetrics (active_addresses, transaction_count,")
print("    market_cap, price_usd, block_count, hash_rate_cm)")
print("\nNOT AVAILABLE IN FREE TIER:")
print("  - Exchange flows (inflow/outflow/netflow)")
print("  - Realized cap")
print("  - MVRV ratio")
print("  - SOPR")
print("  - Miner flows (outflow/inflow)")
print("\n" + "="*80 + "\n")


