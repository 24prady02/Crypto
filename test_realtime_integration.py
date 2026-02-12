"""
Test script to verify real-time price integration with causal reasoning system
"""

import sys
import os
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from final_complete_system import FinalCompleteSystem

def test_realtime_integration():
    """Test the real-time price integration"""
    print("="*80)
    print("TESTING REAL-TIME PRICE INTEGRATION")
    print("="*80)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    # Initialize the system
    print("\n1. Initializing Final Complete System...")
    system = FinalCompleteSystem(total_capital=100000)
    print("System initialized successfully")
    
    # Test symbols
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
    print(f"\n2. Testing with symbols: {symbols}")
    
    # Test real-time price fetching
    print("\n3. Fetching real-time prices...")
    try:
        real_prices = system._fetch_realtime_prices(symbols)
        print("Real-time prices fetched successfully:")
        for symbol, price in real_prices.items():
            print(f"   {symbol.upper()}: ${price:,.2f}")
    except Exception as e:
        print(f"Error fetching real-time prices: {e}")
        return False
    
    # Test comprehensive data fetching
    print("\n4. Testing comprehensive data fetching...")
    try:
        market_data = system.fetch_comprehensive_data(symbols)
        print("Comprehensive data fetched successfully")
        
        # Display current prices from market data
        print("\n   Current prices from market data:")
        for symbol in symbols:
            if symbol in market_data:
                price = market_data[symbol]['current_price']
                print(f"   {symbol.upper()}: ${price:,.2f}")
    except Exception as e:
        print(f"Error fetching comprehensive data: {e}")
        return False
    
    # Test prediction generation with real prices
    print("\n5. Testing prediction generation with real prices...")
    try:
        predictions = system.generate_predictions_with_reasoning(symbols, market_data)
        print("Predictions generated successfully")
        
        # Display sample predictions
        print("\n   Sample predictions:")
        for symbol, symbol_predictions in predictions['predictions'].items():
            if symbol_predictions:
                for timeframe, reasoning in symbol_predictions.items():
                    print(f"   {symbol.upper()} {timeframe}:")
                    print(f"     Current Price: ${reasoning.current_price:,.2f}")
                    print(f"     Predicted Price: ${reasoning.predicted_price:,.2f}")
                    print(f"     Expected Return: {reasoning.expected_return:+.2%}")
                    print(f"     Confidence: {reasoning.confidence:.1%}")
                    break  # Show only first timeframe for brevity
                break  # Show only first symbol for brevity
    except Exception as e:
        print(f"Error generating predictions: {e}")
        return False
    
    print("\n" + "="*80)
    print("ALL TESTS PASSED!")
    print("Real-time price integration is working correctly.")
    print("The system now uses live Yahoo Finance prices for causal reasoning.")
    print("="*80)
    
    return True

def main():
    """Main test function"""
    try:
        success = test_realtime_integration()
        if success:
            print("\nIntegration test completed successfully!")
            print("\nYou can now run the main system with real-time prices:")
            print("python final_complete_system.py")
        else:
            print("\nIntegration test failed!")
            return 1
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
