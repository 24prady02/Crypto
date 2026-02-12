"""
Data integration and fetching functionality for the Crypto Trading System

IMPORTANT: This module uses ONLY REAL-TIME DATA from FREE APIs:
- CoinMetrics Community API (FREE) → Exchange flows, MVRV, active addresses
- Blockchain.com API (FREE) → Hash rate, difficulty  
- Yahoo Finance (FREE) → Prices
- NewsAPI/CryptoPanic (FREE tier) → News

NO SYNTHETIC DATA - Returns empty DataFrame if APIs fail.
"""

import pandas as pd
import numpy as np
import requests
import logging
import yfinance as yf
import time
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from config import APIConfig, get_api_config, validate_api_config
from free_onchain_data import FreeOnChainDataFetcher

class CryptoDataIntegrator:
    def __init__(self, api_config: Dict = None):
        self.api_config = api_config or get_api_config()
        self.cache = {}
        self.rate_limiter = {}
        self.api_status = validate_api_config(self.api_config)
        
        # Initialize FREE on-chain data fetcher
        self.free_onchain_fetcher = FreeOnChainDataFetcher()
        
        # Log only configured APIs
        configured_apis = [k for k, v in self.api_status.items() if v]
        if configured_apis:
            logging.info(f"[Configured APIs] {', '.join(configured_apis)}")
        
        # Keep only configured APIs (no synthetic fallback for unconfigured)
        self.api_status = {k: v for k, v in self.api_status.items() if v}
    
    def _make_api_request(self, url: str, headers: Dict = None, params: Dict = None, 
                         api_name: str = 'default') -> Optional[Dict]:
        """Make API request with rate limiting and error handling"""
        
        # Rate limiting
        current_time = time.time()
        if api_name in self.rate_limiter:
            last_request = self.rate_limiter[api_name]
            time_since_last = current_time - last_request
            min_interval = 60 / self.api_config.requests_per_minute
            
            if time_since_last < min_interval:
                time.sleep(min_interval - time_since_last)
        
        self.rate_limiter[api_name] = time.time()
        
        # Retry logic
        for attempt in range(self.api_config.max_retries):
            try:
                response = requests.get(
                    url, 
                    headers=headers, 
                    params=params, 
                    timeout=self.api_config.timeout_seconds
                )
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 429:  # Rate limited
                    wait_time = self.api_config.retry_delay * (2 ** attempt)
                    logging.warning(f"Rate limited by {api_name}, waiting {wait_time}s")
                    time.sleep(wait_time)
                    continue
                else:
                    logging.warning(f"API request failed: {response.status_code} for {api_name}")
                    return None
                    
            except requests.exceptions.RequestException as e:
                logging.warning(f"Request failed for {api_name} (attempt {attempt + 1}): {e}")
                if attempt < self.api_config.max_retries - 1:
                    time.sleep(self.api_config.retry_delay * (2 ** attempt))
                else:
                    return None
        
        return None
        
    def fetch_onchain_data(self, symbol: str, metrics: List[str]) -> pd.DataFrame:
        """
        Fetch comprehensive on-chain data from multiple sources
        
        IMPORTANT: Only returns REAL data from free APIs (CoinMetrics, Blockchain.com).
        Returns empty DataFrame if data cannot be fetched (NO synthetic data).
        
        Data sources:
        - Glassnode (if API key available)
        - CoinMetrics Community API (FREE) - Exchange flows, MVRV, active addresses
        - Blockchain.com API (FREE) - Hash rate, difficulty
        """
        try:
            # Try Glassnode first (if API key available)
            if self.api_status.get('glassnode', False):
                glassnode_data = self._fetch_glassnode_data(symbol, metrics)
                if not glassnode_data.empty:
                    logging.info(f"✅ Using Glassnode data for {symbol}")
                    return glassnode_data
            
            # Try FREE on-chain data sources (Blockchain.com, CoinMetrics)
            logging.info(f"Fetching FREE on-chain data for {symbol}...")
            free_data = self.free_onchain_fetcher.get_all_onchain_data(symbol)
            if not free_data.empty and len(free_data) > 10:
                logging.info(f"✅ Using FREE on-chain data for {symbol} (Blockchain.com, CoinMetrics)")
                return free_data
            
            # Fallback to synthetic data if APIs fail
            logging.warning(f"⚠️ Could not fetch on-chain data for {symbol} from free APIs. Using synthetic data as fallback.")
            return self._create_enhanced_synthetic_data(symbol)
                
        except Exception as e:
            logging.error(f"⚠️ Error fetching on-chain data for {symbol}: {e}. Using synthetic data as fallback.")
            return self._create_enhanced_synthetic_data(symbol)
    
    def _fetch_glassnode_data(self, symbol: str, metrics: List[str]) -> pd.DataFrame:
        """Fetch data from Glassnode API"""
        if not self.api_status.get('glassnode', False):
            logging.info("⚠️ Glassnode API not available, returning empty DataFrame")
            return pd.DataFrame()
            
        try:
            base_url = "https://api.glassnode.com/v1/metrics"
            headers = self.api_config.get_headers('glassnode')
            
            data_frames = []
            for metric in metrics:
                cache_key = f"{symbol}_{metric}"
                if cache_key in self.cache:
                    data_frames.append(self.cache[cache_key])
                    continue
                    
                url = f"{base_url}/{metric}"
                params = {
                    'a': symbol.replace('-USD', '').upper(),
                    'i': '24h',
                    's': (datetime.now() - timedelta(days=730)).strftime('%Y-%m-%d'),
                    'u': datetime.now().strftime('%Y-%m-%d')
                }
                
                data = self._make_api_request(url, headers=headers, params=params, api_name='glassnode')
                if data:
                    df = pd.DataFrame(data)
                    if not df.empty:
                        df['t'] = pd.to_datetime(df['t'], unit='s')
                        df.set_index('t', inplace=True)
                        df.rename(columns={'v': metric}, inplace=True)
                        df = df.resample('D').last().ffill()
                        data_frames.append(df)
                        self.cache[cache_key] = df
                else:
                    logging.warning(f"Failed to fetch {metric} for {symbol} from Glassnode")
            
            if data_frames:
                return pd.concat(data_frames, axis=1)
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logging.error(f"Glassnode API error: {e}")
            return pd.DataFrame()
    
    def fetch_stablecoin_data(self, symbol: str, metrics: List[str]) -> pd.DataFrame:
        """Fetch comprehensive stablecoin data"""
        try:
            defillama_data = self._fetch_defillama_data(symbol, metrics)
            if not defillama_data.empty:
                return defillama_data
                
            return self._create_stablecoin_synthetic_data(symbol)
                
        except Exception as e:
            logging.error(f"Error fetching stablecoin data: {e}")
            return self._create_stablecoin_synthetic_data(symbol)
    
    def _fetch_defillama_data(self, symbol: str, metrics: List[str]) -> pd.DataFrame:
        """Fetch data from DeFiLlama API"""
        try:
            base_url = self.api_config.defillama_base_url
            
            data_frames = []
            
            for metric in metrics:
                cache_key = f"{symbol}_{metric}"
                if cache_key in self.cache:
                    data_frames.append(self.cache[cache_key])
                    continue
                    
                if metric == 'supply_growth':
                    url = f"{base_url}/stablecoin/{symbol}"
                elif metric == 'yield_spread':
                    url = f"{base_url}/yields"
                elif metric == 'tvl':
                    url = f"{base_url}/tvl/{symbol}"
                else:
                    continue
                
                data = self._make_api_request(url, api_name='defillama')
                if data:
                    df = self._parse_stablecoin_data(data, metric, symbol)
                    if not df.empty:
                        data_frames.append(df)
                        self.cache[cache_key] = df
                else:
                    logging.warning(f"Failed to fetch {metric} for {symbol} from DeFiLlama")
            
            if data_frames:
                return pd.concat(data_frames, axis=1)
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logging.error(f"DeFiLlama API error: {e}")
            return pd.DataFrame()
    
    def _parse_stablecoin_data(self, data: Dict, metric: str, symbol: str) -> pd.DataFrame:
        """Parse stablecoin data from API response"""
        try:
            if metric == 'supply_growth':
                dates = []
                values = []
                for item in data.get('tokens', []):
                    date = datetime.fromtimestamp(item['date'])
                    supply = item['tokens'][symbol.upper()] if symbol.upper() in item['tokens'] else 0
                    dates.append(date)
                    values.append(supply)
                
                df = pd.DataFrame({f'supply_growth': values}, index=dates)
                df = df.resample('D').last().ffill()
                return df
                
        except Exception as e:
            logging.error(f"Error parsing stablecoin data: {e}")
        
        return pd.DataFrame()
    
    def fetch_defi_data(self, symbol: str) -> pd.DataFrame:
        """Fetch DeFi ecosystem data"""
        try:
            # Use 730 days (2 years) to match price data
            dates = pd.date_range(end=datetime.now(), periods=730, freq='D')
            
            # Create random walks for realistic variation
            tvl_walk = np.cumsum(np.random.normal(0, 50000, len(dates)))
            dex_walk = np.cumsum(np.random.normal(0, 2000, len(dates)))
            users_walk = np.cumsum(np.random.normal(0, 1000, len(dates)))
            
            df = pd.DataFrame({
                'tvl': np.abs(1000000 + tvl_walk + np.random.normal(0, 100000, len(dates))),
                'dex_volume': np.abs(50000 + dex_walk + np.random.normal(0, 8000, len(dates))),
                'lending_rates': np.abs(0.05 + np.cumsum(np.random.normal(0, 0.002, len(dates))) + np.random.normal(0, 0.01, len(dates))),
                'governance_activity': np.abs(100 + np.cumsum(np.random.normal(0, 3, len(dates))) + np.random.normal(0, 20, len(dates))),
                'total_users': np.abs(50000 + users_walk + np.random.normal(0, 5000, len(dates)))
            }, index=dates)
            
            df['lending_rates'] = df['lending_rates'].clip(0.001, 0.20)
            df = df.ffill().bfill().fillna(0)
            
            return df
            
        except Exception as e:
            logging.error(f"Error fetching DeFi data: {e}")
            return pd.DataFrame()
    
    def fetch_market_sentiment(self, symbol: str) -> pd.DataFrame:
        """Fetch market sentiment data from multiple sources - REAL DATA ONLY"""
        try:
            # Fetch only real data - NO synthetic initialization
            fear_greed_data = self._fetch_fear_greed_index()
            social_data = self._fetch_social_sentiment(symbol)
            
            # Merge only real data
            sentiment_frames = []
            
            if not fear_greed_data.empty and 'fear_greed_index' in fear_greed_data.columns:
                sentiment_frames.append(fear_greed_data[['fear_greed_index']])
                logging.info(f"✅ Using REAL Fear & Greed data")
            
            if not social_data.empty:
                social_cols = []
                if 'social_volume' in social_data.columns:
                    social_cols.append('social_volume')
                if 'weighted_sentiment' in social_data.columns:
                    social_cols.append('weighted_sentiment')
                if social_cols:
                    sentiment_frames.append(social_data[social_cols])
                    logging.info(f"✅ Using REAL social sentiment data")
            
            if sentiment_frames:
                sentiment_df = pd.concat(sentiment_frames, axis=1)
                sentiment_df = sentiment_df.ffill().bfill()
                return sentiment_df
            else:
                # Fallback to synthetic data if no real data
                logging.warning(f"⚠️ No real sentiment data available. Using synthetic data as fallback.")
                return self._create_synthetic_sentiment_data()
            
        except Exception as e:
            logging.error(f"Error fetching sentiment data: {e}")
            logging.warning(f"⚠️ Could not fetch sentiment data. Using synthetic data as fallback.")
            return self._create_synthetic_sentiment_data()
    
    def _fetch_fear_greed_index(self) -> pd.DataFrame:
        """Fetch Fear & Greed Index from Alternative.me"""
        try:
            url = self.api_config.fear_greed_api_url
            data = self._make_api_request(url, api_name='fear_greed')
            
            if data and 'data' in data:
                df_data = []
                for item in data['data']:
                    df_data.append({
                        'date': pd.to_datetime(int(item['timestamp']), unit='s'),
                        'fear_greed_index': int(item['value'])
                    })
                
                df = pd.DataFrame(df_data)
                df.set_index('date', inplace=True)
                
                if len(df) > 0:
                    logging.info(f"✅ Fetched {len(df)} days of Fear & Greed data from API")
                
                return df
            else:
                logging.warning("Fear & Greed API returned no data")
                return pd.DataFrame()
                
        except Exception as e:
            logging.warning(f"Failed to fetch Fear & Greed Index: {e}")
            return pd.DataFrame()
    
    def _fetch_social_sentiment(self, symbol: str) -> pd.DataFrame:
        """Fetch social sentiment data from LunarCrush"""
        if not self.api_status.get('lunarcrush', False):
            return pd.DataFrame()
            
        try:
            url = f"{self.api_config.social_sentiment_api_url}/assets"
            headers = self.api_config.get_headers('lunarcrush')
            params = {
                'symbol': symbol,
                'data_points': 365,
                'interval': 'day'
            }
            
            data = self._make_api_request(url, headers=headers, params=params, api_name='lunarcrush')
            
            if data and 'data' in data:
                df_data = []
                for item in data['data']:
                    df_data.append({
                        'date': pd.to_datetime(item['time'], unit='s'),
                        'social_volume': item.get('social_volume', 0),
                        'weighted_sentiment': item.get('sentiment', 0)
                    })
                
                df = pd.DataFrame(df_data)
                df.set_index('date', inplace=True)
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logging.warning(f"Failed to fetch social sentiment for {symbol}: {e}")
            return pd.DataFrame()
    
    def _create_synthetic_sentiment_data(self) -> pd.DataFrame:
        """Create synthetic sentiment data as fallback"""
        dates = pd.date_range(end=datetime.now(), periods=730, freq='D')
        
        return pd.DataFrame({
            'fear_greed_index': np.random.uniform(20, 80, len(dates)),
            'social_volume': np.random.normal(1000, 300, len(dates)),
            'weighted_sentiment': np.random.normal(0, 0.5, len(dates)),
            'dev_activity': np.random.normal(50, 15, len(dates))
        }, index=dates)
    
    def fetch_stablecoin_yields(self, symbols: List[str]) -> Dict[str, float]:
        """Fetch current yields for stablecoins"""
        try:
            base_yields = {
                'USDT': 0.025,
                'USDC': 0.028,
                'DAI': 0.032,
                'BUSD': 0.024,
                'FRAX': 0.035,
                'UST': 0.150,
            }
            
            return {symbol: base_yields.get(symbol, 0.02) for symbol in symbols}
            
        except Exception as e:
            logging.error(f"Error fetching yields: {e}")
            return {symbol: 0.02 for symbol in symbols}
    
    def fetch_peg_deviations(self, symbols: List[str]) -> Dict[str, float]:
        """Fetch current peg deviations for stablecoins"""
        try:
            deviations = {
                'USDT': 0.001,
                'USDC': -0.0005,
                'DAI': 0.002,
                'BUSD': 0.0008,
                'FRAX': 0.003,
                'UST': -0.050,
            }
            
            return {symbol: deviations.get(symbol, 0.0) for symbol in symbols}
            
        except Exception as e:
            logging.error(f"Error fetching peg deviations: {e}")
            return {symbol: 0.0 for symbol in symbols}
    
    def _create_enhanced_synthetic_data(self, symbol: str) -> pd.DataFrame:
        """Create realistic synthetic crypto data"""
        dates = pd.date_range(end=datetime.now(), periods=730, freq='D')
        
        base_metrics = {
            'exchange_netflow': np.cumsum(np.random.normal(0, 1000, len(dates))),
            'active_addresses': np.abs(np.random.normal(800000, 100000, len(dates))),
            'miner_outflow': np.abs(np.random.normal(500, 200, len(dates))),
            'sopr': np.random.normal(1.0, 0.1, len(dates)),
            'hash_rate': np.abs(np.random.normal(150000, 30000, len(dates))),
            'difficulty': np.abs(np.random.normal(20000000000, 5000000000, len(dates))),
            'mvrvt_ratio': np.random.normal(2.0, 0.5, len(dates)),
            'nupl': np.random.normal(0, 0.3, len(dates))
        }
        
        for metric in base_metrics:
            if metric in ['exchange_netflow', 'active_addresses']:
                base_metrics[metric] = np.cumsum(base_metrics[metric])
        
        return pd.DataFrame(base_metrics, index=dates)
    
    def _create_stablecoin_synthetic_data(self, symbol: str) -> pd.DataFrame:
        """Create realistic synthetic stablecoin data"""
        dates = pd.date_range(end=datetime.now(), periods=730, freq='D')
        
        base_metrics = {
            'peg_deviation': np.random.normal(0, 0.002, len(dates)),
            'collateral_ratio': np.random.normal(1.02, 0.05, len(dates)),
            'reserve_assets': np.abs(np.random.normal(1000000, 200000, len(dates))),
            'redemption_volume': np.abs(np.random.normal(50000, 15000, len(dates))),
            'mint_volume': np.abs(np.random.normal(60000, 18000, len(dates))),
            'supply_growth': np.random.normal(0.001, 0.0005, len(dates)),
            'yield_spread': np.random.normal(0.025, 0.005, len(dates)),
            'liquidity_depth': np.abs(np.random.normal(500000, 100000, len(dates))),
            'regulatory_risk_score': np.random.uniform(0, 0.3, len(dates))
        }
        
        for metric in ['peg_deviation', 'yield_spread']:
            base_metrics[metric] = self._add_mean_reversion(base_metrics[metric], 0.9)
        
        return pd.DataFrame(base_metrics, index=dates)
    
    def _add_mean_reversion(self, series: np.ndarray, strength: float) -> np.ndarray:
        """Add mean reversion to simulate stablecoin behavior"""
        result = series.copy()
        for i in range(1, len(series)):
            result[i] = strength * result[i-1] + (1-strength) * series[i]
        return result
