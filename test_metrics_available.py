"""Test what metrics are actually available for each asset"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=7)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

assets = ['btc', 'eth', 'bnb', 'ada']

# Try different metric combinations
metric_sets = [
    ['PriceUSD'],
    ['AdrActCnt'],
    ['TxCnt'],
    ['PriceUSD', 'AdrActCnt'],
    ['PriceUSD', 'TxCnt'],
    ['AdrActCnt', 'TxCnt'],
]

print("Testing available metrics for each asset...\n")

for asset in assets:
    print(f"{asset.upper()}:")
    for metrics in metric_sets:
        url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
        params = {
            'assets': asset,
            'metrics': ','.join(metrics),
            'start_time': start_str,
            'end_time': end_str,
            'frequency': '1d'
        }
        
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"  {metrics}: OK - {len(data.get('data', []))} items")
            break  # Found working metrics
        elif response.status_code != 403:
            print(f"  {metrics}: {response.status_code}")
    print()


