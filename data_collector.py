"""
Comprehensive data collection system for crypto trading
Integrates multiple APIs and data sources
"""

import pandas as pd
import numpy as np
import yfinance as yf
import requests
import time
import ccxt
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional, Tuple
import sqlite3
from dataclasses import dataclass
import json

from config import config, DATA_INTERVALS, SUPPORTED_CRYPTOS

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DataPoint:
    """Single data point with metadata"""
    timestamp: datetime
    symbol: str
    data_type: str
    value: float
    source: str
    confidence: float = 1.0

class DataCollector:
    """Main data collection class"""
    
    def __init__(self):
        self.db_path = 'trading_data.db'
        self._init_database()
        self.exchanges = self._init_exchanges()
        
    def _init_database(self):
        """Initialize SQLite database for data storage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables for different data types
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                symbol TEXT,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume REAL,
                source TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS macro_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                symbol TEXT,
                value REAL,
                source TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sentiment_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                symbol TEXT,
                sentiment_score REAL,
                source TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS onchain_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                symbol TEXT,
                metric_name TEXT,
                value REAL,
                source TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _init_exchanges(self) -> Dict:
        """Initialize exchange connections"""
        exchanges = {}
        
        # Binance
        if config.api.binance_api_key and config.api.binance_secret_key:
            exchanges['binance'] = ccxt.binance({
                'apiKey': config.api.binance_api_key,
                'secret': config.api.binance_secret_key,
                'sandbox': False,
                'rateLimit': 1200,
            })
        
        # Coinbase
        if config.api.coinbase_api_key and config.api.coinbase_secret_key:
            exchanges['coinbase'] = ccxt.coinbase({
                'apiKey': config.api.coinbase_api_key,
                'secret': config.api.coinbase_secret_key,
                'sandbox': False,
                'rateLimit': 1000,
            })
        
        return exchanges
    
    def collect_crypto_price_data(self, symbol: str, interval: str, 
                                 start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Collect cryptocurrency price data from multiple sources"""
        logger.info(f"Collecting {symbol} price data from {start_date} to {end_date}")
        
        all_data = []
        
        # Try different data sources
        sources = [
            self._collect_from_yfinance,
            self._collect_from_ccxt,
            self._collect_from_coingecko
        ]
        
        for source_func in sources:
            try:
                data = source_func(symbol, interval, start_date, end_date)
                if data is not None and not data.empty:
                    all_data.append(data)
                    break
            except Exception as e:
                logger.warning(f"Failed to collect from {source_func.__name__}: {e}")
                continue
        
        if not all_data:
            raise Exception(f"Failed to collect price data for {symbol}")
        
        # Combine and clean data
        combined_data = pd.concat(all_data, ignore_index=True)
        combined_data = combined_data.drop_duplicates(subset=['timestamp'])
        combined_data = combined_data.sort_values('timestamp')
        
        # Store in database
        self._store_price_data(combined_data, symbol)
        
        return combined_data
    
    def _collect_from_yfinance(self, symbol: str, interval: str, 
                              start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Collect data using yfinance"""
        try:
            # Map crypto symbols to yfinance format
            yf_symbol = self._map_to_yfinance_symbol(symbol)
            
            ticker = yf.Ticker(yf_symbol)
            data = ticker.history(
                start=start_date,
                end=end_date,
                interval=interval
            )
            
            if data.empty:
                return None
            
            data = data.reset_index()
            data['symbol'] = symbol
            data['source'] = 'yfinance'
            data = data.rename(columns={'Datetime': 'timestamp'})
            
            return data[['timestamp', 'symbol', 'Open', 'High', 'Low', 'Close', 'Volume', 'source']]
        
        except Exception as e:
            logger.error(f"yfinance collection failed: {e}")
            return None
    
    def _collect_from_ccxt(self, symbol: str, interval: str, 
                          start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Collect data using CCXT exchanges"""
        for exchange_name, exchange in self.exchanges.items():
            try:
                # Map symbol to exchange format
                exchange_symbol = self._map_to_exchange_symbol(symbol, exchange_name)
                
                # Convert interval
                exchange_interval = self._map_interval_to_exchange(interval)
                
                # Calculate timestamps
                start_ts = int(start_date.timestamp() * 1000)
                end_ts = int(end_date.timestamp() * 1000)
                
                # Fetch data
                ohlcv = exchange.fetch_ohlcv(
                    exchange_symbol, 
                    exchange_interval, 
                    since=start_ts,
                    limit=1000
                )
                
                if not ohlcv:
                    continue
                
                # Convert to DataFrame
                df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                df['symbol'] = symbol
                df['source'] = f'ccxt_{exchange_name}'
                
                return df[['timestamp', 'symbol', 'open', 'high', 'low', 'close', 'volume', 'source']]
            
            except Exception as e:
                logger.warning(f"CCXT {exchange_name} failed: {e}")
                continue
        
        return None
    
    def _collect_from_coingecko(self, symbol: str, interval: str, 
                               start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Collect data using CoinGecko API"""
        try:
            # Map symbol to CoinGecko ID
            cg_id = self._map_to_coingecko_id(symbol)
            
            # Convert dates to timestamps
            start_ts = int(start_date.timestamp())
            end_ts = int(end_date.timestamp())
            
            # Determine days
            days = (end_date - start_date).days
            
            url = f"https://api.coingecko.com/api/v3/coins/{cg_id}/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': min(days, 365),  # CoinGecko free tier limit
                'interval': 'daily' if interval in ['1d', 'daily'] else 'hourly'
            }
            
            if config.api.coingecko_api_key:
                params['x_cg_demo_api_key'] = config.api.coingecko_api_key
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract price data
            prices = data['prices']
            volumes = data['total_volumes']
            
            # Create DataFrame
            df_data = []
            for i, (timestamp, price) in enumerate(prices):
                if i < len(volumes):
                    volume = volumes[i][1]
                else:
                    volume = 0
                
                df_data.append({
                    'timestamp': pd.to_datetime(timestamp, unit='ms'),
                    'symbol': symbol,
                    'open': price,
                    'high': price,
                    'low': price,
                    'close': price,
                    'volume': volume,
                    'source': 'coingecko'
                })
            
            df = pd.DataFrame(df_data)
            return df
        
        except Exception as e:
            logger.error(f"CoinGecko collection failed: {e}")
            return None
    
    def collect_macro_data(self, symbols: List[str], start_date: datetime, 
                          end_date: datetime) -> pd.DataFrame:
        """Collect macroeconomic data"""
        logger.info(f"Collecting macro data for {len(symbols)} symbols")
        
        all_data = []
        
        for symbol in symbols:
            try:
                data = self._collect_fred_data(symbol, start_date, end_date)
                if data is not None:
                    all_data.append(data)
            except Exception as e:
                logger.warning(f"Failed to collect {symbol}: {e}")
        
        if not all_data:
            raise Exception("Failed to collect any macro data")
        
        combined_data = pd.concat(all_data, ignore_index=True)
        self._store_macro_data(combined_data)
        
        return combined_data
    
    def _collect_fred_data(self, symbol: str, start_date: datetime, 
                          end_date: datetime) -> pd.DataFrame:
        """Collect data from FRED API"""
        try:
            import fredapi
            
            if not config.api.fred_api_key:
                logger.warning("FRED API key not provided")
                return None
            
            fred = fredapi.Fred(api_key=config.api.fred_api_key)
            
            # Map symbols to FRED series
            fred_series = self._map_to_fred_series(symbol)
            
            data = fred.get_series(
                fred_series,
                start=start_date,
                end=end_date
            )
            
            if data.empty:
                return None
            
            df = data.reset_index()
            df.columns = ['timestamp', 'value']
            df['symbol'] = symbol
            df['source'] = 'fred'
            
            return df
        
        except Exception as e:
            logger.error(f"FRED collection failed for {symbol}: {e}")
            return None
    
    def collect_sentiment_data(self, symbol: str, start_date: datetime, 
                              end_date: datetime) -> pd.DataFrame:
        """Collect sentiment data"""
        logger.info(f"Collecting sentiment data for {symbol}")
        
        all_data = []
        
        # Fear & Greed Index
        try:
            fear_greed = self._collect_fear_greed_index(start_date, end_date)
            if fear_greed is not None:
                all_data.append(fear_greed)
        except Exception as e:
            logger.warning(f"Fear & Greed collection failed: {e}")
        
        # Social sentiment (if available)
        try:
            social_sentiment = self._collect_social_sentiment(symbol, start_date, end_date)
            if social_sentiment is not None:
                all_data.append(social_sentiment)
        except Exception as e:
            logger.warning(f"Social sentiment collection failed: {e}")
        
        if not all_data:
            # Create dummy sentiment data
            logger.warning("No sentiment data available, creating dummy data")
            dates = pd.date_range(start_date, end_date, freq='D')
            dummy_data = pd.DataFrame({
                'timestamp': dates,
                'symbol': symbol,
                'sentiment_score': np.random.normal(0, 0.1, len(dates)),
                'source': 'dummy'
            })
            all_data.append(dummy_data)
        
        combined_data = pd.concat(all_data, ignore_index=True)
        self._store_sentiment_data(combined_data)
        
        return combined_data
    
    def _collect_fear_greed_index(self, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Collect Fear & Greed Index from Alternative.me"""
        try:
            url = "https://api.alternative.me/fng/"
            response = requests.get(url)
            response.raise_for_status()
            
            data = response.json()
            
            df_data = []
            for item in data['data']:
                timestamp = pd.to_datetime(int(item['timestamp']), unit='s')
                if start_date <= timestamp <= end_date:
                    df_data.append({
                        'timestamp': timestamp,
                        'symbol': 'fear_greed',
                        'sentiment_score': float(item['value']) / 100.0 - 0.5,  # Normalize to [-0.5, 0.5]
                        'source': 'alternative_me'
                    })
            
            return pd.DataFrame(df_data)
        
        except Exception as e:
            logger.error(f"Fear & Greed collection failed: {e}")
            return None
    
    def _collect_social_sentiment(self, symbol: str, start_date: datetime, 
                                 end_date: datetime) -> pd.DataFrame:
        """Collect social media sentiment (placeholder implementation)"""
        # This would integrate with Twitter/Reddit APIs
        # For now, return dummy data
        dates = pd.date_range(start_date, end_date, freq='H')
        dummy_data = pd.DataFrame({
            'timestamp': dates,
            'symbol': symbol,
            'sentiment_score': np.random.normal(0, 0.2, len(dates)),
            'source': 'social_dummy'
        })
        
        return dummy_data
    
    def collect_onchain_data(self, symbol: str, start_date: datetime, 
                            end_date: datetime) -> pd.DataFrame:
        """Collect on-chain data"""
        logger.info(f"Collecting on-chain data for {symbol}")
        
        all_data = []
        
        # Try different on-chain data sources
        sources = [
            self._collect_glassnode_data,
            self._collect_cryptoquant_data,
            self._collect_dummy_onchain_data
        ]
        
        for source_func in sources:
            try:
                data = source_func(symbol, start_date, end_date)
                if data is not None and not data.empty:
                    all_data.append(data)
                    break
            except Exception as e:
                logger.warning(f"On-chain source {source_func.__name__} failed: {e}")
                continue
        
        if not all_data:
            # Create dummy on-chain data
            logger.warning("No on-chain data available, creating dummy data")
            dates = pd.date_range(start_date, end_date, freq='D')
            dummy_data = pd.DataFrame({
                'timestamp': dates,
                'symbol': symbol,
                'metric_name': 'active_addresses',
                'value': np.random.normal(1000000, 100000, len(dates)),
                'source': 'dummy'
            })
            all_data.append(dummy_data)
        
        combined_data = pd.concat(all_data, ignore_index=True)
        self._store_onchain_data(combined_data)
        
        return combined_data
    
    def _collect_glassnode_data(self, symbol: str, start_date: datetime, 
                               end_date: datetime) -> pd.DataFrame:
        """Collect data from Glassnode API"""
        if not config.api.glassnode_api_key:
            logger.warning("Glassnode API key not provided")
            return None
        
        # This would implement actual Glassnode API calls
        # For now, return None to use dummy data
        return None
    
    def _collect_cryptoquant_data(self, symbol: str, start_date: datetime, 
                                 end_date: datetime) -> pd.DataFrame:
        """Collect data from CryptoQuant API"""
        if not config.api.cryptoquant_api_key:
            logger.warning("CryptoQuant API key not provided")
            return None
        
        # This would implement actual CryptoQuant API calls
        # For now, return None to use dummy data
        return None
    
    def _collect_dummy_onchain_data(self, symbol: str, start_date: datetime, 
                                   end_date: datetime) -> pd.DataFrame:
        """Create dummy on-chain data for testing"""
        dates = pd.date_range(start_date, end_date, freq='D')
        
        metrics = [
            'active_addresses', 'transaction_volume', 'exchange_inflows',
            'exchange_outflows', 'miner_revenue', 'hash_rate'
        ]
        
        all_data = []
        for metric in metrics:
            # Generate realistic-looking data
            base_value = np.random.uniform(100000, 1000000)
            trend = np.random.uniform(-0.01, 0.01)
            noise = np.random.normal(0, 0.05, len(dates))
            
            values = base_value * (1 + trend * np.arange(len(dates)) + noise)
            
            metric_data = pd.DataFrame({
                'timestamp': dates,
                'symbol': symbol,
                'metric_name': metric,
                'value': values,
                'source': 'dummy_onchain'
            })
            
            all_data.append(metric_data)
        
        return pd.concat(all_data, ignore_index=True)
    
    def _map_to_yfinance_symbol(self, symbol: str) -> str:
        """Map crypto symbol to yfinance format"""
        mapping = {
            'bitcoin': 'BTC-USD',
            'ethereum': 'ETH-USD',
            'binancecoin': 'BNB-USD',
            'cardano': 'ADA-USD',
            'solana': 'SOL-USD'
        }
        return mapping.get(symbol.lower(), f"{symbol.upper()}-USD")
    
    def _map_to_exchange_symbol(self, symbol: str, exchange: str) -> str:
        """Map crypto symbol to exchange format"""
        if exchange == 'binance':
            return f"{symbol.upper()}/USDT"
        elif exchange == 'coinbase':
            return f"{symbol.upper()}-USD"
        return symbol
    
    def _map_to_coingecko_id(self, symbol: str) -> str:
        """Map crypto symbol to CoinGecko ID"""
        mapping = {
            'bitcoin': 'bitcoin',
            'ethereum': 'ethereum',
            'binancecoin': 'binancecoin',
            'cardano': 'cardano',
            'solana': 'solana'
        }
        return mapping.get(symbol.lower(), symbol.lower())
    
    def _map_to_fred_series(self, symbol: str) -> str:
        """Map symbol to FRED series ID"""
        mapping = {
            'fed_funds_rate': 'FEDFUNDS',
            'dxy': 'DTWEXBGS',
            'vix': 'VIXCLS',
            'treasury_10y': 'GS10',
            'm2_money_supply': 'M2SL',
            'gold_price': 'GOLDAMGBD228NLBM'
        }
        return mapping.get(symbol, symbol)
    
    def _map_interval_to_exchange(self, interval: str) -> str:
        """Map interval to exchange format"""
        mapping = {
            '1m': '1m',
            '5m': '5m',
            '15m': '15m',
            '1h': '1h',
            '4h': '4h',
            '1d': '1d'
        }
        return mapping.get(interval, '1h')
    
    def _store_price_data(self, data: pd.DataFrame, symbol: str):
        """Store price data in database"""
        conn = sqlite3.connect(self.db_path)
        data.to_sql('price_data', conn, if_exists='append', index=False)
        conn.close()
    
    def _store_macro_data(self, data: pd.DataFrame):
        """Store macro data in database"""
        conn = sqlite3.connect(self.db_path)
        data.to_sql('macro_data', conn, if_exists='append', index=False)
        conn.close()
    
    def _store_sentiment_data(self, data: pd.DataFrame):
        """Store sentiment data in database"""
        conn = sqlite3.connect(self.db_path)
        data.to_sql('sentiment_data', conn, if_exists='append', index=False)
        conn.close()
    
    def _store_onchain_data(self, data: pd.DataFrame):
        """Store on-chain data in database"""
        conn = sqlite3.connect(self.db_path)
        data.to_sql('onchain_data', conn, if_exists='append', index=False)
        conn.close()
    
    def get_combined_dataset(self, symbol: str, start_date: datetime, 
                           end_date: datetime) -> pd.DataFrame:
        """Get combined dataset with all data types"""
        logger.info(f"Creating combined dataset for {symbol}")
        
        # Collect all data types
        price_data = self.collect_crypto_price_data(symbol, '1h', start_date, end_date)
        macro_data = self.collect_macro_data(config.causal.macro_variables, start_date, end_date)
        sentiment_data = self.collect_sentiment_data(symbol, start_date, end_date)
        onchain_data = self.collect_onchain_data(symbol, start_date, end_date)
        
        # Start with price data as base
        combined = price_data.copy()
        combined['timestamp'] = pd.to_datetime(combined['timestamp'])
        combined = combined.set_index('timestamp')
        
        # Add macro data
        macro_pivot = macro_data.pivot(index='timestamp', columns='symbol', values='value')
        macro_pivot.columns = [f'macro_{col}' for col in macro_pivot.columns]
        combined = combined.join(macro_pivot, how='left')
        
        # Add sentiment data
        sentiment_pivot = sentiment_data.pivot(index='timestamp', columns='symbol', values='sentiment_score')
        sentiment_pivot.columns = [f'sentiment_{col}' for col in sentiment_pivot.columns]
        combined = combined.join(sentiment_pivot, how='left')
        
        # Add on-chain data
        onchain_pivot = onchain_data.pivot(index='timestamp', columns='metric_name', values='value')
        onchain_pivot.columns = [f'onchain_{col}' for col in onchain_pivot.columns]
        combined = combined.join(onchain_pivot, how='left')
        
        # Forward fill missing values
        combined = combined.fillna(method='ffill')
        
        # Add technical indicators
        combined = self._add_technical_indicators(combined)
        
        return combined.reset_index()
    
    def _add_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to the dataset"""
        try:
            import talib
            
            # RSI
            data['rsi_14'] = talib.RSI(data['close'].values, timeperiod=14)
            
            # MACD
            macd, macd_signal, macd_hist = talib.MACD(data['close'].values)
            data['macd'] = macd
            data['macd_signal'] = macd_signal
            data['macd_histogram'] = macd_hist
            
            # Bollinger Bands
            bb_upper, bb_middle, bb_lower = talib.BBANDS(data['close'].values)
            data['bb_upper'] = bb_upper
            data['bb_middle'] = bb_middle
            data['bb_lower'] = bb_lower
            data['bb_position'] = (data['close'] - data['bb_lower']) / (data['bb_upper'] - data['bb_lower'])
            
            # Moving averages
            data['ma_20'] = talib.SMA(data['close'].values, timeperiod=20)
            data['ma_50'] = talib.SMA(data['close'].values, timeperiod=50)
            data['ma_200'] = talib.SMA(data['close'].values, timeperiod=200)
            
            # Volume indicators
            data['volume_sma'] = talib.SMA(data['volume'].values, timeperiod=20)
            data['volume_ratio'] = data['volume'] / data['volume_sma']
            
        except ImportError:
            logger.warning("TA-Lib not available, using simple technical indicators")
            
            # Simple technical indicators without TA-Lib
            data['rsi_14'] = self._calculate_rsi(data['close'], 14)
            data['ma_20'] = data['close'].rolling(20).mean()
            data['ma_50'] = data['close'].rolling(50).mean()
            data['ma_200'] = data['close'].rolling(200).mean()
            data['bb_position'] = (data['close'] - data['close'].rolling(20).min()) / (data['close'].rolling(20).max() - data['close'].rolling(20).min())
        
        return data
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI without TA-Lib"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

# Example usage
if __name__ == "__main__":
    collector = DataCollector()
    
    # Collect data for the last 30 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    # Collect Bitcoin data
    btc_data = collector.get_combined_dataset('bitcoin', start_date, end_date)
    print(f"Collected {len(btc_data)} data points")
    print(btc_data.head())
    print(btc_data.columns.tolist())



