"""Debug API responses"""
import requests
import json

print("\nTesting Blockchain.com API response...")
url = "https://blockchain.info/charts/hash-rate?timespan=1year&format=json"
response = requests.get(url, timeout=10)
print(f"Status: {response.status_code}")
print(f"Content-Type: {response.headers.get('Content-Type')}")
print(f"First 500 chars: {response.text[:500]}")

print("\nTrying to parse JSON...")
try:
    data = response.json()
    print(f"Success! Keys: {list(data.keys())}")
    print(f"Values count: {len(data.get('values', []))}")
except json.JSONDecodeError as e:
    print(f"JSON Error: {e}")
    print(f"Response type: {type(response.text)}")



