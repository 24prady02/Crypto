"""
News Analysis Demo
Shows how to use the news analyzer with the trading system
"""

from news_analyzer import CryptoNewsAnalyzer
from ai_explainer import AIDecisionExplainer
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)

def demo_basic_news_analysis():
    """Demo 1: Basic news fetching and sentiment analysis"""
    
    print("\n" + "="*70)
    print("DEMO 1: BASIC NEWS ANALYSIS")
    print("="*70)
    
    # Initialize analyzer
    analyzer = CryptoNewsAnalyzer()
    
    # Fetch news for BTC
    print("\n📰 Fetching news for Bitcoin (BTC)...")
    news = analyzer.fetch_news('BTC', days=7, limit=10)
    
    print(f"Found {len(news)} articles\n")
    
    # Show first 3 headlines
    print("Top 3 Headlines:")
    for i, article in enumerate(news[:3], 1):
        print(f"{i}. {article['title']}")
        print(f"   Source: {article['source']}")
        print()
    
    # Analyze sentiment
    print("\n📊 Analyzing Sentiment...")
    sentiment = analyzer.analyze_sentiment(news)
    
    print(f"Overall Sentiment: {sentiment['sentiment_label'].upper()} ({sentiment['overall_sentiment']:+.2f})")
    print(f"Positive Articles: {sentiment['positive_count']}")
    print(f"Negative Articles: {sentiment['negative_count']}")
    print(f"Neutral Articles: {sentiment['neutral_count']}")
    print(f"Confidence: {sentiment['confidence']:.0%}")


def demo_news_impact_scoring():
    """Demo 2: Calculate news impact scores"""
    
    print("\n" + "="*70)
    print("DEMO 2: NEWS IMPACT SCORING")
    print("="*70)
    
    analyzer = CryptoNewsAnalyzer()
    
    # Analyze Bitcoin
    print("\n🔍 Analyzing Bitcoin (BTC) news impact...")
    news = analyzer.fetch_news('BTC', days=7, limit=20)
    sentiment = analyzer.analyze_sentiment(news)
    impact = analyzer.calculate_news_impact_score(news, sentiment)
    
    print(f"\nImpact Score: {impact['impact_score']:.0f}/100")
    print(f"Impact Level: {impact['impact_level'].upper()}")
    
    if impact['reasons']:
        print("\nKey Factors:")
        for reason in impact['reasons']:
            print(f"  • {reason}")
    
    print(f"\nDetailed Breakdown:")
    for factor, score in impact['factors'].items():
        print(f"  {factor.replace('_', ' ').title()}: {score:.1f}")


def demo_breaking_news_alerts():
    """Demo 3: Get breaking news alerts"""
    
    print("\n" + "="*70)
    print("DEMO 3: BREAKING NEWS ALERTS")
    print("="*70)
    
    analyzer = CryptoNewsAnalyzer()
    
    # Check multiple coins
    coins = ['BTC', 'ETH', 'SOL']
    print(f"\n🚨 Checking breaking news for: {', '.join(coins)}")
    
    alerts = analyzer.get_breaking_news_alerts(coins, hours=24)
    
    if alerts:
        print(f"\nFound {len(alerts)} breaking news alert(s):\n")
        
        for alert in alerts:
            print(f"{'='*70}")
            print(f"🔔 {alert['coin']} - {alert['alert_level'].upper()} ALERT")
            print(f"{'='*70}")
            print(f"Sentiment: {alert['sentiment']['sentiment_label'].upper()}")
            print(f"Impact Score: {alert['impact']['impact_score']:.0f}/100")
            print(f"Articles: {len(alert['articles'])}")
            
            if alert['articles']:
                print(f"\nLatest Headline:")
                print(f"  {alert['articles'][0]['title']}")
            print()
    else:
        print("\n✅ No significant breaking news detected")


def demo_news_summary():
    """Demo 4: Generate comprehensive news summary"""
    
    print("\n" + "="*70)
    print("DEMO 4: COMPREHENSIVE NEWS SUMMARY")
    print("="*70)
    
    analyzer = CryptoNewsAnalyzer()
    
    # Analyze Ethereum
    print("\n📊 Generating news summary for Ethereum (ETH)...\n")
    news = analyzer.fetch_news('ETH', days=7, limit=15)
    sentiment = analyzer.analyze_sentiment(news)
    impact = analyzer.calculate_news_impact_score(news, sentiment)
    
    # Generate summary
    summary = analyzer.generate_news_summary('ETH', news, sentiment, impact)
    print(summary)


