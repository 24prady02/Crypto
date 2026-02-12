# 📰 News Analysis System Guide

## Overview

The **News Analysis System** adds real-time crypto news fetching, sentiment analysis, and impact scoring to your trading system. It explains WHY coins are predicted to go up or down based on actual news.

---

## ✨ Features

✅ **News Fetching** - Get latest crypto news from multiple sources  
✅ **Sentiment Analysis** - Analyze if news is bullish/bearish/neutral  
✅ **Impact Scoring** - Calculate how much news will impact price (0-100)  
✅ **Breaking News Alerts** - Get notified of high-impact news  
✅ **AI Integration** - News explanations in trading decisions  
✅ **Crypto-Specific** - Understands crypto terminology  

---

## 🚀 Quick Start

### Option 1: No API Keys (Demo Mode)

```python
from news_analyzer import CryptoNewsAnalyzer

# Works without API keys (uses demo data)
analyzer = CryptoNewsAnalyzer()

# Fetch news
news = analyzer.fetch_news('BTC', days=7, limit=10)
print(f"Found {len(news)} articles")

# Analyze sentiment
sentiment = analyzer.analyze_sentiment(news)
print(f"Sentiment: {sentiment['sentiment_label']}")  # bullish/bearish/neutral
```

### Option 2: With API Keys (Recommended)

```bash
# Set environment variables
export NEWSAPI_KEY="your_newsapi_key"
export CRYPTOPANIC_API_KEY="your_cryptopanic_key"
```

```python
from news_analyzer import CryptoNewsAnalyzer

analyzer = CryptoNewsAnalyzer(
    newsapi_key="your_newsapi_key",  # Optional
    cryptopanic_key="your_cryptopanic_key"  # Optional
)
```

---

## 📊 Main Features

### 1. Fetch News

```python
news = analyzer.fetch_news(
    coin='BTC',       # Cryptocurrency symbol
    days=7,           # Look back days
    limit=50          # Max articles
)

# Returns list of articles:
# [
#     {
#         'title': 'Bitcoin Breaks $50,000...',
#         'description': '...',
#         'url': 'https://...',
#         'published_at': '2024-10-22T14:30:00',
#         'source': 'CoinDesk'
#     },
#     ...
# ]
```

---

### 2. Analyze Sentiment

```python
sentiment = analyzer.analyze_sentiment(news)

print(sentiment)
# {
#     'overall_sentiment': 0.45,           # -1 to +1 scale
#     'sentiment_label': 'bullish',        # bullish/bearish/neutral
#     'positive_count': 8,                 # Positive articles
#     'negative_count': 2,                 # Negative articles
#     'neutral_count': 5,                  # Neutral articles
#     'confidence': 0.85,                  # 0-1 scale
#     'articles_analyzed': 15
# }
```

**Sentiment Scale:**
- `> +0.1` = Bullish
- `-0.1 to +0.1` = Neutral
- `< -0.1` = Bearish

---

### 3. Calculate Impact Score

```python
impact = analyzer.calculate_news_impact_score(news, sentiment)

print(impact)
# {
#     'impact_score': 75,                  # 0-100 scale
#     'impact_level': 'high',              # minimal/low/medium/high/very_high
#     'reasons': [
#         'Strong positive sentiment (0.45)',
#         'High news volume (50 articles)',
#         'High sentiment consensus (85%)'
#     ],
#     'factors': {
#         'sentiment_strength': 13.5,      # 0-30 points
#         'volume': 20,                    # 0-20 points
#         'consensus': 17,                 # 0-20 points
#         'recency': 12,                   # 0-15 points
#         'credibility': 12.5              # 0-15 points
#     }
# }
```

**Impact Levels:**
- `70-100` = Very High (price likely to move)
- `50-70` = High (significant impact expected)
- `30-50` = Medium (moderate impact)
- `10-30` = Low (minimal impact)
- `0-10` = Minimal (unlikely to affect price)

---

### 4. Breaking News Alerts

