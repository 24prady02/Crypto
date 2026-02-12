"""
News Analysis Module for Crypto Trading System
Fetches and analyzes crypto news with sentiment scoring and impact analysis
"""

import pandas as pd
import numpy as np
import requests
import logging
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import time
import os
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
from config import get_api_config

class CryptoNewsAnalyzer:
    """Fetch and analyze cryptocurrency news with sentiment and impact scoring"""
    
    def __init__(self, newsapi_key: str = None, cryptopanic_key: str = None):
        # Use centralized API config if keys not provided
        if newsapi_key is None or cryptopanic_key is None:
            api_config = get_api_config()
            self.newsapi_key = newsapi_key or api_config.newsapi_key
            self.cryptopanic_key = cryptopanic_key or api_config.cryptopanic_api_key
        else:
            self.newsapi_key = newsapi_key
            self.cryptopanic_key = cryptopanic_key
        
        # Initialize sentiment analyzer
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        
        # Crypto-specific sentiment keywords
        self.bullish_keywords = [
            'bull', 'bullish', 'moon', 'surge', 'rally', 'breakout', 'adoption',
            'milestone', 'partnership', 'upgrade', 'growth', 'positive', 'gain',
            'breakthrough', 'soar', 'skyrocket', 'all-time high', 'ath', 'pump'
        ]
        
        self.bearish_keywords = [
            'bear', 'bearish', 'crash', 'dump', 'fall', 'drop', 'decline',
            'fear', 'concern', 'warning', 'risk', 'scam', 'hack', 'exploit',
            'regulation', 'ban', 'lawsuit', 'investigation', 'plunge', 'collapse'
        ]
        
        self.news_cache = {}
        self.sentiment_history = []
        
        # Log API availability
        if self.newsapi_key:
            logging.info("✅ NewsAPI configured")
        else:
            logging.warning("⚠️ NewsAPI not configured - will use demo news")
        
        if self.cryptopanic_key:
            logging.info("✅ CryptoPanic API configured")
        else:
            logging.warning("⚠️ CryptoPanic API not configured - will use demo news")
        
        logging.info("CryptoNewsAnalyzer initialized")
    
    def fetch_news(self, 
                   coin: str,
                   days: int = 7,
                   limit: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch news articles for a specific cryptocurrency
        
        Args:
            coin: Cryptocurrency symbol (e.g., 'BTC', 'ETH')
            days: Number of days to look back
            limit: Maximum number of articles
        
        Returns:
            List of news articles with metadata
        """
        
        all_news = []
        
        # Try CryptoPanic API (crypto-specific)
        if self.cryptopanic_key:
            cryptopanic_news = self._fetch_cryptopanic_news(coin, limit)
            all_news.extend(cryptopanic_news)
        else:
            logging.info("CryptoPanic API key not configured, using fallback")
        
        # Try NewsAPI (general news)
        if self.newsapi_key:
            newsapi_news = self._fetch_newsapi_news(coin, days, limit)
            all_news.extend(newsapi_news)
        else:
            logging.info("NewsAPI key not configured, using fallback")
        
        # If no API keys, use synthetic/demo news
        if not all_news:
            all_news = self._generate_demo_news(coin, limit)
        
        # Remove duplicates based on title
        seen_titles = set()
        unique_news = []
        for article in all_news:
            title_clean = article['title'].lower().strip()
            if title_clean not in seen_titles:
                seen_titles.add(title_clean)
                unique_news.append(article)
        
        return unique_news[:limit]
    
    def _fetch_cryptopanic_news(self, coin: str, limit: int = 50) -> List[Dict]:
        """Fetch news from CryptoPanic API"""
        
        try:
            # Map coin symbols to CryptoPanic currencies
            currency_map = {
                'BTC': 'BTC', 'ETH': 'ETH', 'ADA': 'ADA', 'SOL': 'SOL',
                'DOT': 'DOT', 'LINK': 'LINK', 'BNB': 'BNB', 'XRP': 'XRP',
                'USDT': 'USDT', 'USDC': 'USDC', 'DAI': 'DAI'
            }
            
            currency = currency_map.get(coin, coin)
            
            url = "https://cryptopanic.com/api/v1/posts/"
            params = {
                'auth_token': self.cryptopanic_key,
                'currencies': currency,
                'filter': 'rising',
                'public': 'true'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                logging.warning(f"CryptoPanic API error: {response.status_code}")
                return []
            
            data = response.json()
            articles = []
            
            for item in data.get('results', [])[:limit]:
                articles.append({
                    'title': item.get('title', ''),
                    'description': item.get('title', ''),  # CryptoPanic doesn't have separate description
                    'url': item.get('url', ''),
                    'published_at': item.get('published_at', datetime.now().isoformat()),
                    'source': item.get('source', {}).get('title', 'CryptoPanic'),
                    'votes': item.get('votes', {}).get('positive', 0) - item.get('votes', {}).get('negative', 0)
                })
            
            logging.info(f"Fetched {len(articles)} articles from CryptoPanic for {coin}")
            return articles
            
        except Exception as e:
            logging.error(f"CryptoPanic API error: {e}")
            return []
    
    def _fetch_newsapi_news(self, coin: str, days: int, limit: int) -> List[Dict]:
        """Fetch news from NewsAPI"""
        
        try:
            # Create search query
            coin_names = {
                'BTC': 'Bitcoin',
                'ETH': 'Ethereum',
                'ADA': 'Cardano',
                'SOL': 'Solana',
                'DOT': 'Polkadot',
                'LINK': 'Chainlink',
                'BNB': 'Binance Coin',
                'XRP': 'Ripple'
            }
            
            query = f"{coin_names.get(coin, coin)} cryptocurrency"
            
            from_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            url = "https://newsapi.org/v2/everything"
            params = {
                'apiKey': self.newsapi_key,
                'q': query,
                'from': from_date,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': limit
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                logging.warning(f"NewsAPI error: {response.status_code}")
                return []
            
            data = response.json()
            articles = []
            
            for item in data.get('articles', []):
                articles.append({
                    'title': item.get('title', ''),
                    'description': item.get('description', ''),
                    'url': item.get('url', ''),
                    'published_at': item.get('publishedAt', datetime.now().isoformat()),
                    'source': item.get('source', {}).get('name', 'NewsAPI'),
                    'votes': 0
                })
            
            logging.info(f"Fetched {len(articles)} articles from NewsAPI for {coin}")
            return articles
            
        except Exception as e:
            logging.error(f"NewsAPI error: {e}")
            return []
    
    def _generate_demo_news(self, coin: str, limit: int = 10) -> List[Dict]:
        """Generate demo news when no API keys are available"""
        
        demo_templates = [
            "{coin} sees increased institutional adoption",
            "{coin} network upgrade successfully deployed",
            "Major partnership announced for {coin}",
            "{coin} trading volume surges 50% in 24 hours",
            "Analysts predict {coin} breakout above key resistance",
            "{coin} developer activity reaches all-time high",
            "New DeFi protocol launches on {coin} network",
            "{coin} staking rewards attract more investors",
            "Regulatory clarity boosts {coin} sentiment",
            "{coin} community celebrates major milestone"
        ]
        
        coin_names = {
            'BTC': 'Bitcoin', 'ETH': 'Ethereum', 'ADA': 'Cardano',
            'SOL': 'Solana', 'DOT': 'Polkadot', 'LINK': 'Chainlink'
        }
        
        coin_name = coin_names.get(coin, coin)
        
        articles = []
        for i, template in enumerate(demo_templates[:limit]):
            articles.append({
                'title': template.format(coin=coin_name),
                'description': f"Demo article about {coin_name} market activity and developments.",
                'url': f'https://demo.crypto-news.com/article-{i}',
                'published_at': (datetime.now() - timedelta(hours=i*6)).isoformat(),
                'source': 'Demo News',
                'votes': 0
            })
        
        logging.info(f"Generated {len(articles)} demo news articles for {coin}")
        return articles
    
    def analyze_sentiment(self, news_articles: List[Dict]) -> Dict[str, Any]:
        """
        Analyze sentiment of news articles
        
        Returns:
            Dictionary with sentiment scores and analysis
        """
        
        if not news_articles:
            return {
                'overall_sentiment': 0,
                'sentiment_label': 'neutral',
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0,
                'confidence': 0,
                'articles_analyzed': 0
            }
        
        sentiments = []
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for article in news_articles:
            # Analyze title and description
            text = f"{article['title']} {article.get('description', '')}"
            
            # Get VADER sentiment
            vader_scores = self.sentiment_analyzer.polarity_scores(text)
            
            # Apply crypto-specific adjustments
            crypto_sentiment = self._analyze_crypto_sentiment(text)
            
            # Combine scores (70% VADER, 30% crypto-specific)
            combined_score = vader_scores['compound'] * 0.7 + crypto_sentiment * 0.3
            
            sentiments.append(combined_score)
            
            # Categorize
            if combined_score > 0.05:
                positive_count += 1
            elif combined_score < -0.05:
                negative_count += 1
            else:
                neutral_count += 1
        
        # Calculate overall sentiment
        overall_sentiment = np.mean(sentiments) if sentiments else 0
        
        # Determine label
        if overall_sentiment > 0.1:
            sentiment_label = 'bullish'
        elif overall_sentiment < -0.1:
            sentiment_label = 'bearish'
        else:
            sentiment_label = 'neutral'
        
        # Calculate confidence (based on agreement between articles)
        confidence = 1 - np.std(sentiments) if len(sentiments) > 1 else 0.5
        
        return {
            'overall_sentiment': overall_sentiment,
            'sentiment_label': sentiment_label,
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'confidence': confidence,
            'articles_analyzed': len(news_articles),
            'sentiment_distribution': {
                'positive': positive_count / len(news_articles) if news_articles else 0,
                'negative': negative_count / len(news_articles) if news_articles else 0,
                'neutral': neutral_count / len(news_articles) if news_articles else 0
            }
        }
    
    def _analyze_crypto_sentiment(self, text: str) -> float:
        """Analyze sentiment using crypto-specific keywords"""
        
        text_lower = text.lower()
        
        bullish_count = sum(1 for word in self.bullish_keywords if word in text_lower)
        bearish_count = sum(1 for word in self.bearish_keywords if word in text_lower)
        
        # Normalize to -1 to 1 range
        total = bullish_count + bearish_count
        if total == 0:
            return 0
        
        sentiment = (bullish_count - bearish_count) / total
        return sentiment
    
    def calculate_news_impact_score(self,
                                    news_articles: List[Dict],
                                    sentiment_analysis: Dict) -> Dict[str, Any]:
        """
        Calculate impact score for news (0-100)
        Higher score = more likely to impact price
        """
        
        if not news_articles:
            return {
                'impact_score': 0,
                'impact_level': 'none',
                'reasons': []
            }
        
        impact_factors = []
        reasons = []
        
        # 1. Sentiment strength (0-30 points)
        sentiment_strength = abs(sentiment_analysis['overall_sentiment']) * 30
        impact_factors.append(sentiment_strength)
        
        if sentiment_analysis['overall_sentiment'] > 0.2:
            reasons.append(f"Strong positive sentiment ({sentiment_analysis['overall_sentiment']:.2f})")
        elif sentiment_analysis['overall_sentiment'] < -0.2:
            reasons.append(f"Strong negative sentiment ({sentiment_analysis['overall_sentiment']:.2f})")
        
        # 2. News volume (0-20 points)
        volume_score = min(len(news_articles) / 50 * 20, 20)
        impact_factors.append(volume_score)
        
        if len(news_articles) > 30:
            reasons.append(f"High news volume ({len(news_articles)} articles)")
        
        # 3. Sentiment consensus (0-20 points)
        consensus_score = sentiment_analysis['confidence'] * 20
        impact_factors.append(consensus_score)
        
        if sentiment_analysis['confidence'] > 0.7:
            reasons.append(f"High sentiment consensus ({sentiment_analysis['confidence']:.0%})")
        
        # 4. Recency (0-15 points)
        recency_score = self._calculate_recency_score(news_articles)
        impact_factors.append(recency_score)
        
        if recency_score > 10:
            reasons.append("Recent breaking news")
        
        # 5. Source credibility (0-15 points)
        credibility_score = self._calculate_source_credibility(news_articles)
        impact_factors.append(credibility_score)
        
        # Total impact score (0-100)
        impact_score = sum(impact_factors)
        
        # Determine impact level
        if impact_score > 70:
            impact_level = 'very_high'
        elif impact_score > 50:
            impact_level = 'high'
        elif impact_score > 30:
            impact_level = 'medium'
        elif impact_score > 10:
            impact_level = 'low'
        else:
            impact_level = 'minimal'
        
        return {
            'impact_score': impact_score,
            'impact_level': impact_level,
            'reasons': reasons,
            'factors': {
                'sentiment_strength': sentiment_strength,
                'volume': volume_score,
                'consensus': consensus_score,
                'recency': recency_score,
                'credibility': credibility_score
            }
        }
    
    def _calculate_recency_score(self, articles: List[Dict]) -> float:
        """Calculate recency score (0-15)"""
        
        if not articles:
            return 0
        
        now = datetime.now()
        recency_scores = []
        
        for article in articles:
            try:
                published = datetime.fromisoformat(article['published_at'].replace('Z', '+00:00'))
                hours_ago = (now - published).total_seconds() / 3600
                
                # More recent = higher score
                if hours_ago < 1:
                    recency_scores.append(15)
                elif hours_ago < 6:
                    recency_scores.append(12)
                elif hours_ago < 24:
                    recency_scores.append(8)
                elif hours_ago < 72:
                    recency_scores.append(4)
                else:
                    recency_scores.append(1)
            except:
                recency_scores.append(5)  # Default
        
        return np.mean(recency_scores) if recency_scores else 0
    
    def _calculate_source_credibility(self, articles: List[Dict]) -> float:
        """Calculate source credibility score (0-15)"""
        
        # Trusted crypto news sources
        high_credibility = ['CoinDesk', 'Cointelegraph', 'The Block', 'Decrypt', 'Bloomberg', 'Reuters']
        medium_credibility = ['CryptoPanic', 'Bitcoin.com', 'NewsBTC', 'CoinTelegraph']
        
        if not articles:
            return 0
        
        scores = []
        for article in articles:
            source = article.get('source', '')
            
            if any(trusted in source for trusted in high_credibility):
                scores.append(15)
            elif any(medium in source for medium in medium_credibility):
                scores.append(10)
            else:
                scores.append(5)
        
        return np.mean(scores) if scores else 7.5
    
    def get_breaking_news_alerts(self, 
                                 coins: List[str],
                                 hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get breaking news alerts for specified coins
        
        Args:
            coins: List of coin symbols
            hours: Look back hours for "breaking" news
        
        Returns:
            List of breaking news with impact scores
        """
        
        alerts = []
        
        for coin in coins:
            news = self.fetch_news(coin, days=hours//24 + 1, limit=20)
            
            # Filter for recent news
            recent_news = []
            cutoff = datetime.now() - timedelta(hours=hours)
            
            for article in news:
                try:
                    published = datetime.fromisoformat(article['published_at'].replace('Z', '+00:00'))
                    if published > cutoff:
                        recent_news.append(article)
                except:
                    continue
            
            if recent_news:
                sentiment = self.analyze_sentiment(recent_news)
                impact = self.calculate_news_impact_score(recent_news, sentiment)
                
                # Only alert if significant impact
                if impact['impact_score'] > 30:
                    alerts.append({
                        'coin': coin,
                        'articles': recent_news,
                        'sentiment': sentiment,
                        'impact': impact,
                        'alert_level': 'high' if impact['impact_score'] > 60 else 'medium'
                    })
        
        # Sort by impact score
        alerts.sort(key=lambda x: x['impact']['impact_score'], reverse=True)
        
        return alerts
    
    def generate_news_summary(self, 
                             coin: str,
                             news_articles: List[Dict],
                             sentiment_analysis: Dict,
                             impact_score: Dict) -> str:
        """Generate human-readable news summary"""
        
        if not news_articles:
            return f"No recent news found for {coin}."
        
        summary = []
        summary.append(f"📰 NEWS SUMMARY FOR {coin}")
        summary.append("=" * 60)
        
        # Sentiment overview
        summary.append(f"\n📊 Sentiment Analysis:")
        summary.append(f"   Overall: {sentiment_analysis['sentiment_label'].upper()} ({sentiment_analysis['overall_sentiment']:+.2f})")
        summary.append(f"   Positive: {sentiment_analysis['positive_count']} articles")
        summary.append(f"   Negative: {sentiment_analysis['negative_count']} articles")
        summary.append(f"   Neutral: {sentiment_analysis['neutral_count']} articles")
        summary.append(f"   Confidence: {sentiment_analysis['confidence']:.0%}")
        
        # Impact assessment
        summary.append(f"\n⚡ Impact Assessment:")
        summary.append(f"   Score: {impact_score['impact_score']:.0f}/100 ({impact_score['impact_level'].upper()})")
        
        if impact_score['reasons']:
            summary.append(f"   Reasons:")
            for reason in impact_score['reasons']:
                summary.append(f"      - {reason}")
        
        # Top headlines
        summary.append(f"\n📌 Top Headlines (latest first):")
        for i, article in enumerate(news_articles[:5], 1):
            try:
                published = datetime.fromisoformat(article['published_at'].replace('Z', '+00:00'))
                time_ago = self._get_time_ago(published)
            except:
                time_ago = "recently"
            
            summary.append(f"   {i}. {article['title']}")
            summary.append(f"      Source: {article['source']} | {time_ago}")
        
        # Trading recommendation
        summary.append(f"\n💡 News-Based Signal:")
        if sentiment_analysis['overall_sentiment'] > 0.2 and impact_score['impact_score'] > 50:
            summary.append(f"   🟢 BULLISH - Positive news with high impact")
        elif sentiment_analysis['overall_sentiment'] < -0.2 and impact_score['impact_score'] > 50:
            summary.append(f"   🔴 BEARISH - Negative news with high impact")
        elif impact_score['impact_score'] > 60:
            summary.append(f"   ⚠️  HIGH ACTIVITY - Monitor for price movement")
        else:
            summary.append(f"   ⚪ NEUTRAL - News unlikely to significantly impact price")
        
        return "\n".join(summary)
    
    def _get_time_ago(self, dt: datetime) -> str:
        """Convert datetime to human-readable 'time ago' string"""
        
        now = datetime.now(dt.tzinfo)
        diff = now - dt
        
        seconds = diff.total_seconds()
        
        if seconds < 60:
            return "just now"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f"{minutes}m ago"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"{hours}h ago"
        else:
            days = int(seconds / 86400)
            return f"{days}d ago"
    
    def get_news_dataframe(self, coin: str, days: int = 7) -> pd.DataFrame:
        """Get news as pandas DataFrame for analysis"""
        
        news = self.fetch_news(coin, days=days)
        
        if not news:
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(news)
        
        # Add sentiment for each article
        sentiments = []
        for _, row in df.iterrows():
            text = f"{row['title']} {row.get('description', '')}"
            vader_scores = self.sentiment_analyzer.polarity_scores(text)
            crypto_sentiment = self._analyze_crypto_sentiment(text)
            combined = vader_scores['compound'] * 0.7 + crypto_sentiment * 0.3
            sentiments.append(combined)
        
        df['sentiment'] = sentiments
        df['sentiment_label'] = df['sentiment'].apply(
            lambda x: 'bullish' if x > 0.05 else ('bearish' if x < -0.05 else 'neutral')
        )
        
        # Parse datetime
        df['published_at'] = pd.to_datetime(df['published_at'])
        df = df.sort_values('published_at', ascending=False)
        
        return df

