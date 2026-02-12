"""
Main execution functions for the Crypto Trading System

Data Sources (100% FREE):
- Prices: Yahoo Finance
- On-chain: CoinMetrics + Blockchain.com (NO payment needed!)
- News: NewsAPI + CryptoPanic (FREE tier)
"""

import pandas as pd
import numpy as np
import logging
import warnings
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any

# Import all necessary modules
from config import (
    CryptoMarketConfig, StablecoinMarketConfig, 
    CryptoCausalConfig, StablecoinCausalConfig,
    PortfolioStrategyConfig, get_api_config
)
from trading_system import UnifiedCryptoStablecoinTradingSystem
from portfolio_optimization import PortfolioStrategySelector

# Set up comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crypto_trading_system.log'),
        logging.StreamHandler()
    ]
)

# Suppress warnings
warnings.filterwarnings('ignore')

def main_crypto_stablecoin_integration():
    """Main function demonstrating integrated crypto and stablecoin trading"""
    
    print("🚀 Running Unified Crypto & Stablecoin Trading System...")
    
    # Configuration
    crypto_config = CryptoMarketConfig(
        symbols=['BTC', 'ETH', 'ADA', 'SOL', 'DOT'],
        initial_cash=50000,
        commission=0.001
    )
    
    stablecoin_config = StablecoinMarketConfig(
        symbols=['USDT', 'USDC', 'DAI', 'BUSD'],
        initial_cash=50000,
        commission=0.001
    )
    
    crypto_causal_config = CryptoCausalConfig(
        model_type='dml',
        confidence_threshold=0.90
    )
    
    stablecoin_causal_config = StablecoinCausalConfig(
        model_type='dml',
        confidence_threshold=0.90
    )
    
    # Portfolio strategies
    crypto_strategy = PortfolioStrategyConfig(
        strategy_type="hierarchical_rp",
        investment_objective="growth",
        risk_tolerance="medium",
        asset_type="crypto"
    )
    
    stablecoin_strategy = PortfolioStrategyConfig(
        strategy_type="yield_optimization",
        investment_objective="income",
        risk_tolerance="low",
        asset_type="stablecoin"
    )
    
    # Initialize system with API configuration
    api_config = get_api_config()
    trading_system = UnifiedCryptoStablecoinTradingSystem(
        crypto_config=crypto_config,
        stablecoin_config=stablecoin_config,
        crypto_causal_config=crypto_causal_config,
        stablecoin_causal_config=stablecoin_causal_config,
        api_config=api_config
    )
    
    # Run complete analysis
    results = trading_system.run_complete_analysis(
        crypto_symbols=crypto_config.symbols,
        stablecoin_symbols=stablecoin_config.symbols,
        crypto_strategy=crypto_strategy,
        stablecoin_strategy=stablecoin_strategy
    )
    
    if results['status'] == 'success':
        print("\n" + "="*70)
        print("🎯 UNIFIED CRYPTO & STABLECOIN TRADING RESULTS")
        print("="*70)
        
        # Display portfolio allocations
        crypto_portfolio = results['portfolios']['crypto']
        stablecoin_portfolio = results['portfolios']['stablecoin']
        
        print(f"\n📊 CRYPTO PORTFOLIO ALLOCATION:")
        for asset, weight in sorted(crypto_portfolio.items(), key=lambda x: x[1], reverse=True):
            print(f"  {asset}: {weight:.2%}")
        
        print(f"\n💰 STABLECOIN PORTFOLIO ALLOCATION:")
        for asset, weight in sorted(stablecoin_portfolio.items(), key=lambda x: x[1], reverse=True):
            print(f"  {asset}: {weight:.2%}")
        
        # Display key metrics
        report = results['report']
        print(f"\n📈 KEY METRICS:")
        print(f"Crypto Assets Analyzed: {len(report['data_summary']['crypto_symbols'])}")
        print(f"Stablecoin Assets Analyzed: {len(report['data_summary']['stablecoin_symbols'])}")
        print(f"Crypto Causal Relationships: {report['causal_analysis_summary']['crypto_relationships']}")
        print(f"Stablecoin Causal Relationships: {report['causal_analysis_summary']['stablecoin_relationships']}")
        print(f"Strong Crypto Effects: {report['causal_analysis_summary']['strong_crypto_effects']}")
        print(f"Strong Stablecoin Effects: {report['causal_analysis_summary']['strong_stablecoin_effects']}")
        
        # Display strategy information
        print(f"\n🎯 STRATEGY SUMMARY:")
        print(f"Crypto Strategy: {crypto_strategy.strategy_type} ({crypto_strategy.investment_objective})")
        print(f"Stablecoin Strategy: {stablecoin_strategy.strategy_type} ({stablecoin_strategy.investment_objective})")
        
        # Calculate combined portfolio metrics
        total_crypto_weight = report['portfolio_summary']['total_crypto_weight']
        total_stablecoin_weight = report['portfolio_summary']['total_stablecoin_weight']
        print(f"\n⚖️  COMBINED PORTFOLIO:")
        print(f"Crypto Allocation: {total_crypto_weight:.1%}")
        print(f"Stablecoin Allocation: {total_stablecoin_weight:.1%}")
        print(f"Risk Profile: {'Balanced' if total_stablecoin_weight > 0.3 else 'Growth'}")
        
    else:
        print(f"❌ Analysis failed: {results.get('error', 'Unknown error')}")

