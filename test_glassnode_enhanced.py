"""Test the enhanced Glassnode API functions"""
import logging
from glassnode_enhanced import fetch_glassnode_live, fetch_glassnode_historical

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_live_data():
    """Test fetching live data"""
    print("\n=== Testing LIVE Data Fetching ===")
    try:
        data = fetch_glassnode_live(symbol='BTC')
        print(f"Successfully fetched {len(data)} metrics")
        print("\nMetrics fetched:")
        for key, value in list(data.items())[:10]:  # Show first 10
            print(f"  {key}: {value}")
        if len(data) > 10:
            print(f"  ... and {len(data) - 10} more")
        return True
    except Exception as e:
        print(f"Error fetching live data: {e}")
        return False

def test_historical_data():
    """Test fetching historical data"""
    print("\n=== Testing HISTORICAL Data Fetching ===")
    try:
        historical = fetch_glassnode_historical(symbol='BTC', days=30)
        print(f"Successfully fetched {len(historical)} historical time series")
        print("\nTime series fetched:")
        for key, series in list(historical.items())[:5]:  # Show first 5
            print(f"  {key}: {len(series)} data points (from {series.index[0]} to {series.index[-1]})")
        if len(historical) > 5:
            print(f"  ... and {len(historical) - 5} more")
        return True
    except Exception as e:
        print(f"Error fetching historical data: {e}")
        return False

if __name__ == '__main__':
    print("Testing Glassnode Enhanced API Functions...")
    
    live_success = test_live_data()
    historical_success = test_historical_data()
    
    print("\n" + "="*50)
    if live_success and historical_success:
        print("ALL TESTS PASSED - Ready for integration!")
    else:
        print("Some tests failed - check logs above")
    print("="*50)