```python
# Check multiple coins for breaking news
alerts = analyzer.get_breaking_news_alerts(
    coins=['BTC', 'ETH', 'SOL'],
    hours=24  # Last 24 hours
)

for alert in alerts:
    print(f"🚨 {alert['coin']} - {alert['alert_level'].upper()}")
    print(f"   Impact: {alert['impact']['impact_score']}/100")
    print(f"   Sentiment: {alert['sentiment']['sentiment_label']}")
    print(f"   Latest: {alert['articles'][0]['title']}")
```

---

### 5. Generate News Summary

```python
summary = analyzer.generate_news_summary(
    coin='BTC',
    news_articles=news,
    sentiment_analysis=sentiment,
    impact_score=impact
)

print(summary)
```

**Output:**
```
📰 NEWS SUMMARY FOR BTC
============================================================

📊 Sentiment Analysis:
   Overall: BULLISH (+0.45)
   Positive: 8 articles
   Negative: 2 articles
   Neutral: 5 articles
   Confidence: 85%

⚡ Impact Assessment:
   Score: 75/100 (HIGH)
   Reasons:
      - Strong positive sentiment (0.45)
      - High news volume (15 articles)
      - High sentiment consensus (85%)

📌 Top Headlines (latest first):
   1. Bitcoin Breaks $50,000 as Institutions Buy
      Source: CoinDesk | 2h ago
   2. Major Bank Announces Bitcoin Services
      Source: Bloomberg | 5h ago

💡 News-Based Signal:
   🟢 BULLISH - Positive news with high impact
```

---

## 🔗 Integration with AI Explanations

### Before (Without News):

```python
explanations = explainer.explain_portfolio_allocation(
    portfolio_weights={'BTC': 0.40, 'ETH': 0.35},
    signals=signals,
    causal_effects=causal_effects,
    returns_data=returns_df,
    strategy_name='risk_parity'
)

# Output:
# BTC: 40%
# Reasoning: positive trading signal; excellent Sharpe ratio (1.45)
```

### After (With News): 🆕

```python
# Fetch news analysis
news_analysis = {}
for coin in ['BTC', 'ETH']:
    news = news_analyzer.fetch_news(coin, days=7)
    sentiment = news_analyzer.analyze_sentiment(news)
    impact = news_analyzer.calculate_news_impact_score(news, sentiment)
    
    news_analysis[coin] = {
        'sentiment': sentiment,
        'impact': impact
    }

# Generate explanations WITH news
explanations = explainer.explain_portfolio_allocation(
    portfolio_weights={'BTC': 0.40, 'ETH': 0.35},
    signals=signals,
    causal_effects=causal_effects,
    returns_data=returns_df,
    strategy_name='risk_parity',
    news_analysis=news_analysis  # 🆕 NEWS ADDED!
)

# Output:
# BTC: 40%
# Reasoning: positive trading signal; excellent Sharpe ratio (1.45);
#            📰 bullish news sentiment (impact: 75/100)
```

---

## 🎯 Complete Example Workflow

```python
from news_analyzer import CryptoNewsAnalyzer
from ai_explainer import AIDecisionExplainer

# 1. Initialize news analyzer
news_analyzer = CryptoNewsAnalyzer()

# 2. Fetch and analyze news for your portfolio
portfolio = ['BTC', 'ETH', 'SOL']
news_analysis = {}

for coin in portfolio:
    # Fetch news
    news = news_analyzer.fetch_news(coin, days=7, limit=20)
    
    # Analyze sentiment
    sentiment = news_analyzer.analyze_sentiment(news)
    
    # Calculate impact
    impact = news_analyzer.calculate_news_impact_score(news, sentiment)
    
    # Store results
    news_analysis[coin] = {
        'sentiment': sentiment,
        'impact': impact,
        'articles': news
    }
    
    print(f"{coin}: {sentiment['sentiment_label']} (impact: {impact['impact_score']}/100)")

# 3. Integrate with AI explanations
explainer = AIDecisionExplainer()

explanations = explainer.explain_portfolio_allocation(
    portfolio_weights=portfolio_weights,
    signals=signals,
    causal_effects=causal_effects,
    returns_data=returns_df,
    strategy_name='risk_parity',
    news_analysis=news_analysis  # Include news!
)

# 4. View explanations
for asset, exp in explanations['asset_explanations'].items():
    print(f"\n{asset}: {exp['weight_percentage']}")
    print(f"Reasoning: {exp['reasons']}")
```