def main_mixed_portfolio_strategies():
    """Demonstrate different portfolio strategies for different investor profiles"""
    
    print("\n" + "="*70)
    print("🎯 MIXED PORTFOLIO STRATEGIES FOR DIFFERENT INVESTOR PROFILES")
    print("="*70)
    
    investor_profiles = {
        'conservative_retail': {
            'risk_tolerance': 'low',
            'investment_objective': 'capital_preservation',
            'asset_type': 'mixed'
        },
        'balanced_investor': {
            'risk_tolerance': 'medium',
            'investment_objective': 'balanced',
            'asset_type': 'mixed'
        },
        'aggressive_trader': {
            'risk_tolerance': 'high',
            'investment_objective': 'aggressive_growth',
            'asset_type': 'mixed'
        },
        'yield_farmer': {
            'risk_tolerance': 'medium',
            'investment_objective': 'income',
            'asset_type': 'stablecoin'
        }
    }
    
    strategy_selector = PortfolioStrategySelector()
    
    for profile_name, profile in investor_profiles.items():
        print(f"\n👤 {profile_name.upper()} PROFILE:")
        print(f"  Risk Tolerance: {profile['risk_tolerance']}")
        print(f"  Investment Objective: {profile['investment_objective']}")
        print(f"  Asset Type: {profile['asset_type']}")
        
        # Select strategies
        if profile['asset_type'] == 'mixed':
            crypto_strategy = strategy_selector.select_strategy({**profile, 'asset_type': 'crypto'})
            stablecoin_strategy = strategy_selector.select_strategy({**profile, 'asset_type': 'stablecoin'})
            
            print(f"  Crypto Strategy: {crypto_strategy.strategy_type}")
            print(f"  Stablecoin Strategy: {stablecoin_strategy.strategy_type}")
            
            # Suggested allocation based on risk profile
            if profile['risk_tolerance'] == 'low':
                crypto_allocation = 0.3
                stablecoin_allocation = 0.7
            elif profile['risk_tolerance'] == 'medium':
                crypto_allocation = 0.6
                stablecoin_allocation = 0.4
            else:  # high risk
                crypto_allocation = 0.8
                stablecoin_allocation = 0.2
            
            print(f"  Suggested Allocation:")
            print(f"    Crypto: {crypto_allocation:.0%}")
            print(f"    Stablecoins: {stablecoin_allocation:.0%}")
            
        else:  # Stablecoin only
            strategy = strategy_selector.select_strategy(profile)
            print(f"  Strategy: {strategy.strategy_type}")
            print(f"  Focus: Yield optimization and stability")

