"""
Configuration file for the Advanced Crypto Trading System
Contains all API keys, parameters, and system settings
"""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional
import yaml

@dataclass
class APIConfig:
    """API configuration settings"""
    # Crypto APIs
    coingecko_api_key: Optional[str] = None
    cryptoquant_api_key: Optional[str] = None
    glassnode_api_key: Optional[str] = None
    
    # Traditional Finance APIs
    fred_api_key: Optional[str] = None
    alpha_vantage_api_key: Optional[str] = None
    quandl_api_key: Optional[str] = None
    
    # Social Media APIs
    twitter_bearer_token: Optional[str] = None
    reddit_client_id: Optional[str] = None
    reddit_client_secret: Optional[str] = None
    
    # Exchange APIs (for live trading)
    binance_api_key: Optional[str] = None
    binance_secret_key: Optional[str] = None
    coinbase_api_key: Optional[str] = None
    coinbase_secret_key: Optional[str] = None

@dataclass
class CausalConfig:
    """Causal analysis configuration"""
    # Causal discovery parameters
    significance_level: float = 0.01
    max_lag: int = 5
    min_causal_strength: float = 0.1
    
    # Variables for causal analysis
    macro_variables: List[str] = None
    crypto_variables: List[str] = None
    sentiment_variables: List[str] = None
    technical_variables: List[str] = None
    
    def __post_init__(self):
        if self.macro_variables is None:
            self.macro_variables = [
                'fed_funds_rate', 'dxy', 'vix', 'treasury_10y',
                'm2_money_supply', 'gold_price', 'sp500'
            ]
        
        if self.crypto_variables is None:
            self.crypto_variables = [
                'btc_price', 'btc_volume', 'btc_market_cap', 'btc_dominance',
                'total_market_cap', 'exchange_inflows', 'exchange_outflows',
                'miner_revenue', 'active_addresses', 'transaction_volume',
                'hash_rate', 'network_difficulty', 'exchange_reserves'
            ]
        
        if self.sentiment_variables is None:
            self.sentiment_variables = [
                'fear_greed_index', 'social_sentiment', 'put_call_ratio',
                'funding_rate', 'open_interest', 'long_short_ratio'
            ]
        
        if self.technical_variables is None:
            self.technical_variables = [
                'rsi_14', 'macd', 'bollinger_position', 'volume_profile',
                'moving_avg_20', 'moving_avg_50', 'moving_avg_200'
            ]

@dataclass
class LSTMConfig:
    """LSTM model configuration"""
    # Model parameters
    short_term_lookback: int = 168  # 1 week of hourly data
    medium_term_lookback: int = 168  # 4 weeks of 4-hour data
    long_term_lookback: int = 90   # 3 months of daily data
    
    # LSTM architecture
    short_term_lstm_units: List[int] = None
    medium_term_lstm_units: List[int] = None
    long_term_lstm_units: List[int] = None
    
    # Training parameters
    batch_size: int = 32
    epochs: int = 100
    learning_rate: float = 0.001
    dropout_rate: float = 0.2
    
    def __post_init__(self):
        if self.short_term_lstm_units is None:
            self.short_term_lstm_units = [64, 64]
        if self.medium_term_lstm_units is None:
            self.medium_term_lstm_units = [128, 128, 128]
        if self.long_term_lstm_units is None:
            self.long_term_lstm_units = [256, 256, 256, 256]

@dataclass
class TradingConfig:
    """Trading system configuration"""
    # Risk management
    max_position_size: float = 0.1  # 10% of portfolio
    stop_loss_pct: float = 0.02     # 2% stop loss
    take_profit_pct: float = 0.06   # 6% take profit
    
    # Kelly criterion parameters
    kelly_fraction: float = 0.25    # 25% of Kelly
    min_confidence: float = 0.6     # Minimum confidence for trade
    
    # Position sizing
    base_position_size: float = 0.05
    max_leverage: float = 3.0
    
    # Trading hours
    trading_hours: Dict[str, str] = None
    
    def __post_init__(self):
        if self.trading_hours is None:
            self.trading_hours = {
                'start': '00:00',
                'end': '23:59',
                'timezone': 'UTC'
            }

@dataclass
class PortfolioConfig:
    """Portfolio optimization configuration"""
    # Portfolio parameters
    target_return: float = 0.15     # 15% annual return
    max_volatility: float = 0.25    # 25% max volatility
    rebalance_frequency: str = 'weekly'
    
    # Risk parity
    risk_budget: Dict[str, float] = None
    
    # Black-Litterman parameters
    tau: float = 0.05
    risk_aversion: float = 3.0
    
    def __post_init__(self):
        if self.risk_budget is None:
            self.risk_budget = {
                'btc': 0.4,
                'eth': 0.3,
                'altcoins': 0.2,
                'stablecoins': 0.1
            }

@dataclass
class PortfolioStrategyConfig:
    """Portfolio strategy configuration for optimization"""
    strategy_type: str = "risk_parity"
    asset_type: str = "cryptocurrency"
    investment_objective: str = "balanced"
    risk_tolerance: Optional[str] = None
    max_drawdown_target: Optional[float] = None
    target_volatility: Optional[float] = None
    rebalancing_frequency: Optional[str] = None

class OptimizationError(Exception):
    """Portfolio optimization error"""
    pass