---

## 🔧 Advanced Features

### Get News as DataFrame

```python
df = analyzer.get_news_dataframe('BTC', days=7)

# DataFrame with columns:
# - title, description, url, published_at, source
# - sentiment, sentiment_label

print(df['sentiment_label'].value_counts())
print(f"Average sentiment: {df['sentiment'].mean():.2f}")
```

### Compare Multiple Coins

```python
coins = ['BTC', 'ETH', 'SOL', 'ADA']
comparison = []

for coin in coins:
    news = analyzer.fetch_news(coin, days=7)
    sentiment = analyzer.analyze_sentiment(news)
    
    comparison.append({
        'Coin': coin,
        'Sentiment': sentiment['sentiment_label'],
        'Score': sentiment['overall_sentiment'],
        'Articles': len(news)
    })

df = pd.DataFrame(comparison)
print(df)
```

---

## 🔑 API Keys (Optional but Recommended)

### Get NewsAPI Key (Free)

1. Visit https://newsapi.org/
2. Sign up for free account
3. Get API key (free tier: 100 requests/day)
4. Set environment variable: `export NEWSAPI_KEY="your_key"`

### Get CryptoPanic Key (Free)

1. Visit https://cryptopanic.com/developers/api/
2. Sign up for free account
3. Get API key (free tier: 1000 requests/day)
4. Set environment variable: `export CRYPTOPANIC_API_KEY="your_key"`

**Note:** System works without API keys (uses demo data), but real APIs provide:
- ✅ Real-time news
- ✅ More articles
- ✅ Better accuracy
- ✅ Source credibility info

---

## 🤖 How Sentiment Analysis Works

### 1. VADER Sentiment (70%)

Uses VADER (Valence Aware Dictionary for Sentiment Reasoning):
- Analyzes text for positive/negative words
- Understands context and intensifiers
- Returns compound score (-1 to +1)

### 2. Crypto-Specific Keywords (30%)

Custom crypto sentiment analysis:

**Bullish Keywords:**
- bull, bullish, moon, surge, rally, breakout
- adoption, partnership, upgrade, growth
- all-time high (ATH), pump

**Bearish Keywords:**
- bear, bearish, crash, dump, fall, decline
- hack, exploit, scam, lawsuit
- regulation, ban, investigation

### Combined Score

Final sentiment = `(VADER * 0.7) + (Crypto Keywords * 0.3)`

---

## 📊 Impact Scoring Formula

Impact score (0-100) based on 5 factors:

| Factor | Points | Description |
|--------|--------|-------------|
| Sentiment Strength | 0-30 | How strong is the sentiment? |
| News Volume | 0-20 | How many articles? |
| Sentiment Consensus | 0-20 | Do articles agree? |
| Recency | 0-15 | How fresh is the news? |
| Source Credibility | 0-15 | Trusted sources? |

**Example Calculation:**
```
Sentiment Strength: 0.45 * 30 = 13.5 points
News Volume: (50 articles / 50 max) * 20 = 20 points
Consensus: 0.85 * 20 = 17 points
Recency: Recent news = 12 points
Credibility: Good sources = 12.5 points

Total Impact Score = 75/100 (HIGH IMPACT)
```

---

## 🎯 Trading Signals from News

### Bullish Signals

- Sentiment > +0.2 AND Impact > 50
- Signal: 🟢 **BUY**
- Example: "Strong positive news with high impact"

### Bearish Signals

- Sentiment < -0.2 AND Impact > 50
- Signal: 🔴 **SELL**
- Example: "Negative news with high impact"

### Neutral Signals

- Sentiment between -0.2 and +0.2 OR Impact < 50
- Signal: ⚪ **HOLD**
- Example: "Mixed sentiment or low impact"

---

