"""Debug ETH and BNB"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=14)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

assets = ['eth', 'bnb']

for asset in assets:
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
    params = {
        'assets': asset,
        'metrics': 'AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate',
        'start_time': start_str,
        'end_time': end_str,
        'frequency': '1d'
    }
    
    print(f"\n{asset.upper()}:")
    response = requests.get(url, params=params, timeout=10)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Items: {len(data.get('data', []))}")
    else:
        print(f"Error: {response.text[:300]}")