class Config:
    """Main configuration class"""
    
    def __init__(self, config_file: str = 'config.yaml'):
        self.api = APIConfig()
        self.causal = CausalConfig()
        self.lstm = LSTMConfig()
        self.trading = TradingConfig()
        self.portfolio = PortfolioConfig()
        
        # Load from environment variables
        self._load_from_env()
        
        # Load from config file if exists
        if os.path.exists(config_file):
            self._load_from_file(config_file)
    
    def _load_from_env(self):
        """Load configuration from environment variables"""
        self.api.coingecko_api_key = os.getenv('COINGECKO_API_KEY')
        self.api.cryptoquant_api_key = os.getenv('CRYPTOQUANT_API_KEY')
        self.api.glassnode_api_key = os.getenv('GLASSNODE_API_KEY')
        self.api.fred_api_key = os.getenv('FRED_API_KEY')
        self.api.alpha_vantage_api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        self.api.quandl_api_key = os.getenv('QUANDL_API_KEY')
        self.api.twitter_bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
        self.api.reddit_client_id = os.getenv('REDDIT_CLIENT_ID')
        self.api.reddit_client_secret = os.getenv('REDDIT_CLIENT_SECRET')
        self.api.binance_api_key = os.getenv('BINANCE_API_KEY')
        self.api.binance_secret_key = os.getenv('BINANCE_SECRET_KEY')
        self.api.coinbase_api_key = os.getenv('COINBASE_API_KEY')
        self.api.coinbase_secret_key = os.getenv('COINBASE_SECRET_KEY')
    
    def _load_from_file(self, config_file: str):
        """Load configuration from YAML file"""
        try:
            with open(config_file, 'r') as f:
                config_data = yaml.safe_load(f)
            
            # Update API keys
            if 'api' in config_data:
                for key, value in config_data['api'].items():
                    if hasattr(self.api, key):
                        setattr(self.api, key, value)
            
            # Update other configurations
            for section in ['causal', 'lstm', 'trading', 'portfolio']:
                if section in config_data:
                    for key, value in config_data[section].items():
                        if hasattr(getattr(self, section), key):
                            setattr(getattr(self, section), key, value)
        
        except Exception as e:
            print(f"Warning: Could not load config file {config_file}: {e}")
    
    def save_to_file(self, config_file: str = 'config.yaml'):
        """Save current configuration to YAML file"""
        config_data = {
            'api': {
                'coingecko_api_key': self.api.coingecko_api_key,
                'cryptoquant_api_key': self.api.cryptoquant_api_key,
                'glassnode_api_key': self.api.glassnode_api_key,
                'fred_api_key': self.api.fred_api_key,
                'alpha_vantage_api_key': self.api.alpha_vantage_api_key,
                'quandl_api_key': self.api.quandl_api_key,
                'twitter_bearer_token': self.api.twitter_bearer_token,
                'reddit_client_id': self.api.reddit_client_id,
                'reddit_client_secret': self.api.reddit_client_secret,
                'binance_api_key': self.api.binance_api_key,
                'binance_secret_key': self.api.binance_secret_key,
                'coinbase_api_key': self.api.coinbase_api_key,
                'coinbase_secret_key': self.api.coinbase_secret_key,
            },
            'causal': {
                'significance_level': self.causal.significance_level,
                'max_lag': self.causal.max_lag,
                'min_causal_strength': self.causal.min_causal_strength,
                'macro_variables': self.causal.macro_variables,
                'crypto_variables': self.causal.crypto_variables,
                'sentiment_variables': self.causal.sentiment_variables,
                'technical_variables': self.causal.technical_variables,
            },
            'lstm': {
                'short_term_lookback': self.lstm.short_term_lookback,
                'medium_term_lookback': self.lstm.medium_term_lookback,
                'long_term_lookback': self.lstm.long_term_lookback,
                'short_term_lstm_units': self.lstm.short_term_lstm_units,
                'medium_term_lstm_units': self.lstm.medium_term_lstm_units,
                'long_term_lstm_units': self.lstm.long_term_lstm_units,
                'batch_size': self.lstm.batch_size,
                'epochs': self.lstm.epochs,
                'learning_rate': self.lstm.learning_rate,
                'dropout_rate': self.lstm.dropout_rate,
            },
            'trading': {
                'max_position_size': self.trading.max_position_size,
                'stop_loss_pct': self.trading.stop_loss_pct,
                'take_profit_pct': self.trading.take_profit_pct,
                'kelly_fraction': self.trading.kelly_fraction,
                'min_confidence': self.trading.min_confidence,
                'base_position_size': self.trading.base_position_size,
                'max_leverage': self.trading.max_leverage,
                'trading_hours': self.trading.trading_hours,
            },
            'portfolio': {
                'target_return': self.portfolio.target_return,
                'max_volatility': self.portfolio.max_volatility,
                'rebalance_frequency': self.portfolio.rebalance_frequency,
                'risk_budget': self.portfolio.risk_budget,
                'tau': self.portfolio.tau,
                'risk_aversion': self.portfolio.risk_aversion,
            }
        }
        
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f, default_flow_style=False)

# Global config instance
config = Config()

# Data collection intervals
DATA_INTERVALS = {
    '1min': '1m',
    '5min': '5m',
    '15min': '15m',
    '1hour': '1h',
    '4hour': '4h',
    '1day': '1d'
}

# Supported cryptocurrencies
SUPPORTED_CRYPTOS = [
    'bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana',
    'polkadot', 'dogecoin', 'avalanche-2', 'chainlink', 'polygon'
]

# Supported exchanges
SUPPORTED_EXCHANGES = [
    'binance', 'coinbase', 'kraken', 'bitfinex', 'huobi'
]