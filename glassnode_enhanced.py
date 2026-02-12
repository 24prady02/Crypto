"""
Enhanced Glassnode API functions to fetch ALL important on-chain metrics
Both LIVE (latest values) and HISTORICAL (time series) data
"""

import requests
import pandas as pd
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional

logger = logging.getLogger(__name__)

# FREE TIER GLASSNODE METRICS (No API key needed - these worked before)
GLASSNODE_FREE_METRICS = {
    # Network Metrics (Free tier)
    'hash_rate': 'mining/hash_rate_mean',
    'active_addresses': 'addresses/active_count',
    'transaction_count': 'transactions/count',
    'exchange_balance': 'distribution/balance_exchanges',
}

# ALL IMPORTANT METRICS (Requires API key/premium subscription)
GLASSNODE_PREMIUM_METRICS = {
    # Miner Metrics
    'miner_outflow': 'transactions/transfers_volume_from_miners_to_exchanges',
    # Exchange Flow Metrics
    'exchange_inflow': 'transactions/transfers_volume_to_exchanges_sum',
    'exchange_outflow': 'transactions/transfers_volume_from_exchanges_sum',
    # Valuation Metrics
    'mvrv': 'indicators/mvrv',
    'sopr': 'indicators/sopr',
    'nupl': 'indicators/net_unrealized_profit_loss',
    'realized_price': 'market/price_realized_usd',
    'realized_cap': 'market/cap_realized_usd',
    # Large Transaction Metrics
    'large_tx_volume': 'transactions/transfers_volume_large',
    'large_tx_count': 'transactions/transfers_count_large',
    # Supply Metrics
    'liquid_supply': 'supply/liquid',
    'illiquid_supply': 'supply/illiquid',
    # HODLer Distribution
    'hodler_1y_2y': 'distribution/balance_1y_2y',
    'hodler_2y_3y': 'distribution/balance_2y_3y',
}

def fetch_glassnode_live(symbol: str = 'BTC', api_key: Optional[str] = None) -> Dict[str, float]:
    """
    Fetch LIVE (latest) values for all important Glassnode metrics
    
    Args:
        symbol: Cryptocurrency symbol (default: 'BTC')
        api_key: Optional Glassnode API key (for premium metrics)
    
    Returns:
        Dictionary with latest values for each metric
    """
    data = {}
    base_url = 'https://api.glassnode.com/v1/metrics'
    base_params = {
        'a': symbol,
        'f': 'JSON',
        'timestamp_format': 'unix'
    }
    
    if api_key:
        base_params['api_key'] = api_key
    
    for key, endpoint in GLASSNODE_METRICS.items():
        try:
            url = f'{base_url}/{endpoint}'
            r = requests.get(url, params=base_params, timeout=10)
            
            if r.status_code == 200:
                json_data = r.json()
                if json_data and len(json_data) > 0:
                    if key == 'exchange_balance' and len(json_data) > 1:
                        # Calculate exchange flows from balance changes
                        current = float(json_data[-1].get('v', 0))
                        previous = float(json_data[-2].get('v', 0))
                        data['exchange_balance'] = current
                        data['exchange_netflow'] = current - previous
                        data['exchange_inflow'] = max(0, current - previous)
                        data['exchange_outflow'] = max(0, previous - current)
                    else:
                        data[key] = float(json_data[-1].get('v', 0))
            elif r.status_code == 401:
                logger.debug(f"Glassnode {key} requires API key")
            elif r.status_code == 403:
                logger.debug(f"Glassnode {key} requires paid subscription")
                
        except Exception as e:
            logger.debug(f"Glassnode live {key} failed: {e}")
    
    if data:
        logger.info(f"✅ Fetched Glassnode LIVE data for {symbol}: {len(data)} metrics")
    
    return data


def fetch_glassnode_historical(symbol: str = 'BTC', days: int = 365, 
                                api_key: Optional[str] = None,
                                interval: str = '24h') -> Dict[str, pd.Series]:
    """
    Fetch HISTORICAL time series data for Glassnode metrics
    Always fetches free tier metrics, optionally fetches premium metrics if API key provided
    
    Args:
        symbol: Cryptocurrency symbol (default: 'BTC')
        days: Number of days of history to fetch (default: 365)
        api_key: Optional Glassnode API key (for premium metrics)
        interval: Data interval ('1h', '24h', '1w' - default: '24h')
    
    Returns:
        Dictionary with pandas Series (time series) for each metric
    """
    historical = {}
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    base_params = {
        'a': symbol,
        'f': 'JSON',
        'timestamp_format': 'unix',
        's': int(start_date.timestamp()),
        'u': int(end_date.timestamp()),
        'i': interval
    }
    
    # Always try FREE tier metrics first
    metrics_to_fetch = GLASSNODE_FREE_METRICS.copy()
    
    # Add premium metrics if API key provided
    if api_key:
        base_params['api_key'] = api_key
        metrics_to_fetch.update(GLASSNODE_PREMIUM_METRICS)
    
    base_url = 'https://api.glassnode.com/v1/metrics'
    
    for key, endpoint in metrics_to_fetch.items():
        try:
            url = f'{base_url}/{endpoint}'
            r = requests.get(url, params=base_params, timeout=15)
            
            if r.status_code == 200:
                json_data = r.json()
                if json_data and len(json_data) > 0:
                    # Convert to pandas Series with datetime index
                    timestamps = [datetime.fromtimestamp(item['t']) for item in json_data]
                    values = [float(item.get('v', 0)) for item in json_data]
                    series = pd.Series(values, index=timestamps, name=key)
                    series = series.sort_index()
                    historical[key] = series
            elif r.status_code == 401:
                logger.debug(f"Glassnode historical {key} requires API key")
            elif r.status_code == 403:
                logger.debug(f"Glassnode historical {key} requires paid subscription")
                
        except Exception as e:
            logger.debug(f"Glassnode historical {key} failed: {e}")
    
    if historical:
        logger.info(f"✅ Fetched Glassnode HISTORICAL data for {symbol}: {len(historical)} metrics ({days} days)")
    
    return historical

