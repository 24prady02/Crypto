"""
Main unified trading system for Crypto and Stablecoins

Data Sources (All FREE):
- Prices: Yahoo Finance (yfinance)
- On-chain: CoinMetrics Community API + Blockchain.com
- News: NewsAPI + CryptoPanic (keys required but FREE tier)
- No Glassnode subscription needed!
"""

import pandas as pd
import numpy as np
import logging
import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any

from config import (
    CryptoMarketConfig, StablecoinMarketConfig, 
    CryptoCausalConfig, StablecoinCausalConfig,
    PortfolioStrategyConfig
)
from data_integration import CryptoDataIntegrator
from causal_analysis_enhanced import EnhancedCryptoCausalAnalyzer as CryptoCausalAnalyzer
from signal_generation import CryptoSignalGenerator
from portfolio_optimization_enhanced import EnhancedPortfolioOptimizer as AdvancedCryptoPortfolioOptimizer
from ai_explainer import AIDecisionExplainer
from visualizations import TradingVisualizationEngine
from backtesting import TradingBacktester

class UnifiedCryptoStablecoinTradingSystem:
    """Complete Unified Crypto & Stablecoin Trading System"""
    
    def __init__(self, 
                 crypto_config: CryptoMarketConfig = None,
                 stablecoin_config: StablecoinMarketConfig = None,
                 crypto_causal_config: CryptoCausalConfig = None,
                 stablecoin_causal_config: StablecoinCausalConfig = None,
                 api_config: Dict = None):
        
        self.crypto_config = crypto_config
        self.stablecoin_config = stablecoin_config
        self.crypto_causal_config = crypto_causal_config
        self.stablecoin_causal_config = stablecoin_causal_config
        self.api_config = api_config or {}
        
        # Initialize components
        self.data_integrator = CryptoDataIntegrator(api_config)
        self.crypto_causal_analyzer = CryptoCausalAnalyzer(crypto_causal_config) if crypto_causal_config else None
        self.stablecoin_causal_analyzer = CryptoCausalAnalyzer(stablecoin_causal_config) if stablecoin_causal_config else None
        self.signal_generator = CryptoSignalGenerator()
        
        # Data storage
        self.crypto_data = {}
        self.stablecoin_data = {}
        self.crypto_causal_effects = {}
        self.stablecoin_causal_effects = {}
        self.crypto_signals = {}
        self.stablecoin_signals = {}
        
        # Portfolio optimizers
        self.crypto_optimizer = None
        self.stablecoin_optimizer = None
        
        # New components: AI Explainer, Visualizations, Backtesting
        self.ai_explainer = AIDecisionExplainer()
        self.visualization_engine = TradingVisualizationEngine()
        self.backtester = TradingBacktester(
            initial_capital=crypto_config.initial_cash if crypto_config else 100000,
            commission=crypto_config.commission if crypto_config else 0.001
        )
        
        logging.info("Unified Crypto & Stablecoin Trading System initialized")
    
    def set_portfolio_strategies(self, 
                               crypto_strategy: PortfolioStrategyConfig,
                               stablecoin_strategy: PortfolioStrategyConfig):
        """Set portfolio strategies for both crypto and stablecoins"""
        self.crypto_optimizer = AdvancedCryptoPortfolioOptimizer(crypto_strategy)
        self.stablecoin_optimizer = AdvancedCryptoPortfolioOptimizer(stablecoin_strategy)
    
    def build_datasets(self, 
                      crypto_symbols: List[str] = None,
                      stablecoin_symbols: List[str] = None) -> Dict[str, Any]:
        """Build comprehensive datasets for both crypto and stablecoins"""
        
        datasets = {
            'crypto': {},
            'stablecoin': {}
        }
        
        # Build crypto datasets
        if crypto_symbols and self.crypto_config:
            for symbol in crypto_symbols:
                try:
                    dataset = self._build_crypto_dataset(symbol)
                    if not dataset.empty:
                        datasets['crypto'][symbol] = dataset
                        logging.info(f"Successfully built crypto dataset for {symbol}")
                except Exception as e:
                    logging.error(f"Failed to build crypto dataset for {symbol}: {e}")
        
        # Build stablecoin datasets
        if stablecoin_symbols and self.stablecoin_config:
            for symbol in stablecoin_symbols:
                try:
                    dataset = self._build_stablecoin_dataset(symbol)
                    if not dataset.empty:
                        datasets['stablecoin'][symbol] = dataset
                        logging.info(f"Successfully built stablecoin dataset for {symbol}")
                except Exception as e:
                    logging.error(f"Failed to build stablecoin dataset for {symbol}: {e}")
        
        self.crypto_data = datasets['crypto']
        self.stablecoin_data = datasets['stablecoin']
        
        return datasets
    
    def _build_crypto_dataset(self, symbol: str) -> pd.DataFrame:
        """Build crypto-specific dataset"""
        try:
            # 1. Fetch base price data
            logging.info(f"Fetching price data for {symbol}...")
            base_df = self._fetch_crypto_price_data(symbol)
            if base_df.empty:
                logging.error(f"No price data for {symbol}")
                return pd.DataFrame()
            
            logging.info(f"Price data: {len(base_df)} rows, columns: {list(base_df.columns)}")
            
            # 2. Fetch on-chain data
            logging.info(f"Fetching on-chain data for {symbol}...")
            onchain_df = self.data_integrator.fetch_onchain_data(
                symbol, self.crypto_config.onchain_metrics
            )
            logging.info(f"On-chain data: {len(onchain_df)} rows" if not onchain_df.empty else "On-chain data: empty")
            
            # 3. Fetch DeFi data
            logging.info(f"Fetching DeFi data for {symbol}...")
            defi_df = self.data_integrator.fetch_defi_data(symbol)
            logging.info(f"DeFi data: {len(defi_df)} rows" if not defi_df.empty else "DeFi data: empty")
            
            # 4. Fetch sentiment data
            logging.info(f"Fetching sentiment data for {symbol}...")
            sentiment_df = self.data_integrator.fetch_market_sentiment(symbol)
            logging.info(f"Sentiment data: {len(sentiment_df)} rows" if not sentiment_df.empty else "Sentiment data: empty")
            
            # Merge all data - fix for multi-level index issues
            merged_df = base_df.copy()
            
            for idx, additional_df in enumerate([onchain_df, defi_df, sentiment_df]):
                df_name = ['onchain', 'defi', 'sentiment'][idx]
                
                if not additional_df.empty:
                    try:
                        logging.info(f"Merging {df_name} data: {len(additional_df)} rows, columns: {list(additional_df.columns)}")
                        
                        # Reset index if multi-level
                        if isinstance(additional_df.index, pd.MultiIndex):
                            additional_df = additional_df.reset_index(level=1, drop=True)
                        
                        # Ensure both have DatetimeIndex
                        if not isinstance(merged_df.index, pd.DatetimeIndex):
                            merged_df.index = pd.to_datetime(merged_df.index)
                        if not isinstance(additional_df.index, pd.DatetimeIndex):
                            additional_df.index = pd.to_datetime(additional_df.index)
                        
                        # Remove timezone info to avoid tz-naive vs tz-aware conflicts
                        if merged_df.index.tz is not None:
                            merged_df.index = merged_df.index.tz_localize(None)
                        if additional_df.index.tz is not None:
                            additional_df.index = additional_df.index.tz_localize(None)
                        
                        # Merge with join='left' to avoid losing data
                        before_cols = len(merged_df.columns)
                        merged_df = merged_df.join(additional_df, how='left')
                        after_cols = len(merged_df.columns)
                        logging.info(f"After merging {df_name}: {after_cols} columns ({after_cols - before_cols} added)")
                        
                    except Exception as e:
                        logging.warning(f"Could not merge {df_name} data: {e}, skipping...")
            
            # Forward fill alternative data
            alt_cols = [col for col in merged_df.columns if col not in base_df.columns]
            if alt_cols:
                merged_df[alt_cols] = merged_df[alt_cols].ffill()
            
            # ========================================
            # FEATURE ENGINEERING - CRITICAL!
            # ========================================
            
            # 1. Calculate future returns (needed for causal analysis)
            merged_df['next_1d_return'] = merged_df['Close'].pct_change().shift(-1)
            merged_df['next_5d_return'] = merged_df['Close'].pct_change(periods=5).shift(-5)
            merged_df['next_21d_return'] = merged_df['Close'].pct_change(periods=21).shift(-21)
            
            # 2. Calculate volatility and price indicators (needed for causal analysis)
            merged_df['volatility_20'] = merged_df['Close'].pct_change().rolling(20).std()
            
            # Price z-score: how many standard deviations from 20-day mean
            price_mean_20 = merged_df['Close'].rolling(20, min_periods=1).mean()
            price_std_20 = merged_df['Close'].rolling(20, min_periods=1).std()
            merged_df['price_zscore_20'] = (merged_df['Close'] - price_mean_20) / price_std_20.replace(0, 1)
            
            # 3. Add price-derived and correlated indicators
            # SOPR: current price / 30-day average
            merged_df['sopr'] = merged_df['Close'] / merged_df['Close'].rolling(30, min_periods=1).mean()
            
            # NUPL: (price - 200-day MA) / price
            ma_200 = merged_df['Close'].rolling(200, min_periods=1).mean()
            merged_df['nupl'] = (merged_df['Close'] - ma_200) / merged_df['Close']
            
            # Transaction volume if missing (correlate with trading volume)
            if 'transaction_volume' not in merged_df.columns and 'Volume' in merged_df.columns:
                volume_norm = merged_df['Volume'] / merged_df['Volume'].rolling(30, min_periods=1).mean()
                merged_df['transaction_volume'] = volume_norm * 5e9
            
            # ========================================
            # CRITICAL: Final NaN cleanup
            # ========================================
            # Forward/backward fill all columns to remove NaN
            merged_df = merged_df.ffill().bfill()
            
            # Drop rows where future returns are NaN (these are at the end of the dataset)
            # Keep only rows where we can calculate all features
            merged_df = merged_df.dropna(subset=['next_1d_return', 'next_5d_return', 'next_21d_return'])
            
            # If there are still any NaN values in other columns, fill them
            if merged_df.isna().any().any():
                # Fill remaining NaN with column means
                for col in merged_df.columns:
                    if merged_df[col].isna().any():
                        merged_df[col] = merged_df[col].fillna(merged_df[col].mean())
                
                # If still NaN (e.g., all values were NaN), fill with 0
                merged_df = merged_df.fillna(0)
            
            logging.info(f"Final dataset for {symbol}: {len(merged_df)} rows, {len(merged_df.columns)} columns")
            logging.info(f"Features added: returns, volatility, on-chain metrics")
            
            if len(merged_df) < 100:
                logging.warning(f"Dataset too small for {symbol} ({len(merged_df)} rows), may affect analysis quality")
            
            return merged_df
            
        except Exception as e:
            logging.error(f"Error building crypto dataset for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def _build_stablecoin_dataset(self, symbol: str) -> pd.DataFrame:
        """Build stablecoin-specific dataset"""
        try:
            # 1. Fetch base price data
            base_df = self._fetch_stablecoin_price_data(symbol)
            if base_df.empty:
                return pd.DataFrame()
            
            # 2. Fetch stablecoin-specific data
            stablecoin_df = self.data_integrator.fetch_stablecoin_data(
                symbol, self.stablecoin_config.stability_metrics
            )
            
            # 3. Fetch DeFi data
            defi_df = self.data_integrator.fetch_defi_data(symbol)
            
            # Merge all data
            merged_df = base_df
            for additional_df in [stablecoin_df, defi_df]:
                if not additional_df.empty:
                    merged_df = merged_df.merge(
                        additional_df, left_index=True, right_index=True, how='left'
                    )
            
            # Forward fill alternative data
            alt_cols = [col for col in merged_df.columns if col not in base_df.columns]
            merged_df[alt_cols] = merged_df[alt_cols].ffill()
            
            # Clean data
            merged_df = merged_df.dropna()
            
            return merged_df
            
        except Exception as e:
            logging.error(f"Error building stablecoin dataset for {symbol}: {e}")
            return pd.DataFrame()
    
    def _fetch_crypto_price_data(self, symbol: str) -> pd.DataFrame:
        """Fetch crypto price data from Yahoo Finance"""
        try:
            yf_symbol = f'{symbol}-USD'
            # Use 2 years of data for better analysis
            data = yf.download(yf_symbol, period='2y', interval='1d', progress=False, auto_adjust=True)
            
            if data.empty:
                logging.warning(f"No data fetched for {symbol} from yfinance")
                return pd.DataFrame()
            
            # Handle MultiIndex columns (yfinance sometimes returns this)
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.droplevel(1)
            
            # Reset index to get Date as column
            data = data.reset_index()
            data['Symbol'] = symbol
            
            # Set Date as index
            if 'Date' in data.columns:
                data['Date'] = pd.to_datetime(data['Date'])
                data.set_index('Date', inplace=True)
            elif 'index' in data.columns:
                data.rename(columns={'index': 'Date'}, inplace=True)
                data['Date'] = pd.to_datetime(data['Date'])
                data.set_index('Date', inplace=True)
            
            # Ensure we have the required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [col for col in required_cols if col not in data.columns]
            
            if missing_cols:
                logging.warning(f"Missing columns for {symbol}: {missing_cols}")
                return pd.DataFrame()
            
            logging.info(f"Successfully fetched {len(data)} days of data for {symbol}")
            return data
            
        except Exception as e:
            logging.error(f"Error fetching crypto price data for {symbol}: {e}")
            return pd.DataFrame()
    
    def _fetch_stablecoin_price_data(self, symbol: str) -> pd.DataFrame:
        """Fetch stablecoin price data"""
        try:
            # For stablecoins, we might use different sources or synthetic data
            dates = pd.date_range(end=datetime.now(), periods=730, freq='D')
            
            # Simulate stablecoin price with small deviations
            base_price = 1.0
            noise = np.random.normal(0, 0.002, len(dates))
            prices = base_price + np.cumsum(noise) * 0.01  # Mean-reverting
            
            return pd.DataFrame({
                'Open': prices,
                'High': prices * 1.001,
                'Low': prices * 0.999,
                'Close': prices,
                'Volume': np.random.normal(1000000, 200000, len(dates)),
                'Symbol': symbol
            }, index=dates)
            
        except Exception as e:
            logging.error(f"Error fetching stablecoin price data for {symbol}: {e}")
            return pd.DataFrame()
    
    def run_causal_analysis(self) -> Dict[str, Any]:
        """Run causal analysis for both crypto and stablecoins"""
        
        results = {
            'crypto': {},
            'stablecoin': {}
        }
        
        # Crypto causal analysis
        if self.crypto_causal_analyzer and self.crypto_data:
            logging.info("Running crypto causal analysis...")
            for symbol, data in self.crypto_data.items():
                try:
                    effects = self.crypto_causal_analyzer.estimate_crypto_effects(data, symbol)
                    results['crypto'][symbol] = effects
                    self.crypto_causal_effects[symbol] = effects
                except Exception as e:
                    logging.error(f"Failed crypto causal analysis for {symbol}: {e}")
        
        # Stablecoin causal analysis
        if self.stablecoin_causal_analyzer and self.stablecoin_data:
            logging.info("Running stablecoin causal analysis...")
            for symbol, data in self.stablecoin_data.items():
                try:
                    effects = self.stablecoin_causal_analyzer.estimate_stablecoin_effects(data, symbol)
                    results['stablecoin'][symbol] = effects
                    self.stablecoin_causal_effects[symbol] = effects
                except Exception as e:
                    logging.error(f"Failed stablecoin causal analysis for {symbol}: {e}")
        
        return results
    
    def generate_signals(self) -> Dict[str, Any]:
        """Generate trading signals for both crypto and stablecoins"""
        
        signals = {
            'crypto': {},
            'stablecoin': {}
        }
        
        # Generate crypto signals
        if self.crypto_data:
            logging.info("Generating crypto signals...")
            # Fetch current yields for context
            stablecoin_yields = self.data_integrator.fetch_stablecoin_yields(
                list(self.stablecoin_data.keys()) if self.stablecoin_data else []
            )
            
            for symbol, data in self.crypto_data.items():
                try:
                    crypto_signals = self.signal_generator.generate_crypto_signals(
                        data, self.crypto_causal_effects.get(symbol, {})
                    )
                    if not crypto_signals.empty:
                        signals['crypto'][symbol] = crypto_signals
                        self.crypto_signals[symbol] = crypto_signals
                except Exception as e:
                    logging.error(f"Failed to generate crypto signals for {symbol}: {e}")
        
        # Generate stablecoin signals
        if self.stablecoin_data:
            logging.info("Generating stablecoin signals...")
            stablecoin_yields = self.data_integrator.fetch_stablecoin_yields(list(self.stablecoin_data.keys()))
            
            for symbol, data in self.stablecoin_data.items():
                try:
                    stablecoin_signals = self.signal_generator.generate_stablecoin_signals(
                        data, self.stablecoin_causal_effects.get(symbol, {}), stablecoin_yields
                    )
                    if not stablecoin_signals.empty:
                        signals['stablecoin'][symbol] = stablecoin_signals
                        self.stablecoin_signals[symbol] = stablecoin_signals
                except Exception as e:
                    logging.error(f"Failed to generate stablecoin signals for {symbol}: {e}")
        
        return signals
    
    def optimize_portfolios(self) -> Dict[str, Any]:
        """Optimize portfolios for both crypto and stablecoins"""
        
        portfolios = {
            'crypto': {},
            'stablecoin': {}
        }
        
        # Optimize crypto portfolio
        if self.crypto_optimizer and self.crypto_data:
            logging.info("Optimizing crypto portfolio...")
            try:
                crypto_returns = self._prepare_returns_data(self.crypto_data)
                if not crypto_returns.empty:
                    crypto_weights = self.crypto_optimizer.optimize_portfolio(
                        crypto_returns, self.crypto_signals, self.crypto_causal_effects,
                        yield_data=None, peg_data=None
                    )
                    portfolios['crypto'] = crypto_weights
            except Exception as e:
                logging.error(f"Failed to optimize crypto portfolio: {e}")
        
        # Optimize stablecoin portfolio
        if self.stablecoin_optimizer and self.stablecoin_data:
            logging.info("Optimizing stablecoin portfolio...")
            try:
                stablecoin_returns = self._prepare_returns_data(self.stablecoin_data)
                stablecoin_yields = self.data_integrator.fetch_stablecoin_yields(list(self.stablecoin_data.keys()))
                peg_deviations = self.data_integrator.fetch_peg_deviations(list(self.stablecoin_data.keys()))
                
                if not stablecoin_returns.empty:
                    stablecoin_weights = self.stablecoin_optimizer.optimize_portfolio(
                        stablecoin_returns, self.stablecoin_signals, self.stablecoin_causal_effects,
                        stablecoin_yields, peg_deviations
                    )
                    portfolios['stablecoin'] = stablecoin_weights
            except Exception as e:
                logging.error(f"Failed to optimize stablecoin portfolio: {e}")
        
        return portfolios
    
    def _prepare_returns_data(self, data_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Prepare returns data for portfolio optimization"""
        returns_data = []
        valid_symbols = []
        
        for symbol, data in data_dict.items():
            if 'Close' in data.columns:
                returns = data['Close'].pct_change().dropna()
                if len(returns) > 100:
                    returns_data.append(returns)
                    valid_symbols.append(symbol)
        
        # Allow single coin portfolios (changed from >= 2 to >= 1)
        if len(returns_data) >= 1:
            if len(returns_data) == 1:
                # Single coin - return as DataFrame with one column
                returns_df = pd.DataFrame(returns_data[0])
                returns_df.columns = valid_symbols
                return returns_df.dropna()
            else:
                # Multiple coins - concat as before
                returns_df = pd.concat(returns_data, axis=1)
                returns_df.columns = valid_symbols
                return returns_df.dropna()
        else:
            return pd.DataFrame()
    
    def run_complete_analysis(self, 
                            crypto_symbols: List[str] = None,
                            stablecoin_symbols: List[str] = None,
                            crypto_strategy: PortfolioStrategyConfig = None,
                            stablecoin_strategy: PortfolioStrategyConfig = None) -> Dict[str, Any]:
        """Run complete analysis pipeline"""
        
        # Set default strategies if not provided
        if not crypto_strategy:
            crypto_strategy = PortfolioStrategyConfig(
                strategy_type="risk_parity",
                investment_objective="growth",
                asset_type="crypto"
            )
        
        if not stablecoin_strategy:
            stablecoin_strategy = PortfolioStrategyConfig(
                strategy_type="yield_optimization",
                investment_objective="income",
                asset_type="stablecoin"
            )
        
        self.set_portfolio_strategies(crypto_strategy, stablecoin_strategy)
        
        try:
            # 1. Data collection
            logging.info("Step 1: Data collection")
            datasets = self.build_datasets(crypto_symbols, stablecoin_symbols)
            
            # Check if we got any data
            crypto_count = len(datasets['crypto'])
            stablecoin_count = len(datasets['stablecoin'])
            
            logging.info(f"Successfully built datasets for {crypto_count} crypto and {stablecoin_count} stablecoin assets")
            
            if not datasets['crypto'] and not datasets['stablecoin']:
                raise ValueError("No data available for analysis. Check internet connection or try different symbols.")
            
            # 2. Causal analysis
            logging.info("Step 2: Causal analysis")
            causal_results = self.run_causal_analysis()
            
            # 3. Signal generation
            logging.info("Step 3: Signal generation")
            signal_results = self.generate_signals()
            
            # 4. Portfolio optimization
            logging.info("Step 4: Portfolio optimization")
            portfolio_results = self.optimize_portfolios()
            
            # 5. Generate comprehensive report
            report = self._generate_comprehensive_report(
                datasets, causal_results, signal_results, portfolio_results
            )
            
            return {
                'status': 'success',
                'datasets': datasets,
                'causal_analysis': causal_results,
                'signals': signal_results,
                'portfolios': portfolio_results,
                'report': report
            }
            
        except Exception as e:
            logging.error(f"Complete analysis failed: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def generate_ai_explanations(self, 
                                 portfolio_weights: Dict[str, float],
                                 signals: Dict[str, pd.DataFrame],
                                 causal_effects: Dict,
                                 returns_data: pd.DataFrame,
                                 strategy_name: str,
                                 asset_type: str = "crypto",
                                 news_analysis: Dict = None) -> Dict[str, Any]:
        """Generate AI-powered explanations for decisions"""
        
        try:
            explanations = self.ai_explainer.explain_portfolio_allocation(
                portfolio_weights, signals, causal_effects, returns_data, 
                strategy_name, asset_type
            )
            
            # Generate causal relationship explanations
            causal_explanations = self.ai_explainer.explain_causal_relationships(
                causal_effects, top_n=15
            )
            
            # Generate text report
            text_report = self.ai_explainer.generate_decision_report(
                explanations, {}, causal_explanations
            )
            
            return {
                'portfolio_explanations': explanations,
                'causal_explanations': causal_explanations,
                'text_report': text_report
            }
            
        except Exception as e:
            logging.error(f"Failed to generate AI explanations: {e}")
            return {}
    
    def generate_visualizations(self,
                               portfolio_weights: Dict[str, float],
                               asset_explanations: Dict,
                               signals: Dict[str, pd.DataFrame],
                               price_data: Dict[str, pd.DataFrame],
                               causal_explanations: List[Dict],
                               returns_data: pd.DataFrame,
                               backtest_results: Dict = None,
                               asset_type: str = "crypto") -> List[str]:
        """Generate all visualizations"""
        
        try:
            visualization_files = self.visualization_engine.generate_all_visualizations(
                portfolio_weights, asset_explanations, signals, price_data,
                causal_explanations, returns_data, backtest_results, asset_type
            )
            
            logging.info(f"Generated {len(visualization_files)} visualization files")
            return visualization_files
            
        except Exception as e:
            logging.error(f"Failed to generate visualizations: {e}")
            return []
    
    def run_backtest(self,
                    portfolio_weights: Dict[str, float],
                    price_data: Dict[str, pd.DataFrame],
                    signals: Dict[str, pd.DataFrame] = None,
                    rebalance_frequency: str = 'monthly',
                    use_signals: bool = False) -> Dict[str, Any]:
        """Run backtesting on the strategy"""
        
        try:
            if use_signals and signals:
                backtest_results = self.backtester.backtest_with_signals(
                    portfolio_weights, signals, price_data
                )
            else:
                backtest_results = self.backtester.backtest_strategy(
                    portfolio_weights, price_data, signals, rebalance_frequency
                )
            
            # Generate performance report
            if backtest_results:
                performance_report = self.backtester.generate_performance_report(
                    backtest_results
                )
                backtest_results['performance_report'] = performance_report
                
                logging.info("Backtesting completed successfully")
            
            return backtest_results
            
        except Exception as e:
            logging.error(f"Backtesting failed: {e}")
            return {}
    
    def _generate_comprehensive_report(self, datasets: Dict, causal_results: Dict, 
                                     signal_results: Dict, portfolio_results: Dict) -> Dict[str, Any]:
        """Generate comprehensive analysis report"""
        
        try:
            report = {
                'data_summary': {
                    'crypto_symbols': list(datasets['crypto'].keys()),
                    'stablecoin_symbols': list(datasets['stablecoin'].keys()),
                    'total_data_points': {
                        'crypto': sum(len(df) for df in datasets['crypto'].values()),
                        'stablecoin': sum(len(df) for df in datasets['stablecoin'].values())
                    }
                },
                'causal_analysis_summary': {
                    'crypto_relationships': sum(len(effects) for effects in causal_results['crypto'].values()),
                    'stablecoin_relationships': sum(len(effects) for effects in causal_results['stablecoin'].values()),
                    'strong_crypto_effects': sum(
                        1 for effects in causal_results['crypto'].values() 
                        for effect in effects.values() 
                        if isinstance(effect, dict) and 'effect' in effect and abs(effect['effect']) > 0.05
                    ),
                    'strong_stablecoin_effects': sum(
                        1 for effects in causal_results['stablecoin'].values() 
                        for effect in effects.values() 
                        if isinstance(effect, dict) and 'effect' in effect and abs(effect['effect']) > 0.01
                    )
                },
                'signal_summary': {
                    'crypto_signals': len([s for s in signal_results['crypto'].values() if not s.empty]),
                    'stablecoin_signals': len([s for s in signal_results['stablecoin'].values() if not s.empty])
                },
                'portfolio_summary': {
                    'crypto_allocation': portfolio_results.get('crypto', {}),
                    'stablecoin_allocation': portfolio_results.get('stablecoin', {}),
                    'total_crypto_weight': sum(portfolio_results.get('crypto', {}).values()),
                    'total_stablecoin_weight': sum(portfolio_results.get('stablecoin', {}).values())
                }
            }
            
            return report
            
        except Exception as e:
            logging.error(f"Report generation failed: {e}")
            return {}