def run_custom_analysis(crypto_symbols: List[str] = None, 
                       stablecoin_symbols: List[str] = None,
                       crypto_strategy_type: str = "risk_parity",
                       stablecoin_strategy_type: str = "yield_optimization",
                       investment_objective: str = "growth"):
    """Run custom analysis with user-specified parameters"""
    
    print(f"\n🔧 Running Custom Analysis...")
    print(f"Crypto Symbols: {crypto_symbols}")
    print(f"Stablecoin Symbols: {stablecoin_symbols}")
    print(f"Crypto Strategy: {crypto_strategy_type}")
    print(f"Stablecoin Strategy: {stablecoin_strategy_type}")
    print(f"Investment Objective: {investment_objective}")
    
    # Set default symbols if not provided
    if not crypto_symbols:
        crypto_symbols = ['BTC', 'ETH', 'ADA', 'SOL', 'DOT']
    if not stablecoin_symbols:
        stablecoin_symbols = ['USDT', 'USDC', 'DAI', 'BUSD']
    
    # Configuration
    crypto_config = CryptoMarketConfig(
        symbols=crypto_symbols,
        initial_cash=50000,
        commission=0.001
    )
    
    stablecoin_config = StablecoinMarketConfig(
        symbols=stablecoin_symbols,
        initial_cash=50000,
        commission=0.001
    )
    
    crypto_causal_config = CryptoCausalConfig(
        model_type='dml',
        confidence_threshold=0.90
    )
    
    stablecoin_causal_config = StablecoinCausalConfig(
        model_type='dml',
        confidence_threshold=0.90
    )
    
    # Portfolio strategies
    crypto_strategy = PortfolioStrategyConfig(
        strategy_type=crypto_strategy_type,
        investment_objective=investment_objective,
        risk_tolerance="medium",
        asset_type="crypto"
    )
    
    stablecoin_strategy = PortfolioStrategyConfig(
        strategy_type=stablecoin_strategy_type,
        investment_objective="income",
        risk_tolerance="low",
        asset_type="stablecoin"
    )
    
    # Initialize system with API configuration
    api_config = get_api_config()
    trading_system = UnifiedCryptoStablecoinTradingSystem(
        crypto_config=crypto_config,
        stablecoin_config=stablecoin_config,
        crypto_causal_config=crypto_causal_config,
        stablecoin_causal_config=stablecoin_causal_config,
        api_config=api_config
    )
    
    # Run complete analysis
    results = trading_system.run_complete_analysis(
        crypto_symbols=crypto_symbols,
        stablecoin_symbols=stablecoin_symbols,
        crypto_strategy=crypto_strategy,
        stablecoin_strategy=stablecoin_strategy
    )
    
    return results

def display_results_summary(results: Dict[str, Any]):
    """Display a summary of analysis results"""
    
    if results['status'] != 'success':
        print(f"❌ Analysis failed: {results.get('error', 'Unknown error')}")
        return
    
    print("\n" + "="*70)
    print("📊 ANALYSIS RESULTS SUMMARY")
    print("="*70)
    
    # Portfolio allocations
    crypto_portfolio = results['portfolios']['crypto']
    stablecoin_portfolio = results['portfolios']['stablecoin']
    
    if crypto_portfolio:
        print(f"\n📈 CRYPTO PORTFOLIO:")
        for asset, weight in sorted(crypto_portfolio.items(), key=lambda x: x[1], reverse=True):
            print(f"  {asset}: {weight:.2%}")
    
    if stablecoin_portfolio:
        print(f"\n💰 STABLECOIN PORTFOLIO:")
        for asset, weight in sorted(stablecoin_portfolio.items(), key=lambda x: x[1], reverse=True):
            print(f"  {asset}: {weight:.2%}")
    
    # Key metrics
    report = results['report']
    print(f"\n📊 KEY METRICS:")
    print(f"Total Crypto Assets: {len(report['data_summary']['crypto_symbols'])}")
    print(f"Total Stablecoin Assets: {len(report['data_summary']['stablecoin_symbols'])}")
    print(f"Causal Relationships Found: {report['causal_analysis_summary']['crypto_relationships'] + report['causal_analysis_summary']['stablecoin_relationships']}")
    print(f"Strong Effects Identified: {report['causal_analysis_summary']['strong_crypto_effects'] + report['causal_analysis_summary']['strong_stablecoin_effects']}")

