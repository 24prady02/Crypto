"""
Test if Glassnode alternatives are working correctly
"""
import logging
logging.basicConfig(level=logging.INFO, format='%(message)s')

print("="*80)
print("TESTING GLASSNODE FREE ALTERNATIVES")
print("="*80)

# Test 1: Free On-Chain Data Fetcher
print("\n[TEST 1] FreeOnChainDataFetcher (CoinMetrics + Blockchain.com)")
print("-"*80)

from free_onchain_data import FreeOnChainDataFetcher

fetcher = FreeOnChainDataFetcher()
btc_data = fetcher.fetch_btc_onchain_metrics(days=30)

if not btc_data.empty:
    print(f"[OK] Fetched {len(btc_data)} days of data")
    print(f"Columns: {list(btc_data.columns)}")
    print(f"\nSample (last 3 rows):")
    print(btc_data.tail(3).to_string())
    
    # Check if data is real
    for col in btc_data.columns:
        unique_pct = len(btc_data[col].unique()) / len(btc_data) * 100
        print(f"\n{col}: {unique_pct:.1f}% unique values")
        if unique_pct > 80:
            print(f"  [REAL DATA] High uniqueness")
        elif unique_pct > 20:
            print(f"  [MIXED] Some real, some filled")
        else:
            print(f"  [SYNTHETIC?] Low uniqueness")
else:
    print("[ERROR] No data fetched!")

# Test 2: Integration in Data Integrator
print("\n[TEST 2] CryptoDataIntegrator Integration")
print("-"*80)

from data_integration import CryptoDataIntegrator

integrator = CryptoDataIntegrator()
onchain_data = integrator.fetch_onchain_data('BTC', ['exchange_netflow', 'hash_rate', 'mvrvt_ratio'])

if not onchain_data.empty:
    print(f"[OK] Integrated on-chain data: {len(onchain_data)} rows")
    print(f"Columns: {list(onchain_data.columns)}")
else:
    print("[ERROR] Integration failed!")

# Test 3: Compare to Glassnode Metrics
print("\n[TEST 3] Metrics Comparison")
print("-"*80)

glassnode_metrics = [
    'exchange_netflow',
    'hash_rate', 
    'difficulty',
    'active_addresses',
    'transaction_volume',
    'miner_outflow',
    'sopr',
    'mvrvt_ratio',
    'nupl'
]

available_metrics = []
missing_metrics = []

for metric in glassnode_metrics:
    if metric in btc_data.columns:
        available_metrics.append(metric)
    else:
        missing_metrics.append(metric)

print(f"\n[OK] Available metrics ({len(available_metrics)}/{len(glassnode_metrics)}):")
for metric in available_metrics:
    print(f"  - {metric}")

if missing_metrics:
    print(f"\n[MISSING] Not available from free APIs:")
    for metric in missing_metrics:
        print(f"  - {metric}")

# Final verdict
print("\n" + "="*80)
print("VERDICT")
print("="*80)

coverage = len(available_metrics) / len(glassnode_metrics) * 100
print(f"\nGlassnode Metric Coverage: {coverage:.0f}%")

if coverage >= 50:
    print(f"[OK] Good coverage - alternatives are working!")
else:
    print(f"[WARNING] Low coverage - may need more data sources")

if not btc_data.empty:
    print(f"\n[SUCCESS] Glassnode alternatives are INSTALLED and WORKING!")
    print(f"You're getting {len(available_metrics)} key metrics for FREE!")
else:
    print(f"\n[FAILED] Glassnode alternatives not fetching data properly")

print("\n" + "="*80)


