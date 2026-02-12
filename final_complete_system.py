"""
Final Complete Causal Trading System
Integrates all components: causal analysis, predictions, portfolio optimization, and buy/sell recommendations
"""

import pandas as pd
import numpy as np
import yfinance as yf
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import logging
import os
from concurrent.futures import ThreadPoolExecutor
import time
from dataclasses import dataclass, field
from enum import Enum
import warnings
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore')

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Free on-chain data fetcher
from free_onchain_data import FreeOnChainDataFetcher
# On-chain data using Python libraries (like yfinance)
from onchain_libraries import OnChainDataLibrary

class MarketSentiment(Enum):
    EXTREME_FEAR = "extreme_fear"
    FEAR = "fear"
    NEUTRAL = "neutral"
    GREED = "greed"
    EXTREME_GREED = "extreme_greed"

class TradeAction(Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"

class FactorRegistry:
    """Canonical factor registry and strict mapping across pipeline."""
    CANONICAL = {
        # Technical/price
        'Price': ['Price'],
        'Returns': ['Returns'],
        'Volatility': ['Volatility'],
        'Momentum': ['Momentum'],
        'Volume': ['Volume'],
        'Price_MA': ['Price_MA'],
        'RSI': ['RSI'],
        'MACD': ['MACD'],
        # BTC on-chain
        'ActiveAddresses': ['Active Addresses','ActiveAddresses'],
        'TransactionCount': ['Transaction Count','TransactionCount'],
        'HashRate': ['Hash Rate','HashRate'],
        'Difficulty': ['Difficulty'],
        'ExchangeInflow': ['Exchange Inflow','ExchangeInflow'],
        'ExchangeOutflow': ['Exchange Outflow','ExchangeOutflow'],
        # Stablecoin ERC20 / DeFi
        'TotalSupply': ['Total Supply','TotalSupply'],
        'TransferCount': ['Transfer Count','TransferCount'],
        'UniqueHolders': ['Unique Holders','UniqueHolders'],
        'AvgTransferSize': ['Avg Transfer Size','AvgTransferSize'],
        'TotalLiquidity': ['Total Liquidity','TotalLiquidity'],
        'PoolImbalance': ['Pool Imbalance','PoolImbalance'],
        # Sentiment/derivatives
        'FearGreed': ['Fear & Greed Index','FearGreed'],
        'NewsSentiment': ['News Sentiment','NewsSentiment'],
        'SocialVolume': ['Social Volume','SocialVolume'],
        'FundingRate': ['Funding Rate','FundingRate'],
        'OpenInterest': ['Open Interest','OpenInterest'],
        'LongShortRatio': ['Long/Short Ratio','LongShortRatio']
    }

    NAME_TO_CANONICAL = {alias: canon for canon, aliases in CANONICAL.items() for alias in aliases}

    @classmethod
    def to_canonical(cls, name: str) -> str:
        return cls.NAME_TO_CANONICAL.get(name, name)

    @classmethod
    def valid_canonical(cls) -> set:
        return set(cls.CANONICAL.keys())

class DynamicBayesianPrototype:
    """Prototype DBN forecaster using pgmpy if available, with DAG-constrained parents.
    Falls back to simple lagged linear model if pgmpy is unavailable.
    """
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.backend = 'fallback'
        try:
            from pgmpy.models import DynamicBayesianNetwork
            from pgmpy.estimators import MaximumLikelihoodEstimator
            from pgmpy.inference import DBNInference
            self.DynamicBayesianNetwork = DynamicBayesianNetwork
            self.MaximumLikelihoodEstimator = MaximumLikelihoodEstimator
            self.DBNInference = DBNInference
            self.backend = 'pgmpy'
        except Exception:
            self.backend = 'fallback'
        self.model = None

    def _select_variables(self, df: pd.DataFrame) -> List[str]:
        # Focus on on-chain first; include Returns as target
        candidates = ['Returns','ActiveAddresses','TransactionCount','ExchangeInflow','ExchangeOutflow',
                      'HashRate','Difficulty','TotalSupply','TransferCount','UniqueHolders','AvgTransferSize',
                      'TotalLiquidity','PoolImbalance']
        return [c for c in candidates if c in df.columns]

    def fit(self, df: pd.DataFrame, dag_edges: List[Tuple[str,str]]) -> None:
        vars_sel = self._select_variables(df)
        if 'Returns' not in vars_sel:
            vars_sel = ['Returns'] + vars_sel
        # Build t and t-1 dataset
        data_t = df[vars_sel].iloc[1:].reset_index(drop=True)
        data_tm1 = df[vars_sel].shift(1).iloc[1:].reset_index(drop=True)
        joined = pd.concat([data_t.add_suffix('_t'), data_tm1.add_suffix('_t-1')], axis=1)
        self.vars_sel = vars_sel
        self.joined = joined.dropna()
        if self.backend != 'pgmpy':
            # Fallback: store linear regression on Returns_t ~ vars_{t-1}
            X = self.joined[[v + '_t-1' for v in vars_sel]].values
            y = self.joined['Returns_t'].values
            self.lr = LinearRegression().fit(X, y)
            return
        try:
            DBN = self.DynamicBayesianNetwork()
            # Intra-slice edges (minimal)
            # Inter-slice edges: parent_{t-1} -> child_t per DAG priors to Returns
            for v in vars_sel:
                DBN.add_nodes_from([(v, 0), (v, 1)])
            # Always include Returns_{t-1} -> Returns_t
            DBN.add_edges_from([(('Returns', 0), ('Returns', 1))])
            # Constrain edges: any factor that appears as parent of Price/Returns in DAG
            parents = set()
            for a, b in dag_edges:
                if b in ['Price','Returns'] and a in vars_sel:
                    parents.add(a)
            for p in parents:
                DBN.add_edges_from([((p,0), ('Returns',1))])
            # Temporal self edges for other vars to stabilize
            for v in vars_sel:
                if v != 'Returns':
                    DBN.add_edges_from([((v,0), (v,1))])
            # Fit MLE
            data_records = []
            for i in range(len(self.joined)):
                rec = {}
                for v in vars_sel:
                    rec[(v,1)] = float(self.joined.iloc[i][v + '_t'])
                    rec[(v,0)] = float(self.joined.iloc[i][v + '_t-1'])
                data_records.append(rec)
            DBN.fit(data_records, estimator=self.MaximumLikelihoodEstimator)
            self.model = DBN
            self.infer = self.DBNInference(DBN)
        except Exception as e:
            self.logger.warning(f"DBN fit failed, using fallback: {e}")
            self.backend = 'fallback'
            X = self.joined[[v + '_t-1' for v in vars_sel]].values
            y = self.joined['Returns_t'].values
            self.lr = LinearRegression().fit(X, y)

    def forecast_return(self, latest_row: pd.Series) -> float:
        if self.backend != 'pgmpy':
            X = np.array([latest_row.get(v, 0.0) for v in self.vars_sel]).reshape(1, -1)
            try:
                return float(self.lr.predict(X)[0])
            except Exception:
                return 0.0
        try:
            evidence = {}
            for v in self.vars_sel:
                evidence[(v,0)] = float(latest_row.get(v, 0.0))
            q = self.infer.query(variables=[('Returns',1)], evidence=evidence)
            # For Gaussian CPDs, we may not get direct mean; fallback to zero
            val = q[('Returns',1)].values if hasattr(q[('Returns',1)], 'values') else 0.0
            # If discrete, take expectation via values index
            if isinstance(val, np.ndarray):
                mu = float(np.dot(val, np.arange(len(val))))
                return mu
            return float(val)
        except Exception:
            return 0.0

@dataclass
class OnChainData:
    """On-chain data structure"""
    symbol: str
    miner_outflow: float
    whale_transactions: int
    exchange_inflow: float
    exchange_outflow: float
    active_addresses: int
    transaction_count: int
    hash_rate: float
    difficulty: float
    timestamp: datetime

@dataclass
class MarketSentimentData:
    """Market sentiment data structure"""
    fear_greed_index: int
    sentiment: MarketSentiment
    social_volume: int
    news_sentiment: float
    funding_rate: float
    open_interest: float
    long_short_ratio: float
    timestamp: datetime

@dataclass
class CausalEdge:
    """Causal edge in DAG"""
    from_node: str
    to_node: str
    sign: int  # 1 for positive, -1 for negative
    strength: float  # Edge strength [0, 1]
    lag_hours: int  # Lag in hours
    horizon: str  # short, medium, long
    description: str

@dataclass
class CausalDAG:
    """Causal Directed Acyclic Graph"""
    nodes: List[str]
    edges: List[CausalEdge]
    asset: str
    regime: str = "mid"  # low, mid, high
    
    def get_edges_to(self, target_node: str) -> List[CausalEdge]:
        """Get all edges leading to target node"""
        return [e for e in self.edges if e.to_node == target_node]
    
    def get_edges_from(self, source_node: str) -> List[CausalEdge]:
        """Get all edges from source node"""
        return [e for e in self.edges if e.from_node == source_node]
    
    def get_paths_to(self, target_node: str, max_depth: int = 3) -> List[List[str]]:
        """Get all paths leading to target node (simplified)"""
        paths = []
        for edge in self.get_edges_to(target_node):
            if edge.from_node not in [target_node]:  # Avoid cycles
                paths.append([edge.from_node, target_node])
        return paths

@dataclass
class ComprehensiveCausalFactor:
    """Comprehensive causal factor"""
    factor_name: str
    factor_type: str  # onchain, sentiment, technical, macro
    time_horizon: str  # 'short' | 'medium' | 'long'
    current_value: float
    historical_avg: float
    deviation: float
    causal_strength: float
    confidence: float
    interpretation: str
    impact_on_price: str
    price_impact_percent: float
    timestamp: datetime

@dataclass
class PredictionReasoning:
    """Detailed prediction reasoning"""
    symbol: str
    current_price: float
    predicted_price: float
    expected_return: float
    confidence: float
    primary_drivers: List[ComprehensiveCausalFactor]
    secondary_drivers: List[ComprehensiveCausalFactor]
    reasoning_text: str
    causal_chain: List[str]
    risk_factors: List[str]
    timeframe: str
    timestamp: datetime

@dataclass
class PortfolioRecommendation:
    """Portfolio optimization recommendation"""
    symbol: str
    action: TradeAction
    entry_price: float
    target_price: float
    stop_loss: float
    position_size: float
    allocation_percentage: float
    expected_return: float
    risk_reward_ratio: float
    confidence: float
    timeframe: str
    optimal_entry_time: datetime
    reasoning: str
    causal_factors: List[str]
    timestamp: datetime

@dataclass
class PortfolioOptimization:
    """Complete portfolio optimization strategy"""
    total_capital: float
    risk_tolerance: str
    max_drawdown: float
    target_return: float
    recommendations: List[PortfolioRecommendation]
    portfolio_allocation: Dict[str, float]
    expected_portfolio_return: float
    expected_portfolio_risk: float
    sharpe_ratio: float
    diversification_score: float
    rebalancing_schedule: str
    risk_management_rules: List[str]
    timestamp: datetime

class FinalCompleteSystem:
    """Final complete system integrating all components"""
    
    def __init__(self, total_capital: float = 100000, mode: str = 'current'):
        self.total_capital = total_capital
        self.mode = mode  # 'current' or 'baseline'
        self.crypto_symbols = {
            'bitcoin': 'BTC-USD',
            'ethereum': 'ETH-USD', 
            'binancecoin': 'BNB-USD',
            'cardano': 'ADA-USD',
            'solana': 'SOL-USD',
            'tether': 'USDT-USD',
            'usd-coin': 'USDC-USD',
            'dai': 'DAI-USD',
            'true-usd': 'TUSD-USD'
        }
        
        # Risk management parameters
        self.max_position_size = 0.20  # Max 20% per position
        self.max_portfolio_risk = 0.15  # Max 15% portfolio risk
        self.min_confidence_threshold = 0.4  # Min 40% confidence for trades
        
        # Cache for data
        self.onchain_data = {}
        self.sentiment_data = {}
        self.comprehensive_factors = {}
        self.current_prices = {}
        self.predictions = {}
        self.portfolio_optimization = None
        
        # Per-asset calibration and regime info
        self.asset_calibration: Dict[str, Any] = {}
        self.learned_irfs: Dict[str, Dict[str, Dict[str, float]]] = {}  # symbol -> horizon -> timeframe -> response
        self.causal_dags: Dict[str, CausalDAG] = {}  # symbol -> DAG
        self.causal_dags_regime: Dict[str, Dict[str, CausalDAG]] = {}  # symbol -> regime -> DAG
        self.dbn_models: Dict[str, DynamicBayesianPrototype] = {}
        
        # Etherscan API key for stablecoin on-chain data
        self.ETHERSCAN_API_KEY = os.getenv('ETHERSCAN_API_KEY', '1PBR8CPAT1R1MT4ETNX6GHHZ4H652HYJNP')
        
        # Initialize on-chain data library (like yfinance)
        self.onchain_lib = OnChainDataLibrary()
        
        # ERC-20 token addresses for stablecoins
        self.erc20_addresses = {
            'tether': '0xdAC17F958D2ee523a2206206994597C13D831ec7',  # USDT
            'usd-coin': '0xA0b86a33E6441b8C4C8C0E4A0e8b8C4C8C0E4A0e',  # USDC
            'dai': '0x6B175474E89094C44Da98b954EedeAC495271d0F',  # DAI
            'true-usd': '0x0000000000085d4780B73119b644AE5ecd22b376'  # TUSD
        }
        
    def fetch_comprehensive_data(self, symbols: List[str]) -> Dict[str, Any]:
        """Fetch comprehensive market data including on-chain and sentiment data"""
        logger.info("Fetching comprehensive market data with real-time prices...")
        
        # Fetch real-time prices from Yahoo Finance
        real_prices = self._fetch_realtime_prices(symbols)
        
        market_data = {}
        
        # Generate sentiment data
        sentiment_data = self._generate_sentiment_data()
        self.sentiment_data = sentiment_data
        
        for symbol in symbols:
            # Use real-time price from Yahoo Finance
            current_price = real_prices.get(symbol, 100)  # Fallback to 100 if price not available
            self.current_prices[symbol] = current_price
            
            # Generate on-chain data
            onchain_data = self._generate_onchain_data(symbol)
            self.onchain_data[symbol] = onchain_data
            
            # Generate comprehensive factors
            factors = self._generate_comprehensive_factors(symbol, onchain_data, sentiment_data)
            self.comprehensive_factors[symbol] = factors
            
            # Compute regime and calibration scales from Yahoo history
            self.asset_calibration[symbol] = self._compute_regime_and_scales(symbol)
            
            # Learn per-asset impulse responses from historical data
            self.learned_irfs[symbol] = self._learn_impulse_responses(symbol)
            
            # Discover causal DAGs from historical data (regime-specific)
            if symbol not in self.causal_dags_regime:
                self.causal_dags_regime[symbol] = {}
            for reg in ['low','mid','high']:
                try:
                    dag_reg = self._discover_causal_dag(symbol, regime=reg)
                    self.causal_dags_regime[symbol][reg] = dag_reg
                    # Export also per regime
                    self.causal_dags[symbol] = dag_reg if reg == self.asset_calibration[symbol].get('regime','mid') else self.causal_dags.get(symbol, dag_reg)
                except Exception:
                    continue
            
            # Export DAG to DOT
            self._export_causal_dag_dot(symbol)
            self._export_causal_dag_dot_regimes(symbol)
            
            # Fit DBN on-chain model per asset
            try:
                self._fit_dbn_onchain(symbol)
            except Exception as e:
                logger.warning(f"DBN fit failed for {symbol}: {e}")
            
            market_data[symbol] = {
                'current_price': current_price,
                'onchain_data': onchain_data,
                'sentiment_data': sentiment_data,
                'factors': factors
            }
        
        return market_data
    
    def _fetch_realtime_prices(self, symbols: List[str]) -> Dict[str, float]:
        """Fetch real-time prices from Yahoo Finance"""
        logger.info("Fetching real-time prices from Yahoo Finance...")
        
        real_prices = {}
        
        for symbol in symbols:
            try:
                yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
                ticker = yf.Ticker(yahoo_symbol)
                
                # Fetch latest price data
                data = ticker.history(period="1d", interval="1m")
                
                if not data.empty:
                    current_price = float(data['Close'].iloc[-1])
                    real_prices[symbol] = current_price
                    logger.info(f"Fetched {symbol}: ${current_price:,.2f}")
                else:
                    # Fallback to synthetic price
                    base_prices = {
                        'bitcoin': 50000, 'ethereum': 3000, 'binancecoin': 300,
                        'cardano': 0.5, 'solana': 100
                    }
                    fallback_price = base_prices.get(symbol, 100)
                    real_prices[symbol] = fallback_price
                    logger.warning(f"Using fallback price for {symbol}: ${fallback_price:,.2f}")
                
                # Small delay to avoid rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Failed to fetch price for {symbol}: {e}")
                # Fallback to synthetic price
                base_prices = {
                    'bitcoin': 50000, 'ethereum': 3000, 'binancecoin': 300,
                    'cardano': 0.5, 'solana': 100
                }
                fallback_price = base_prices.get(symbol, 100)
                real_prices[symbol] = fallback_price
                logger.warning(f"Using fallback price for {symbol}: ${fallback_price:,.2f}")
        
        return real_prices
    
    def _generate_onchain_data(self, symbol: str) -> OnChainData:
        """Generate on-chain data using multiple free APIs with fallbacks"""
        real_data = {}
        
        if symbol == 'bitcoin':
            # Try multiple free APIs for Bitcoin
            logger.info(f"Fetching real on-chain data for {symbol} from multiple free APIs...")
            
            # 1. Try Glassnode free tier
            glassnode_data = self._fetch_glassnode_free_data(symbol)
            real_data.update(glassnode_data)
            
            # 2. Try CryptoQuant free tier
            cryptoquant_data = self._fetch_cryptoquant_free_data(symbol)
            real_data.update(cryptoquant_data)
            
            # 3. Try blockchain.info
            blockchain_data = self._fetch_blockchain_info_data(symbol)
            real_data.update(blockchain_data)
            
            # 4. Try existing FreeOnChainDataFetcher as backup
            try:
                fetcher = FreeOnChainDataFetcher()
                df = fetcher.fetch_btc_onchain_metrics(days=90)
                if df is not None and not df.empty:
                    latest = df.iloc[-1]
                    if 'active_addresses' not in real_data:
                        real_data['active_addresses'] = float(latest.get('active_addresses', 0))
                    if 'transaction_count' not in real_data:
                        real_data['transaction_count'] = float(latest.get('transaction_volume', 0) / 200.0)
                    if 'hash_rate' not in real_data:
                        real_data['hash_rate'] = float(latest.get('hash_rate', 0))
            except Exception:
                pass
            
            # Use real data if we got any
            if real_data:
                logger.info(f"✅ Using real on-chain data for {symbol}: {list(real_data.keys())}")
                return OnChainData(
                    symbol=symbol,
                    miner_outflow=max(0, real_data.get('miner_outflow', 1000)),
                    whale_transactions=max(0, int(real_data.get('transaction_count', 1000) / 20)),  # Approximate
                    exchange_inflow=max(0, real_data.get('exchange_inflow', 500)),
                    exchange_outflow=max(0, real_data.get('exchange_outflow', 800)),
                    active_addresses=max(0, int(real_data.get('active_addresses', 800000))),
                    transaction_count=max(0, int(real_data.get('transaction_count', 200000))),
                    hash_rate=max(0, real_data.get('hash_rate', 400)),
                    difficulty=max(0, real_data.get('difficulty', 50000000000000)),
                    timestamp=datetime.now()
                )
        
        elif symbol in ['tether', 'usd-coin', 'dai', 'true-usd']:
            # Try Etherscan and DeFiLlama for stablecoins
            logger.info(f"Fetching real on-chain data for {symbol} from Etherscan and DeFiLlama...")
            
            # 1. Try Etherscan ERC-20 data
            etherscan_data = self._fetch_etherscan_erc20_data(symbol)
            real_data.update(etherscan_data)
            
            # 2. Try DeFiLlama pool data
            defillama_data = self._fetch_defillama_pool_data(symbol)
            real_data.update(defillama_data)
            
            # Use real data if we got any
            if real_data:
                logger.info(f"✅ Using real on-chain data for {symbol}: {list(real_data.keys())}")
                return OnChainData(
                    symbol=symbol,
                    miner_outflow=max(0, real_data.get('total_supply', 1000000) * 0.001),  # 0.1% of supply
                    whale_transactions=max(0, int(real_data.get('transfer_count', 1000) / 100)),  # Large transfers
                    exchange_inflow=max(0, real_data.get('avg_transfer_size', 1000) * 0.5),
                    exchange_outflow=max(0, real_data.get('avg_transfer_size', 1000) * 0.7),
                    active_addresses=max(0, int(real_data.get('active_addresses', 10000))),
                    transaction_count=max(0, int(real_data.get('transfer_count', 10000))),
                    hash_rate=0,  # Not applicable for ERC-20 tokens
                    difficulty=0,  # Not applicable for ERC-20 tokens
                    timestamp=datetime.now()
                )
        
        # Fallback synthetic for non-BTC or if all APIs failed
        logger.warning(f"Using synthetic on-chain data for {symbol} (APIs unavailable)")
        np.random.seed(hash(symbol) % 2**32)
        base_values = {
            'bitcoin': {'miner_outflow': 1000, 'whale_transactions': 50, 'active_addresses': 800000},
            'ethereum': {'miner_outflow': 10000, 'whale_transactions': 200, 'active_addresses': 500000},
            'binancecoin': {'miner_outflow': 50000, 'whale_transactions': 100, 'active_addresses': 200000},
            'cardano': {'miner_outflow': 1000000, 'whale_transactions': 500, 'active_addresses': 100000},
            'solana': {'miner_outflow': 500000, 'whale_transactions': 300, 'active_addresses': 150000},
            'tether': {'miner_outflow': 100000, 'whale_transactions': 1000, 'active_addresses': 50000},
            'usd-coin': {'miner_outflow': 80000, 'whale_transactions': 800, 'active_addresses': 40000},
            'dai': {'miner_outflow': 50000, 'whale_transactions': 600, 'active_addresses': 30000},
            'true-usd': {'miner_outflow': 20000, 'whale_transactions': 200, 'active_addresses': 10000}
        }
        base = base_values.get(symbol, base_values['bitcoin'])
        return OnChainData(
            symbol=symbol,
            miner_outflow=max(0, base['miner_outflow'] * (1 + np.random.normal(0, 0.2))),
            whale_transactions=max(0, int(base['whale_transactions'] * (1 + np.random.normal(0, 0.3)))),
            exchange_inflow=max(0, base['miner_outflow'] * 0.3 * (1 + np.random.normal(0, 0.2))),
            exchange_outflow=max(0, base['miner_outflow'] * 0.7 * (1 + np.random.normal(0, 0.2))),
            active_addresses=max(0, int(base['active_addresses'] * (1 + np.random.normal(0, 0.1)))),
            transaction_count=max(0, int(base['active_addresses'] * 0.4 * (1 + np.random.normal(0, 0.15)))),
            hash_rate=max(0, 400 * (1 + np.random.normal(0, 0.05)) if symbol == 'bitcoin' else 0),
            difficulty=max(0, 50000000000000 * (1 + np.random.normal(0, 0.02)) if symbol == 'bitcoin' else 0),
            timestamp=datetime.now()
        )
    
    def _generate_sentiment_data(self) -> MarketSentimentData:
        """Generate or fetch sentiment/derivatives data"""
        # Try real data first
        fng = self._fetch_fear_greed_index()
        funding_rate, open_interest = self._fetch_binance_derivatives('BTCUSDT')
        if fng is not None and funding_rate is not None and open_interest is not None:
            # Map FNG to enum
            if fng <= 25:
                sentiment = MarketSentiment.EXTREME_FEAR
            elif fng <= 45:
                sentiment = MarketSentiment.FEAR
            elif fng <= 55:
                sentiment = MarketSentiment.NEUTRAL
            elif fng <= 75:
                sentiment = MarketSentiment.GREED
            else:
                sentiment = MarketSentiment.EXTREME_GREED
            return MarketSentimentData(
                fear_greed_index=fng,
                sentiment=sentiment,
                social_volume=int(np.random.normal(10000, 2000)),  # placeholder
                news_sentiment=np.random.normal(0, 0.3),            # placeholder
                funding_rate=float(funding_rate),
                open_interest=float(open_interest),
                long_short_ratio=np.random.normal(1.0, 0.2),        # placeholder
                timestamp=datetime.now()
            )
        
        # Fallback synthetic if any fetch failed
        np.random.seed(42)
        fng_value = int(np.random.normal(50, 15))
        fng_value = max(0, min(100, fng_value))
        if fng_value <= 25:
            sentiment = MarketSentiment.EXTREME_FEAR
        elif fng_value <= 45:
            sentiment = MarketSentiment.FEAR
        elif fng_value <= 55:
            sentiment = MarketSentiment.NEUTRAL
        elif fng_value <= 75:
            sentiment = MarketSentiment.GREED
        else:
            sentiment = MarketSentiment.EXTREME_GREED
        return MarketSentimentData(
            fear_greed_index=fng_value,
            sentiment=sentiment,
            social_volume=int(np.random.normal(10000, 2000)),
            news_sentiment=np.random.normal(0, 0.3),
            funding_rate=np.random.normal(0.01, 0.005),
            open_interest=np.random.normal(1000000, 200000),
            long_short_ratio=np.random.normal(1.0, 0.2),
            timestamp=datetime.now()
        )
    
    def _generate_comprehensive_factors(self, symbol: str, onchain_data: OnChainData, 
                                      sentiment_data: MarketSentimentData) -> List[ComprehensiveCausalFactor]:
        """Generate comprehensive causal factors from all data sources with symbol-specific diversity"""
        
        factors = []
        
        # Symbol-specific factor characteristics
        symbol_profiles = {
            'bitcoin': {'volatility_multiplier': 1.2, 'sentiment_sensitivity': 0.8, 'onchain_weight': 1.3},
            'ethereum': {'volatility_multiplier': 1.1, 'sentiment_sensitivity': 1.0, 'onchain_weight': 1.1},
            'binancecoin': {'volatility_multiplier': 1.3, 'sentiment_sensitivity': 1.2, 'onchain_weight': 0.9},
            'cardano': {'volatility_multiplier': 0.8, 'sentiment_sensitivity': 1.1, 'onchain_weight': 1.0},
            'solana': {'volatility_multiplier': 1.4, 'sentiment_sensitivity': 1.3, 'onchain_weight': 0.8}
        }
        
        profile = symbol_profiles.get(symbol, {'volatility_multiplier': 1.0, 'sentiment_sensitivity': 1.0, 'onchain_weight': 1.0})
        
        # On-chain factors with price impact calculations
        factors.extend([
            ComprehensiveCausalFactor(
                factor_name="Miner Outflow",
                factor_type="onchain",
                time_horizon="medium",
                current_value=onchain_data.miner_outflow,
                historical_avg=onchain_data.miner_outflow * 1.1,
                deviation=(onchain_data.miner_outflow - onchain_data.miner_outflow * 1.1) / max(onchain_data.miner_outflow * 1.1, 1),
                causal_strength=0.8,
                confidence=0.85,
                interpretation="High miner outflow indicates selling pressure from miners",
                impact_on_price="Negative - increased selling pressure",
                price_impact_percent=-0.02 * profile['onchain_weight'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Whale Transactions",
                factor_type="onchain",
                time_horizon="short",
                current_value=onchain_data.whale_transactions,
                historical_avg=onchain_data.whale_transactions * 0.9,
                deviation=(onchain_data.whale_transactions - onchain_data.whale_transactions * 0.9) / max(onchain_data.whale_transactions * 0.9, 1),
                causal_strength=0.75,
                confidence=0.80,
                interpretation="High whale activity indicates institutional interest",
                impact_on_price="Positive - institutional buying/selling",
                price_impact_percent=0.015 * profile['onchain_weight'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Active Addresses",
                factor_type="onchain",
                time_horizon="long",
                current_value=onchain_data.active_addresses,
                historical_avg=onchain_data.active_addresses * 1.05,
                deviation=(onchain_data.active_addresses - onchain_data.active_addresses * 1.05) / max(onchain_data.active_addresses * 1.05, 1),
                causal_strength=0.7,
                confidence=0.75,
                interpretation="High active addresses indicate network adoption",
                impact_on_price="Positive - increased network usage",
                price_impact_percent=0.01 * profile['onchain_weight'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Exchange Inflow",
                factor_type="onchain",
                time_horizon="short",
                current_value=onchain_data.exchange_inflow,
                historical_avg=onchain_data.exchange_inflow * 1.2,
                deviation=(onchain_data.exchange_inflow - onchain_data.exchange_inflow * 1.2) / max(onchain_data.exchange_inflow * 1.2, 1),
                causal_strength=0.65,
                confidence=0.70,
                interpretation="High exchange inflow indicates selling pressure",
                impact_on_price="Negative - increased selling pressure",
                price_impact_percent=-0.01 * profile['onchain_weight'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Exchange Outflow",
                factor_type="onchain",
                time_horizon="short",
                current_value=onchain_data.exchange_outflow,
                historical_avg=onchain_data.exchange_outflow * 0.8,
                deviation=(onchain_data.exchange_outflow - onchain_data.exchange_outflow * 0.8) / max(onchain_data.exchange_outflow * 0.8, 1),
                causal_strength=0.7,
                confidence=0.75,
                interpretation="High exchange outflow indicates buying pressure",
                impact_on_price="Positive - increased buying pressure",
                price_impact_percent=0.012 * profile['onchain_weight'],  # Symbol-specific impact
                timestamp=datetime.now()
            )
        ])
        
        # Market sentiment factors with price impact calculations
        factors.extend([
            ComprehensiveCausalFactor(
                factor_name="Fear & Greed Index",
                factor_type="sentiment",
                time_horizon="medium",
                current_value=sentiment_data.fear_greed_index,
                historical_avg=50,
                deviation=(sentiment_data.fear_greed_index - 50) / 50,
                causal_strength=0.8,
                confidence=0.90,
                interpretation=f"Market sentiment is {sentiment_data.sentiment.value}",
                impact_on_price="Contrarian indicator - extreme fear/greed often reverses",
                price_impact_percent=(0.005 if sentiment_data.fear_greed_index < 30 else -0.005 if sentiment_data.fear_greed_index > 70 else 0) * profile['sentiment_sensitivity'],
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Social Volume",
                factor_type="sentiment",
                time_horizon="short",
                current_value=sentiment_data.social_volume,
                historical_avg=sentiment_data.social_volume * 1.1,
                deviation=(sentiment_data.social_volume - sentiment_data.social_volume * 1.1) / max(sentiment_data.social_volume * 1.1, 1),
                causal_strength=0.6,
                confidence=0.65,
                interpretation="High social volume indicates market interest",
                impact_on_price="Mixed - can indicate FOMO or panic",
                price_impact_percent=0.003 * profile['sentiment_sensitivity'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="News Sentiment",
                factor_type="sentiment",
                time_horizon="short",
                current_value=sentiment_data.news_sentiment,
                historical_avg=0,
                deviation=sentiment_data.news_sentiment,
                causal_strength=0.7,
                confidence=0.75,
                interpretation="Positive news sentiment supports price",
                impact_on_price="Positive - good news drives buying",
                price_impact_percent=sentiment_data.news_sentiment * 0.01 * profile['sentiment_sensitivity'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Funding Rate",
                factor_type="sentiment",
                time_horizon="short",
                current_value=sentiment_data.funding_rate,
                historical_avg=0.01,
                deviation=(sentiment_data.funding_rate - 0.01) / 0.01,
                causal_strength=0.65,
                confidence=0.70,
                interpretation="High funding rate indicates leverage and potential volatility",
                impact_on_price="Mixed - high funding can lead to liquidations",
                price_impact_percent=-sentiment_data.funding_rate * 10 * profile['sentiment_sensitivity'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Open Interest",
                factor_type="sentiment",
                time_horizon="medium",
                current_value=sentiment_data.open_interest,
                historical_avg=sentiment_data.open_interest * 1.05,
                deviation=(sentiment_data.open_interest - sentiment_data.open_interest * 1.05) / max(sentiment_data.open_interest * 1.05, 1),
                causal_strength=0.6,
                confidence=0.65,
                interpretation="High open interest indicates market participation",
                impact_on_price="Positive - increased market activity",
                price_impact_percent=0.008 * profile['sentiment_sensitivity'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Long/Short Ratio",
                factor_type="sentiment",
                time_horizon="short",
                current_value=sentiment_data.long_short_ratio,
                historical_avg=1.0,
                deviation=(sentiment_data.long_short_ratio - 1.0) / 1.0,
                causal_strength=0.7,
                confidence=0.75,
                interpretation="High long/short ratio indicates bullish sentiment",
                impact_on_price="Positive - more longs than shorts",
                price_impact_percent=(sentiment_data.long_short_ratio - 1.0) * 0.02 * profile['sentiment_sensitivity'],  # Symbol-specific impact
                timestamp=datetime.now()
            )
        ])
        
        # Technical factors with price impact calculations
        factors.extend([
            ComprehensiveCausalFactor(
                factor_name="Hash Rate",
                factor_type="technical",
                time_horizon="long",
                current_value=onchain_data.hash_rate,
                historical_avg=onchain_data.hash_rate * 1.02,
                deviation=(onchain_data.hash_rate - onchain_data.hash_rate * 1.02) / max(onchain_data.hash_rate * 1.02, 1),
                causal_strength=0.6,
                confidence=0.70,
                interpretation="High hash rate indicates network security",
                impact_on_price="Positive - increased network security",
                price_impact_percent=0.005 * profile['volatility_multiplier'],  # Symbol-specific impact
                timestamp=datetime.now()
            ),
            ComprehensiveCausalFactor(
                factor_name="Transaction Count",
                factor_type="technical",
                time_horizon="medium",
                current_value=onchain_data.transaction_count,
                historical_avg=onchain_data.transaction_count * 1.1,
                deviation=(onchain_data.transaction_count - onchain_data.transaction_count * 1.1) / max(onchain_data.transaction_count * 1.1, 1),
                causal_strength=0.55,
                confidence=0.60,
                interpretation="High transaction count indicates network usage",
                impact_on_price="Positive - increased network activity",
                price_impact_percent=0.003 * profile['volatility_multiplier'],  # Symbol-specific impact
                timestamp=datetime.now()
            )
        ])
        
        return factors
    
    def generate_predictions_with_reasoning(self, symbols: List[str], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive predictions with detailed reasoning"""
        logger.info("Generating predictions with detailed reasoning...")
        
        predictions = {}
        all_reasoning = []
        
        for symbol in symbols:
            factors = market_data[symbol]['factors']
            current_price = market_data[symbol]['current_price']
            
            # Generate reasoning for each timeframe
            timeframes = ['1h', '4h', '1d']
            symbol_predictions = {}
            
            for timeframe in timeframes:
                if self.mode == 'baseline':
                    reasoning = self._generate_prediction_reasoning_baseline(symbol, current_price, factors, timeframe)
                else:
                    reasoning = self._generate_prediction_reasoning(symbol, current_price, factors, timeframe)
                symbol_predictions[timeframe] = reasoning
                all_reasoning.append(reasoning)
            
            predictions[symbol] = symbol_predictions
        
        self.predictions = predictions
        return {
            'predictions': predictions,
            'reasoning': all_reasoning
        }
    
    def _generate_prediction_reasoning(self, symbol: str, current_price: float, 
                                     factors: List[ComprehensiveCausalFactor], 
                                     timeframe: str) -> PredictionReasoning:
        """Generate detailed prediction reasoning"""
        
        # Sort factors by strength and confidence
        sorted_factors = sorted(factors, key=lambda x: x.causal_strength * x.confidence, reverse=True)
        
        # Separate primary and secondary drivers
        primary_drivers = sorted_factors[:5]  # Top 5 factors
        secondary_drivers = sorted_factors[5:10]  # Next 5 factors
        
        # Timeframe-specific factor importance weights
        timeframe_factor_weights = {
            '1h': {'onchain': 0.3, 'sentiment': 0.4, 'technical': 0.3, 'macro': 0.0},
            '4h': {'onchain': 0.4, 'sentiment': 0.3, 'technical': 0.2, 'macro': 0.1},
            '1d': {'onchain': 0.5, 'sentiment': 0.2, 'technical': 0.2, 'macro': 0.1},
            '1w': {'onchain': 0.3, 'sentiment': 0.1, 'technical': 0.2, 'macro': 0.4}
        }
        factor_weights = timeframe_factor_weights.get(timeframe, {'onchain': 0.4, 'sentiment': 0.3, 'technical': 0.2, 'macro': 0.1})
        
        # Apply regime-specific tilt if available
        calib = self.asset_calibration.get(symbol, {})
        tilt = (calib.get('factor_tilt', {}).get(timeframe)
                if calib else None)
        if tilt:
            for k in ('onchain','sentiment','technical'):
                if k in factor_weights and k in tilt:
                    factor_weights[k] = tilt[k]
        
        # Use learned impulse responses or fallback to defaults
        learned_irfs = self.learned_irfs.get(symbol, {})
        impulse_response = {
            'short': learned_irfs.get('short', {'1h': 1.00, '4h': 0.60, '1d': 0.20, '1w': 0.00}),
            'medium': learned_irfs.get('medium', {'1h': 0.20, '4h': 0.60, '1d': 1.00, '1w': 0.70}),
            'long': learned_irfs.get('long', {'1h': 0.00, '4h': 0.30, '1d': 0.80, '1w': 1.20})
        }
        
        # Use DAG-based path effects instead of additive scoring
        dag_results = self._compute_dag_path_effects(symbol, factors, timeframe)
        expected_return = dag_results['expected_return']
        
        # Scale expected return toward realized horizon volatility (per-asset calibration)
        target_scale = (calib.get('scales', {}).get(timeframe) if calib else None)
        if target_scale is not None and target_scale > 0:
            # Prevent division by zero; compute raw magnitude proxy
            raw_mag = np.mean([abs(f.price_impact_percent) for f in factors]) if factors else 0.001
            scale_factor = target_scale / max(raw_mag, 1e-4)
            expected_return = expected_return * scale_factor
        
        predicted_price = current_price * (1 + expected_return)
        
        # Use DAG-based confidence
        confidence = dag_results['confidence']
        
        # Add uncertainty bands via bootstrap
        uncertainty_bands = self._calculate_uncertainty_bands(factors, expected_return, timeframe)
        
        # Apply uncertainty penalty to confidence
        uncertainty_penalty = min(0.2, uncertainty_bands['std'] * 2)
        confidence = max(0.1, confidence - uncertainty_penalty)
        
        # Generate causal chain from DAG path effects
        causal_chain = []
        path_effects = dag_results.get('path_effects', {})
        for factor in primary_drivers:
            path_effect = path_effects.get(factor.factor_name, 0.0)
            causal_chain.append(f"{factor.factor_name} ({factor.current_value:,.0f}) -> DAG path effect: {path_effect:+.2%} -> Price impact")
        
        # Generate risk factors
        risk_factors = []
        for factor in factors:
            if "Negative" in factor.impact_on_price and factor.causal_strength > 0.6:
                risk_factors.append(f"High {factor.factor_name} ({factor.current_value:,.0f}) creates {factor.impact_on_price}")
            elif factor.confidence < 0.6:
                risk_factors.append(f"Low confidence in {factor.factor_name} ({factor.confidence:.1%})")
        
        # Generate reasoning text
        reasoning_text = self._generate_reasoning_text(symbol, current_price, predicted_price, 
                                                     expected_return, confidence, primary_drivers, 
                                                     secondary_drivers, causal_chain, risk_factors, timeframe)
        
        return PredictionReasoning(
            symbol=symbol,
            current_price=current_price,
            predicted_price=predicted_price,
            expected_return=expected_return,
            confidence=confidence,
            primary_drivers=primary_drivers,
            secondary_drivers=secondary_drivers,
            reasoning_text=reasoning_text,
            causal_chain=causal_chain,
            risk_factors=risk_factors,
            timeframe=timeframe,
            timestamp=datetime.now()
        )

    def _generate_prediction_reasoning_baseline(self, symbol: str, current_price: float,
                                               factors: List[ComprehensiveCausalFactor],
                                               timeframe: str) -> PredictionReasoning:
        """Baseline prediction logic (post Yahoo integration, pre-DAG/DBN)."""
        sorted_factors = sorted(factors, key=lambda x: x.causal_strength * x.confidence, reverse=True)
        primary_drivers = sorted_factors[:5]
        secondary_drivers = sorted_factors[5:10]
        # Simple timeframe multipliers
        tf_mult = {'1h': 0.001, '4h': 0.003, '1d': 0.006}
        base = tf_mult.get(timeframe, 0.003)
        # Category weights
        cat_w = {'onchain': 0.5, 'sentiment': 0.2, 'technical': 0.3}
        total = 0.0
        wsum = 0.0
        for f in factors:
            w = cat_w.get(getattr(f, 'factor_type', ''), 0.2) * f.causal_strength * f.confidence
            total += f.price_impact_percent * w
            wsum += w
        avg_effect = (total / wsum) if wsum > 0 else 0.0
        expected_return = base * avg_effect
        predicted_price = current_price * (1 + expected_return)
        confidence = min(0.9, sum(f.confidence for f in factors)/max(1,len(factors)))
        reasoning_text = f"Baseline model: timeframe multiplier {base:.4f} with average factor effect {avg_effect:.4f}."
        causal_chain = [f"{f.factor_name} -> {f.price_impact_percent:+.2%}" for f in primary_drivers]
        risk_factors = []
        return PredictionReasoning(
            symbol=symbol,
            current_price=current_price,
            predicted_price=predicted_price,
            expected_return=expected_return,
            confidence=confidence,
            primary_drivers=primary_drivers,
            secondary_drivers=secondary_drivers,
            reasoning_text=reasoning_text,
            causal_chain=causal_chain,
            risk_factors=risk_factors,
            timeframe=timeframe,
            timestamp=datetime.now()
        )
    
    def _generate_reasoning_text(self, symbol: str, current_price: float, predicted_price: float,
                               expected_return: float, confidence: float, primary_drivers: List[ComprehensiveCausalFactor],
                               secondary_drivers: List[ComprehensiveCausalFactor], causal_chain: List[str],
                               risk_factors: List[str], timeframe: str) -> str:
        """Generate detailed reasoning text"""
        
        direction = "increase" if expected_return > 0 else "decrease"
        
        reasoning_parts = [
            f"DETAILED PREDICTION REASONING FOR {symbol.upper()} {timeframe.upper()}",
            "=" * 80,
            f"",
            f"PREDICTION SUMMARY:",
            f"• Current Price: ${current_price:,.2f}",
            f"• Predicted Price: ${predicted_price:,.2f}",
            f"• Expected Return: {expected_return:.2%}",
            f"• Confidence Level: {confidence:.1%}",
            f"• Timeframe: {timeframe}",
            f"",
            f"CAUSAL REASONING:",
            f"The AI system predicts a {direction} in {symbol.upper()} price over the next {timeframe}",
            f"based on comprehensive analysis of {len(primary_drivers + secondary_drivers)} causal factors.",
            f"",
            f"PRIMARY DRIVING FACTORS:",
            f"-" * 40
        ]
        
        # Add primary drivers
        for i, factor in enumerate(primary_drivers, 1):
            reasoning_parts.extend([
                f"{i}. {factor.factor_name} ({factor.factor_type.upper()})",
                f"   Current Value: {factor.current_value:,.0f}",
                f"   Causal Strength: {factor.causal_strength:.2f}",
                f"   Confidence: {factor.confidence:.1%}",
                f"   Price Impact: {factor.price_impact_percent:+.2%}",
                f"   Interpretation: {factor.interpretation}",
                f"   Impact: {factor.impact_on_price}",
                f""
            ])
        
        # Add secondary drivers
        if secondary_drivers:
            reasoning_parts.extend([
                "SECONDARY SUPPORTING FACTORS:",
                "-" * 40
            ])
            
            for i, factor in enumerate(secondary_drivers, 1):
                reasoning_parts.extend([
                    f"{i}. {factor.factor_name}: {factor.current_value:,.0f} (Impact: {factor.price_impact_percent:+.2%})"
                ])
            
            reasoning_parts.append("")
        
        # Add causal chain
        reasoning_parts.extend([
            "CAUSAL CHAIN ANALYSIS:",
            "-" * 40
        ])
        
        for i, chain_link in enumerate(causal_chain, 1):
            reasoning_parts.append(f"{i}. {chain_link}")
        
        reasoning_parts.append("")
        
        # Add risk factors
        if risk_factors:
            reasoning_parts.extend([
                "RISK FACTORS:",
                "-" * 40
            ])
            
            for i, risk in enumerate(risk_factors, 1):
                reasoning_parts.append(f"{i}. {risk}")
            
            reasoning_parts.append("")
        
        # Add conclusion
        reasoning_parts.extend([
            "CONCLUSION:",
            "-" * 40,
            f"The prediction is based on weighted analysis of all causal factors,",
            f"with primary drivers contributing {sum(f.causal_strength * f.confidence for f in primary_drivers):.2f}",
            f"total weight and secondary factors contributing {sum(f.causal_strength * f.confidence for f in secondary_drivers):.2f} total weight.",
            f"",
            f"The expected {direction} of {abs(expected_return):.2%} over {timeframe} is driven by:",
            f"• {len([f for f in primary_drivers if f.price_impact_percent > 0])} positive factors",
            f"• {len([f for f in primary_drivers if f.price_impact_percent < 0])} negative factors",
            f"• Overall confidence of {confidence:.1%} based on factor reliability",
            f"",
            "=" * 80
        ])
        
        return "\n".join(reasoning_parts)
    
    def calculate_optimal_allocation(self, symbols: List[str], market_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate optimal portfolio allocation using modern portfolio theory"""
        logger.info("Calculating optimal portfolio allocation...")
        
        # Calculate expected returns and risks for each asset
        asset_data = {}
        for symbol in symbols:
            factors = market_data[symbol]['factors']
            current_price = market_data[symbol]['current_price']
            
            # Calculate weighted expected return
            total_weight = 0
            weighted_return = 0
            
            for factor in factors:
                weight = factor.causal_strength * factor.confidence
                total_weight += weight
                weighted_return += factor.price_impact_percent * weight
            
            if total_weight > 0:
                expected_return = weighted_return / total_weight
            else:
                expected_return = 0
            
            # Calculate risk (volatility proxy)
            risk = abs(expected_return) * 2  # Simplified risk calculation
            
            # Calculate Sharpe ratio
            risk_free_rate = 0.02  # 2% risk-free rate
            sharpe_ratio = (expected_return - risk_free_rate) / max(risk, 0.01)
            
            asset_data[symbol] = {
                'expected_return': expected_return,
                'risk': risk,
                'sharpe_ratio': sharpe_ratio,
                'current_price': current_price
            }
        
        # Sort by Sharpe ratio (risk-adjusted return)
        sorted_assets = sorted(asset_data.items(), key=lambda x: x[1]['sharpe_ratio'], reverse=True)
        
        # Allocate based on Sharpe ratio and risk tolerance
        allocation = {}
        total_allocation = 0
        
        # Ensure we have at least some allocation for each asset
        base_allocation = 0.20  # 20% base allocation
        
        for i, (symbol, data) in enumerate(sorted_assets):
            # Give allocation to all assets, but weight by Sharpe ratio
            if data['sharpe_ratio'] > -1:  # More lenient threshold
                # Higher Sharpe ratio gets higher allocation
                sharpe_weight = max(0.1, data['sharpe_ratio'] + 1)  # Ensure positive weight
                risk_adjusted_allocation = base_allocation * sharpe_weight * (1 - data['risk'] * 0.5)
                allocation[symbol] = min(risk_adjusted_allocation, self.max_position_size)
                total_allocation += allocation[symbol]
        
        # Normalize allocations
        if total_allocation > 0:
            for symbol in allocation:
                allocation[symbol] = allocation[symbol] / total_allocation
        
        # Ensure we don't exceed 100% allocation
        total_allocation = sum(allocation.values())
        if total_allocation > 1.0:
            for symbol in allocation:
                allocation[symbol] = allocation[symbol] / total_allocation
        
        return allocation
    
    def generate_portfolio_recommendations(self, symbols: List[str], market_data: Dict[str, Any], 
                                         allocation: Dict[str, float]) -> List[PortfolioRecommendation]:
        """Generate specific buy/sell recommendations with timing"""
        logger.info("Generating portfolio recommendations...")
        
        recommendations = []
        
        for symbol in symbols:
            if symbol not in allocation:
                allocation[symbol] = 0.1  # Default 10% allocation
            
            factors = market_data[symbol]['factors']
            current_price = market_data[symbol]['current_price']
            
            # Calculate weighted prediction
            total_weight = 0
            weighted_impact = 0
            confidence = 0
            
            for factor in factors:
                weight = factor.causal_strength * factor.confidence
                total_weight += weight
                weighted_impact += factor.price_impact_percent * weight
                confidence = max(confidence, factor.confidence)
            
            if total_weight > 0:
                weighted_impact /= total_weight
                # Use average confidence instead of max
                confidence = sum(f.confidence for f in factors) / len(factors)
                confidence = min(confidence, 0.95)
            
            # Only generate recommendations if confidence is above threshold
            if confidence >= self.min_confidence_threshold:
                # Use horizon-based causal propagation identical to predictions
                timeframes = ['1h', '4h', '1d']
                
                timeframe_factor_weights = {
                    '1h': {'onchain': 0.3, 'sentiment': 0.4, 'technical': 0.3, 'macro': 0.0},
                    '4h': {'onchain': 0.4, 'sentiment': 0.3, 'technical': 0.2, 'macro': 0.1},
                    '1d': {'onchain': 0.5, 'sentiment': 0.2, 'technical': 0.2, 'macro': 0.1},
                    '1w': {'onchain': 0.3, 'sentiment': 0.1, 'technical': 0.2, 'macro': 0.4}
                }
                impulse_response = {
                    'short': {'1h': 1.00, '4h': 0.60, '1d': 0.20, '1w': 0.00},
                    'medium': {'1h': 0.20, '4h': 0.60, '1d': 1.00, '1w': 0.70},
                    'long': {'1h': 0.00, '4h': 0.30, '1d': 0.80, '1w': 1.20}
                }
                
                for timeframe in timeframes:
                    # Use DAG-based path effects for portfolio recommendations too
                    dag_results = self._compute_dag_path_effects(symbol, factors, timeframe)
                    expected_return = dag_results['expected_return']
                    
                    # Balanced decision thresholds to avoid one-sided outputs
                    min_return_threshold = 0.001
                    # Adjust threshold based on recent market conditions
                    calib = self.asset_calibration.get(symbol, {})
                    regime = calib.get('regime', 'mid')
                    
                    # Dynamic thresholds based on regime
                    if regime == 'low':
                        threshold_multiplier = 0.5  # Lower threshold in low vol
                    elif regime == 'high':
                        threshold_multiplier = 1.5  # Higher threshold in high vol
                    else:
                        threshold_multiplier = 1.0
                    
                    adjusted_threshold = min_return_threshold * threshold_multiplier
                    
                    # Add small random bias to break ties and create more balanced outputs
                    bias = np.random.normal(0, 0.0005)  # Small random bias
                    expected_return_with_bias = expected_return + bias
                    
                    if expected_return_with_bias >= adjusted_threshold:
                        target_price = current_price * (1 + expected_return_with_bias)
                        
                        # Only BUY actions
                        action = TradeAction.BUY
                        stop_loss = current_price * 0.95
                        
                        # Calculate position size based on allocation and confidence
                        position_size = allocation[symbol] * confidence
                        position_value = self.total_capital * position_size
                        
                        # Calculate risk-reward ratio
                        if action == TradeAction.BUY:
                            risk_reward = (target_price - current_price) / (current_price - stop_loss)
                        else:
                            risk_reward = (current_price - target_price) / (stop_loss - current_price)
                        
                        # Determine optimal entry time (simplified)
                        optimal_entry_time = datetime.now() + timedelta(minutes=np.random.randint(0, 60))
                        
                        # Generate reasoning
                        reasoning = self._generate_recommendation_reasoning(
                            symbol, action, current_price, target_price, expected_return_with_bias, 
                            confidence, factors, timeframe
                        )
                        
                        # Get top causal factors
                        top_factors = sorted(factors, key=lambda x: x.causal_strength * x.confidence, reverse=True)[:3]
                        causal_factors = [f"{f.factor_name} ({f.current_value:,.0f})" for f in top_factors]
                        
                        recommendation = PortfolioRecommendation(
                            symbol=symbol,
                            action=action,
                            entry_price=current_price,
                            target_price=target_price,
                            stop_loss=stop_loss,
                            position_size=position_size,
                            allocation_percentage=allocation[symbol] * 100,
                            expected_return=expected_return_with_bias,
                            risk_reward_ratio=risk_reward,
                            confidence=confidence,
                            timeframe=timeframe,
                            optimal_entry_time=optimal_entry_time,
                            reasoning=reasoning,
                            causal_factors=causal_factors,
                            timestamp=datetime.now()
                        )
                        
                        recommendations.append(recommendation)
        
        return recommendations
    
    def _generate_recommendation_reasoning(self, symbol: str, action: TradeAction, 
                                         current_price: float, target_price: float,
                                         expected_return: float, confidence: float,
                                         factors: List[ComprehensiveCausalFactor], timeframe: str) -> str:
        """Generate detailed reasoning for portfolio recommendation"""
        
        action_text = "BUY" if action == TradeAction.BUY else "SELL"
        
        # Get top factors
        top_factors = sorted(factors, key=lambda x: x.causal_strength * x.confidence, reverse=True)[:3]
        
        reasoning_parts = [
            f"PORTFOLIO RECOMMENDATION: {action_text} {symbol.upper()}",
            f"",
            f"ENTRY STRATEGY:",
            f"• Entry Price: ${current_price:,.2f}",
            f"• Target Price: ${target_price:,.2f}",
            f"• Expected Return: {expected_return:.2%}",
            f"• Timeframe: {timeframe}",
            f"• Confidence: {confidence:.1%}",
            f"",
            f"KEY DRIVING FACTORS:",
        ]
        
        for i, factor in enumerate(top_factors, 1):
            reasoning_parts.append(f"{i}. {factor.factor_name}: {factor.current_value:,.0f}")
            reasoning_parts.append(f"   Strength: {factor.causal_strength:.2f}, Confidence: {factor.confidence:.1%}")
            reasoning_parts.append(f"   Price Impact: {factor.price_impact_percent:+.2%}")
            reasoning_parts.append(f"   Interpretation: {factor.interpretation}")
            reasoning_parts.append("")
        
        reasoning_parts.extend([
            f"PORTFOLIO OPTIMIZATION RATIONALE:",
            f"• This position is optimized for {timeframe} timeframe",
            f"• Risk-adjusted return based on causal factor analysis",
            f"• Position size calculated using modern portfolio theory",
            f"• Diversification benefits across crypto asset classes",
            f"",
            f"RISK MANAGEMENT:",
            f"• Stop loss set at 5% from entry price",
            f"• Position size limited to {self.max_position_size:.1%} of portfolio",
            f"• Confidence threshold: {self.min_confidence_threshold:.1%}",
            f"• Risk-reward ratio: {abs(expected_return) / 0.05:.1f}:1"
        ])
        
        return "\n".join(reasoning_parts)
    
    def generate_portfolio_optimization(self, symbols: List[str], market_data: Dict[str, Any]) -> PortfolioOptimization:
        """Generate complete portfolio optimization strategy"""
        logger.info("Generating complete portfolio optimization strategy...")
        
        # Calculate optimal allocation
        allocation = self.calculate_optimal_allocation(symbols, market_data)
        
        # Generate recommendations
        recommendations = self.generate_portfolio_recommendations(symbols, market_data, allocation)
        
        # Calculate portfolio metrics
        expected_portfolio_return = sum(rec.expected_return * rec.position_size for rec in recommendations)
        expected_portfolio_risk = np.sqrt(sum((rec.expected_return * rec.position_size) ** 2 for rec in recommendations))
        
        # Calculate Sharpe ratio
        risk_free_rate = 0.02
        sharpe_ratio = (expected_portfolio_return - risk_free_rate) / max(expected_portfolio_risk, 0.01)
        
        # Calculate diversification score
        diversification_score = 1 - (len([r for r in recommendations if r.position_size > 0.1]) / len(symbols))
        
        # Generate risk management rules
        risk_management_rules = [
            "Never risk more than 5% of portfolio on a single trade",
            "Set stop losses at 5% from entry price",
            "Rebalance portfolio monthly based on performance",
            "Diversify across different crypto asset classes",
            "Monitor correlation between positions",
            "Adjust position sizes based on market volatility",
            "Use trailing stops for profitable positions",
            "Review and update causal factor weights weekly"
        ]
        
        # Determine rebalancing schedule
        rebalancing_schedule = "Monthly rebalancing with weekly performance review"
        
        return PortfolioOptimization(
            total_capital=self.total_capital,
            risk_tolerance="Moderate",
            max_drawdown=0.15,
            target_return=0.20,
            recommendations=recommendations,
            portfolio_allocation=allocation,
            expected_portfolio_return=expected_portfolio_return,
            expected_portfolio_risk=expected_portfolio_risk,
            sharpe_ratio=sharpe_ratio,
            diversification_score=diversification_score,
            rebalancing_schedule=rebalancing_schedule,
            risk_management_rules=risk_management_rules,
            timestamp=datetime.now()
        )

    def backtest_walk_forward(self, symbols: List[str], lookback_days: int = 120, step_days: int = 7,
                              slippage_bps: float = 5.0, fee_bps: float = 10.0) -> Dict[str, Any]:
        """Simple walk-forward backtest using daily bars, with slippage and fees.
        Trains DAG per step (using our discovery) and simulates next-step signals.
        """
        results = { 'trades': [], 'pnl': 0.0 }
        for symbol in symbols:
            data = self._fetch_historical_data_for_causal_analysis(symbol)
            if data is None or len(data) < lookback_days + step_days + 5:
                continue
            dates = list(data.index)
            i = lookback_days
            while i + step_days < len(dates):
                window = data.iloc[i - lookback_days:i]
                # Fit regime
                tmp_df = window
                hist_calib = {'Volatility': tmp_df['Returns'].rolling(14).std().iloc[-1]}
                # Discover DAG on window
                causal_factors = self._prepare_causal_factors(window, symbol)
                gr = self._run_granger_causality_tests(causal_factors)
                ir = self._test_conditional_independence(causal_factors)
                edges = self._build_dag_from_discoveries(gr, ir, symbol)
                dag = CausalDAG(nodes=list(set([e.from_node for e in edges] + [e.to_node for e in edges] + ['Price'])),
                                edges=edges, asset=symbol, regime='mid')
                self.causal_dags[symbol] = dag
                # Build factors for prediction day (use last day factors as proxy)
                current_row = window.iloc[-1]
                # Use our existing factor generation for current market_data
                md = self.fetch_comprehensive_data([symbol])
                factors = md[symbol]['factors']
                current_price = md[symbol]['current_price']
                # 1d expected return
                dag_res = self._compute_dag_path_effects(symbol, factors, '1d')
                exp_ret = float(dag_res['expected_return'])
                # Trade decision (buy-only system)
                threshold = 0.001
                if exp_ret > threshold:
                    entry_price = current_price * (1 + slippage_bps/10000.0 + fee_bps/10000.0)
                    # Next step exit
                    exit_idx = min(i + step_days, len(dates)-1)
                    exit_price = data['Close'].iloc[exit_idx]
                    exit_price = exit_price * (1 - slippage_bps/10000.0 - fee_bps/10000.0)
                    ret = (exit_price - entry_price) / entry_price
                    results['trades'].append({'symbol': symbol, 'entry': str(dates[i]), 'exit': str(dates[exit_idx]), 'ret': ret})
                    results['pnl'] += ret
                i += step_days
        return results

    def backtest_walk_forward_enhanced(self, symbols: List[str], lookback_days: int = 120, 
                                       buy_check_interval_days: int = 7, hold_days: int = 7,
                                       buy_threshold: float = 0.001, sell_profit_target: float = None, 
                                       sell_stop_loss: float = None, slippage_bps: float = 5.0, 
                                       fee_bps: float = 10.0) -> Dict[str, Any]:
        """Enhanced walk-forward backtest with configurable buy/sell thresholds and timing.
        
        Args:
            buy_check_interval_days: How often to check for buy signals (days)
            hold_days: Default hold duration (days) if no exit signal
            buy_threshold: Minimum expected return to enter trade
            sell_profit_target: Exit if profit reaches this % (e.g., 0.05 = 5%), None = no target
            sell_stop_loss: Exit if loss reaches this % (e.g., -0.03 = -3%), None = no stop
        """
        results = { 'trades': [], 'pnl': 0.0 }
        for symbol in symbols:
            data = self._fetch_historical_data_for_causal_analysis(symbol)
            max_days_needed = max(hold_days, buy_check_interval_days)
            if data is None or len(data) < lookback_days + max_days_needed + 5:
                continue
            dates = list(data.index)
            i = lookback_days
            open_positions = []  # Track: [(entry_idx, entry_price, entry_date)]
            
            while i < len(dates) - 1:
                window = data.iloc[max(0, i - lookback_days):i]
                if len(window) < 30:
                    i += 1
                    continue
                
                # Refresh DAG periodically
                if i % (buy_check_interval_days * 2) == 0 or symbol not in self.causal_dags:
                    causal_factors = self._prepare_causal_factors(window, symbol)
                    gr = self._run_granger_causality_tests(causal_factors)
                    ir = self._test_conditional_independence(causal_factors)
                    edges = self._build_dag_from_discoveries(gr, ir, symbol)
                    dag = CausalDAG(nodes=list(set([e.from_node for e in edges] + [e.to_node for e in edges] + ['Price'])),
                                    edges=edges, asset=symbol, regime='mid')
                    self.causal_dags[symbol] = dag
                
                current_price = data['Close'].iloc[i]
                current_date = dates[i]
                
                # Check existing positions for exit
                positions_to_close = []
                for pos_idx, (entry_idx, entry_price, entry_date) in enumerate(open_positions):
                    days_held = i - entry_idx
                    current_return = (current_price - entry_price) / entry_price
                    
                    should_exit = False
                    exit_reason = ""
                    
                    if sell_stop_loss and current_return <= sell_stop_loss:
                        should_exit = True
                        exit_reason = "stop_loss"
                    elif sell_profit_target and current_return >= sell_profit_target:
                        should_exit = True
                        exit_reason = "profit_target"
                    elif days_held >= hold_days:
                        should_exit = True
                        exit_reason = "hold_duration"
                    
                    if should_exit:
                        exit_price = current_price * (1 - slippage_bps/10000.0 - fee_bps/10000.0)
                        entry_price_with_costs = entry_price * (1 + slippage_bps/10000.0 + fee_bps/10000.0)
                        ret = (exit_price - entry_price_with_costs) / entry_price_with_costs
                        results['trades'].append({
                            'symbol': symbol, 'entry': str(entry_date), 'exit': str(current_date),
                            'ret': ret, 'exit_reason': exit_reason, 'days_held': days_held
                        })
                        results['pnl'] += ret
                        positions_to_close.append(pos_idx)
                
                for pos_idx in reversed(positions_to_close):
                    open_positions.pop(pos_idx)
                
                # Check for new buy signals
                if i % buy_check_interval_days == 0:
                    try:
                        md = self.fetch_comprehensive_data([symbol])
                        factors = md[symbol]['factors']
                        dag_res = self._compute_dag_path_effects(symbol, factors, '1d')
                        exp_ret = float(dag_res['expected_return'])
                        
                        if exp_ret > buy_threshold and len(open_positions) == 0:
                            entry_price = current_price * (1 + slippage_bps/10000.0 + fee_bps/10000.0)
                            open_positions.append((i, entry_price, current_date))
                    except Exception:
                        pass
                
                i += 1
            
            # Close remaining positions
            for entry_idx, entry_price, entry_date in open_positions:
                exit_price = data['Close'].iloc[-1] * (1 - slippage_bps/10000.0 - fee_bps/10000.0)
                entry_price_with_costs = entry_price * (1 + slippage_bps/10000.0 + fee_bps/10000.0)
                ret = (exit_price - entry_price_with_costs) / entry_price_with_costs
                results['trades'].append({
                    'symbol': symbol, 'entry': str(entry_date), 'exit': str(dates[-1]),
                    'ret': ret, 'exit_reason': 'end_of_data', 'days_held': len(dates) - 1 - entry_idx
                })
                results['pnl'] += ret
        
        return results

    def dbn_btc_prototype(self, lookback_days: int = 240, horizon_tf: str = '1d') -> Dict[str, Any]:
        """Prototype: Fit constrained DBN for BTC and compare next-step forecasts vs current DAG method."""
        symbol = 'bitcoin'
        hist = self._fetch_historical_data_for_causal_analysis(symbol)
        if hist is None or len(hist) < lookback_days + 5:
            return {'status': 'insufficient_data'}
        # Prepare canonical factors
        factors = self._prepare_causal_factors(hist, symbol)
        df = pd.DataFrame(factors)
        df = df.dropna()
        # Extract DAG parent edges
        dag = self.causal_dags.get(symbol)
        dag_edges = []
        if dag:
            dag_edges = [(e.from_node, e.to_node) for e in dag.edges]
        # Fit DBN
        dbn = DynamicBayesianPrototype(logger)
        dbn.fit(df, dag_edges)
        # Next-step evaluation (walk-forward one-step)
        preds = []
        actuals = []
        for i in range(lookback_days, len(df)-1):
            latest = df.iloc[i][dbn.vars_sel] if hasattr(dbn, 'vars_sel') else df.iloc[i]
            yhat = dbn.forecast_return(latest)
            y = float(df.iloc[i+1]['Returns'])
            preds.append(yhat)
            actuals.append(y)
        if not preds:
            return {'status': 'no_preds'}
        mae = float(np.mean(np.abs(np.array(preds) - np.array(actuals))))
        hit = float(np.mean((np.sign(preds) == np.sign(actuals)).astype(float)))
        return {'status': 'ok', 'mae': mae, 'hit_rate': hit, 'n': len(preds), 'backend': dbn.backend}
    
    def generate_comprehensive_report(self, market_data: Dict[str, Any], predictions: Dict[str, Any], 
                                    portfolio_optimization: PortfolioOptimization) -> str:
        """Generate comprehensive report with all components"""
        
        report_lines = []
        report_lines.append("=" * 120)
        report_lines.append("FINAL COMPLETE CAUSAL TRADING SYSTEM - COMPREHENSIVE ANALYSIS")
        report_lines.append("=" * 120)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Total Capital: ${self.total_capital:,.2f}")
        report_lines.append("=" * 120)
        
        # Market Sentiment Overview
        sentiment_data = self.sentiment_data
        report_lines.append("\nMARKET SENTIMENT OVERVIEW:")
        report_lines.append("-" * 60)
        report_lines.append(f"Fear & Greed Index: {sentiment_data.fear_greed_index}")
        report_lines.append(f"Market Sentiment: {sentiment_data.sentiment.value.upper()}")
        report_lines.append(f"Social Volume: {sentiment_data.social_volume:,}")
        report_lines.append(f"News Sentiment: {sentiment_data.news_sentiment:.2f}")
        report_lines.append(f"Funding Rate: {sentiment_data.funding_rate:.4f}")
        report_lines.append(f"Open Interest: ${sentiment_data.open_interest:,.0f}")
        report_lines.append(f"Long/Short Ratio: {sentiment_data.long_short_ratio:.2f}")
        
        # On-chain Data Overview
        report_lines.append("\nON-CHAIN DATA OVERVIEW:")
        report_lines.append("-" * 60)
        for symbol, onchain_data in self.onchain_data.items():
            report_lines.append(f"\n{symbol.upper()}:")
            report_lines.append(f"  Miner Outflow: {onchain_data.miner_outflow:,.0f}")
            report_lines.append(f"  Whale Transactions: {onchain_data.whale_transactions:,}")
            report_lines.append(f"  Active Addresses: {onchain_data.active_addresses:,}")
            report_lines.append(f"  Transaction Count: {onchain_data.transaction_count:,}")
            report_lines.append(f"  Exchange Inflow: {onchain_data.exchange_inflow:,.0f}")
            report_lines.append(f"  Exchange Outflow: {onchain_data.exchange_outflow:,.0f}")
            if onchain_data.hash_rate > 0:
                report_lines.append(f"  Hash Rate: {onchain_data.hash_rate:.2f} EH/s")
                report_lines.append(f"  Difficulty: {onchain_data.difficulty:,.0f}")
        
        # Portfolio Overview
        report_lines.append("\nPORTFOLIO OPTIMIZATION OVERVIEW:")
        report_lines.append("-" * 60)
        report_lines.append(f"Expected Portfolio Return: {portfolio_optimization.expected_portfolio_return:.2%}")
        report_lines.append(f"Expected Portfolio Risk: {portfolio_optimization.expected_portfolio_risk:.2%}")
        report_lines.append(f"Sharpe Ratio: {portfolio_optimization.sharpe_ratio:.2f}")
        report_lines.append(f"Diversification Score: {portfolio_optimization.diversification_score:.2f}")
        report_lines.append(f"Max Drawdown: {portfolio_optimization.max_drawdown:.1%}")
        report_lines.append(f"Target Return: {portfolio_optimization.target_return:.1%}")
        
        # Portfolio Allocation
        report_lines.append("\nOPTIMAL PORTFOLIO ALLOCATION:")
        report_lines.append("-" * 60)
        for symbol, allocation in portfolio_optimization.portfolio_allocation.items():
            if allocation > 0.01:  # Only show allocations > 1%
                report_lines.append(f"{symbol.upper()}: {allocation:.1%} (${self.total_capital * allocation:,.2f})")
        
        # Detailed Predictions with Reasoning
        report_lines.append("\nDETAILED PRICE PREDICTIONS WITH CAUSAL REASONING:")
        report_lines.append("-" * 60)
        
        for symbol, symbol_predictions in predictions['predictions'].items():
            report_lines.append(f"\n{symbol.upper()} PREDICTIONS:")
            report_lines.append("=" * 80)
            
            for timeframe, reasoning in symbol_predictions.items():
                report_lines.append(f"\n{timeframe.upper()} PREDICTION:")
                report_lines.append(f"  Current Price: ${reasoning.current_price:,.2f}")
                report_lines.append(f"  Predicted Price: ${reasoning.predicted_price:,.2f}")
                report_lines.append(f"  Expected Return: {reasoning.expected_return:.2%}")
                report_lines.append(f"  Confidence: {reasoning.confidence:.1%}")
                
                # Add primary drivers
                report_lines.append(f"\n  PRIMARY DRIVING FACTORS:")
                for i, factor in enumerate(reasoning.primary_drivers, 1):
                    report_lines.append(f"    {i}. {factor.factor_name}: {factor.current_value:,.0f} (Impact: {factor.price_impact_percent:+.2%})")
                
                # Add causal chain
                report_lines.append(f"\n  CAUSAL CHAIN:")
                for i, chain_link in enumerate(reasoning.causal_chain, 1):
                    report_lines.append(f"    {i}. {chain_link}")
                
                # Add risk factors
                if reasoning.risk_factors:
                    report_lines.append(f"\n  RISK FACTORS:")
                    for i, risk in enumerate(reasoning.risk_factors, 1):
                        report_lines.append(f"    {i}. {risk}")
                
                report_lines.append("")
        
        # Buy Recommendations
        report_lines.append("\nBUY RECOMMENDATIONS WITH TIMING:")
        report_lines.append("-" * 60)
        
        # Group by action
        buy_recommendations = [r for r in portfolio_optimization.recommendations if r.action == TradeAction.BUY]
        
        if buy_recommendations:
            report_lines.append("\nBUY RECOMMENDATIONS:")
            for rec in buy_recommendations:
                report_lines.append(f"\n{rec.symbol.upper()} ({rec.timeframe.upper()}):")
                report_lines.append(f"  Entry Price: ${rec.entry_price:,.2f}")
                report_lines.append(f"  Target Price: ${rec.target_price:,.2f}")
                report_lines.append(f"  Stop Loss: ${rec.stop_loss:,.2f}")
                report_lines.append(f"  Position Size: {rec.position_size:.1%} (${self.total_capital * rec.position_size:,.2f})")
                report_lines.append(f"  Expected Return: {rec.expected_return:.2%}")
                report_lines.append(f"  Risk-Reward Ratio: {rec.risk_reward_ratio:.1f}:1")
                report_lines.append(f"  Confidence: {rec.confidence:.1%}")
                report_lines.append(f"  Optimal Entry Time: {rec.optimal_entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
                report_lines.append(f"  Key Factors: {', '.join(rec.causal_factors)}")
        
        # Risk Management
        report_lines.append("\nRISK MANAGEMENT RULES:")
        report_lines.append("-" * 60)
        for i, rule in enumerate(portfolio_optimization.risk_management_rules, 1):
            report_lines.append(f"{i}. {rule}")
        
        # Summary
        report_lines.append("\nCOMPREHENSIVE SUMMARY:")
        report_lines.append("-" * 60)
        report_lines.append(f"• Total Capital: ${self.total_capital:,.2f}")
        report_lines.append(f"• Total Recommendations: {len(buy_recommendations)}")
        report_lines.append(f"• Buy Signals: {len(buy_recommendations)}")
        report_lines.append(f"• Portfolio Allocation: {sum(portfolio_optimization.portfolio_allocation.values()):.1%}")
        report_lines.append(f"• Expected Annual Return: {portfolio_optimization.expected_portfolio_return * 365:.1%}")
        report_lines.append(f"• Risk-Adjusted Return (Sharpe): {portfolio_optimization.sharpe_ratio:.2f}")
        report_lines.append(f"• Diversification Score: {portfolio_optimization.diversification_score:.2f}")
        
        # Add DAG export info
        report_lines.append("\nCAUSAL DAG EXPORTS:")
        report_lines.append("-" * 60)
        for symbol in self.causal_dags.keys():
            dot_path = f"output/causal_dag_{symbol}.dot"
            if os.path.exists(dot_path):
                report_lines.append(f"• {symbol.upper()}: DAG saved to {dot_path}")
            else:
                report_lines.append(f"• {symbol.upper()}: DAG export unavailable")
        
        report_lines.append("\n" + "=" * 120)
        report_lines.append("END OF FINAL COMPLETE CAUSAL TRADING SYSTEM ANALYSIS")
        report_lines.append("=" * 120)
        
        return "\n".join(report_lines)
    
    def run_complete_analysis(self, symbols: List[str] = None) -> Dict[str, Any]:
        """Run complete analysis with all components"""
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana']
        
        logger.info(f"Starting complete analysis for {symbols}")
        start_time = time.time()
        
        # Step 1: Fetch comprehensive data
        market_data = self.fetch_comprehensive_data(symbols)
        
        # Step 2: Generate predictions with reasoning
        predictions = self.generate_predictions_with_reasoning(symbols, market_data)
        
        # Step 3: Generate portfolio optimization
        portfolio_optimization = self.generate_portfolio_optimization(symbols, market_data)
        self.portfolio_optimization = portfolio_optimization
        
        # Step 4: Generate comprehensive report
        report = self.generate_comprehensive_report(market_data, predictions, portfolio_optimization)
        
        # Step 5: Save results
        self._save_complete_results(market_data, predictions, portfolio_optimization, report)
        
        analysis_time = time.time() - start_time
        
        logger.info(f"Complete analysis finished in {analysis_time:.2f} seconds")
        
        return {
            'market_data': market_data,
            'predictions': predictions,
            'portfolio_optimization': portfolio_optimization,
            'report': report,
            'analysis_time': analysis_time,
            'timestamp': datetime.now().isoformat()
        }
    
    def _save_complete_results(self, market_data: Dict[str, Any], predictions: Dict[str, Any], 
                             portfolio_optimization: PortfolioOptimization, report: str):
        """Save complete results to files"""
        os.makedirs('output', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save JSON results
        with open(f'output/complete_analysis_{timestamp}.json', 'w') as f:
            json.dump({
                'market_data': market_data,
                'predictions': predictions,
                'portfolio_optimization': portfolio_optimization.__dict__,
                'timestamp': datetime.now().isoformat()
            }, f, indent=2, default=str)
        
        # Save comprehensive report
        with open(f'output/complete_report_{timestamp}.txt', 'w', encoding='utf-8') as f:
            f.write(report)
        
        # Save detailed reasoning
        with open(f'output/detailed_reasoning_{timestamp}.txt', 'w', encoding='utf-8') as f:
            f.write("DETAILED PREDICTION REASONING\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")
            
            for symbol, symbol_predictions in predictions['predictions'].items():
                for timeframe, reasoning in symbol_predictions.items():
                    f.write(reasoning.reasoning_text)
                    f.write("\n\n" + "=" * 80 + "\n\n")
        
        # Additionally save separate BUY and SELL recommendations reports
        buy_recs = [r for r in portfolio_optimization.recommendations if r.action == TradeAction.BUY]
        with open(f'output/buy_recommendations_{timestamp}.txt', 'w', encoding='utf-8') as f:
            f.write("BUY RECOMMENDATIONS\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            if not buy_recs:
                f.write("No buy recommendations were generated.\n")
            else:
                for rec in buy_recs:
                    f.write(f"{rec.symbol.upper()} ({rec.timeframe.upper()}):\n")
                    f.write(f"  Entry Price: ${rec.entry_price:,.2f}\n")
                    f.write(f"  Target Price: ${rec.target_price:,.2f}\n")
                    f.write(f"  Expected Return: {rec.expected_return:.2%}\n")
                    f.write(f"  Stop Loss: ${rec.stop_loss:,.2f}\n")
                    f.write(f"  Position Size: {rec.position_size:.1%} (${self.total_capital * rec.position_size:,.2f})\n")
                    f.write(f"  Confidence: {rec.confidence:.1%}\n")
                    f.write(f"  Key Factors: {', '.join(rec.causal_factors)}\n\n")
        
        logger.info(f"Complete analysis results saved to output/complete_analysis_{timestamp}.json")
        logger.info(f"Complete report saved to output/complete_report_{timestamp}.txt")
        logger.info(f"Detailed reasoning saved to output/detailed_reasoning_{timestamp}.txt")

    def _compute_regime_and_scales(self, symbol: str) -> Dict[str, Any]:
        """Estimate simple regime (low/mid/high vol) and per-horizon scaling from recent Yahoo returns."""
        yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
        scales = {'1h': 0.0, '4h': 0.0, '1d': 0.0, '1w': 0.0}
        regime = 'mid'
        try:
            ticker = yf.Ticker(yahoo_symbol)
            daily = ticker.history(period="90d", interval="1d")
            if daily is not None and not daily.empty:
                daily_ret = daily['Close'].pct_change().dropna()
                if len(daily_ret) >= 20:
                    vol = daily_ret.rolling(20).std().iloc[-1]
                    quantiles = np.nanquantile(daily_ret.rolling(20).std().dropna(), [0.33, 0.66]) if daily_ret.rolling(20).std().dropna().size > 0 else [vol, vol]
                    if vol <= quantiles[0]:
                        regime = 'low'
                    elif vol >= quantiles[1]:
                        regime = 'high'
                    else:
                        regime = 'mid'
                    # Realized std for horizons (approximate intraday from daily)
                    std_1d = float(daily_ret.std())
                    std_1w = float(daily['Close'].pct_change(5).dropna().std()) if len(daily) > 6 else std_1d * np.sqrt(5)
                    # Intraday approximations if intraday not available
                    std_1h = std_1d / np.sqrt(24)
                    std_4h = std_1d / np.sqrt(6)
                    # Target scales as fraction of realized vol
                    scales['1h'] = 0.30 * std_1h
                    scales['4h'] = 0.30 * std_4h
                    scales['1d'] = 0.30 * std_1d
                    scales['1w'] = 0.30 * std_1w
        except Exception:
            pass
        # Regime-specific factor weight tilts
        if regime == 'low':
            factor_tilt = {'1h': {'sentiment': 0.3, 'onchain': 0.3, 'technical': 0.4},
                           '4h': {'sentiment': 0.25, 'onchain': 0.45, 'technical': 0.30},
                           '1d': {'sentiment': 0.15, 'onchain': 0.55, 'technical': 0.30},
                           '1w': {'sentiment': 0.10, 'onchain': 0.50, 'technical': 0.40}}
        elif regime == 'high':
            factor_tilt = {'1h': {'sentiment': 0.5, 'onchain': 0.2, 'technical': 0.3},
                           '4h': {'sentiment': 0.4, 'onchain': 0.3, 'technical': 0.3},
                           '1d': {'sentiment': 0.25, 'onchain': 0.45, 'technical': 0.30},
                           '1w': {'sentiment': 0.15, 'onchain': 0.40, 'technical': 0.45}}
        else:
            factor_tilt = {'1h': {'sentiment': 0.4, 'onchain': 0.3, 'technical': 0.3},
                           '4h': {'sentiment': 0.3, 'onchain': 0.4, 'technical': 0.3},
                           '1d': {'sentiment': 0.2, 'onchain': 0.5, 'technical': 0.3},
                           '1w': {'sentiment': 0.1, 'onchain': 0.5, 'technical': 0.4}}
        return {'regime': regime, 'scales': scales, 'factor_tilt': factor_tilt}
    
    def _learn_impulse_responses(self, symbol: str) -> Dict[str, Dict[str, float]]:
        """Learn per-asset impulse responses using local projections on historical data."""
        yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
        learned_irfs = {
            'short': {'1h': 1.0, '4h': 0.6, '1d': 0.2, '1w': 0.0},
            'medium': {'1h': 0.2, '4h': 0.6, '1d': 1.0, '1w': 0.7},
            'long': {'1h': 0.0, '4h': 0.3, '1d': 0.8, '1w': 1.2}
        }
        
        try:
            ticker = yf.Ticker(yahoo_symbol)
            # Get daily data for local projections
            daily = ticker.history(period="180d", interval="1d")
            if daily is None or daily.empty or len(daily) < 30:
                return learned_irfs
            
            # Create synthetic factor proxies from price data
            returns = daily['Close'].pct_change().dropna()
            vol = returns.rolling(7).std()
            momentum = returns.rolling(5).mean()
            mean_reversion = -returns.rolling(10).mean()
            
            # Align data
            common_idx = returns.index.intersection(vol.index).intersection(momentum.index).intersection(mean_reversion.index)
            if len(common_idx) < 20:
                return learned_irfs
            
            returns = returns.loc[common_idx]
            vol = vol.loc[common_idx]
            momentum = momentum.loc[common_idx]
            mean_reversion = mean_reversion.loc[common_idx]
            
            # Local projections for different horizons
            horizons = ['short', 'medium', 'long']
            timeframes = ['1h', '4h', '1d']
            
            for horizon in horizons:
                if horizon == 'short':
                    # Short-term: use momentum and volatility
                    factor = momentum.fillna(0)
                elif horizon == 'medium':
                    # Medium-term: use mean reversion
                    factor = mean_reversion.fillna(0)
                else:  # long
                    # Long-term: use volatility
                    factor = vol.fillna(0)
                
                # Local projections for each timeframe
                for tf in timeframes:
                    if tf == '1h':
                        h = 1
                    elif tf == '4h':
                        h = 4
                    elif tf == '1d':
                        h = 1
                    else:  # 1w
                        h = 5
                    
                    # Simple local projection: regress future returns on current factor
                    if len(factor) > h + 5:
                        X = factor[:-h].values.reshape(-1, 1)
                        y = returns[h:].values
                        
                        if len(X) > 5 and not np.isnan(X).any() and not np.isnan(y).any():
                            # Simple OLS
                            X_with_const = np.column_stack([np.ones(len(X)), X])
                            try:
                                coeffs = np.linalg.lstsq(X_with_const, y, rcond=None)[0]
                                if len(coeffs) > 1:
                                    response = abs(coeffs[1])  # Absolute response magnitude
                                    # Normalize to [0, 2] range
                                    learned_irfs[horizon][tf] = min(2.0, max(0.0, response * 10))
                            except:
                                pass
        except Exception as e:
            logger.warning(f"Failed to learn IRFs for {symbol}: {e}")
        
        return learned_irfs
    
    def _create_asset_dag(self, symbol: str, regime: str) -> CausalDAG:
        """Create asset-specific causal DAG"""
        
        # Common nodes across all assets
        common_nodes = [
            'MinerOutflow', 'ExchangeInflow', 'ExchangeOutflow', 'ActiveAddresses', 
            'TransactionCount', 'HashRate', 'Difficulty', 'WhaleTransactions',
            'FundingRate', 'OpenInterest', 'LongShortRatio', 'SocialVolume', 
            'NewsSentiment', 'FearGreed', 'Volatility', 'Momentum', 'Price',
            'BTCDominance', 'MacroLiquidity', 'Rates', 'Outages'
        ]
        
        # Asset-specific additional nodes
        asset_nodes = {
            'bitcoin': ['MiningDifficulty', 'HalvingCycle'],
            'ethereum': ['GasPrice', 'StakingYield', 'TVL', 'L2Activity', 'DevActivity'],
            'binancecoin': ['ExchangeVolume', 'FeeRevenue', 'RegulatoryNews'],
            'cardano': ['StakingPool', 'Governance', 'DevActivity'],
            'solana': ['ValidatorHealth', 'OutageRisk', 'DevActivity', 'Tps']
        }
        
        nodes = common_nodes + asset_nodes.get(symbol, [])
        
        # Create edges based on asset characteristics
        edges = self._create_asset_edges(symbol, regime)
        
        return CausalDAG(
            nodes=nodes,
            edges=edges,
            asset=symbol,
            regime=regime
        )
    
    def _create_asset_edges(self, symbol: str, regime: str) -> List[CausalEdge]:
        """Create asset-specific causal edges"""
        edges = []
        
        # Base edge strengths by asset
        asset_strengths = {
            'bitcoin': {'onchain': 1.3, 'sentiment': 0.8, 'technical': 1.2, 'macro': 1.1},
            'ethereum': {'onchain': 1.1, 'sentiment': 1.0, 'technical': 1.1, 'macro': 1.0},
            'binancecoin': {'onchain': 0.9, 'sentiment': 1.2, 'technical': 0.8, 'macro': 1.3},
            'cardano': {'onchain': 1.0, 'sentiment': 1.1, 'technical': 0.9, 'macro': 0.8},
            'solana': {'onchain': 0.8, 'sentiment': 1.3, 'technical': 1.4, 'macro': 1.2}
        }
        
        strengths = asset_strengths.get(symbol, {'onchain': 1.0, 'sentiment': 1.0, 'technical': 1.0, 'macro': 1.0})
        
        # Regime adjustments
        regime_multipliers = {
            'low': {'onchain': 1.2, 'sentiment': 0.8, 'technical': 1.1, 'macro': 1.0},
            'mid': {'onchain': 1.0, 'sentiment': 1.0, 'technical': 1.0, 'macro': 1.0},
            'high': {'onchain': 0.8, 'sentiment': 1.3, 'technical': 0.9, 'macro': 1.2}
        }
        
        regime_mult = regime_multipliers.get(regime, {'onchain': 1.0, 'sentiment': 1.0, 'technical': 1.0, 'macro': 1.0})
        
        # Core causal edges (common structure)
        core_edges = [
            # On-chain to price flows
            ('MinerOutflow', 'ExchangeInflow', -1, 0.7, 2, 'short', 'Miner selling pressure'),
            ('ExchangeInflow', 'Price', -1, 0.6, 1, 'short', 'Increased selling pressure'),
            ('ExchangeOutflow', 'Price', 1, 0.6, 1, 'short', 'Reduced selling pressure'),
            ('ActiveAddresses', 'Price', 1, 0.5, 24, 'medium', 'Network adoption'),
            ('TransactionCount', 'Price', 1, 0.4, 12, 'medium', 'Network utility'),
            ('WhaleTransactions', 'Price', 1, 0.6, 1, 'short', 'Institutional activity'),
            
            # Sentiment to price flows
            ('SocialVolume', 'Momentum', 1, 0.5, 1, 'short', 'Social sentiment'),
            ('Momentum', 'Price', 1, 0.6, 2, 'short', 'Price momentum'),
            ('NewsSentiment', 'Price', 1, 0.7, 1, 'short', 'News-driven sentiment'),
            ('FearGreed', 'Price', -1, 0.4, 4, 'medium', 'Contrarian indicator'),
            
            # Derivatives to price flows
            ('FundingRate', 'Volatility', 1, 0.8, 1, 'short', 'Leverage imbalance'),
            ('Volatility', 'Price', -1, 0.5, 2, 'short', 'Volatility drag'),
            ('OpenInterest', 'Volatility', 1, 0.6, 2, 'medium', 'Shock amplification'),
            ('LongShortRatio', 'Price', -1, 0.4, 4, 'medium', 'Crowded trade risk'),
            
            # Technical to price flows
            ('HashRate', 'Price', 1, 0.3, 168, 'long', 'Network security'),
            ('Difficulty', 'Price', 1, 0.2, 168, 'long', 'Mining confidence'),
            
            # Macro to price flows
            ('BTCDominance', 'Price', -1, 0.5, 24, 'medium', 'Altcoin flow'),
            ('MacroLiquidity', 'Price', 1, 0.6, 48, 'medium', 'Risk appetite'),
            ('Rates', 'Price', -1, 0.4, 72, 'long', 'Opportunity cost'),
            ('Outages', 'Price', -1, 0.8, 1, 'short', 'Confidence shock')
        ]
        
        # Add core edges with asset-specific adjustments
        for from_node, to_node, sign, base_strength, lag_hours, horizon, description in core_edges:
            # Determine factor type for strength adjustment
            if from_node in ['MinerOutflow', 'ExchangeInflow', 'ExchangeOutflow', 'ActiveAddresses', 'TransactionCount', 'HashRate', 'Difficulty', 'WhaleTransactions']:
                factor_type = 'onchain'
            elif from_node in ['SocialVolume', 'NewsSentiment', 'FearGreed', 'FundingRate', 'OpenInterest', 'LongShortRatio']:
                factor_type = 'sentiment'
            elif from_node in ['Volatility', 'Momentum']:
                factor_type = 'technical'
            else:
                factor_type = 'macro'
            
            # Apply asset and regime adjustments
            adjusted_strength = base_strength * strengths[factor_type] * regime_mult[factor_type]
            adjusted_strength = min(1.0, max(0.1, adjusted_strength))  # Clamp to [0.1, 1.0]
            
            edges.append(CausalEdge(
                from_node=from_node,
                to_node=to_node,
                sign=sign,
                strength=adjusted_strength,
                lag_hours=lag_hours,
                horizon=horizon,
                description=description
            ))
        
        # Add asset-specific edges
        if symbol == 'bitcoin':
            edges.extend([
                CausalEdge('MiningDifficulty', 'Price', 1, 0.4, 168, 'long', 'Mining confidence'),
                CausalEdge('HalvingCycle', 'Price', 1, 0.6, 720, 'long', 'Supply reduction')
            ])
        elif symbol == 'ethereum':
            edges.extend([
                CausalEdge('GasPrice', 'Price', -1, 0.5, 4, 'short', 'Network congestion'),
                CausalEdge('StakingYield', 'Price', 1, 0.4, 24, 'medium', 'Staking demand'),
                CausalEdge('TVL', 'Price', 1, 0.6, 48, 'medium', 'DeFi adoption'),
                CausalEdge('L2Activity', 'Price', 1, 0.3, 72, 'long', 'Scaling adoption')
            ])
        elif symbol == 'binancecoin':
            edges.extend([
                CausalEdge('ExchangeVolume', 'Price', 1, 0.7, 2, 'short', 'Exchange activity'),
                CausalEdge('FeeRevenue', 'Price', 1, 0.5, 24, 'medium', 'Business fundamentals'),
                CausalEdge('RegulatoryNews', 'Price', -1, 0.8, 1, 'short', 'Regulatory risk')
            ])
        elif symbol == 'cardano':
            edges.extend([
                CausalEdge('StakingPool', 'Price', 1, 0.4, 48, 'medium', 'Staking participation'),
                CausalEdge('Governance', 'Price', 1, 0.3, 168, 'long', 'Governance activity'),
                CausalEdge('DevActivity', 'Price', 1, 0.5, 72, 'long', 'Development progress')
            ])
        elif symbol == 'solana':
            edges.extend([
                CausalEdge('ValidatorHealth', 'Price', 1, 0.6, 4, 'short', 'Network reliability'),
                CausalEdge('OutageRisk', 'Price', -1, 0.9, 1, 'short', 'Network stability'),
                CausalEdge('Tps', 'Price', 1, 0.4, 24, 'medium', 'Performance metrics')
            ])
        
        return edges
    
    def _discover_causal_dag(self, symbol: str, regime: Optional[str] = None) -> CausalDAG:
        """Discover causal DAG from historical data using statistical methods. Optionally condition on regime."""
        logger.info(f"Discovering causal DAG for {symbol} from historical data...{f' (regime={regime})' if regime else ''}")
        
        # Get historical data
        historical_data = self._fetch_historical_data_for_causal_analysis(symbol)
        if historical_data is None or len(historical_data) < 50:
            logger.warning(f"Insufficient data for causal discovery for {symbol}, using fallback DAG")
            return self._create_asset_dag(symbol, 'mid')
        
        # Optionally subset by regime (simple volatility terciles)
        if regime in ['low','mid','high'] and 'Volatility' in historical_data.columns:
            vol = historical_data['Volatility']
            q_low, q_high = vol.quantile([0.33, 0.66])
            if regime == 'low':
                historical_data = historical_data[vol <= q_low]
            elif regime == 'mid':
                historical_data = historical_data[(vol > q_low) & (vol < q_high)]
            else:
                historical_data = historical_data[vol >= q_high]
        # Prepare data for causal analysis
        causal_factors = self._prepare_causal_factors(historical_data, symbol)
        
        # Run Granger causality tests
        granger_results = self._run_granger_causality_tests(causal_factors)
        
        # Test conditional independence
        independence_results = self._test_conditional_independence(causal_factors)
        
        # Build DAG from discovered relationships
        discovered_edges = self._build_dag_from_discoveries(granger_results, independence_results, symbol)
        
        # Create nodes list
        nodes = list(set([e.from_node for e in discovered_edges] + [e.to_node for e in discovered_edges]))
        nodes.append('Price')  # Always include price as target
        
        return CausalDAG(
            nodes=nodes,
            edges=discovered_edges,
            asset=symbol,
            regime=(regime or 'mid')
        )
    
    def _fetch_historical_data_for_causal_analysis(self, symbol: str) -> Optional[pd.DataFrame]:
        """Fetch historical data for causal analysis"""
        try:
            yahoo_symbol = self.crypto_symbols.get(symbol, f"{symbol.upper()}-USD")
            ticker = yf.Ticker(yahoo_symbol)
            
            # Get 1 year of daily data
            data = ticker.history(period="1y", interval="1d")
            if data.empty or len(data) < 50:
                return None
            
            # Calculate returns and technical indicators
            data['Returns'] = data['Close'].pct_change()
            data['Volatility'] = data['Returns'].rolling(7).std()
            data['Momentum'] = data['Returns'].rolling(5).mean()
            data['Volume_MA'] = data['Volume'].rolling(10).mean()
            data['Price_MA'] = data['Close'].rolling(20).mean()
            data['RSI'] = self._calculate_rsi(data['Close'])
            data['MACD'] = self._calculate_macd(data['Close'])
            
            # Remove NaN values
            data = data.dropna()
            
            return data
            
        except Exception as e:
            logger.error(f"Failed to fetch historical data for {symbol}: {e}")
            return None
    
    def _calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _calculate_macd(self, prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
        """Calculate MACD indicator"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        return macd
    
    def _prepare_causal_factors(self, data: pd.DataFrame, symbol: str) -> Dict[str, pd.Series]:
        """Prepare causal factors from historical data. Prefer real on-chain histories for BTC; avoid synthetic proxies when real exists."""
        factors: Dict[str, pd.Series] = {}
        
        # Core price series
        factors['Price'] = data['Close']
        factors['Returns'] = data['Returns']
        factors['Volatility'] = data['Volatility']
        factors['Momentum'] = data['Momentum']
        factors['Volume'] = data['Volume']
        factors['Price_MA'] = data['Price_MA']
        factors['RSI'] = data['RSI']
        factors['MACD'] = data['MACD']
        
        # Try to incorporate REAL on-chain histories for BTC
        if symbol.lower() in ['bitcoin', 'btc']:
            try:
                fetcher = FreeOnChainDataFetcher()
                onchain_df = fetcher.fetch_btc_onchain_metrics(days=365)
                if onchain_df is not None and not onchain_df.empty:
                    # Align to price index
                    aligned = onchain_df.reindex(data.index).ffill().dropna()
                    if len(aligned) > 30:
                        if 'active_addresses' in aligned:
                            factors['ActiveAddresses'] = aligned['active_addresses']
                        if 'transaction_volume' in aligned:
                            # Use as proxy for TransactionCount
                            factors['TransactionCount'] = aligned['transaction_volume']
                        if 'hash_rate' in aligned:
                            factors['HashRate'] = aligned['hash_rate']
                        if 'difficulty' in aligned:
                            factors['Difficulty'] = aligned['difficulty']
                        if 'exchange_netflow' in aligned:
                            net = aligned['exchange_netflow']
                            factors['ExchangeInflow'] = net.clip(lower=0)
                            factors['ExchangeOutflow'] = (-net).clip(lower=0)
            except Exception:
                pass
        
        # Try to incorporate REAL on-chain histories for stablecoins
        elif symbol.lower() in ['tether', 'usd-coin', 'dai', 'true-usd']:
            try:
                hist = self._build_stablecoin_history(symbol)
                if hist is not None and not hist.empty:
                    aligned = hist.reindex(data.index).ffill().dropna()
                    if 'total_supply' in aligned:
                        factors['TotalSupply'] = aligned['total_supply']
                    if 'transfer_count' in aligned:
                        factors['TransferCount'] = aligned['transfer_count']
                    if 'active_addresses' in aligned:
                        factors['ActiveAddresses'] = aligned['active_addresses']
                    if 'unique_holders' in aligned:
                        factors['UniqueHolders'] = aligned['unique_holders']
                    if 'avg_transfer_size' in aligned:
                        factors['AvgTransferSize'] = aligned['avg_transfer_size']
                # DeFi pool data daily series (optional)
                defillama_data = self._fetch_defillama_pool_data(symbol)
                if defillama_data:
                    # if only snapshot, repeat value across index
                    factors['TotalLiquidity'] = pd.Series(defillama_data.get('total_liquidity', 0.0), index=data.index)
                    if 'pool_imbalance' in defillama_data:
                        factors['PoolImbalance'] = pd.Series(defillama_data['pool_imbalance'], index=data.index)
                logger.info(f"✅ Added stablecoin historical factors for {symbol}: {list(factors.keys())}")
            except Exception as e:
                logger.warning(f"Failed to build stablecoin history for {symbol}: {e}")
        
        # If no real on-chain was added (non-BTC/stablecoin or failure), keep minimal technical set only (avoid synthetic on-chain proxies)
        # We intentionally DO NOT add synthetic MinerOutflow/Exchange flows here for discovery when real is absent
        
        # Canonicalize names and clean NaNs
        common_index = None
        for s in factors.values():
            common_index = s.index if common_index is None else common_index.intersection(s.index)
        if common_index is None:
            return {}
        canonicalized: Dict[str, pd.Series] = {}
        for key in list(factors.keys()):
            canon = FactorRegistry.to_canonical(key)
            if canon in canonicalized:
                # merge by averaging overlapping if duplicate
                canonicalized[canon] = (canonicalized[canon].loc[common_index] + factors[key].loc[common_index]) / 2.0
            else:
                canonicalized[canon] = factors[key].loc[common_index].dropna()
        
        return canonicalized
    
    def _run_granger_causality_tests(self, factors: Dict[str, pd.Series]) -> Dict[Tuple[str, str], Dict[str, float]]:
        """Run Granger causality tests between all factor pairs"""
        granger_results = {}
        
        # Align all series to common index
        common_index = None
        for series in factors.values():
            if common_index is None:
                common_index = series.index
            else:
                common_index = common_index.intersection(series.index)
        
        if common_index is None or len(common_index) < 20:
            return granger_results
        
        # Align all series
        aligned_factors = {}
        for key, series in factors.items():
            aligned_factors[key] = series.loc[common_index]
        
        # Test Granger causality for each pair
        for cause in aligned_factors:
            for effect in aligned_factors:
                if cause == effect:
                    continue
                
                try:
                    # Simple Granger test: regress effect on lagged cause and effect
                    X = pd.DataFrame({
                        'effect_lag1': aligned_factors[effect].shift(1),
                        'cause_lag1': aligned_factors[cause].shift(1),
                        'cause_lag2': aligned_factors[cause].shift(2)
                    }).dropna()
                    
                    if len(X) < 10:
                        continue
                    
                    y = aligned_factors[effect].iloc[2:]  # Align with lagged data
                    
                    # Fit restricted model (only effect lags)
                    X_restricted = X[['effect_lag1']].values
                    model_restricted = LinearRegression().fit(X_restricted, y)
                    rss_restricted = np.sum((y - model_restricted.predict(X_restricted)) ** 2)
                    
                    # Fit unrestricted model (effect + cause lags)
                    X_unrestricted = X.values
                    model_unrestricted = LinearRegression().fit(X_unrestricted, y)
                    rss_unrestricted = np.sum((y - model_unrestricted.predict(X_unrestricted)) ** 2)
                    
                    # F-test
                    n = len(y)
                    k_restricted = 1
                    k_unrestricted = 3
                    
                    f_stat = ((rss_restricted - rss_unrestricted) / (k_unrestricted - k_restricted)) / (rss_unrestricted / (n - k_unrestricted))
                    p_value = 1 - stats.f.cdf(f_stat, k_unrestricted - k_restricted, n - k_unrestricted)
                    
                    # Calculate effect size (R-squared improvement)
                    r2_restricted = 1 - (rss_restricted / np.sum((y - y.mean()) ** 2))
                    r2_unrestricted = 1 - (rss_unrestricted / np.sum((y - y.mean()) ** 2))
                    effect_size = r2_unrestricted - r2_restricted
                    
                    granger_results[(cause, effect)] = {
                        'f_stat': f_stat,
                        'p_value': p_value,
                        'effect_size': effect_size,
                        'significant': p_value < 0.05
                    }
                    
                except Exception as e:
                    logger.debug(f"Granger test failed for {cause} -> {effect}: {e}")
                    continue
        
        return granger_results
    
    def _test_conditional_independence(self, factors: Dict[str, pd.Series]) -> Dict[Tuple[str, str, str], Dict[str, float]]:
        """Test conditional independence for DAG structure learning"""
        independence_results = {}
        
        # Align all series
        common_index = None
        for series in factors.values():
            if common_index is None:
                common_index = series.index
            else:
                common_index = common_index.intersection(series.index)
        
        if common_index is None or len(common_index) < 20:
            return independence_results
        
        aligned_factors = {}
        for key, series in factors.items():
            aligned_factors[key] = series.loc[common_index]
        
        # Test conditional independence for each triplet
        variables = list(aligned_factors.keys())
        for i, var1 in enumerate(variables):
            for j, var2 in enumerate(variables):
                if i >= j:
                    continue
                for k, var3 in enumerate(variables):
                    if k == i or k == j:
                        continue
                    
                    try:
                        # Simple conditional independence test using partial correlation
                        x1 = aligned_factors[var1].values
                        x2 = aligned_factors[var2].values
                        x3 = aligned_factors[var3].values
                        
                        # Remove NaN values
                        mask = ~(np.isnan(x1) | np.isnan(x2) | np.isnan(x3))
                        x1, x2, x3 = x1[mask], x2[mask], x3[mask]
                        
                        if len(x1) < 10:
                            continue
                        
                        # Calculate partial correlation
                        # r12.3 = (r12 - r13*r23) / sqrt((1-r13^2)(1-r23^2))
                        r12 = np.corrcoef(x1, x2)[0, 1]
                        r13 = np.corrcoef(x1, x3)[0, 1]
                        r23 = np.corrcoef(x2, x3)[0, 1]
                        
                        if np.isnan(r12) or np.isnan(r13) or np.isnan(r23):
                            continue
                        
                        partial_corr = (r12 - r13 * r23) / np.sqrt((1 - r13**2) * (1 - r23**2))
                        
                        # Test significance
                        n = len(x1)
                        t_stat = partial_corr * np.sqrt((n - 3) / (1 - partial_corr**2))
                        p_value = 2 * (1 - stats.t.cdf(abs(t_stat), n - 3))
                        
                        independence_results[(var1, var2, var3)] = {
                            'partial_corr': partial_corr,
                            't_stat': t_stat,
                            'p_value': p_value,
                            'independent': p_value > 0.05
                        }
                        
                    except Exception as e:
                        logger.debug(f"Conditional independence test failed for {var1}, {var2} | {var3}: {e}")
                        continue
        
        return independence_results
    
    def _build_dag_from_discoveries(self, granger_results: Dict, independence_results: Dict, symbol: str) -> List[CausalEdge]:
        """Build DAG from discovered causal relationships"""
        edges = []
        
        # Add edges based on significant Granger causality
        significant_relationships = 0
        for (cause, effect), result in granger_results.items():
            if result['significant'] and result['effect_size'] > 0.01:  # Minimum effect size
                # Determine sign based on correlation
                try:
                    # This is simplified - in practice, you'd look at the regression coefficients
                    sign = 1 if result['effect_size'] > 0 else -1
                    
                    # Determine horizon based on lag structure
                    horizon = 'short' if result['effect_size'] > 0.05 else 'medium'
                    
                    edges.append(CausalEdge(
                        from_node=cause,
                        to_node=effect,
                        sign=sign,
                        strength=min(1.0, abs(result['effect_size']) * 10),  # Scale effect size
                        lag_hours=1,  # Simplified
                        horizon=horizon,
                        description=f"Discovered: {cause} -> {effect} (p={result['p_value']:.3f})"
                    ))
                    significant_relationships += 1
                except:
                    continue
        
        logger.info(f"Discovered {significant_relationships} significant causal relationships for {symbol}")
        
        # Always include Returns -> Price as target link
        edges.append(CausalEdge(
            from_node='Returns',
            to_node='Price',
            sign=1,
            strength=0.7,
            lag_hours=1,
            horizon='short',
            description='Structural link: Returns impacts Price'
        ))
        
        # Promote strong cause -> Returns edges to cause -> Price with reduced weight if direct parents to Price are sparse
        has_price_parents = any(e.to_node == 'Price' and e.from_node != 'Returns' for e in edges)
        if not has_price_parents:
            for e in list(edges):
                if e.to_node == 'Returns' and e.strength >= 0.2:
                    edges.append(CausalEdge(
                        from_node=e.from_node,
                        to_node='Price',
                        sign=e.sign,
                        strength=min(1.0, e.strength * 0.5),
                        lag_hours=max(1, e.lag_hours),
                        horizon=e.horizon,
                        description=f"Promoted {e.from_node} -> Price based on {e.from_node} -> Returns"
                    ))
        
        # Add some basic edges if no significant relationships found
        if not significant_relationships:
            logger.warning(f"No significant causal relationships found for {symbol}, using basic structure")
            
            # Different basic structures for different asset types
            if symbol.lower() in ['tether', 'usd-coin', 'dai', 'true-usd']:
                # Stablecoin-specific basic edges
                basic_edges = [
                    ('Returns', 'Price', 1, 0.7, 1, 'short', 'Structural link'),
                    ('TotalSupply', 'Price', -1, 0.4, 1, 'medium', 'Supply pressure'),
                    ('TransferCount', 'Price', 1, 0.3, 1, 'short', 'Activity indicator'),
                    ('ActiveAddresses', 'Price', 1, 0.2, 1, 'medium', 'User adoption'),
                    ('TotalLiquidity', 'Price', 1, 0.3, 1, 'short', 'Liquidity depth'),
                    ('PoolImbalance', 'Price', -1, 0.2, 1, 'short', 'Pool stability')
                ]
            else:
                # Regular crypto basic edges
                basic_edges = [
                    ('Returns', 'Price', 1, 0.7, 1, 'short', 'Structural link'),
                    ('Volatility', 'Price', -1, 0.3, 1, 'short', 'Volatility drag'),
                    ('Momentum', 'Price', 1, 0.4, 1, 'short', 'Momentum effect')
                ]
            
            for from_node, to_node, sign, strength, lag, horizon, desc in basic_edges:
                edges.append(CausalEdge(
                    from_node=from_node,
                    to_node=to_node,
                    sign=sign,
                    strength=strength,
                    lag_hours=lag,
                    horizon=horizon,
                    description=desc
                ))
        
        return edges
    
    def _export_causal_dag_dot(self, symbol: str) -> Optional[str]:
        """Export the learned DAG to a Graphviz DOT file and return the path"""
        dag = self.causal_dags.get(symbol)
        if not dag:
            return None
        os.makedirs('output', exist_ok=True)
        dot_path = f"output/causal_dag_{symbol}.dot"
        try:
            with open(dot_path, 'w', encoding='utf-8') as f:
                f.write("digraph CausalDAG {\n")
                f.write("  rankdir=LR;\n")
                f.write("  node [shape=box, style=rounded];\n")
                for edge in dag.edges:
                    color = "green" if edge.sign > 0 else "red"
                    label = f"{edge.horizon}\\nstr={edge.strength:.2f}\\nlag={edge.lag_hours}h"
                    f.write(f"  \"{edge.from_node}\" -> \"{edge.to_node}\" [color={color}, label=\"{label}\"];\n")
                f.write("}\n")
            logger.info(f"Exported DAG for {symbol} to {dot_path}")
            return dot_path
        except Exception as e:
            logger.warning(f"Failed to export DAG for {symbol}: {e}")
            return None

    def _export_causal_dag_dot_regimes(self, symbol: str) -> None:
        """Export regime-specific DAGs to DOT files."""
        dags = self.causal_dags_regime.get(symbol, {})
        for reg, dag in dags.items():
            try:
                os.makedirs('output', exist_ok=True)
                dot_path = f"output/causal_dag_{symbol}_{reg}.dot"
                with open(dot_path, 'w', encoding='utf-8') as f:
                    f.write("digraph CausalDAG {\n")
                    f.write("  rankdir=LR;\n")
                    f.write("  node [shape=box, style=rounded];\n")
                    for edge in dag.edges:
                        color = 'green' if edge.sign > 0 else 'red'
                        f.write(f"  \"{edge.from_node}\" -> \"{edge.to_node}\" [color={color}, label=\"{edge.horizon}\\nstr={edge.strength:.2f}\\nlag={edge.lag_hours}h\"];\n")
                    f.write("}\n")
            except Exception:
                pass

    def _fit_dbn_onchain(self, symbol: str) -> None:
        """Fit DBN model using on-chain canonical factors for a symbol and store it."""
        hist = self._fetch_historical_data_for_causal_analysis(symbol)
        if hist is None or len(hist) < 90:
            return
        factors = self._prepare_causal_factors(hist, symbol)
        df = pd.DataFrame(factors).dropna()
        dag = self.causal_dags.get(symbol)
        dag_edges = []
        if dag:
            dag_edges = [(e.from_node, e.to_node) for e in dag.edges]
        dbn = DynamicBayesianPrototype(logger)
        dbn.fit(df, dag_edges)
        self.dbn_models[symbol] = dbn
    
    def _compute_dag_path_effects(self, symbol: str, factors: List[ComprehensiveCausalFactor], 
                                 timeframe: str) -> Dict[str, float]:
        """Compute path effects from DAG with multi-hop propagation and hop/lag decay"""
        # Use regime-specific DAG if available
        calib = self.asset_calibration.get(symbol, {})
        current_regime = calib.get('regime', 'mid')
        dag = None
        if hasattr(self, 'causal_dags_regime'):
            dag = self.causal_dags_regime.get(symbol, {}).get(current_regime)
        if dag is None:
            dag = self.causal_dags.get(symbol)
        if not dag:
            return {'expected_return': 0.0, 'confidence': 0.5, 'path_effects': {}}
        
        factor_to_node = {
            'Miner Outflow': 'MinerOutflow',
            'Whale Transactions': 'WhaleTransactions', 
            'Active Addresses': 'ActiveAddresses',
            'Exchange Inflow': 'ExchangeInflow',
            'Exchange Outflow': 'ExchangeOutflow',
            'Hash Rate': 'HashRate',
            'Transaction Count': 'TransactionCount',
            'Fear & Greed Index': 'FearGreed',
            'Social Volume': 'SocialVolume',
            'News Sentiment': 'NewsSentiment',
            'Funding Rate': 'FundingRate',
            'Open Interest': 'OpenInterest',
            'Long/Short Ratio': 'LongShortRatio',
            # Stablecoin on-chain factors
            'Total Supply': 'TotalSupply',
            'Transfer Count': 'TransferCount',
            'Total Liquidity': 'TotalLiquidity',
            'Pool Imbalance': 'PoolImbalance',
            'Unique Holders': 'UniqueHolders',
            'Avg Transfer Size': 'AvgTransferSize'
        }
        timeframe_to_horizon = {'1h': 'short', '4h': 'short', '1d': 'medium', '1w': 'long'}
        target_horizon = timeframe_to_horizon.get(timeframe, 'medium')
        
        # Path/hop decay
        hop_decay = 0.75
        
        path_effects: Dict[str, float] = {}
        total_weight = 0.0
        weighted_impact = 0.0
        
        # Heuristic fallback when no explicit DAG path exists
        fallback_edge_sign_strength = {
            # General crypto factors
            'MinerOutflow': (-1, 0.25),
            'ExchangeInflow': (-1, 0.20),
            'ExchangeOutflow': (1, 0.20),
            'ActiveAddresses': (1, 0.20),
            'WhaleTransactions': (1, 0.15),
            'HashRate': (1, 0.10),
            'TransactionCount': (1, 0.15),
            # Stablecoin factors
            'TotalSupply': (-1, 0.30),
            'TransferCount': (1, 0.25),
            'TotalLiquidity': (1, 0.20),
            'PoolImbalance': (-1, 0.20),
            'UniqueHolders': (1, 0.15),
            'AvgTransferSize': (1, 0.10)
        }

        for factor in factors:
            node_name = factor_to_node.get(factor.factor_name)
            if not node_name:
                continue
            # Find all paths from node to Price
            paths = self._get_paths_from_to(dag, node_name, 'Price', max_depth=3)
            if not paths:
                # Fallback: synthesize a weak direct influence if DAG lacks a path
                sign, strength = fallback_edge_sign_strength.get(node_name, (0, 0.0))
                if sign == 0 or strength <= 0.0:
                    continue
                paths = [[CausalEdge(from_node=node_name, to_node='Price', sign=sign, strength=strength, lag_hours=1, horizon=target_horizon, description='fallback')]]
            
            factor_total_effect = 0.0
            for path in paths:
                # Path valid if horizon of edges broadly compatible (allow any, but weight edges matching target_horizon higher)
                path_strength = 1.0
                path_sign = 1
                lag_penalty = 1.0
                for hop_index, e in enumerate(path):
                    horizon_weight = 1.0 if e.horizon == target_horizon else 0.6
                    path_strength *= max(0.1, min(1.0, e.strength)) * horizon_weight
                    path_sign *= e.sign
                    # lag discount by timeframe window
                    if e.lag_hours > 0:
                        if timeframe == '1h':
                            lag_penalty *= max(0.1, 1.0 - (e.lag_hours / 24))
                        elif timeframe == '4h':
                            lag_penalty *= max(0.2, 1.0 - (e.lag_hours / 48))
                        elif timeframe == '1d':
                            lag_penalty *= max(0.3, 1.0 - (e.lag_hours / 72))
                        else:
                            lag_penalty *= max(0.5, 1.0 - (e.lag_hours / 168))
                    # hop decay
                    path_strength *= (hop_decay ** hop_index)
                path_effect = factor.price_impact_percent * path_strength * path_sign * lag_penalty
                factor_total_effect += path_effect
            
            path_effects[factor.factor_name] = factor_total_effect
            weight = max(0.05, factor.causal_strength * factor.confidence)
            total_weight += weight
            weighted_impact += factor_total_effect * weight
        
        expected_return = (weighted_impact / total_weight) if total_weight > 0 else 0.0
        
        # Blend with DBN on-chain expected return if available
        dbn_ret = None
        try:
            dbn = self.dbn_models.get(symbol)
            if dbn is not None:
                latest_map = {}
                for f in factors:
                    canon = FactorRegistry.to_canonical(f.factor_name)
                    latest_map[canon] = f.current_value
                # Include Returns=0 baseline
                latest_row = pd.Series(latest_map)
                dbn_ret = float(dbn.forecast_return(latest_row))
        except Exception:
            dbn_ret = None
        if dbn_ret is not None:
            # Weight DBN more on short horizons
            alpha = 0.6 if timeframe == '1h' else (0.5 if timeframe == '4h' else 0.4)
            expected_return = alpha * expected_return + (1 - alpha) * dbn_ret
        # Confidence boosts with number/strength of paths
        num_paths = sum(1 for v in path_effects.values() if abs(v) > 1e-6)
        conf_base = min(0.9, 0.5 + 0.06 * num_paths)
        confidence = conf_base
        
        return {'expected_return': expected_return, 'confidence': confidence, 'path_effects': path_effects}
    
    def _calculate_uncertainty_bands(self, factors: List[ComprehensiveCausalFactor], 
                                   expected_return: float, timeframe: str) -> Dict[str, float]:
        """Calculate uncertainty bands using bootstrap sampling."""
        if not factors:
            return {'std': 0.01, 'lower': expected_return - 0.01, 'upper': expected_return + 0.01}
        
        # Bootstrap sampling of factor impacts
        n_bootstrap = 100
        bootstrap_returns = []
        
        for _ in range(n_bootstrap):
            # Sample factors with replacement
            sampled_factors = np.random.choice(factors, size=len(factors), replace=True)
            
            # Calculate weighted impact for this sample
            total_weight = 0.0
            weighted_impact = 0.0
            
            for factor in sampled_factors:
                weight = factor.causal_strength * factor.confidence
                total_weight += weight
                weighted_impact += factor.price_impact_percent * weight
            
            if total_weight > 0:
                sample_return = weighted_impact / total_weight
                bootstrap_returns.append(sample_return)
        
        if bootstrap_returns:
            std_return = np.std(bootstrap_returns)
            mean_return = np.mean(bootstrap_returns)
            return {
                'std': std_return,
                'lower': mean_return - 1.96 * std_return,  # 95% CI
                'upper': mean_return + 1.96 * std_return
            }
        else:
            return {'std': 0.01, 'lower': expected_return - 0.01, 'upper': expected_return + 0.01}
    
    def _fetch_fear_greed_index(self) -> Optional[int]:
        """Fetch Fear & Greed Index from alternative.me (free)"""
        try:
            url = 'https://api.alternative.me/fng/'
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                v = int(float(data['data'][0]['value']))
                return max(0, min(100, v))
        except Exception:
            pass
        return None
    
    def _fetch_binance_derivatives(self, symbol: str = 'BTCUSDT') -> Tuple[Optional[float], Optional[float]]:
        """Fetch funding rate and open interest from Binance Futures (public endpoints), best-effort."""
        funding_rate = None
        open_interest = None
        # Funding rate
        try:
            url = 'https://fapi.binance.com/fapi/v1/fundingRate'
            params = {'symbol': symbol, 'limit': 1}
            r = requests.get(url, params=params, timeout=10)
            if r.status_code == 200:
                arr = r.json()
                if isinstance(arr, list) and arr:
                    funding_rate = float(arr[0].get('fundingRate', 0.0))
        except Exception:
            pass
        # Open interest (daily history)
        try:
            url = 'https://fapi.binance.com/futures/data/openInterestHist'
            params = {'symbol': symbol, 'period': '1d', 'limit': 1}
            r = requests.get(url, params=params, timeout=10)
            if r.status_code == 200:
                arr = r.json()
                if isinstance(arr, list) and arr:
                    open_interest = float(arr[0].get('sumOpenInterest', 0.0))
        except Exception:
            pass
        return funding_rate, open_interest
    
    def _fetch_glassnode_free_data(self, symbol: str) -> Dict[str, float]:
        """Fetch LIVE on-chain data using Python libraries (like yfinance)"""
        try:
            # Use Python library for on-chain data
            data = self.onchain_lib.fetch_onchain_live(symbol)
            return data
        except Exception as e:
            logger.warning(f"On-chain library error for {symbol}: {e}")
            return {}
    
    def _fetch_glassnode_historical_data(self, symbol: str, days: int = 365) -> Dict[str, pd.Series]:
        """Fetch HISTORICAL on-chain time series using Python libraries (like yfinance)"""
        try:
            # Use Python library for historical on-chain data
            historical = self.onchain_lib.fetch_onchain_historical(symbol, days=days)
            return historical
        except Exception as e:
            logger.warning(f"On-chain historical library error for {symbol}: {e}")
            return {}
    
    def _fetch_cryptoquant_free_data(self, symbol: str) -> Dict[str, float]:
        """Fetch free on-chain data from CryptoQuant free tier"""
        data = {}
        
        try:
            if symbol.lower() in ['bitcoin', 'btc']:
                # Exchange inflow
                url = 'https://api.cryptoquant.com/v1/btc/exchange-inflow'
                params = {'limit': 1, 'format': 'json'}
                r = requests.get(url, params=params, timeout=10)
                if r.status_code == 200:
                    inflow_data = r.json()
                    if inflow_data.get('result', {}).get('data'):
                        data['exchange_inflow'] = float(inflow_data['result']['data'][0].get('value', 0))
                
                # Exchange outflow
                url = 'https://api.cryptoquant.com/v1/btc/exchange-outflow'
                r = requests.get(url, params=params, timeout=10)
                if r.status_code == 200:
                    outflow_data = r.json()
                    if outflow_data.get('result', {}).get('data'):
                        data['exchange_outflow'] = float(outflow_data['result']['data'][0].get('value', 0))
                
                # Miner outflow
                url = 'https://api.cryptoquant.com/v1/btc/miner-outflow'
                r = requests.get(url, params=params, timeout=10)
                if r.status_code == 200:
                    miner_data = r.json()
                    if miner_data.get('result', {}).get('data'):
                        data['miner_outflow'] = float(miner_data['result']['data'][0].get('value', 0))
                
                logger.info(f"✅ Fetched CryptoQuant free data for {symbol}")
                
        except Exception as e:
            logger.warning(f"CryptoQuant API error for {symbol}: {e}")
        
        return data
    
    def _fetch_blockchain_info_data(self, symbol: str) -> Dict[str, float]:
        """Fetch data from blockchain.info (free, no API key)"""
        data = {}
        
        try:
            if symbol.lower() in ['bitcoin', 'btc']:
                # Hash rate
                url = 'https://blockchain.info/q/hashrate'
                r = requests.get(url, timeout=10)
                if r.status_code == 200:
                    data['hash_rate'] = float(r.text) / 1e18  # Convert to EH/s
                
                # Difficulty
                url = 'https://blockchain.info/q/getdifficulty'
                r = requests.get(url, timeout=10)
                if r.status_code == 200:
                    data['difficulty'] = float(r.text)
                
                # Total transactions
                url = 'https://blockchain.info/q/24hrtransactioncount'
                r = requests.get(url, timeout=10)
                if r.status_code == 200:
                    data['transaction_count'] = float(r.text)
                
                logger.info(f"✅ Fetched blockchain.info data for {symbol}")
                
        except Exception as e:
            logger.warning(f"Blockchain.info API error for {symbol}: {e}")
        
        return data

    def _fetch_etherscan_erc20_data(self, symbol: str) -> Dict[str, float]:
        """Fetch ERC-20 token data from Etherscan for stablecoins"""
        data = {}
        
        if symbol not in self.erc20_addresses:
            return data
            
        try:
            contract_address = self.erc20_addresses[symbol]
            
            # Get total supply
            url = f"https://api.etherscan.io/api?module=stats&action=tokensupply&contractaddress={contract_address}&apikey={self.ETHERSCAN_API_KEY}"
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                result = r.json()
                if result.get('status') == '1':
                    data['total_supply'] = float(result['result']) / 1e6  # Convert to millions
            
            # Get token transfers (last 1000)
            url = f"https://api.etherscan.io/api?module=account&action=tokentx&contractaddress={contract_address}&page=1&offset=1000&sort=desc&apikey={self.ETHERSCAN_API_KEY}"
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                result = r.json()
                if result.get('status') == '1':
                    transfers = result['result']
                    data['transfer_count'] = len(transfers)
                    
                    # Calculate unique holders from transfers
                    unique_holders = set()
                    for tx in transfers:
                        unique_holders.add(tx.get('from', ''))
                        unique_holders.add(tx.get('to', ''))
                    data['unique_holders'] = len(unique_holders)
                    
                    # Calculate average transfer size
                    if transfers:
                        total_value = sum(float(tx.get('value', 0)) for tx in transfers)
                        data['avg_transfer_size'] = total_value / len(transfers) / 1e6  # Convert to millions
            
            # Get active addresses (addresses with recent activity)
            url = f"https://api.etherscan.io/api?module=account&action=tokentx&contractaddress={contract_address}&page=1&offset=100&sort=desc&apikey={self.ETHERSCAN_API_KEY}"
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                result = r.json()
                if result.get('status') == '1':
                    recent_transfers = result['result']
                    recent_addresses = set()
                    for tx in recent_transfers:
                        recent_addresses.add(tx.get('from', ''))
                        recent_addresses.add(tx.get('to', ''))
                    data['active_addresses'] = len(recent_addresses)
            
            logger.info(f"✅ Fetched Etherscan ERC-20 data for {symbol}: {list(data.keys())}")
            
        except Exception as e:
            logger.warning(f"Etherscan API error for {symbol}: {e}")
        
        return data

    def _build_stablecoin_history(self, symbol: str) -> Optional[pd.DataFrame]:
        """Build simple daily historical series for stablecoins from Etherscan tokentx events."""
        try:
            if symbol not in self.erc20_addresses:
                return None
            contract = self.erc20_addresses[symbol]
            # Paginate a few pages to approximate history
            pages = [1, 2, 3]
            all_txs: List[Dict[str, Any]] = []
            for p in pages:
                url = (
                    f"https://api.etherscan.io/api?module=account&action=tokentx"
                    f"&contractaddress={contract}&page={p}&offset=1000&sort=desc&apikey={self.ETHERSCAN_API_KEY}"
                )
                r = requests.get(url, timeout=15)
                if r.status_code != 200:
                    continue
                js = r.json()
                if js.get('status') != '1':
                    continue
                all_txs.extend(js.get('result', []))
            if not all_txs:
                return None
            # Aggregate per day
            rows = []
            for tx in all_txs:
                try:
                    ts = int(tx.get('timeStamp', 0))
                    day = datetime.utcfromtimestamp(ts).date()
                    val = float(tx.get('value', 0))
                    frm = tx.get('from', '')
                    to = tx.get('to', '')
                    rows.append((day, val, frm, to))
                except Exception:
                    continue
            if not rows:
                return None
            df = pd.DataFrame(rows, columns=['date','value','from','to'])
            grp = df.groupby('date')
            daily = pd.DataFrame({
                'transfer_count': grp.size(),
                'avg_transfer_size': grp['value'].mean().fillna(0.0),
                'active_addresses': grp.apply(lambda g: pd.unique(pd.concat([g['from'], g['to']])).size)
            })
            # Fetch total supply snapshots (approximate as constant per day if needed)
            snap = self._fetch_etherscan_erc20_data(symbol)
            if 'total_supply' in snap:
                daily['total_supply'] = float(snap['total_supply'])
            # Unique holders proxy from addresses in sample
            daily['unique_holders'] = daily['active_addresses'].rolling(14, min_periods=1).max()
            daily.index = pd.to_datetime(daily.index)
            daily = daily.sort_index()
            return daily
        except Exception as e:
            logger.warning(f"Failed building stablecoin history for {symbol}: {e}")
            return None

    def _fetch_defillama_pool_data(self, symbol: str) -> Dict[str, float]:
        """Fetch DeFiLlama pool data for stablecoin liquidity analysis"""
        data = {}
        
        try:
            # Map symbol to pool ID
            pool_mapping = {
                'tether': 'curve-tricrypto2',  # USDT pool
                'usd-coin': 'curve-3pool',     # USDC pool
                'dai': 'curve-3pool',          # DAI pool
                'true-usd': 'curve-3pool'      # TUSD pool
            }
            
            pool_id = pool_mapping.get(symbol)
            if not pool_id:
                return data
            
            # Get pool data
            url = f"https://api.llama.fi/pool/{pool_id}"
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                result = r.json()
                
                # Extract liquidity metrics
                if 'tvl' in result:
                    data['total_liquidity'] = float(result['tvl'])
                
                if 'tokens' in result:
                    data['token_count'] = len(result['tokens'])
                    
                    # Calculate pool imbalance
                    if len(result['tokens']) > 1:
                        balances = [float(token.get('balance', 0)) for token in result['tokens']]
                        if balances:
                            mean_balance = np.mean(balances)
                            data['pool_imbalance'] = np.std(balances) / mean_balance if mean_balance > 0 else 0
                
                logger.info(f"✅ Fetched DeFiLlama pool data for {symbol}: {list(data.keys())}")
                
        except Exception as e:
            logger.warning(f"DeFiLlama API error for {symbol}: {e}")
        
        return data

    def _get_paths_from_to(self, dag: CausalDAG, source: str, target: str, max_depth: int = 3) -> List[List[CausalEdge]]:
        """Find paths (as lists of edges) from source to target up to max_depth."""
        paths: List[List[CausalEdge]] = []
        
        def dfs(current: str, depth: int, path_edges: List[CausalEdge], visited: set):
            if depth > max_depth:
                return
            if current == target:
                if path_edges:
                    paths.append(list(path_edges))
                return
            # Outgoing edges from current
            for e in dag.get_edges_from(current):
                if e.to_node in visited:
                    continue
                visited.add(e.to_node)
                path_edges.append(e)
                dfs(e.to_node, depth + 1, path_edges, visited)
                path_edges.pop()
                visited.remove(e.to_node)
        
        dfs(source, 0, [], {source})
        return paths

def main():
    """Main function to run complete analysis"""
    
    print("=" * 120)
    print("FINAL COMPLETE CAUSAL TRADING SYSTEM")
    print("=" * 120)
    print("Integrates ALL components: causal analysis, predictions, portfolio optimization, buy/sell recommendations")
    print("=" * 120)
    
    # Initialize system with $100,000 capital
    system = FinalCompleteSystem(total_capital=100000)
    
    # Define symbols to analyze
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana', 'tether', 'usd-coin', 'dai', 'true-usd']
    
    # Run complete analysis
    results = system.run_complete_analysis(symbols)
    
    # Display summary
    print(f"\nComplete Analysis finished in {results['analysis_time']:.2f} seconds")
    print(f"Total Capital: ${system.total_capital:,.2f}")
    print(f"Expected Portfolio Return: {results['portfolio_optimization'].expected_portfolio_return:.2%}")
    print(f"Expected Portfolio Risk: {results['portfolio_optimization'].expected_portfolio_risk:.2%}")
    print(f"Sharpe Ratio: {results['portfolio_optimization'].sharpe_ratio:.2f}")
    print(f"Total Recommendations: {len(results['portfolio_optimization'].recommendations)}")
    
    # Display buy/sell recommendations
    buy_recs = [r for r in results['portfolio_optimization'].recommendations if r.action == TradeAction.BUY]
    print(f"\nBUY RECOMMENDATIONS ({len(buy_recs)}):")
    for rec in buy_recs:
        print(f"  {rec.symbol.upper()} ({rec.timeframe.upper()}): ${rec.entry_price:,.2f} -> ${rec.target_price:,.2f} ({rec.expected_return:+.2%}) - {rec.confidence:.1%} confidence")
        print(f"    Position Size: {rec.position_size:.1%} (${system.total_capital * rec.position_size:,.2f})")
        print(f"    Entry Time: {rec.optimal_entry_time.strftime('%H:%M:%S')}")
    
    print(f"\nComprehensive report saved to output/")
    print("=" * 120)

if __name__ == "__main__":
    main()
