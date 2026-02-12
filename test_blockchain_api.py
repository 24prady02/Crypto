"""Test different blockchain.com API formats"""
import requests

# Different URL formats to try
formats = [
    "https://api.blockchain.info/charts/hash-rate?format=json",
    "https://api.blockchain.info/charts/hash-rate?timespan=1year&format=json",
    "https://blockchain.info/q/hashrate",
    "https://blockchain.info/charts/hash-rate?format=txt",
    "https://api.blockchain.info/stats",
]

print("Testing different Blockchain.com API formats...\n")
for i, url in enumerate(formats, 1):
    try:
        response = requests.get(url, timeout=10)
        print(f"{i}. {url}")
        print(f"   Status: {response.status_code}")
        print(f"   Content-Type: {response.headers.get('Content-Type')}")
        if response.status_code == 200:
            # Try to detect if it's JSON
            if 'json' in response.headers.get('Content-Type', ''):
                try:
                    data = response.json()
                    print(f"   JSON Success! Type: {type(data)}")
                    if isinstance(data, dict):
                        print(f"   Keys: {list(data.keys())[:5]}")
                    elif isinstance(data, list):
                        print(f"   List length: {len(data)}")
                except:
                    print(f"   Not valid JSON")
            else:
                print(f"   Preview: {response.text[:100]}")
        print()
    except Exception as e:
        print(f"   Error: {str(e)[:100]}\n")



