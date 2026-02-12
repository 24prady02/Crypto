"""
Enhanced On-Chain Data Fetcher
Supports BTC, ETH, SOL, BNB, Cardano (ADA)
Uses 100% FREE APIs with comprehensive metrics
"""

import requests
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import yfinance as yf

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancedOnChainDataFetcher:
    """Enhanced on-chain data fetcher supporting multiple cryptocurrencies"""
    
    def __init__(self):
        self.blockchain_api = "https://api.blockchain.info"
        self.coinmetrics_api = "https://community-api.coinmetrics.io/v4"
        
        # Symbol mappings for different APIs
        self.symbol_map = {
            'BTC': {'cm': 'btc', 'yf': 'BTC-USD'},
            'ETH': {'cm': 'eth', 'yf': 'ETH-USD'},
            'SOL': {'cm': 'sol', 'yf': 'SOL-USD'},
            'BNB': {'cm': 'bnb', 'yf': 'BNB-USD'},
            'ADA': {'cm': 'ada', 'yf': 'ADA-USD'}
        }
    
    def fetch_onchain_metrics(self, symbol: str, days: int = 30) -> pd.DataFrame:
        """Fetch on-chain metrics for any supported cryptocurrency"""
        if symbol not in self.symbol_map:
            logger.warning(f"Unsupported symbol: {symbol}")
            return pd.DataFrame()
        
        # Fetch data based on symbol
        if symbol == 'BTC':
            return self._fetch_btc_metrics(days)
        elif symbol == 'ETH':
            return self._fetch_eth_metrics(days)
        elif symbol == 'SOL':
            return self._fetch_sol_metrics(days)
        elif symbol == 'BNB':
            return self._fetch_bnb_metrics(days)
        elif symbol == 'ADA':
            return self._fetch_ada_metrics(days)
        else:
            return pd.DataFrame()
    
    def _fetch_btc_metrics(self, days: int) -> pd.DataFrame:
        """Fetch comprehensive Bitcoin on-chain metrics"""
        logger.info(f"Fetching BTC onchain metrics for {days} days...")
        
        data_frames = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 1. Blockchain.com data
        bc_data = self._fetch_blockchain_com(days)
        if not bc_data.empty:
            data_frames.append(bc_data)
        
        # 2. CoinMetrics data
        cm_data = self._fetch_coinmetrics('btc', days, start_date, end_date)
        if not cm_data.empty:
            data_frames.append(cm_data)
        
        # Merge all data
        if data_frames:
            merged = pd.concat(data_frames, axis=1)
            merged = merged.loc[:, ~merged.columns.duplicated()]
            logger.info(f"[OK] Fetched BTC onchain data: {len(merged)} rows, {len(merged.columns)} columns")
            return merged.ffill()
        
        return pd.DataFrame()
    
    def _fetch_blockchain_com(self, days: int) -> pd.DataFrame:
        """Fetch from Blockchain.com API"""
        data_frames = []
        
        try:
            # Timespan selection based on days
            if days <= 60:
                timespan = "2months"
            elif days <= 365:
                timespan = "1year"
            else:
                timespan = "2years"
            
            # Hash rate
            url = f"{self.blockchain_api}/charts/hash-rate?timespan={timespan}&format=json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                dates = [datetime.fromtimestamp(p['x']) for p in data.get('values', [])]
                values = [p['y'] for p in data.get('values', [])]
                data_frames.append(pd.DataFrame({'hash_rate': values}, index=dates))
                logger.info("[OK] Fetched hash rate")
            
            # Difficulty
            url = f"{self.blockchain_api}/charts/difficulty?timespan={timespan}&format=json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                dates = [datetime.fromtimestamp(p['x']) for p in data.get('values', [])]
                values = [p['y'] for p in data.get('values', [])]
                data_frames.append(pd.DataFrame({'difficulty': values}, index=dates))
                logger.info("[OK] Fetched difficulty")
            
            # Mining revenue
            url = f"{self.blockchain_api}/charts/miners-revenue?timespan={timespan}&format=json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                dates = [datetime.fromtimestamp(p['x']) for p in data.get('values', [])]
                values = [p['y'] for p in data.get('values', [])]
                data_frames.append(pd.DataFrame({'miner_revenue': values}, index=dates))
                logger.info("[OK] Fetched miner revenue")
            
            if data_frames:
                result = pd.concat(data_frames, axis=1)
                result = result.loc[:, ~result.columns.duplicated()]
                return result
            
        except Exception as e:
            logger.warning(f"Blockchain.com error: {e}")
        
        return pd.DataFrame()
    
    def _fetch_coinmetrics(self, asset: str, days: int, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch from CoinMetrics API"""
        try:
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            
            # Base metrics available in free tier
            metrics_list = [
                'AdrActCnt',  # Active addresses
                'TxCnt',  # Transaction count
                'TxTfrValAdjUSD',  # Adjusted transaction volume
                'CapMrktCurUSD',  # Market cap
                'CapRealUSD',  # Realized cap
                'PriceUSD',  # Price
                'HashRate',  # Hash rate (for PoW)
                'BlkCnt',  # Block count
                'BlkSizeMeanByte',  # Average block size
                'FeeTotUSD',  # Total fees
            ]
            
            url = f"{self.coinmetrics_api}/timeseries/asset-metrics"
            params = {
                'assets': asset,
                'metrics': ','.join(metrics_list),
                'start_time': start_str,
                'end_time': end_str,
                'frequency': '1d'
            }
            
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, params=params, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'data' not in data or not data['data']:
                    logger.warning("No data returned from CoinMetrics")
                    return pd.DataFrame()
                
                # Parse data
                records = []
                for item in data['data']:
                    try:
                        time_str = item['time'].replace('Z', '+00:00')
                        if '.' in time_str and len(time_str.split('.')[1]) > 6:
                            time_str = time_str.split('.')[0] + '+00:00'
                        
                        dt = datetime.fromisoformat(time_str)
                        records.append({
                            'time': dt,
                            'active_addresses': float(item.get('AdrActCnt', 0)),
                            'tx_count': float(item.get('TxCnt', 0)),
                            'tx_volume_usd': float(item.get('TxTfrValAdjUSD', 0)),
                            'market_cap': float(item.get('CapMrktCurUSD', 0)),
                            'realized_cap': float(item.get('CapRealUSD', 0)),
                            'price_usd': float(item.get('PriceUSD', 0)),
                            'hash_rate_cm': float(item.get('HashRate', 0)),
                            'block_count': float(item.get('BlkCnt', 0)),
                            'avg_block_size': float(item.get('BlkSizeMeanByte', 0)),
                            'total_fees_usd': float(item.get('FeeTotUSD', 0)),
                        })
                    except Exception as e:
                        continue
                
                if not records:
                    return pd.DataFrame()
                
                df = pd.DataFrame(records)
                df.set_index('time', inplace=True)
                
                # Calculate derived metrics
                if 'market_cap' in df.columns and 'realized_cap' in df.columns:
                    df['mvrvt_ratio'] = df['market_cap'] / df['realized_cap'].replace(0, np.nan)
                    df['mvrvt_ratio'] = df['mvrvt_ratio'].fillna(1.0)
                
                if 'price_usd' in df.columns:
                    df['sopr_approx'] = df['price_usd'] / df['price_usd'].rolling(window=30, min_periods=1).mean()
                
                # Calculate transaction fees per transaction
                if 'total_fees_usd' in df.columns and 'tx_count' in df.columns:
                    df['fee_per_tx'] = df['total_fees_usd'] / df['tx_count'].replace(0, np.nan)
                
                logger.info(f"[OK] Fetched {len(df)} rows from CoinMetrics")
                return df
            else:
                logger.warning(f"CoinMetrics returned {response.status_code}")
                
        except Exception as e:
            logger.warning(f"CoinMetrics error: {e}")
        
        return pd.DataFrame()
    
    def _fetch_eth_metrics(self, days: int) -> pd.DataFrame:
        """Fetch Ethereum on-chain metrics"""
        logger.info(f"Fetching ETH onchain metrics for {days} days...")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return self._fetch_coinmetrics('eth', days, start_date, end_date)
    
    def _fetch_sol_metrics(self, days: int) -> pd.DataFrame:
        """Fetch Solana on-chain metrics"""
        logger.info(f"Fetching SOL onchain metrics for {days} days...")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return self._fetch_coinmetrics('sol', days, start_date, end_date)
    
    def _fetch_bnb_metrics(self, days: int) -> pd.DataFrame:
        """Fetch Binance Coin on-chain metrics"""
        logger.info(f"Fetching BNB onchain metrics for {days} days...")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Try CoinMetrics for BNB
        return self._fetch_coinmetrics('bnb', days, start_date, end_date)
    
    def _fetch_ada_metrics(self, days: int) -> pd.DataFrame:
        """Fetch Cardano on-chain metrics"""
        logger.info(f"Fetching ADA onchain metrics for {days} days...")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return self._fetch_coinmetrics('ada', days, start_date, end_date)


# Example usage
if __name__ == "__main__":
    fetcher = EnhancedOnChainDataFetcher()
    
    print("\n" + "="*80)
    print("Testing Enhanced Onchain Data Fetcher")
    print("="*80)
    
    for symbol in ['BTC', 'ETH', 'SOL', 'BNB', 'ADA']:
        print(f"\n{symbol}:")
        data = fetcher.fetch_onchain_metrics(symbol, days=30)
        if not data.empty:
            print(f"  [OK] Fetched {len(data)} rows")
            print(f"  Columns: {list(data.columns)}")
        else:
            print("  [FAIL] No data")

