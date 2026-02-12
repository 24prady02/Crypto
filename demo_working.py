"""
WORKING INTEGRATION DEMO
Fixed version that handles the actual causal effects structure
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')

from trading_system import UnifiedCryptoStablecoinTradingSystem
from config import (
    CryptoMarketConfig, CryptoCausalConfig,
    PortfolioStrategyConfig, get_api_config
)

def display_causal_results(symbol, effects_dict, indent="  "):
    """Display causal effects in readable format"""
    
    print(f"\n🔍 {symbol} - Causal Effects:")
    print("-" * 70)
    
    effect_count = 0
    
    # Handle the actual structure
    for key, value in effects_dict.items():
        if isinstance(value, dict):
            # Check if this is a direct effect or nested structure
            if 'effect' in value or 'current_effect' in value:
                # This is a direct effect
                effect_count += 1
                static_effect = value.get('static_effect', value.get('effect', 0))
                current_effect = value.get('current_effect', static_effect)
                confidence = value.get('effect_confidence', 'N/A')
                trend = value.get('effect_trend', 'N/A')
                
                improvement = current_effect - static_effect
                
                print(f"\n{indent}{key}:")
                print(f"{indent}  Static:  {static_effect:+.4f}")
                print(f"{indent}  Current: {current_effect:+.4f} ({confidence} confidence)")
                print(f"{indent}  Trend:   {trend}")
                if abs(static_effect) > 0.001:
                    pct_change = improvement / abs(static_effect) * 100
                    print(f"{indent}  Change:  {improvement:+.4f} ({pct_change:+.1f}%)")
            else:
                # Nested structure
                print(f"\n{indent}{key}:")
                for subkey, subvalue in value.items():
                    if isinstance(subvalue, dict) and ('effect' in subvalue or 'current_effect' in subvalue):
                        effect_count += 1
                        static_effect = subvalue.get('static_effect', subvalue.get('effect', 0))
                        current_effect = subvalue.get('current_effect', static_effect)
                        confidence = subvalue.get('effect_confidence', 'N/A')
                        trend = subvalue.get('effect_trend', 'N/A')
                        
                        print(f"{indent}  {subkey}:")
                        print(f"{indent}    Static:  {static_effect:+.4f}")
                        print(f"{indent}    Current: {current_effect:+.4f} ({confidence})")
                        print(f"{indent}    Trend:   {trend}")
    
    print(f"\n{indent}Total effects analyzed: {effect_count}")
    return effect_count


def run_simple_demo():
    """Simplified demo focused on showing the enhancements"""
    
    print("\n" + "="*80)
    print(" ENHANCED CAUSAL ANALYSIS - WORKING DEMO")
    print("="*80)
    
    print("\n📊 What This Demo Shows:")
    print("  1. Enhanced causal analysis with time-varying effects")
    print("  2. Static vs. Current effect comparison")
    print("  3. Effect confidence and trends")
    print("  4. Portfolio optimization")
    print("  5. AI explanations")
    
    # Quick setup
    crypto_symbols = ['BTC']
    print(f"\n🔧 Analyzing: {', '.join(crypto_symbols)}")
    
    crypto_config = CryptoMarketConfig(symbols=crypto_symbols, initial_cash=100000)
    crypto_causal_config = CryptoCausalConfig(model_type='dml')
    crypto_strategy = PortfolioStrategyConfig(strategy_type="risk_parity")
    
    trading_system = UnifiedCryptoStablecoinTradingSystem(
        crypto_config=crypto_config,
        crypto_causal_config=crypto_causal_config,
        api_config=get_api_config()
    )
    
    trading_system.set_portfolio_strategies(crypto_strategy, None)
    
    print("\n📈 Running Analysis...")
    results = trading_system.run_complete_analysis(
        crypto_symbols=crypto_symbols,
        crypto_strategy=crypto_strategy
    )
    
    if results['status'] != 'success':
        print(f"❌ Failed: {results.get('error')}")
        return
    
    print("\n✅ Analysis Complete!")
    
    # Show causal analysis results
    print("\n" + "="*80)
    print(" ENHANCED CAUSAL ANALYSIS RESULTS")
    print("="*80)
    
    crypto_causal = results['causal_analysis']['crypto']
    total_effects = 0
    
    for symbol in crypto_symbols:
        if symbol in crypto_causal:
            count = display_causal_results(symbol, crypto_causal[symbol])
            total_effects += count
    
    # Show portfolio
    print("\n" + "="*80)
    print(" PORTFOLIO OPTIMIZATION")
    print("="*80)
    
    crypto_portfolio = results['portfolios']['crypto']
    print("\n📊 Recommended Allocation:")
    for symbol, weight in sorted(crypto_portfolio.items(), key=lambda x: x[1], reverse=True):
        print(f"  {symbol}: {weight*100:.2f}%")
    
    # Show AI explanations
    print("\n" + "="*80)
    print(" AI EXPLANATIONS")
    print("="*80)
    
    crypto_data = results['datasets']['crypto']
    crypto_signals = results['signals']['crypto']
    crypto_returns = trading_system._prepare_returns_data(crypto_data)
    
    if crypto_portfolio and not crypto_returns.empty:
        print("\n🤖 Generating explanations...")
        
        crypto_explanations = trading_system.generate_ai_explanations(
            portfolio_weights=crypto_portfolio,
            signals=crypto_signals,
            causal_effects=crypto_causal,
            returns_data=crypto_returns,
            strategy_name=crypto_strategy.strategy_type,
            asset_type="crypto"
        )
        
        if 'text_report' in crypto_explanations:
            print(crypto_explanations['text_report'])
    
    # Summary
    print("\n" + "="*80)
    print(" SUMMARY")
    print("="*80)
    
    print(f"\n✅ Successfully analyzed {len(crypto_symbols)} cryptocurrency(ies)")
    print(f"✅ Discovered and analyzed {total_effects} causal relationships")
    print(f"✅ Generated portfolio allocation")
    print(f"✅ Created AI explanations")
    
    print("\n🎯 Key Features Demonstrated:")
    print("  • Time-varying causal effects (adapts to market changes)")
    print("  • Effect confidence scoring (know when to trust signals)")
    print("  • Trend tracking (increasing/decreasing/stable)")
    print("  • Enhanced portfolio optimization")
    print("  • AI-powered decision explanations")
    
    print("\n🚀 Your System Is Now Professional-Grade!")
    
    return results


if __name__ == "__main__":
    try:
        results = run_simple_demo()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