def main_with_ai_explanations_and_visualizations():
    """Main function demonstrating AI explanations, visualizations, and backtesting"""
    
    print("\n" + "="*70)
    print("🤖 AI-POWERED TRADING SYSTEM WITH EXPLANATIONS & VISUALIZATIONS")
    print("="*70)
    
    # Configuration
    crypto_config = CryptoMarketConfig(
        symbols=['BTC', 'ETH', 'SOL'],
        initial_cash=100000,
        commission=0.001
    )
    
    stablecoin_config = StablecoinMarketConfig(
        symbols=['USDT', 'USDC', 'DAI'],
        initial_cash=50000,
        commission=0.001
    )
    
    crypto_causal_config = CryptoCausalConfig(
        model_type='dml',
        confidence_threshold=0.90
    )
    
    stablecoin_causal_config = StablecoinCausalConfig(
        model_type='dml',
        confidence_threshold=0.90
    )
    
    # Portfolio strategies
    crypto_strategy = PortfolioStrategyConfig(
        strategy_type="risk_parity",
        investment_objective="growth",
        risk_tolerance="medium",
        asset_type="crypto"
    )
    
    stablecoin_strategy = PortfolioStrategyConfig(
        strategy_type="yield_optimization",
        investment_objective="income",
        risk_tolerance="low",
        asset_type="stablecoin"
    )
    
    # Initialize system
    api_config = get_api_config()
    trading_system = UnifiedCryptoStablecoinTradingSystem(
        crypto_config=crypto_config,
        stablecoin_config=stablecoin_config,
        crypto_causal_config=crypto_causal_config,
        stablecoin_causal_config=stablecoin_causal_config,
        api_config=api_config
    )
    
    # Run complete analysis
    print("\n📊 Running complete analysis...")
    results = trading_system.run_complete_analysis(
        crypto_symbols=crypto_config.symbols,
        stablecoin_symbols=stablecoin_config.symbols,
        crypto_strategy=crypto_strategy,
        stablecoin_strategy=stablecoin_strategy
    )
    
    if results['status'] != 'success':
        print(f"❌ Analysis failed: {results.get('error', 'Unknown error')}")
        return
    
    print("✅ Analysis complete!\n")
    
    # Generate AI Explanations for Crypto Portfolio
    print("🤖 Generating AI explanations for crypto portfolio...")
    
    crypto_portfolio = results['portfolios']['crypto']
    crypto_data = results['datasets']['crypto']
    crypto_signals = results['signals']['crypto']
    crypto_causal = results['causal_analysis']['crypto']
    
    # Prepare returns data
    crypto_returns = trading_system._prepare_returns_data(crypto_data)
    
    if crypto_portfolio and not crypto_returns.empty:
        crypto_explanations = trading_system.generate_ai_explanations(
            portfolio_weights=crypto_portfolio,
            signals=crypto_signals,
            causal_effects=crypto_causal,
            returns_data=crypto_returns,
            strategy_name=crypto_strategy.strategy_type,
            asset_type="crypto"
        )
        
        if 'text_report' in crypto_explanations:
            print("\n" + crypto_explanations['text_report'])
        
        # Run backtesting on crypto portfolio
        print("\n📈 Running backtest on crypto portfolio...")
        crypto_backtest = trading_system.run_backtest(
            portfolio_weights=crypto_portfolio,
            price_data=crypto_data,
            signals=crypto_signals,
            rebalance_frequency='monthly',
            use_signals=False
        )
        
        if crypto_backtest and 'performance_report' in crypto_backtest:
            print("\n" + crypto_backtest['performance_report'])
        
        # Generate visualizations
        print("\n📊 Generating visualizations...")
        
        asset_explanations = crypto_explanations.get('portfolio_explanations', {}).get('asset_explanations', {})
        causal_explanations = crypto_explanations.get('causal_explanations', [])
        
        viz_files = trading_system.generate_visualizations(
            portfolio_weights=crypto_portfolio,
            asset_explanations=asset_explanations,
            signals=crypto_signals,
            price_data=crypto_data,
            causal_explanations=causal_explanations,
            returns_data=crypto_returns,
            backtest_results=crypto_backtest,
            asset_type="crypto"
        )
        
        print(f"\n✅ Generated {len(viz_files)} visualization files:")
        for viz_file in viz_files:
            print(f"   📁 {viz_file}")
    
    # Generate AI Explanations for Stablecoin Portfolio
    print("\n\n💰 Generating AI explanations for stablecoin portfolio...")
    
    stablecoin_portfolio = results['portfolios']['stablecoin']
    stablecoin_data = results['datasets']['stablecoin']
    stablecoin_signals = results['signals']['stablecoin']
    stablecoin_causal = results['causal_analysis']['stablecoin']
    
    stablecoin_returns = trading_system._prepare_returns_data(stablecoin_data)
    
    if stablecoin_portfolio and not stablecoin_returns.empty:
        stablecoin_explanations = trading_system.generate_ai_explanations(
            portfolio_weights=stablecoin_portfolio,
            signals=stablecoin_signals,
            causal_effects=stablecoin_causal,
            returns_data=stablecoin_returns,
            strategy_name=stablecoin_strategy.strategy_type,
            asset_type="stablecoin"
        )
        
        if 'text_report' in stablecoin_explanations:
            print("\n" + stablecoin_explanations['text_report'])
        
        # Run backtesting on stablecoin portfolio
        print("\n📈 Running backtest on stablecoin portfolio...")
        stablecoin_backtest = trading_system.run_backtest(
            portfolio_weights=stablecoin_portfolio,
            price_data=stablecoin_data,
            signals=stablecoin_signals,
            rebalance_frequency='weekly',
            use_signals=False
        )
        
        if stablecoin_backtest and 'performance_report' in stablecoin_backtest:
            print("\n" + stablecoin_backtest['performance_report'])
        
        # Generate visualizations
        print("\n📊 Generating stablecoin visualizations...")
        
        asset_explanations_sc = stablecoin_explanations.get('portfolio_explanations', {}).get('asset_explanations', {})
        causal_explanations_sc = stablecoin_explanations.get('causal_explanations', [])
        
        viz_files_sc = trading_system.generate_visualizations(
            portfolio_weights=stablecoin_portfolio,
            asset_explanations=asset_explanations_sc,
            signals=stablecoin_signals,
            price_data=stablecoin_data,
            causal_explanations=causal_explanations_sc,
            returns_data=stablecoin_returns,
            backtest_results=stablecoin_backtest,
            asset_type="stablecoin"
        )
        
        print(f"\n✅ Generated {len(viz_files_sc)} stablecoin visualization files:")
        for viz_file in viz_files_sc:
            print(f"   📁 {viz_file}")
    
    print("\n" + "="*70)
    print("✅ AI-POWERED ANALYSIS COMPLETE!")
    print("   Check the 'visualizations' folder for interactive charts")
    print("="*70)

# ======================
# MAIN EXECUTION
# ======================
if __name__ == "__main__":
    # Run the main integrated system
    main_crypto_stablecoin_integration()
    
    # Demonstrate different portfolio strategies
    main_mixed_portfolio_strategies()
    
    # Run AI-powered system with explanations and visualizations
    main_with_ai_explanations_and_visualizations()
    
    print("\n" + "="*70)
    print("✅ UNIFIED TRADING SYSTEM EXECUTION COMPLETE")
    print("="*70)
