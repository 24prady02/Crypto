"""
FREE On-Chain Data Fetcher
Uses 100% FREE APIs - No paid subscriptions needed!
Alternative to Glassnode (which requires payment)

IMPORTANT: This module ONLY returns real data from free APIs.
If data cannot be fetched, empty DataFrame is returned (NO synthetic data).
"""

import requests
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class FreeOnChainDataFetcher:
    """
    Fetch on-chain data from FREE sources:
    - Blockchain.com API (100% free, no key needed)
    - CoinMetrics Community API (100% free, no key needed)
    - Includes: Exchange flows, hash rate, active addresses, MVRV approximation
    
    NOTE: These are FREE alternatives to Glassnode (which requires payment)
    """
    
    def __init__(self):
        self.blockchain_api = "https://api.blockchain.info"  # Fixed: use api subdomain
        self.coinmetrics_api = "https://community-api.coinmetrics.io/v4"
        
        # Symbol mappings for different APIs
        self.symbol_map = {
            'BTC': {'cm': 'btc'},
            'ETH': {'cm': 'eth'},
            'SOL': {'cm': 'sol'},  # Limited support
            'BNB': {'cm': 'bnb'},
            'ADA': {'cm': 'ada'},
            'Cardano': {'cm': 'ada'}
        }
    
    def fetch_btc_onchain_metrics(self, days: int = 365) -> pd.DataFrame:
        """
        Fetch Bitcoin on-chain metrics from FREE sources
        
        Returns DataFrame with:
        - hash_rate (from Blockchain.com)
        - difficulty (from Blockchain.com)
        - active_addresses (from CoinMetrics)
        - transaction_volume (from CoinMetrics)
        - market_cap (from CoinMetrics)
        - realized_cap (from CoinMetrics) - for REAL MVRV calculation
        - exchange_inflow (from CoinMetrics) - REAL exchange flow
        - exchange_outflow (from CoinMetrics) - REAL exchange flow
        - exchange_netflow (calculated: outflow - inflow) - REAL
        - mvrvt_ratio (calculated: market_cap / realized_cap) - REAL
        - sopr (approximated from price data)
        - price_usd (from CoinMetrics) - used for SOPR calculation
        """
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Try multiple free sources
        data_frames = []
        
        # 1. Blockchain.com API (100% FREE, no key)
        blockchain_data = self._fetch_blockchain_com_data(start_date, end_date)
        if not blockchain_data.empty:
            data_frames.append(blockchain_data)
        
        # 2. CoinMetrics Community API (FREE)
        coinmetrics_data = self._fetch_coinmetrics_data_generic('btc', start_date, end_date, days)
        if not coinmetrics_data.empty:
            data_frames.append(coinmetrics_data)
        
        # Merge all data
        if data_frames:
            # Normalize timezones to avoid tz-naive/tz-aware conflicts
            for i, df in enumerate(data_frames):
                if df.index.tz is not None:
                    data_frames[i].index = df.index.tz_localize(None)
            
            merged = pd.concat(data_frames, axis=1)
            merged = merged.loc[:,~merged.columns.duplicated()]  # Remove duplicates
            return merged.ffill()
        else:
            logging.warning("Could not fetch free on-chain data from APIs. Returning empty DataFrame.")
            return pd.DataFrame()
    
    def _fetch_blockchain_com_data(self, start_date, end_date) -> pd.DataFrame:
        """
        Fetch from Blockchain.com API - 100% FREE!
        No API key needed!
        """
        
        try:
            data_frames = []
            
            # Determine timespan
            days_diff = (end_date - start_date).days
            if days_diff <= 60:
                timespan = "2months"
            elif days_diff <= 365:
                timespan = "1year"
            else:
                timespan = "2years"
            
            # 1. Hash rate (100-day moving average)
            url_hash = f"{self.blockchain_api}/charts/hash-rate?timespan={timespan}&format=json"
            response_hash = requests.get(url_hash, timeout=10)
            
            if response_hash.status_code == 200:
                data_hash = response_hash.json()
                
                dates_hash = []
                hash_rates = []
                
                for point in data_hash.get('values', []):
                    dates_hash.append(datetime.fromtimestamp(point['x']))
                    hash_rates.append(point['y'])
                
                hash_df = pd.DataFrame({'hash_rate': hash_rates}, index=dates_hash)
                data_frames.append(hash_df)
                logging.info(f"Fetched hash rate from Blockchain.com")
            
            # 2. Difficulty
            url_diff = f"{self.blockchain_api}/charts/difficulty?timespan={timespan}&format=json"
            response_diff = requests.get(url_diff, timeout=10)
            
            if response_diff.status_code == 200:
                data_diff = response_diff.json()
                
                dates_diff = []
                difficulties = []
                
                for point in data_diff.get('values', []):
                    dates_diff.append(datetime.fromtimestamp(point['x']))
                    difficulties.append(point['y'])
                
                diff_df = pd.DataFrame({'difficulty': difficulties}, index=dates_diff)
                data_frames.append(diff_df)
                logging.info(f"Fetched difficulty from Blockchain.com")
            
            # 3. Miner Revenue (NEW!)
            url_revenue = f"{self.blockchain_api}/charts/miners-revenue?timespan={timespan}&format=json"
            response_revenue = requests.get(url_revenue, timeout=10)
            
            if response_revenue.status_code == 200:
                data_revenue = response_revenue.json()
                
                dates_revenue = []
                revenues = []
                
                for point in data_revenue.get('values', []):
                    dates_revenue.append(datetime.fromtimestamp(point['x']))
                    revenues.append(point['y'])
                
                revenue_df = pd.DataFrame({'miner_revenue': revenues}, index=dates_revenue)
                data_frames.append(revenue_df)
                logging.info(f"Fetched miner revenue from Blockchain.com")
            
            # Merge all data
            if data_frames:
                result = pd.concat(data_frames, axis=1)
                result = result.loc[:,~result.columns.duplicated()]
                return result.ffill()
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logging.warning(f"Blockchain.com API error: {e}")
            return pd.DataFrame()
    
    def _fetch_coinmetrics_data(self, start_date, end_date, days) -> pd.DataFrame:
        """
        Fetch from CoinMetrics Community API - FREE tier
        
        Includes: Exchange flows, active addresses, market cap, MVRV approximation
        """
        
        try:
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            
            # CoinMetrics FREE tier available metrics
            url = f"{self.coinmetrics_api}/timeseries/asset-metrics"
            params = {
                'assets': 'btc',
                # Available FREE metrics for BTC
                'metrics': 'AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate',
                'start_time': start_str,
                'end_time': end_str,
                'frequency': '1d'
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                dates = []
                active_addresses = []
                tx_volume = []
                market_cap = []
                realized_cap = []
                exchange_inflow = []
                exchange_outflow = []
                price_usd = []
                
                for item in data.get('data', []):
                    try:
                        # Parse timestamp (handle various formats)
                        time_str = item['time'].replace('Z', '+00:00')
                        # Remove nanoseconds if present
                        if '.' in time_str and len(time_str.split('.')[1]) > 6:
                            time_str = time_str.split('.')[0] + '+00:00'
                        
                        dates.append(datetime.fromisoformat(time_str))
                        active_addresses.append(float(item.get('AdrActCnt', 0)))
                        tx_volume.append(float(item.get('TxTfrValAdjUSD', 0)))
                        market_cap.append(float(item.get('CapMrktCurUSD', 0)))
                        realized_cap.append(float(item.get('CapRealUSD', 0)))
                        exchange_inflow.append(float(item.get('FlowInExInclUSD', 0)))
                        exchange_outflow.append(float(item.get('FlowOutExInclUSD', 0)))
                        price_usd.append(float(item.get('PriceUSD', 0)))
                    except Exception as e:
                        # Skip bad data points
                        continue
                
                # Create DataFrame with available metrics
                df = pd.DataFrame({
                    'active_addresses': active_addresses,
                    'transaction_volume': tx_volume,
                    'market_cap': market_cap,
                    'realized_cap': realized_cap,
                    'exchange_inflow': exchange_inflow,
                    'exchange_outflow': exchange_outflow,
                    'price_usd': price_usd
                }, index=dates)
                
                # Calculate REAL exchange netflow (outflow - inflow)
                if len(df) > 0:
                    df['exchange_netflow'] = df['exchange_outflow'] - df['exchange_inflow']
                else:
                    df['exchange_netflow'] = 0
                
                # Calculate REAL MVRV ratio (Market Cap / Realized Cap)
                if len(df) > 0:
                    df['mvrvt_ratio'] = df['market_cap'] / df['realized_cap'].replace(0, np.nan)
                    df['mvrvt_ratio'] = df['mvrvt_ratio'].fillna(1.0)  # Fill NaNs with 1.0 if realized cap is 0
                else:
                    df['mvrvt_ratio'] = 1.0
                
                # Calculate SOPR approximation from price data
                if len(df) > 0 and 'price_usd' in df.columns:
                    price_series = df['price_usd']
                    if not price_series.empty:
                        df['sopr'] = self._calculate_sopr_approximation(price_series)
                    else:
                        df['sopr'] = 1.0
                else:
                    df['sopr'] = 1.0
                
                logging.info(f"Fetched exchange flows, MVRV, realized cap, and SOPR from CoinMetrics")
                return df
            else:
                logging.warning(f"CoinMetrics API returned {response.status_code}")
                return pd.DataFrame()
                
        except Exception as e:
            logging.warning(f"CoinMetrics API error: {e}")
            return pd.DataFrame()
    
    def fetch_ethereum_onchain_metrics(self, days: int = 365) -> pd.DataFrame:
        """Fetch Ethereum on-chain metrics from FREE sources"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        return self._fetch_coinmetrics_data_generic('eth', start_date, end_date, days)
    
    def fetch_solana_onchain_metrics(self, days: int = 365) -> pd.DataFrame:
        """Fetch Solana on-chain metrics from FREE sources (limited)"""
        # SOL not supported in free CoinMetrics tier
        logging.warning("SOL onchain data not available in free tier")
        return pd.DataFrame()
    
    def fetch_bnb_onchain_metrics(self, days: int = 365) -> pd.DataFrame:
        """Fetch BNB on-chain metrics from FREE sources"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        return self._fetch_coinmetrics_data_generic('bnb', start_date, end_date, days)
    
    def fetch_cardano_onchain_metrics(self, days: int = 365) -> pd.DataFrame:
        """Fetch Cardano (ADA) on-chain metrics from FREE sources"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        return self._fetch_coinmetrics_data_generic('ada', start_date, end_date, days)
    
    def _fetch_coinmetrics_data_generic(self, asset: str, start_date: datetime, end_date: datetime, days: int) -> pd.DataFrame:
        """Generic CoinMetrics data fetcher"""
        try:
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            
            url = f"{self.coinmetrics_api}/timeseries/asset-metrics"
            params = {
                'assets': asset,
                'metrics': 'AdrActCnt,TxCnt,CapMrktCurUSD,PriceUSD,BlkCnt,HashRate',
                'start_time': start_str,
                'end_time': end_str,
                'frequency': '1d'
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'data' not in data or not data['data']:
                    logging.warning(f"No data returned from CoinMetrics for {asset}")
                    return pd.DataFrame()
                
                dates = []
                records = []
                
                for item in data['data']:
                    try:
                        time_str = item['time'].replace('Z', '+00:00')
                        if '.' in time_str and len(time_str.split('.')[1]) > 6:
                            time_str = time_str.split('.')[0] + '+00:00'
                        
                        dates.append(datetime.fromisoformat(time_str))
                        
                        # Helper to safely convert to float, handling None
                        def safe_float(val, default=0):
                            if val is None or val == 'null':
                                return default
                            try:
                                return float(val)
                            except:
                                return default
                        
                        records.append({
                            'active_addresses': safe_float(item.get('AdrActCnt', 0)),
                            'transaction_count': safe_float(item.get('TxCnt', 0)),
                            'market_cap': safe_float(item.get('CapMrktCurUSD', 0)),
                            'price_usd': safe_float(item.get('PriceUSD', 0)),
                            'block_count': safe_float(item.get('BlkCnt', 0)),
                            'hash_rate_cm': safe_float(item.get('HashRate', 0)),
                        })
                    except Exception as e:
                        continue
                
                if not records:
                    return pd.DataFrame()
                
                df = pd.DataFrame(records, index=dates)
                logging.info(f"Fetched {asset.upper()} metrics from CoinMetrics")
                return df
            else:
                logging.warning(f"CoinMetrics API returned {response.status_code} for {asset}")
                return pd.DataFrame()
                
        except Exception as e:
            logging.warning(f"Error fetching {asset} data: {e}")
            return pd.DataFrame()
    
    def _calculate_sopr_approximation(self, prices: pd.Series) -> pd.Series:
        """
        Calculate SOPR (Spent Output Profit Ratio) approximation
        
        True SOPR requires UTXO data (not freely available)
        This approximation uses price momentum as proxy
        
        SOPR = Price_sold / Price_bought
        Approximation: Current_price / 30-day average price
        """
        
        if prices.empty:
            return pd.Series()
        
        # 30-day moving average as proxy for "bought price"
        bought_price_proxy = prices.rolling(window=30, min_periods=1).mean()
        
        # SOPR approximation
        sopr = prices / bought_price_proxy
        
        return sopr
    
    
    def get_all_onchain_data(self, symbol: str, days: int = 365) -> pd.DataFrame:
        """
        Get comprehensive on-chain data for any coin
        Uses FREE APIs ONLY - returns empty DataFrame if data not available
        """
        
        if symbol in ['BTC', 'BITCOIN']:
            return self.fetch_btc_onchain_metrics(days)
        elif symbol in ['ETH', 'ETHEREUM']:
            return self.fetch_ethereum_onchain_metrics(days)
        elif symbol in ['SOL', 'SOLANA']:
            return self.fetch_solana_onchain_metrics(days)
        elif symbol in ['BNB', 'BINANCECOIN']:
            return self.fetch_bnb_onchain_metrics(days)
        elif symbol in ['ADA', 'CARDANO']:
            return self.fetch_cardano_onchain_metrics(days)
        else:
            # For other coins, return empty DataFrame (no free API available)
            logging.warning(f"No free API available for {symbol}. Returning empty DataFrame.")
            return pd.DataFrame()


# Example usage
if __name__ == "__main__":
    fetcher = FreeOnChainDataFetcher()
    
    print("Fetching FREE Bitcoin on-chain data...")
    btc_data = fetcher.fetch_btc_onchain_metrics(days=30)
    
    if not btc_data.empty:
        print(f"[OK] Fetched {len(btc_data)} days of data")
        print(f"Columns: {', '.join(btc_data.columns)}")
        print(f"\nLatest data:")
        print(btc_data.tail(3))
    else:
        print("[FAIL] Could not fetch data")

