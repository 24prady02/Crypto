"""Test more available metrics"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=7)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

assets = ['btc', 'eth']

# Test more metrics
more_metrics = [
    'PriceUSD,AdrActCnt,TxCnt,CapMrktCurUSD,HashRate',  # Base working
    'PriceUSD,AdrActCnt,TxCnt,CapMrktCurUSD,HashRate,FeeTotUSD',  # Add fees
    'PriceUSD,AdrActCnt,TxCnt,CapMrktCurUSD,HashRate,FeeTotUSD,TxTfrValUSD',  # Add tx value
    'PriceUSD,AdrActCnt,TxCnt,CapMrktCurUSD,HashRate,FeeTotUSD,TxTfrValUSD,BlkCnt',  # Add blocks
    'PriceUSD,AdrActCnt,TxCnt,CapMrktCurUSD,HashRate,FeeTotUSD,TxTfrValUSD,BlkCnt,BlkSizeMeanByte',  # Add block size
    'PriceUSD,AdrActCnt,TxCnt,CapMrktCurUSD,HashRate,FeeTotUSD,TxTfrValUSD,BlkCnt,BlkSizeMeanByte,CapRealUSD',  # Add realized cap
]

print("Testing additional metrics...\n")

for asset in assets:
    print(f"{asset.upper()}:")
    for metrics in more_metrics:
        url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
        params = {
            'assets': asset,
            'metrics': metrics,
            'start_time': start_str,
            'end_time': end_str,
            'frequency': '1d'
        }
        
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            count = len(data.get('data', []))
            last_metric = metrics.split(',')[-1]
            print(f"  OK: {last_metric} ({count} items)")
        elif response.status_code == 403:
            last_metric = metrics.split(',')[-1]
            print(f"  403: {last_metric}")
            break
        else:
            print(f"  {response.status_code}")
    print()


