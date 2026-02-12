"""Test simple metrics that work"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=30)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

assets = ['btc', 'eth', 'bnb', 'ada']
simple_metrics = 'PriceUSD,AdrActCnt'

print("Testing simple metrics for each asset...\n")

for asset in assets:
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
    params = {
        'assets': asset,
        'metrics': simple_metrics,
        'start_time': start_str,
        'end_time': end_str,
        'frequency': '1d'
    }
    
    response = requests.get(url, params=params, timeout=10)
    print(f"{asset.upper()}: Status {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Items: {len(data.get('data', []))}")
    else:
        print(f"  Error: {response.text[:150]}")


