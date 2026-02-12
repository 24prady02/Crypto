"""Test CoinMetrics catalog to see available metrics"""
import requests

# Try to get catalog
url = "https://community-api.coinmetrics.io/v4/catalog"
response = requests.get(url, timeout=10)

print("CoinMetrics Catalog:")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Keys: {list(data.keys())[:10]}")
    
    # Look for metrics
    if 'metrics' in data:
        metrics = data['metrics']
        print(f"\nAvailable metrics count: {len(metrics)}")
        # Show first few
        for i, metric in enumerate(list(metrics.keys())[:20]):
            print(f"  {metric}")
        
        # Filter for commonly used ones
        important = ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD', 'FlowInEx', 'Mining']
        print("\nSearching for important metrics:")
        for imp in important:
            found = [m for m in metrics.keys() if imp in m]
            if found:
                print(f"  {imp}: {found[:5]}")

else:
    print(f"Error: {response.text[:300]}")

# Try alternative endpoint
print("\n" + "="*60)
print("Trying alternative: catalog/all-metrics")
url2 = "https://community-api.coinmetrics.io/v4/catalog/all-metrics"
response2 = requests.get(url2, timeout=10)
print(f"Status: {response2.status_code}")
if response2.status_code == 200:
    data2 = response2.json()
    print(f"Type: {type(data2)}")
    if isinstance(data2, list):
        print(f"Count: {len(data2)}")
        print("Sample:", data2[:10] if len(data2) > 10 else data2)


