"""Test expanding metrics for each asset"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=7)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

assets = ['btc', 'eth', 'bnb', 'ada']

# Try expanding metrics
metric_groups = [
    ['PriceUSD'],
    ['PriceUSD', 'AdrActCnt'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD', 'HashRate'],
]

print("Testing metric expansion...\n")

for asset in assets:
    print(f"{asset.upper()}:")
    for metrics in metric_groups:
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
            print(f"  OK: {metrics}")
        elif response.status_code == 403:
            print(f"  403: {metrics[-1] if len(metrics) > 0 else 'unknown'}")
            break
        else:
            print(f"  {response.status_code}: {metrics}")
    print()


