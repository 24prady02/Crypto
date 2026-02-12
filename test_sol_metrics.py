"""Test what metrics are available for SOL"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=7)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

# Try different frequencies
frequencies = ['1d', '1h']
metrics_tests = [
    ['PriceUSD'],
    ['AdrActCnt'],
    ['TxCnt'],
]

print("Testing SOL on CoinMetrics...\n")

for freq in frequencies:
    print(f"Frequency: {freq}")
    for metrics in metrics_tests:
        url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
        params = {
            'assets': 'sol',
            'metrics': ','.join(metrics),
            'start_time': start_str,
            'end_time': end_str,
            'frequency': freq
        }
        
        response = requests.get(url, params=params, timeout=10)
        print(f"  {metrics}: Status {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"    Items: {len(data.get('data', []))}")
        else:
            print(f"    {response.text[:150]}")
    print()


