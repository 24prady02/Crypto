"""Test if Glassnode data is actually being fetched"""
import logging
import os
from glassnode_enhanced import fetch_glassnode_live, fetch_glassnode_historical

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_glassnode_fetching():
    """Test if Glassnode API is returning data"""
    
    print("="*80)
    print("TESTING GLASSNODE API DATA FETCHING")
    print("="*80)
    
    # Check if API key is set
    api_key = os.getenv('GLASSNODE_API_KEY', None)
    if api_key:
        print(f"\nAPI Key found: {api_key[:10]}...")
    else:
        print("\nNo API key found - testing free tier endpoints only")
    
    print("\n" + "-"*80)
    print("TEST 1: LIVE DATA (Latest Values)")
    print("-"*80)
    
    try:
        live_data = fetch_glassnode_live(symbol='BTC', api_key=api_key)
        print(f"\nResult: Fetched {len(live_data)} metrics")
        
        if live_data:
            print("\nSuccessfully fetched metrics:")
            for key, value in list(live_data.items())[:15]:
                print(f"  {key}: {value}")
            if len(live_data) > 15:
                print(f"  ... and {len(live_data) - 15} more metrics")
        else:
            print("\nWARNING: No data fetched - check API key or subscription tier")
            
    except Exception as e:
        print(f"\nERROR fetching live data: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "-"*80)
    print("TEST 2: HISTORICAL DATA (Time Series - 30 days)")
    print("-"*80)
    
    try:
        historical_data = fetch_glassnode_historical(symbol='BTC', days=30, api_key=api_key)
        print(f"\nResult: Fetched {len(historical_data)} time series")
        
        if historical_data:
            print("\nSuccessfully fetched time series:")
            for key, series in list(historical_data.items())[:10]:
                if len(series) > 0:
                    print(f"  {key}: {len(series)} data points (first: {series.index[0].date()}, last: {series.index[-1].date()})")
                else:
                    print(f"  {key}: Empty series")
            if len(historical_data) > 10:
                print(f"  ... and {len(historical_data) - 10} more time series")
        else:
            print("\nWARNING: No historical data fetched - check API key or subscription tier")
            
    except Exception as e:
        print(f"\nERROR fetching historical data: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    if live_data and len(live_data) > 0:
        print(f"LIVE DATA: SUCCESS - {len(live_data)} metrics fetched")
    else:
        print("LIVE DATA: FAILED - No data fetched")
        print("  Possible reasons:")
        print("    - Glassnode free tier has limited endpoints")
        print("    - Need API key for most metrics")
        print("    - Need paid subscription for premium metrics")
    
    if historical_data and len(historical_data) > 0:
        print(f"HISTORICAL DATA: SUCCESS - {len(historical_data)} time series fetched")
    else:
        print("HISTORICAL DATA: FAILED - No data fetched")
        print("  Possible reasons:")
        print("    - Glassnode free tier may not support historical data")
        print("    - Need API key for historical endpoints")
        print("    - Need paid subscription for time series data")
    
    print("="*80)

if __name__ == '__main__':
    test_glassnode_fetching()

