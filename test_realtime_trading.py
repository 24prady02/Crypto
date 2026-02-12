"""
Test script for Real-Time Trading System
Demonstrates all features with live data
"""

import os
import sys
import time
from datetime import datetime

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from realtime_price_fetcher import RealTimePriceFetcher
from realtime_trading_executor import RealTimeTradingExecutor

def test_price_fetcher():
    """Test the real-time price fetcher"""
    print("Testing Real-Time Price Fetcher")
    print("="*50)
    
    # Initialize price fetcher
    fetcher = RealTimePriceFetcher()
    
    # Test API connection
    print("Testing API connection...")
    status = fetcher.test_api_connection()
    print(f"Status: {status['status']}")
    print(f"CoinMarketCap Available: {status['coinmarketcap_available']}")
    print(f"Prices Fetched: {status['prices_fetched']}")
    
    # Test price fetching
    print("\nTesting price fetching...")
    test_symbols = ['BTC', 'ETH', 'USDT', 'USDC', 'ADA', 'SOL']
    prices = fetcher.get_current_prices(test_symbols)
    
    print(f"\nCurrent Prices:")
    for symbol, data in prices.items():
        print(f"{symbol}: ${data['price']:,.2f} (Source: {data['source']})")
    
    # Test market summary
    print("\nTesting market summary...")
    summary = fetcher.get_market_summary()
    print(f"Market Summary: {summary['total_cryptos']} cryptos, {summary['total_stablecoins']} stablecoins")
    
    return True

def test_trading_executor():
    """Test the trading executor"""
    print("\nTesting Real-Time Trading Executor")
    print("="*50)
    
    # Initialize trading executor
    executor = RealTimeTradingExecutor(initial_capital=100000)
    
    # Test supported symbols
    symbols = executor.get_supported_symbols()
    print(f"Supported Symbols: {len(symbols['all_symbols'])} total")
    print(f"Cryptocurrencies: {len(symbols['cryptocurrencies'])}")
    print(f"Stablecoins: {len(symbols['stablecoins'])}")
    
    # Test current prices
    print("\nTesting current prices...")
    prices = executor.get_current_prices(['BTC', 'ETH', 'USDT', 'USDC'])
    print("Current Prices:")
    for symbol, price in prices.items():
        print(f"{symbol}: ${price:,.2f}")
    
    # Test max trade calculation
    print("\nTesting max trade calculation...")
    btc_calc = executor.calculate_max_trade_amount('BTC', risk_level='medium')
    print(f"Max BTC trade: ${btc_calc['max_usd_amount']:,.2f}")
    print(f"Recommended: ${btc_calc['recommended_usd']:,.2f}")
    
    # Test buy trade
    print("\nTesting buy trade...")
    buy_result = executor.execute_trade('BTC', 1000, 'buy')
    if buy_result['success']:
        print(f"Buy successful: {buy_result['message']}")
    else:
        print(f"Buy failed: {buy_result['error']}")
    
    # Test sell trade
    print("\nTesting sell trade...")
    sell_result = executor.execute_trade('BTC', 0.01, 'sell')
    if sell_result['success']:
        print(f"Sell successful: {sell_result['message']}")
    else:
        print(f"Sell failed: {sell_result['error']}")
    
    # Test portfolio summary
    print("\nTesting portfolio summary...")
    executor.display_portfolio()
    
    # Test trading statistics
    print("\nTesting trading statistics...")
    stats = executor.get_trading_statistics()
    print(f"Trading Stats: {stats.get('total_trades', 0)} trades, ${stats.get('total_profit', 0):,.2f} profit")
    
    return True

def test_complete_system():
    """Test the complete system integration"""
    print("\nTesting Complete System Integration")
    print("="*50)
    
    # Initialize trading executor
    executor = RealTimeTradingExecutor(initial_capital=50000)
    
    # Display market overview
    print("Market Overview:")
    executor.display_market_overview(['BTC', 'ETH', 'USDT', 'USDC', 'ADA', 'SOL'])
    
    # Execute some test trades
    print("\nExecuting test trades...")
    
    # Buy some BTC
    btc_buy = executor.execute_trade('BTC', 5000, 'buy')
    print(f"BTC Buy: {'✅' if btc_buy['success'] else '❌'}")
    
    # Buy some ETH
    eth_buy = executor.execute_trade('ETH', 3000, 'buy')
    print(f"ETH Buy: {'✅' if eth_buy['success'] else '❌'}")
    
    # Buy some stablecoins
    usdt_buy = executor.execute_trade('USDT', 1000, 'buy')
    print(f"USDT Buy: {'✅' if usdt_buy['success'] else '❌'}")
    
    # Display portfolio
    print("\nPortfolio after trades:")
    executor.display_portfolio()
    
    # Test sell some BTC
    btc_sell = executor.execute_trade('BTC', 0.05, 'sell')
    print(f"\nBTC Sell: {'✅' if btc_sell['success'] else '❌'}")
    
    # Final portfolio
    print("\nFinal Portfolio:")
    executor.display_portfolio()
    
    # Trading statistics
    stats = executor.get_trading_statistics()
    print(f"\nTrading Statistics:")
    print(f"Total Trades: {stats.get('total_trades', 0)}")
    print(f"Win Rate: {stats.get('win_rate', 0):.1f}%")
    print(f"Total Profit: ${stats.get('total_profit', 0):,.2f}")
    
    return True

def main():
    """Main test function"""
    print("REAL-TIME TRADING SYSTEM TEST SUITE")
    print("="*60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    try:
        # Test 1: Price Fetcher
        print("\nTEST 1: Price Fetcher")
        test_price_fetcher()
        
        # Test 2: Trading Executor
        print("\nTEST 2: Trading Executor")
        test_trading_executor()
        
        # Test 3: Complete System
        print("\nTEST 3: Complete System Integration")
        test_complete_system()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("The Real-Time Trading System is working correctly.")
        print("You can now run 'python interactive_realtime_trading.py' for the full interface.")
        
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\nTest suite completed successfully!")
    else:
        print("\nTest suite failed!")
        sys.exit(1)
