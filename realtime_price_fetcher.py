"""
Real-Time Price Fetcher with CoinMarketCap API Integration
Fetches live cryptocurrency and stablecoin prices for trading execution
"""

import requests
import pandas as pd
import numpy as np
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
import json
import yfinance as yf

logger = logging.getLogger(__name__)

class RealTimePriceFetcher:
    """Fetches real-time prices from CoinMarketCap and other sources"""
    
    def __init__(self, coinmarketcap_api_key: str = None):
        self.coinmarketcap_api_key = coinmarketcap_api_key
        self.base_url = "https://pro-api.coinmarketcap.com/v1"
        self.headers = {
            'Accepts': 'application/json',
            'X-CMC_PRO_API_KEY': coinmarketcap_api_key or '',
        }
        
        # Comprehensive list of cryptocurrencies and stablecoins
        self.crypto_symbols = {
            # Major Cryptocurrencies
            'BTC': 'bitcoin',
            'ETH': 'ethereum', 
            'BNB': 'binancecoin',
            'ADA': 'cardano',
            'SOL': 'solana',
            'DOT': 'polkadot',
            'DOGE': 'dogecoin',
            'AVAX': 'avalanche-2',
            'LINK': 'chainlink',
            'MATIC': 'polygon',
            'UNI': 'uniswap',
            'LTC': 'litecoin',
            'ATOM': 'cosmos',
            'XRP': 'ripple',
            'BCH': 'bitcoin-cash',
            'ALGO': 'algorand',
            'VET': 'vechain',
            'FIL': 'filecoin',
            'TRX': 'tron',
            'ICP': 'internet-computer',
            'NEAR': 'near',
            'FTM': 'fantom',
            'HBAR': 'hedera-hashgraph',
            'MANA': 'decentraland',
            'SAND': 'the-sandbox',
            'AXS': 'axie-infinity',
            'CRV': 'curve-dao-token',
            'COMP': 'compound-governance-token',
            'MKR': 'maker',
            'AAVE': 'aave',
            'YFI': 'yearn-finance',
            'SNX': 'synthetix-network-token',
            'UMA': 'uma',
            'BAL': 'balancer',
            '1INCH': '1inch',
            'SUSHI': 'sushi',
            'CAKE': 'pancakeswap-token',
            'QUICK': 'quickswap',
            'JEWEL': 'defi-kingdoms',
            'GMX': 'gmx',
            'GNS': 'gains-network',
            'DYDX': 'dydx',
            'PERP': 'perpetual-protocol',
            'RUNE': 'thorchain',
            'LUNA': 'terra-luna',
            'UST': 'terrausd',
            'OSMO': 'osmosis',
            'JUNO': 'juno-network',
            'SCRT': 'secret',
            'KAVA': 'kava',
            'INJ': 'injective-protocol',
            'TIA': 'celestia',
            'DYM': 'dymension',
            'SEI': 'sei-network',
            'SUI': 'sui',
            'APT': 'aptos',
            'ARB': 'arbitrum',
            'OP': 'optimism',
            'MAGIC': 'magic',
            'IMX': 'immutable-x',
            'LRC': 'loopring',
            'ZKS': 'zksync',
            'STRK': 'starknet',
            'PENDLE': 'pendle',
            'RDNT': 'radiant-capital',
            'GRAIL': 'camelot-token',
            'VELA': 'vela-exchange',
            'GMX': 'gmx',
            'GNS': 'gains-network',
            'DYDX': 'dydx',
            'PERP': 'perpetual-protocol',
            'RUNE': 'thorchain',
            'LUNA': 'terra-luna',
            'UST': 'terrausd',
            'OSMO': 'osmosis',
            'JUNO': 'juno-network',
            'SCRT': 'secret',
            'KAVA': 'kava',
            'INJ': 'injective-protocol',
            'TIA': 'celestia',
            'DYM': 'dymension',
            'SEI': 'sei-network',
            'SUI': 'sui',
            'APT': 'aptos',
            'ARB': 'arbitrum',
            'OP': 'optimism',
            'MAGIC': 'magic',
            'IMX': 'immutable-x',
            'LRC': 'loopring',
            'ZKS': 'zksync',
            'STRK': 'starknet',
            'PENDLE': 'pendle',
            'RDNT': 'radiant-capital',
            'GRAIL': 'camelot-token',
            'VELA': 'vela-exchange'
        }
        
        self.stablecoin_symbols = {
            # Major Stablecoins
            'USDT': 'tether',
            'USDC': 'usd-coin',
            'DAI': 'dai',
            'BUSD': 'binance-usd',
            'TUSD': 'true-usd',
            'USDP': 'paxos-standard',
            'GUSD': 'gemini-dollar',
            'SUSD': 'nusd',
            'FRAX': 'frax',
            'LUSD': 'liquity-usd',
            'MIM': 'magic-internet-money',
            'UST': 'terrausd',
            'USDN': 'neutrino-usd',
            'DUSD': 'defidollar',
            'USDX': 'usdx',
            'VAI': 'vai',
            'CUSD': 'celo-dollar',
            'EURS': 'stasis-eurs',
            'USDS': 'stableusd',
            'USDD': 'usdd',
            'USDJ': 'just-stablecoin',
            'HUSD': 'husd',
            'RSV': 'reserve',
            'SUSD': 'nusd',
            'USDK': 'usdk',
            'USDS': 'stableusd',
            'USDD': 'usdd',
            'USDJ': 'just-stablecoin',
            'HUSD': 'husd',
            'RSV': 'reserve',
            'SUSD': 'nusd',
            'USDK': 'usdk'
        }
        
        # Fallback prices for when API fails
        self.fallback_prices = {
            'BTC': 50000, 'ETH': 3000, 'BNB': 300, 'ADA': 0.5, 'SOL': 100,
            'DOT': 6, 'DOGE': 0.08, 'AVAX': 25, 'LINK': 15, 'MATIC': 0.8,
            'UNI': 6, 'LTC': 100, 'ATOM': 8, 'XRP': 0.5, 'BCH': 250,
            'ALGO': 0.2, 'VET': 0.02, 'FIL': 5, 'TRX': 0.1, 'ICP': 10,
            'NEAR': 3, 'FTM': 0.3, 'HBAR': 0.05, 'MANA': 0.4, 'SAND': 0.5,
            'AXS': 5, 'CRV': 1, 'COMP': 50, 'MKR': 2000, 'AAVE': 100,
            'YFI': 8000, 'SNX': 3, 'UMA': 5, 'BAL': 5, '1INCH': 0.5,
            'SUSHI': 1, 'CAKE': 2, 'QUICK': 100, 'JEWEL': 0.5, 'GMX': 50,
            'GNS': 5, 'DYDX': 2, 'PERP': 1, 'RUNE': 2, 'LUNA': 0.1,
            'UST': 1, 'OSMO': 0.5, 'JUNO': 0.3, 'SCRT': 0.5, 'KAVA': 0.8,
            'INJ': 20, 'TIA': 10, 'DYM': 5, 'SEI': 0.5, 'SUI': 1,
            'APT': 8, 'ARB': 1, 'OP': 2, 'MAGIC': 1, 'IMX': 2,
            'LRC': 0.3, 'ZKS': 0.3, 'STRK': 1, 'PENDLE': 5, 'RDNT': 0.3,
            'GRAIL': 2, 'VELA': 0.5,
            # Stablecoins
            'USDT': 1.0, 'USDC': 1.0, 'DAI': 1.0, 'BUSD': 1.0, 'TUSD': 1.0,
            'USDP': 1.0, 'GUSD': 1.0, 'SUSD': 1.0, 'FRAX': 1.0, 'LUSD': 1.0,
            'MIM': 1.0, 'USDN': 1.0, 'DUSD': 1.0, 'USDX': 1.0, 'VAI': 1.0,
            'CUSD': 1.0, 'EURS': 1.0, 'USDS': 1.0, 'USDD': 1.0, 'USDJ': 1.0,
            'HUSD': 1.0, 'RSV': 1.0, 'USDK': 1.0
        }
        
        # Cache for prices to avoid excessive API calls
        self.price_cache = {}
        self.cache_duration = 30  # seconds
        
    def get_all_supported_symbols(self) -> Dict[str, List[str]]:
        """Get all supported cryptocurrency and stablecoin symbols"""
        return {
            'cryptocurrencies': list(self.crypto_symbols.keys()),
            'stablecoins': list(self.stablecoin_symbols.keys()),
            'all_symbols': list(self.crypto_symbols.keys()) + list(self.stablecoin_symbols.keys())
        }
    
    def fetch_coinmarketcap_prices(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        """Fetch prices from CoinMarketCap API"""
        if not self.coinmarketcap_api_key:
            logger.warning("CoinMarketCap API key not provided, using fallback prices")
            return self._get_fallback_prices(symbols)
        
        try:
            # Get symbol IDs for CoinMarketCap
            symbol_ids = []
            symbol_mapping = {}
            
            for symbol in symbols:
                if symbol in self.crypto_symbols:
                    symbol_ids.append(self.crypto_symbols[symbol])
                    symbol_mapping[self.crypto_symbols[symbol]] = symbol
                elif symbol in self.stablecoin_symbols:
                    symbol_ids.append(self.stablecoin_symbols[symbol])
                    symbol_mapping[self.stablecoin_symbols[symbol]] = symbol
            
            if not symbol_ids:
                return self._get_fallback_prices(symbols)
            
            # Make API request
            url = f"{self.base_url}/cryptocurrency/quotes/latest"
            params = {
                'symbol': ','.join(symbol_ids),
                'convert': 'USD'
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status']['error_code'] != 0:
                logger.error(f"CoinMarketCap API error: {data['status']['error_message']}")
                return self._get_fallback_prices(symbols)
            
            # Process response
            prices = {}
            for symbol_id, info in data['data'].items():
                symbol = symbol_mapping.get(symbol_id)
                if symbol:
                    prices[symbol] = {
                        'price': info['quote']['USD']['price'],
                        'market_cap': info['quote']['USD']['market_cap'],
                        'volume_24h': info['quote']['USD']['volume_24h'],
                        'percent_change_1h': info['quote']['USD']['percent_change_1h'],
                        'percent_change_24h': info['quote']['USD']['percent_change_24h'],
                        'percent_change_7d': info['quote']['USD']['percent_change_7d'],
                        'last_updated': info['last_updated'],
                        'source': 'coinmarketcap'
                    }
            
            # Cache the results
            self.price_cache = {
                'prices': prices,
                'timestamp': time.time()
            }
            
            return prices
            
        except Exception as e:
            logger.error(f"Error fetching CoinMarketCap prices: {e}")
            return self._get_fallback_prices(symbols)
    
    def fetch_yahoo_prices(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        """Fetch prices from Yahoo Finance as fallback"""
        prices = {}
        
        for symbol in symbols:
            try:
                yahoo_symbol = f"{symbol}-USD"
                ticker = yf.Ticker(yahoo_symbol)
                data = ticker.history(period="1d", interval="1m")
                
                if not data.empty:
                    current_price = float(data['Close'].iloc[-1])
                    volume_24h = float(data['Volume'].sum()) if 'Volume' in data.columns else 0
                    
                    prices[symbol] = {
                        'price': current_price,
                        'market_cap': None,
                        'volume_24h': volume_24h,
                        'percent_change_1h': None,
                        'percent_change_24h': None,
                        'percent_change_7d': None,
                        'last_updated': datetime.now().isoformat(),
                        'source': 'yahoo_finance'
                    }
                else:
                    # Use fallback price
                    prices[symbol] = {
                        'price': self.fallback_prices.get(symbol, 100),
                        'market_cap': None,
                        'volume_24h': None,
                        'percent_change_1h': None,
                        'percent_change_24h': None,
                        'percent_change_7d': None,
                        'last_updated': datetime.now().isoformat(),
                        'source': 'fallback'
                    }
                
                time.sleep(0.1)  # Rate limiting
                
            except Exception as e:
                logger.error(f"Error fetching Yahoo price for {symbol}: {e}")
                prices[symbol] = {
                    'price': self.fallback_prices.get(symbol, 100),
                    'market_cap': None,
                    'volume_24h': None,
                    'percent_change_1h': None,
                    'percent_change_24h': None,
                    'percent_change_7d': None,
                    'last_updated': datetime.now().isoformat(),
                    'source': 'fallback'
                }
        
        return prices
    
    def get_current_prices(self, symbols: List[str], use_cache: bool = True) -> Dict[str, Dict[str, Any]]:
        """Get current prices for symbols with caching"""
        
        # Check cache first
        if use_cache and self.price_cache:
            cache_age = time.time() - self.price_cache.get('timestamp', 0)
            if cache_age < self.cache_duration:
                cached_prices = self.price_cache.get('prices', {})
                # Return only requested symbols
                return {symbol: cached_prices.get(symbol, self._get_fallback_price(symbol)) 
                       for symbol in symbols}
        
        # Try CoinMarketCap first
        if self.coinmarketcap_api_key:
            prices = self.fetch_coinmarketcap_prices(symbols)
            if prices:
                return prices
        
        # Fallback to Yahoo Finance
        return self.fetch_yahoo_prices(symbols)
    
    def get_simple_prices(self, symbols: List[str]) -> Dict[str, float]:
        """Get simple price dictionary for easy use"""
        prices_data = self.get_current_prices(symbols)
        return {symbol: data['price'] for symbol, data in prices_data.items()}
    
    def _get_fallback_prices(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        """Get fallback prices when APIs fail"""
        prices = {}
        for symbol in symbols:
            prices[symbol] = self._get_fallback_price(symbol)
        return prices
    
    def _get_fallback_price(self, symbol: str) -> Dict[str, Any]:
        """Get fallback price for a single symbol"""
        return {
            'price': self.fallback_prices.get(symbol, 100),
            'market_cap': None,
            'volume_24h': None,
            'percent_change_1h': None,
            'percent_change_24h': None,
            'percent_change_7d': None,
            'last_updated': datetime.now().isoformat(),
            'source': 'fallback'
        }
    
    def get_trading_pairs(self) -> Dict[str, List[str]]:
        """Get available trading pairs"""
        all_symbols = list(self.crypto_symbols.keys()) + list(self.stablecoin_symbols.keys())
        
        return {
            'crypto_to_usd': [f"{symbol}/USD" for symbol in all_symbols],
            'crypto_to_stablecoin': [f"{crypto}/{stable}" for crypto in self.crypto_symbols.keys() 
                                   for stable in self.stablecoin_symbols.keys()],
            'stablecoin_pairs': [f"{s1}/{s2}" for s1 in self.stablecoin_symbols.keys() 
                               for s2 in self.stablecoin_symbols.keys() if s1 != s2]
        }
    
    def calculate_trade_value(self, symbol: str, amount: float, action: str = 'buy') -> Dict[str, Any]:
        """Calculate trade value for buying or selling"""
        price_data = self.get_current_prices([symbol])
        
        if symbol not in price_data:
            return {'error': f'Price not available for {symbol}'}
        
        current_price = price_data[symbol]['price']
        
        if action == 'buy':
            # Calculate how much of the symbol we can buy with the amount
            quantity = amount / current_price
            total_value = amount
        else:  # sell
            # Calculate how much USD we get for selling the amount
            quantity = amount
            total_value = amount * current_price
        
        return {
            'symbol': symbol,
            'action': action,
            'current_price': current_price,
            'quantity': quantity,
            'total_value': total_value,
            'price_data': price_data[symbol]
        }
    
    def get_market_summary(self) -> Dict[str, Any]:
        """Get market summary for all major cryptocurrencies"""
        major_cryptos = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'DOT', 'DOGE', 'AVAX', 'LINK', 'MATIC']
        major_stablecoins = ['USDT', 'USDC', 'DAI', 'BUSD']
        
        crypto_prices = self.get_current_prices(major_cryptos)
        stablecoin_prices = self.get_current_prices(major_stablecoins)
        
        return {
            'cryptocurrencies': crypto_prices,
            'stablecoins': stablecoin_prices,
            'timestamp': datetime.now().isoformat(),
            'total_cryptos': len(crypto_prices),
            'total_stablecoins': len(stablecoin_prices)
        }
    
    def test_api_connection(self) -> Dict[str, Any]:
        """Test API connection and return status"""
        test_symbols = ['BTC', 'ETH', 'USDT', 'USDC']
        
        try:
            prices = self.get_current_prices(test_symbols, use_cache=False)
            
            return {
                'status': 'success',
                'coinmarketcap_available': self.coinmarketcap_api_key is not None,
                'prices_fetched': len(prices),
                'test_symbols': test_symbols,
                'sample_prices': {symbol: data['price'] for symbol, data in prices.items()},
                'sources': {symbol: data['source'] for symbol, data in prices.items()}
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'coinmarketcap_available': self.coinmarketcap_api_key is not None
            }


class RealTimeTradingInterface:
    """Real-time trading interface with live price updates"""
    
    def __init__(self, price_fetcher: RealTimePriceFetcher):
        self.price_fetcher = price_fetcher
        self.portfolio = {}
        self.trade_history = []
        
    def display_current_prices(self, symbols: List[str] = None):
        """Display current prices in a formatted table"""
        if symbols is None:
            symbols = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'USDT', 'USDC', 'DAI', 'BUSD']
        
        prices = self.price_fetcher.get_current_prices(symbols)
        
        print("\n" + "="*80)
        print("📊 REAL-TIME CRYPTOCURRENCY PRICES")
        print("="*80)
        print(f"{'Symbol':<8} {'Price (USD)':<15} {'24h Change':<12} {'Source':<15} {'Last Updated':<20}")
        print("-"*80)
        
        for symbol, data in prices.items():
            price = data['price']
            change_24h = data.get('percent_change_24h', 'N/A')
            source = data['source']
            last_updated = data['last_updated'][:19] if data['last_updated'] else 'N/A'
            
            change_str = f"{change_24h:+.2f}%" if isinstance(change_24h, (int, float)) else str(change_24h)
            
            print(f"{symbol:<8} ${price:<14,.2f} {change_str:<12} {source:<15} {last_updated:<20}")
        
        print("="*80)
    
    def execute_trade(self, symbol: str, amount: float, action: str) -> Dict[str, Any]:
        """Execute a trade with real-time pricing"""
        trade_calc = self.price_fetcher.calculate_trade_value(symbol, amount, action)
        
        if 'error' in trade_calc:
            return trade_calc
        
        # Simulate trade execution
        trade_id = f"trade_{len(self.trade_history) + 1}_{int(time.time())}"
        
        trade_record = {
            'trade_id': trade_id,
            'symbol': symbol,
            'action': action,
            'amount': amount,
            'price': trade_calc['current_price'],
            'quantity': trade_calc['quantity'],
            'total_value': trade_calc['total_value'],
            'timestamp': datetime.now().isoformat(),
            'status': 'executed'
        }
        
        self.trade_history.append(trade_record)
        
        # Update portfolio
        if action == 'buy':
            if symbol not in self.portfolio:
                self.portfolio[symbol] = 0
            self.portfolio[symbol] += trade_calc['quantity']
        else:  # sell
            if symbol in self.portfolio:
                self.portfolio[symbol] -= trade_calc['quantity']
                if self.portfolio[symbol] <= 0:
                    del self.portfolio[symbol]
        
        return {
            'success': True,
            'trade_record': trade_record,
            'message': f"Successfully {action} {trade_calc['quantity']:.6f} {symbol} at ${trade_calc['current_price']:.2f}"
        }
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get current portfolio summary with real-time values"""
        if not self.portfolio:
            return {'message': 'Portfolio is empty'}
        
        portfolio_value = 0
        portfolio_details = {}
        
        for symbol, quantity in self.portfolio.items():
            if quantity > 0:
                price_data = self.price_fetcher.get_current_prices([symbol])
                if symbol in price_data:
                    current_price = price_data[symbol]['price']
                    value = quantity * current_price
                    portfolio_value += value
                    
                    portfolio_details[symbol] = {
                        'quantity': quantity,
                        'current_price': current_price,
                        'value': value
                    }
        
        return {
            'total_value': portfolio_value,
            'holdings': portfolio_details,
            'total_holdings': len(portfolio_details),
            'timestamp': datetime.now().isoformat()
        }
    
    def display_portfolio(self):
        """Display current portfolio with real-time values"""
        summary = self.get_portfolio_summary()
        
        if 'message' in summary:
            print(f"\n{summary['message']}")
            return
        
        print("\n" + "="*80)
        print("💼 PORTFOLIO SUMMARY")
        print("="*80)
        print(f"Total Portfolio Value: ${summary['total_value']:,.2f}")
        print(f"Number of Holdings: {summary['total_holdings']}")
        print("-"*80)
        print(f"{'Symbol':<8} {'Quantity':<15} {'Current Price':<15} {'Value (USD)':<15}")
        print("-"*80)
        
        for symbol, data in summary['holdings'].items():
            print(f"{symbol:<8} {data['quantity']:<15.6f} ${data['current_price']:<14.2f} ${data['value']:<14.2f}")
        
        print("="*80)


def main():
    """Demo function to test the real-time price fetcher"""
    print("🚀 Real-Time Price Fetcher Demo")
    print("="*50)
    
    # Initialize without API key (will use Yahoo Finance fallback)
    fetcher = RealTimePriceFetcher()
    
    # Test API connection
    print("\n🔍 Testing API Connection...")
    status = fetcher.test_api_connection()
    print(f"Status: {status['status']}")
    print(f"CoinMarketCap Available: {status['coinmarketcap_available']}")
    print(f"Prices Fetched: {status['prices_fetched']}")
    
    # Get supported symbols
    symbols = fetcher.get_all_supported_symbols()
    print(f"\n📋 Supported Symbols:")
    print(f"Cryptocurrencies: {len(symbols['cryptocurrencies'])}")
    print(f"Stablecoins: {len(symbols['stablecoin_symbols'])}")
    print(f"Total: {len(symbols['all_symbols'])}")
    
    # Test price fetching
    print("\n💰 Testing Price Fetching...")
    test_symbols = ['BTC', 'ETH', 'USDT', 'USDC', 'ADA', 'SOL']
    prices = fetcher.get_current_prices(test_symbols)
    
    print(f"\nCurrent Prices:")
    for symbol, data in prices.items():
        print(f"{symbol}: ${data['price']:,.2f} (Source: {data['source']})")
    
    # Test trading interface
    print("\n💼 Testing Trading Interface...")
    trading_interface = RealTimeTradingInterface(fetcher)
    
    # Display current prices
    trading_interface.display_current_prices(['BTC', 'ETH', 'USDT', 'USDC'])
    
    # Test trade calculation
    print("\n🧮 Testing Trade Calculations...")
    buy_calc = fetcher.calculate_trade_value('BTC', 1000, 'buy')
    print(f"Buy $1000 of BTC: {buy_calc['quantity']:.6f} BTC at ${buy_calc['current_price']:,.2f}")
    
    sell_calc = fetcher.calculate_trade_value('BTC', 0.01, 'sell')
    print(f"Sell 0.01 BTC: ${sell_calc['total_value']:,.2f} at ${sell_calc['current_price']:,.2f}")
    
    print("\n✅ Demo completed successfully!")


if __name__ == "__main__":
    main()




