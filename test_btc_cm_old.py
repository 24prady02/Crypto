"""Test the old BTC CoinMetrics function"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=14)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

print("Testing old BTC CoinMetrics call...\n")

url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
params = {
    'assets': 'btc',
    'metrics': 'AdrActCnt,TxCnt,TxTfrValAdjUSD,CapMrktCurUSD,CapRealUSD,FlowInExInclUSD,FlowOutExInclUSD,PriceUSD',
    'start_time': start_str,
    'end_time': end_str,
    'frequency': '1d'
}

headers = {'User-Agent': 'Mozilla/5.0'}

response = requests.get(url, params=params, headers=headers, timeout=15)
print(f"Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print(f"Items: {len(data.get('data', []))}")
else:
    print(f"Error: {response.text[:300]}")


