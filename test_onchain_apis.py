"""Test onchain API endpoints to see why they're failing"""
import requests
from free_onchain_data import FreeOnChainDataFetcher
from datetime import datetime, timedelta

print("\n" + "="*80)
print("Testing Onchain API Endpoints")
print("="*80)

# Test Blockchain.com API
print("\n1. Testing Blockchain.com API...")
try:
    url = "https://blockchain.info/charts/hash-rate?timespan=1year&format=json"
    response = requests.get(url, timeout=10)
    print(f"   Status Code: {response.status_code}")
    print(f"   Response Length: {len(response.text)} characters")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   Success! Data points: {len(data.get('values', []))}")
    elif response.status_code == 403:
        print("   ERROR: 403 Forbidden - API may have changed or requires authentication")
    else:
        print(f"   Response: {response.text[:200]}")
except Exception as e:
    print(f"   Error: {e}")

# Test CoinMetrics API
print("\n2. Testing CoinMetrics API...")
try:
    end_date = datetime.now()
    start_date = end_date - timedelta(days=14)
    start_str = start_date.strftime('%Y-%m-%d')
    end_str = end_date.strftime('%Y-%m-%d')
    
    url = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
    params = {
        'assets': 'btc',
        'metrics': 'AdrActCnt,TxCnt,PriceUSD',
        'start_time': start_str,
        'end_time': end_str,
        'frequency': '1d'
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    response = requests.get(url, params=params, headers=headers, timeout=15)
    print(f"   Status Code: {response.status_code}")
    print(f"   URL: {response.url[:150]}...")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   Success! Data items: {len(data.get('data', []))}")
    elif response.status_code == 403:
        print("   ERROR: 403 Forbidden - API may require authentication")
        print(f"   Response: {response.text[:300]}")
    else:
        print(f"   Response: {response.text[:300]}")
except Exception as e:
    print(f"   Error: {e}")

# Test FreeOnChainDataFetcher
print("\n3. Testing FreeOnChainDataFetcher...")
try:
    fetcher = FreeOnChainDataFetcher()
    btc_data = fetcher.fetch_btc_onchain_metrics(days=14)
    
    if not btc_data.empty:
        print(f"   Success! Fetched {len(btc_data)} rows")
        print(f"   Columns: {list(btc_data.columns)}")
    else:
        print("   No data returned - check errors above")
except Exception as e:
    print(f"   Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("Diagnosis: Check the errors above to determine API issues")
print("="*80 + "\n")