def demo_news_with_trading_explanations():
    """Demo 5: Integrate news with AI trading explanations"""
    
    print("\n" + "="*70)
    print("DEMO 5: NEWS + AI TRADING EXPLANATIONS")
    print("="*70)
    
    # Fetch news analysis
    news_analyzer = CryptoNewsAnalyzer()
    
    print("\n📰 Fetching news for portfolio assets...")
    assets = ['BTC', 'ETH', 'SOL']
    news_analysis = {}
    
    for asset in assets:
        news = news_analyzer.fetch_news(asset, days=7, limit=20)
        sentiment = news_analyzer.analyze_sentiment(news)
        impact = news_analyzer.calculate_news_impact_score(news, sentiment)
        
        news_analysis[asset] = {
            'sentiment': sentiment,
            'impact': impact,
            'articles': news
        }
        
        print(f"  {asset}: {sentiment['sentiment_label']} (impact: {impact['impact_score']:.0f}/100)")
    
    # Create mock portfolio data
    portfolio_weights = {'BTC': 0.40, 'ETH': 0.35, 'SOL': 0.25}
    
    # Mock signals and causal effects
    signals = {}
    causal_effects = {
        'BTC': {
            'miner_flows': {
                ('miner_outflow', 'next_1d_return'): {
                    'effect': 0.032,
                    'confidence_interval': (0.020, 0.044)
                }
            }
        }
    }
    
    # Mock returns data
    returns_data = pd.DataFrame({
        'BTC': np.random.randn(100) * 0.03,
        'ETH': np.random.randn(100) * 0.04,
        'SOL': np.random.randn(100) * 0.05
    })
    
    # Generate AI explanations with news
    explainer = AIDecisionExplainer()
    
    print("\n🤖 Generating AI explanations with news analysis...\n")
    explanations = explainer.explain_portfolio_allocation(
        portfolio_weights=portfolio_weights,
        signals=signals,
        causal_effects=causal_effects,
        returns_data=returns_data,
        strategy_name='risk_parity',
        asset_type='crypto',
        news_analysis=news_analysis  # 🆕 NEWS INTEGRATED!
    )
    
    # Display explanations
    print("="*70)
    print("PORTFOLIO ALLOCATION EXPLANATIONS (with NEWS)")
    print("="*70)
    
    for asset, exp in explanations['asset_explanations'].items():
        print(f"\n🔹 {asset}")
        print(f"   Allocation: {exp['weight_percentage']}")
        print(f"   Confidence: {exp['confidence']:.1f}%")
        print(f"   Reasoning: {exp['reasons']}")
        print(f"   Recommendation: {exp['recommendation']}")


def demo_news_dataframe():
    """Demo 6: Get news as pandas DataFrame for analysis"""
    
    print("\n" + "="*70)
    print("DEMO 6: NEWS AS PANDAS DATAFRAME")
    print("="*70)
    
    analyzer = CryptoNewsAnalyzer()
    
    print("\n📊 Fetching news as DataFrame for Bitcoin...")
    df = analyzer.get_news_dataframe('BTC', days=7)
    
    if not df.empty:
        print(f"\nDataFrame shape: {df.shape}")
        print(f"\nColumns: {', '.join(df.columns)}")
        
        print(f"\n📈 Sentiment Distribution:")
        print(df['sentiment_label'].value_counts())
        
        print(f"\n📰 Sample Articles:")
        print(df[['title', 'sentiment', 'sentiment_label']].head(3).to_string())
        
        print(f"\n📊 Average Sentiment: {df['sentiment'].mean():+.2f}")
    else:
        print("No news data available")


def demo_compare_multiple_coins():
    """Demo 7: Compare news sentiment across multiple coins"""
    
    print("\n" + "="*70)
    print("DEMO 7: COMPARE NEWS ACROSS COINS")
    print("="*70)
    
    analyzer = CryptoNewsAnalyzer()
    coins = ['BTC', 'ETH', 'SOL', 'ADA']
    
    print(f"\n📊 Comparing news sentiment for: {', '.join(coins)}\n")
    
    comparison = []
    
    for coin in coins:
        news = analyzer.fetch_news(coin, days=7, limit=20)
        sentiment = analyzer.analyze_sentiment(news)
        impact = analyzer.calculate_news_impact_score(news, sentiment)
        
        comparison.append({
            'Coin': coin,
            'Sentiment': sentiment['sentiment_label'],
            'Score': f"{sentiment['overall_sentiment']:+.2f}",
            'Impact': f"{impact['impact_score']:.0f}/100",
            'Articles': len(news)
        })
    
    # Create DataFrame
    df = pd.DataFrame(comparison)
    print(df.to_string(index=False))
    
    # Trading recommendation
    print(f"\n💡 News-Based Trading Signals:")
    for item in comparison:
        coin = item['Coin']
        sentiment_label = item['Sentiment']
        
        if sentiment_label == 'bullish':
            signal = "🟢 BUY"
        elif sentiment_label == 'bearish':
            signal = "🔴 SELL"
        else:
            signal = "⚪ HOLD"
        
        print(f"   {coin}: {signal} ({sentiment_label})")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🗞️  CRYPTO NEWS ANALYZER - DEMO SUITE")
    print("="*70)
    print("\nNote: This demo works with or without API keys.")
    print("For best results, set NEWSAPI_KEY and/or CRYPTOPANIC_API_KEY")
    print("in your environment variables.\n")
    
    print("Choose a demo to run:")
    print("1. Basic News Analysis")
    print("2. News Impact Scoring")
    print("3. Breaking News Alerts")
    print("4. Comprehensive News Summary")
    print("5. News + AI Trading Explanations (FULL INTEGRATION)")
    print("6. News as DataFrame")
    print("7. Compare Multiple Coins")
    print("8. Run All Demos")
    
    choice = input("\nEnter choice (1-8): ").strip()
    
    if choice == '1':
        demo_basic_news_analysis()
    elif choice == '2':
        demo_news_impact_scoring()
    elif choice == '3':
        demo_breaking_news_alerts()
    elif choice == '4':
        demo_news_summary()
    elif choice == '5':
        demo_news_with_trading_explanations()
    elif choice == '6':
        demo_news_dataframe()
    elif choice == '7':
        demo_compare_multiple_coins()
    elif choice == '8':
        demo_basic_news_analysis()
        demo_news_impact_scoring()
        demo_breaking_news_alerts()
        demo_news_summary()
        demo_news_with_trading_explanations()
        demo_news_dataframe()
        demo_compare_multiple_coins()
    else:
        print("Invalid choice!")
    
    print("\n" + "="*70)
    print("✅ DEMO COMPLETE")
    print("="*70)

