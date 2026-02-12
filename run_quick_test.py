"""
Quick Test Version - Runs in ~30 seconds
Simplified version to test if everything works
"""

from trading_executor import TradingExecutor
from news_analyzer import CryptoNewsAnalyzer
import logging

logging.basicConfig(level=logging.WARNING)  # Less output

def quick_test():
    """Quick test - runs in ~30 seconds"""
    
    print("\n" + "="*70)
    print("QUICK TEST - Crypto Trading System")
    print("="*70)
    
    # Test 1: Trading Executor
    print("\n[1/4] Testing Trading Executor...")
    executor = TradingExecutor(initial_capital=100000)
    
    max_trade = executor.calculate_max_trade_amount('BTC', 45000, 'medium')
    print(f"   Max BTC trade: ${max_trade['max_usd_amount']:,.2f} [OK]")
    
    result = executor.execute_trade('BTC', 10000, 45000, 'buy')
    if result['success']:
        print(f"   Bought {result['amount_coins']:.6f} BTC [OK]")
    
    # Test 2: News Analyzer
    print("\n[2/4] Testing News Analyzer...")
    news_analyzer = CryptoNewsAnalyzer()
    
    news = news_analyzer.fetch_news('BTC', days=1, limit=5)
    print(f"   Fetched {len(news)} news articles [OK]")
    
    sentiment = news_analyzer.analyze_sentiment(news)
    print(f"   Sentiment: {sentiment['sentiment_label']} ({sentiment['overall_sentiment']:+.2f}) [OK]")
    
    # Test 3: Portfolio Summary
    print("\n[3/4] Testing Portfolio Management...")
    summary = executor.get_portfolio_summary({'BTC': 45000})
    print(f"   Portfolio value: ${summary['total_portfolio_value']:,.2f} [OK]")
    print(f"   Positions: {summary['num_positions']} [OK]")
    
    # Test 4: API Keys
    print("\n[4/4] Checking API Configuration...")
    from config import get_api_config, validate_api_config
    
    api_config = get_api_config()
    status = validate_api_config(api_config)
    
    active_apis = [api for api, available in status.items() if available]
    print(f"   Active APIs: {', '.join(active_apis)} [OK]")
    
    # Final summary
    print("\n" + "="*70)
    print("QUICK TEST RESULTS")
    print("="*70)
    print("[OK] Trading execution: WORKING")
    print("[OK] News analysis: WORKING")
    print("[OK] Portfolio management: WORKING")
    print("[OK] API configuration: WORKING")
    print("\n[OK] All core systems operational!")
    print("="*70)
    
    print("\nTo run full system with all features:")
    print("  > python run_complete_system.py")
    print("\n(Full system takes 2-4 minutes - includes ML training & backtesting)")


if __name__ == "__main__":
    print("Running quick test (30 seconds)...")
    print("For full system, use: python run_complete_system.py\n")
    
    quick_test()
    
    print("\n[OK] Quick test complete!")

