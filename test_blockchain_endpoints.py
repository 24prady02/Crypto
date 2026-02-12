"""Test all Blockchain.com chart endpoints for BTC"""
import requests

base = "https://api.blockchain.info/charts"
charts = [
    "hash-rate",
    "difficulty",
    "miners-revenue",
    "transactions-per-block",
    "blocks-size",
    "avg-block-size",
    "total-bitcoins",
    "market-cap",
    "trade-volume",
    "network-deficit"
]

print("Testing Blockchain.com chart endpoints...\n")

for chart in charts:
    url = f"{base}/{chart}?timespan=2months&format=json"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            count = len(data.get('values', []))
            print(f"[OK] {chart}: {count} points")
        else:
            print(f"[FAIL] {chart}: {response.status_code}")
    except:
        print(f"[FAIL] {chart}: Error")

