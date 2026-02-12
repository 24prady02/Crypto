"""Test if CoinMetrics has any miner-related metrics"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=7)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

assets = ['btc', 'eth']

# Try to find any miner-related metrics
metrics_to_try = [
    'IssTotNtv',  # Total native units issued
    'IssContNtv',  # Continuous native units issued  
    'NvtAdj',  # NVT adjusted
    'NvtAdj90',  # NVT adjusted 90 day
    'CapMrktCurUSD',  # Market cap
    'PriceUSD',
]

print("Testing for miner-related metrics in CoinMetrics...\n")

for asset in assets:
    print(f"{asset.upper()}:")
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
    params = {
        'assets': asset,
        'metrics': ','.join(metrics_to_try),
        'start_time': start_str,
        'end_time': end_str,
        'frequency': '1d'
    }
    
    response = requests.get(url, params=params, timeout=10)
    if response.status_code == 200:
        data = response.json()
        print(f"  Status: OK")
        print(f"  Items: {len(data.get('data', []))}")
        if data.get('data'):
            sample = data['data'][0]
            print(f"  Available metrics: {[k for k in sample.keys() if k != 'asset' and k != 'time']}")
    else:
        print(f"  Status: {response.status_code}")