## 💡 Best Practices

### 1. Check News Before Trading

```python
# Before executing trades, check news
news = analyzer.fetch_news('BTC', days=1, limit=10)
sentiment = analyzer.analyze_sentiment(news)

if sentiment['overall_sentiment'] < -0.3:
    print("⚠️  Negative news detected - reconsider trade")
```

### 2. Combine with Other Signals

News should be ONE factor, not the only factor:

```python
decision_factors = {
    'technical_signal': 0.75,      # Positive
    'causal_effect': 0.032,        # Positive  
    'news_sentiment': 0.45,        # Bullish
    'sharpe_ratio': 1.45           # Good
}

# All factors align → Strong buy signal
```

### 3. Monitor Breaking News

```python
# Run periodically (e.g., every hour)
alerts = analyzer.get_breaking_news_alerts(['BTC', 'ETH'], hours=1)

if alerts:
    for alert in alerts:
        if alert['impact']['impact_score'] > 70:
            print(f"🚨 High impact news for {alert['coin']}!")
            # Consider rebalancing portfolio
```

### 4. Track Sentiment Trends

```python
# Daily sentiment tracking
sentiments = []

for i in range(7):  # Last 7 days
    news = analyzer.fetch_news('BTC', days=1)
    sentiment = analyzer.analyze_sentiment(news)
    sentiments.append(sentiment['overall_sentiment'])

# Trend analysis
if sentiments[-1] > sentiments[0]:
    print("📈 Sentiment improving")
else:
    print("📉 Sentiment deteriorating")
```

---

## 🔍 Example Outputs

### News Summary Output

```
📰 NEWS SUMMARY FOR ETH
============================================================

📊 Sentiment Analysis:
   Overall: BULLISH (+0.32)
   Positive: 12 articles
   Negative: 3 articles
   Neutral: 8 articles
   Confidence: 78%

⚡ Impact Assessment:
   Score: 68/100 (HIGH)
   Reasons:
      - Strong positive sentiment (0.32)
      - Recent breaking news

📌 Top Headlines:
   1. Ethereum 2.0 Staking Reaches New Milestone
      Source: CoinDesk | 1h ago
   2. Major DeFi Protocol Launches on Ethereum
      Source: The Block | 3h ago

💡 News-Based Signal:
   🟢 BULLISH - Positive news with high impact
```

### AI Explanation with News

```
🔹 BTC
   Allocation: 40.0%
   Confidence: 82.3%
   Risk Level: MEDIUM
   Recommendation: HOLD/INCREASE - Strong position with positive signals
   Reasoning: positive trading signal (strength: 0.82); 
              miner_outflow shows positive causal impact on returns (+3.2%);
              excellent risk-adjusted returns (Sharpe: 1.45);
              📰 bullish news sentiment (impact: 75/100)
```

---

## 📝 Summary

**You can now:**

✅ Fetch real crypto news  
✅ Analyze sentiment (bullish/bearish/neutral)  
✅ Calculate impact scores (0-100)  
✅ Get breaking news alerts  
✅ Integrate news into AI explanations  
✅ Understand WHY coins are predicted to move  

**Next steps:**
1. Run `python news_demo.py` to try it
2. (Optional) Get API keys for real-time news
3. Integrate news analysis with your trading system
4. Monitor breaking news alerts

---

## 🚀 Quick Command Reference

```python
from news_analyzer import CryptoNewsAnalyzer

analyzer = CryptoNewsAnalyzer()

# Fetch news
news = analyzer.fetch_news('BTC', days=7, limit=20)

# Analyze sentiment
sentiment = analyzer.analyze_sentiment(news)

# Calculate impact
impact = analyzer.calculate_news_impact_score(news, sentiment)

# Generate summary
summary = analyzer.generate_news_summary('BTC', news, sentiment, impact)

# Breaking news
alerts = analyzer.get_breaking_news_alerts(['BTC', 'ETH'], hours=24)

# As DataFrame
df = analyzer.get_news_dataframe('BTC', days=7)
```

---

**Happy News-Enhanced Trading! 📰🚀**

