# API Configuration Guide

This guide explains how to configure external APIs for the Crypto Trading System.

**IMPORTANT UPDATE:** System now uses 100% FREE data sources!
- NO Glassnode subscription needed ($800/month saved!)
- Uses CoinMetrics + Blockchain.com instead (FREE!)
- Real on-chain data at $0 cost!

## Required Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Glassnode API (for on-chain data)
GLASSNODE_API_KEY=your_glassnode_api_key_here

# CoinGecko API (for market data)
COINGECKO_API_KEY=your_coingecko_api_key_here

# LunarCrush API (for social sentiment data)
LUNARCRUSH_API_KEY=your_lunarcrush_api_key_here

# NewsAPI (for crypto news)
NEWSAPI_KEY=your_newsapi_key_here

# CryptoPanic API (for crypto-specific news)
CRYPTOPANIC_API_KEY=your_cryptopanic_api_key_here
```

## API Sources

### 1. CoinMetrics Community API (RECOMMENDED - 100% FREE!)
- **Purpose**: On-chain metrics (exchange flows, MVRV, active addresses)
- **Website**: https://community-api.coinmetrics.io/
- **Free Tier**: Unlimited (no key needed!)
- **Required**: NO - Automatically used by system
- **Replaces**: Glassnode (saves you $800/month!)

### 2. Blockchain.com API (100% FREE!)
- **Purpose**: Hash rate, mining difficulty
- **Website**: https://blockchain.info/
- **Free Tier**: Unlimited (no key needed!)
- **Required**: NO - Automatically used by system

### 3. Glassnode API (OPTIONAL - Not recommended, requires payment)
- **Purpose**: On-chain metrics (exchange flows, active addresses, etc.)
- **Website**: https://glassnode.com/
- **Free Tier**: Very limited
- **Cost**: $800/month for useful data
- **Required**: NO - System uses FREE CoinMetrics instead!

### 4. CoinGecko API
- **Purpose**: Market data and prices
- **Website**: https://www.coingecko.com/en/api
- **Free Tier**: 10-50 calls/minute
- **Required**: Optional (Yahoo Finance is used as fallback)

### 5. LunarCrush API
- **Purpose**: Social sentiment and volume data
- **Website**: https://lunarcrush.com/
- **Free Tier**: Limited requests
- **Required**: Optional (synthetic data used as fallback)

### 6. DeFiLlama API
- **Purpose**: DeFi TVL and yield data
- **Website**: https://defillama.com/
- **Free Tier**: No API key required
- **Required**: No

### 7. Fear & Greed Index
- **Purpose**: Market sentiment indicator
- **Website**: https://alternative.me/crypto/fear-and-greed-index/
- **Free Tier**: No API key required
- **Required**: No

### 8. NewsAPI
- **Purpose**: General cryptocurrency news articles
- **Website**: https://newsapi.org/
- **Free Tier**: 100 requests/day, 1 month of historical data
- **Required**: Recommended (demo news used as fallback)

### 9. CryptoPanic API
- **Purpose**: Crypto-specific news aggregator with voting
- **Website**: https://cryptopanic.com/developers/api/
- **Free Tier**: 1000 requests/day
- **Required**: No (demo news used as fallback)

## Data Source Priority (How System Fetches Data)

The system tries multiple sources in order of preference:

### For On-Chain Data:
1. **CoinMetrics Community API** (FREE, no key) → Exchange flows, MVRV, active addresses ✅
2. **Blockchain.com API** (FREE, no key) → Hash rate, difficulty ✅
3. Glassnode (only if you have paid subscription) → Premium metrics
4. Synthetic data (last resort) → Only for metrics not available FREE

### For Price Data:
1. **Yahoo Finance** (FREE, no key) → All crypto prices ✅
2. CoinGecko (optional) → Enhanced market data

### For News:
1. **NewsAPI** (FREE tier, key needed) → General crypto news ✅
2. **CryptoPanic** (FREE tier, key needed) → Crypto-specific news ✅
3. Demo news (fallback) → For testing without keys

**Bottom Line:** System works 100% without ANY paid subscriptions! ✅

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file with your API keys (optional)

3. Run the system:
```bash
python main.py
```

## Rate Limiting

The system includes built-in rate limiting to respect API limits:
- Default: 60 requests per minute
- Automatic retry with exponential backoff
- Graceful fallback to synthetic data on failures

## Troubleshooting

### Common Issues

1. **API Key Not Working**
   - Verify the key is correct
   - Check if you've exceeded rate limits
   - Ensure the key has the required permissions

2. **Rate Limiting Errors**
   - The system will automatically retry
   - Consider upgrading to a paid API plan for higher limits

3. **Network Issues**
   - The system will fall back to synthetic data
   - Check your internet connection

### Logs

The system logs API status on startup:
- ✅ API available
- ⚠️ API not configured - using fallback data

Check the console output for detailed information about which APIs are working.

