"""Test parsing issue"""
import requests
import json
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=14)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

assets = ['eth', 'bnb', 'ada']

for asset in assets:
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
    params = {
        'assets': asset,
        'metrics': 'AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate',
        'start_time': start_str,
        'end_time': end_str,
        'frequency': '1d'
    }
    
    response = requests.get(url, params=params, timeout=10)
    if response.status_code == 200:
        data = response.json()
        print(f"\n{asset.upper()}:")
        print(f"Items: {len(data.get('data', []))}")
        if data.get('data'):
            # Show first item
            first = data['data'][0]
            print(f"First item keys: {list(first.keys())[:10]}")
            print(f"First item: {json.dumps(first, indent=2)[:500]}")


