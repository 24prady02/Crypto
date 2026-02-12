"""Find all available BTC metrics from CoinMetrics"""
import requests
from datetime import datetime, timedelta

end_date = datetime.now()
start_date = end_date - timedelta(days=7)
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

# Try different metric combinations
test_sets = [
    ['PriceUSD'],
    ['PriceUSD', 'AdrActCnt'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD', 'BlkCnt'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD', 'BlkCnt', 'HashRate'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD', 'BlkCnt', 'HashRate', 'FeeTotUSD'],
    ['PriceUSD', 'AdrActCnt', 'TxCnt', 'CapMrktCurUSD', 'BlkCnt', 'HashRate', 'FeeTotUSD', 'BlkSizeMeanByte'],
]

print("Finding available BTC metrics from CoinMetrics...\n")

working_metrics = []

for metrics in test_sets:
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
    params = {
        'assets': 'btc',
        'metrics': ','.join(metrics),
        'start_time': start_str,
        'end_time': end_str,
        'frequency': '1d'
    }
    
    response = requests.get(url, params=params, timeout=10)
    if response.status_code == 200:
        working_metrics = metrics
        print(f"Working: {','.join(metrics)}")
    else:
        print(f"Failed at: {metrics[-1]}")
        break

print(f"\n[RESULT] Available BTC metrics: {','.join(working_metrics)}")


