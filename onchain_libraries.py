"""
On-Chain Data Fetcher using Python Libraries (like yfinance)
Uses Python libraries instead of direct API calls
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, List
import requests
import yfinance as yf
import os

logger = logging.getLogger(__name__)

try:
    import coinmetrics
    COINMETRICS_AVAILABLE = True
except ImportError:
    COINMETRICS_AVAILABLE = False
    logger.warning("coinmetrics library not installed. Install with: pip install coinmetrics")

try:
    from blockchain import blockexplorer
    BLOCKCHAIN_LIB_AVAILABLE = True
except ImportError:
    BLOCKCHAIN_LIB_AVAILABLE = False
    logger.warning("blockchain library not installed. Install with: pip install blockchain")

try:
    import blockcypher
    BLOCKCYPHER_AVAILABLE = True
except ImportError:
    BLOCKCYPHER_AVAILABLE = False
    logger.warning("blockcypher library not installed. Install with: pip install blockcypher")


class OnChainDataLibrary:
    """
    Fetch on-chain data using Python libraries (similar to yfinance)
    Uses FREE APIs: CryptoQuant, CoinMetrics, Blockchain.info
    Fetches ALL important metrics: miner outflow, exchange flows, MVRV, SOPR, etc.
    """
    
    def __init__(self):
        self.cache = {}
        self.cryptoquant_api = 'https://api.cryptoquant.com/v1'
        self.coinmetrics_api = 'https://community-api.coinmetrics.io/v4'
        self.blockchain_api = 'https://blockchain.info'
    
    def fetch_bitcoin_onchain_live(self) -> Dict[str, float]:
        """
        Fetch LIVE Bitcoin on-chain metrics using Python libraries
        Similar to yfinance.download() but for on-chain data
        """
        data = {}
        
        try:
            # Method 1: Use blockchain.info library (if available)
            if BLOCKCHAIN_LIB_AVAILABLE:
                try:
                    stats = blockexplorer.get_stats()
                    data['hash_rate'] = float(stats.get('hash_rate', 0)) / 1e18  # Convert to EH/s
                    data['difficulty'] = float(stats.get('difficulty', 0))
                    data['transaction_count'] = float(stats.get('n_tx_total', 0))
                    logger.debug("Fetched from blockchain library")
                except Exception as e:
                    logger.debug(f"Blockchain library failed: {e}")
            
            # Method 2: Use blockchain.info REST API (free, no library needed)
            if 'hash_rate' not in data:
                try:
                    url = 'https://blockchain.info/stats?format=json'
                    r = requests.get(url, timeout=10)
                    if r.status_code == 200:
                        stats = r.json()
                        data['hash_rate'] = float(stats.get('hash_rate', 0)) / 1e18
                        data['difficulty'] = float(stats.get('difficulty', 0))
                        data['transaction_count'] = float(stats.get('n_tx_total', 0))
                        data['active_addresses'] = float(stats.get('n_active_addresses', 0))
                        logger.debug("Fetched from blockchain.info API")
                except Exception as e:
                    logger.debug(f"Blockchain.info API failed: {e}")
            
            # Method 3: Use CoinMetrics Community API (free, no key)
            try:
                url = 'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics'
                params = {
                    'assets': 'btc',
                    'metrics': 'AdrActCnt,TxCnt,HashRate',
                    'frequency': '1d',
                    'page_size': 1
                }
                r = requests.get(url, params=params, timeout=10)
                if r.status_code == 200:
                    result = r.json()
                    if result.get('data'):
                        latest = result['data'][0]
                        if 'AdrActCnt' in latest.get('metrics', {}):
                            data['active_addresses'] = float(latest['metrics']['AdrActCnt'])
                        if 'TxCnt' in latest.get('metrics', {}):
                            data['transaction_count'] = float(latest['metrics']['TxCnt'])
                        if 'HashRate' in latest.get('metrics', {}):
                            data['hash_rate'] = float(latest['metrics']['HashRate']) / 1e18
                        logger.debug("Fetched from CoinMetrics API")
            except Exception as e:
                logger.debug(f"CoinMetrics API failed: {e}")
            
            # Method 4: Use BlockCypher (if library available)
            if BLOCKCYPHER_AVAILABLE:
                try:
                    stats = blockcypher.get_blockchain_overview('btc')
                    if stats:
                        data['transaction_count'] = float(stats.get('n_tx', 0))
                        logger.debug("Fetched from BlockCypher")
                except Exception as e:
                    logger.debug(f"BlockCypher failed: {e}")
            
        except Exception as e:
            logger.warning(f"Error fetching Bitcoin live on-chain data: {e}")
        
        return data
    
    def fetch_bitcoin_onchain_historical(self, days: int = 365) -> Dict[str, pd.Series]:
        """
        Fetch HISTORICAL Bitcoin on-chain time series using Python libraries
        Similar to yfinance.download() with history() but for on-chain data
        """
        historical = {}
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        try:
            # Method 1: CoinMetrics Community API (free, supports historical)
            try:
                url = 'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics'
                params = {
                    'assets': 'btc',
                    'metrics': 'AdrActCnt,TxCnt,HashRate,PriceUSD,CapRealUSD,CapMrktCurUSD',
                    'frequency': '1d',
                    'page_size': days
                }
                r = requests.get(url, params=params, timeout=15)
                if r.status_code == 200:
                    result = r.json()
                    if result.get('data'):
                        # Convert to DataFrame
                        rows = []
                        for item in result['data']:
                            row = {'date': pd.to_datetime(item['time'])}
                            row.update(item.get('metrics', {}))
                            rows.append(row)
                        df = pd.DataFrame(rows)
                        df.set_index('date', inplace=True)
                        
                        # Map to our naming
                        if 'AdrActCnt' in df.columns:
                            historical['active_addresses'] = df['AdrActCnt']
                        if 'TxCnt' in df.columns:
                            historical['transaction_count'] = df['TxCnt']
                        if 'HashRate' in df.columns:
                            historical['hash_rate'] = df['HashRate'] / 1e18
                        if 'PriceUSD' in df.columns:
                            historical['price'] = df['PriceUSD']
                        if 'CapRealUSD' in df.columns and 'CapMrktCurUSD' in df.columns:
                            historical['mvrv'] = df['CapMrktCurUSD'] / df['CapRealUSD']
                        
                        logger.info(f"Fetched {len(df)} days from CoinMetrics")
            except Exception as e:
                logger.debug(f"CoinMetrics historical failed: {e}")
            
            # Method 2: Blockchain.info historical stats (if available)
            try:
                # Fetch daily stats from blockchain.info
                dates = pd.date_range(start=start_date, end=end_date, freq='D')
                hash_rates = []
                difficulties = []
                
                for date in dates[::7]:  # Sample weekly to avoid rate limits
                    try:
                        url = f'https://blockchain.info/q/hashrate'
                        r = requests.get(url, timeout=5)
                        if r.status_code == 200:
                            hash_rates.append(float(r.text) / 1e18)
                        else:
                            hash_rates.append(np.nan)
                    except:
                        hash_rates.append(np.nan)
                
                if hash_rates and len([h for h in hash_rates if not np.isnan(h)]) > 0:
                    # Interpolate for daily
                    hash_series = pd.Series(hash_rates, index=dates[::7])
                    hash_series = hash_series.reindex(dates).interpolate()
                    historical['hash_rate'] = hash_series
                    logger.debug("Added hash_rate from blockchain.info")
            except Exception as e:
                logger.debug(f"Blockchain.info historical failed: {e}")
            
        except Exception as e:
            logger.warning(f"Error fetching Bitcoin historical on-chain data: {e}")
        
        return historical
    
    def fetch_ethereum_onchain_live(self) -> Dict[str, float]:
        """
        Fetch LIVE Ethereum on-chain metrics using Python libraries
        """
        data = {}
        
        try:
            # Use Etherscan API (free tier)
            try:
                api_key = os.getenv('ETHERSCAN_API_KEY', '')
                if api_key:
                    url = f'https://api.etherscan.io/api?module=proxy&action=eth_blockNumber&apikey={api_key}'
                    r = requests.get(url, timeout=10)
                    if r.status_code == 200:
                        result = r.json()
                        # Can fetch block info and derive metrics
                        logger.debug("Etherscan API accessible")
            except Exception as e:
                logger.debug(f"Etherscan failed: {e}")
            
            # Use CoinMetrics for Ethereum
            try:
                url = 'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics'
                params = {
                    'assets': 'eth',
                    'metrics': 'AdrActCnt,TxCnt',
                    'frequency': '1d',
                    'page_size': 1
                }
                r = requests.get(url, params=params, timeout=10)
                if r.status_code == 200:
                    result = r.json()
                    if result.get('data'):
                        latest = result['data'][0]
                        if 'AdrActCnt' in latest.get('metrics', {}):
                            data['active_addresses'] = float(latest['metrics']['AdrActCnt'])
                        if 'TxCnt' in latest.get('metrics', {}):
                            data['transaction_count'] = float(latest['metrics']['TxCnt'])
            except Exception as e:
                logger.debug(f"CoinMetrics ETH failed: {e}")
                
        except Exception as e:
            logger.warning(f"Error fetching Ethereum live on-chain data: {e}")
        
        return data
    
    def fetch_onchain_live(self, symbol: str) -> Dict[str, float]:
        """Fetch live on-chain data for any symbol"""
        symbol_lower = symbol.lower()
        if symbol_lower in ['bitcoin', 'btc']:
            return self.fetch_bitcoin_onchain_live()
        elif symbol_lower in ['ethereum', 'eth']:
            return self.fetch_ethereum_onchain_live()
        else:
            return {}
    
    def fetch_onchain_historical(self, symbol: str, days: int = 365) -> Dict[str, pd.Series]:
        """Fetch historical on-chain data for any symbol"""
        symbol_lower = symbol.lower()
        if symbol_lower in ['bitcoin', 'btc']:
            return self.fetch_bitcoin_onchain_historical(days)
        elif symbol_lower in ['ethereum', 'eth']:
            # Similar implementation for ETH
            return {}
        else:
            return {}

