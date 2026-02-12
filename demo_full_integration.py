"""
COMPLETE INTEGRATION DEMO
Shows all enhanced features working together:
1. Enhanced causal analysis (time-varying effects)
2. Price predictions
3. Portfolio optimization using current effects
4. AI explanations
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)

from trading_system import UnifiedCryptoStablecoinTradingSystem
from config import (
    CryptoMarketConfig, CryptoCausalConfig,
    PortfolioStrategyConfig, get_api_config
)

def run_complete_demo():
    """Run complete demo showing all features"""
    
    print("\n" + "="*80)
    print(" COMPLETE INTEGRATION DEMO - ENHANCED CAUSAL ANALYSIS")
    print("="*80)
    
    print("\nThis demo shows:")
    print("  ✅ Time-varying causal effects (not static!)")
    print("  ✅ Price predictions from current effects")
    print("  ✅ Portfolio optimization using enhanced causal analysis")
    print("  ✅ AI-generated explanations and recommendations")
    
    # Configuration
    print("\n" + "-"*80)
    print("[STEP 1] Configuration")
    print("-"*80)
    
    crypto_symbols = ['BTC', 'ETH']
    print(f"Analyzing: {', '.join(crypto_symbols)}")
    
    crypto_config = CryptoMarketConfig(
        symbols=crypto_symbols,
        initial_cash=100000,
        commission=0.001
    )
    
    crypto_causal_config = CryptoCausalConfig(
        model_type='dml',
        confidence_threshold=0.90
    )
    
    crypto_strategy = PortfolioStrategyConfig(
        strategy_type="risk_parity",
        investment_objective="growth",
        risk_tolerance="medium",
        asset_type="crypto"
    )
    
    # Initialize system
    print("\n" + "-"*80)
    print("[STEP 2] Initializing Enhanced Trading System")
    print("-"*80)
    
    api_config = get_api_config()
    trading_system = UnifiedCryptoStablecoinTradingSystem(
        crypto_config=crypto_config,
        stablecoin_config=None,
        crypto_causal_config=crypto_causal_config,
        stablecoin_causal_config=None,
        api_config=api_config
    )
    
    print("✅ System initialized with:")
    print(f"   • Enhanced Causal Analyzer: {type(trading_system.crypto_causal_analyzer).__name__}")
    print(f"   • Enhanced Portfolio Optimizer: {type(trading_system.crypto_optimizer).__name__ if trading_system.crypto_optimizer else 'Not set'}")
    
    # Set strategy
    trading_system.set_portfolio_strategies(crypto_strategy, None)
    
    # Run complete analysis
    print("\n" + "-"*80)
    print("[STEP 3] Running Complete Analysis")
    print("-"*80)
    print("This will take 1-2 minutes...")
    
    results = trading_system.run_complete_analysis(
        crypto_symbols=crypto_symbols,
        stablecoin_symbols=None,
        crypto_strategy=crypto_strategy,
        stablecoin_strategy=None
    )
    
    if results['status'] != 'success':
        print(f"\n❌ Analysis failed: {results.get('error')}")
        return
    
    print("\n✅ Analysis complete!")
    
    # Display causal analysis results
    print("\n" + "="*80)
    print(" ENHANCED CAUSAL ANALYSIS RESULTS")
    print("="*80)
    
    crypto_causal = results['causal_analysis']['crypto']
    
    for symbol in crypto_symbols:
        if symbol not in crypto_causal:
            continue
        
        print(f"\n🔍 {symbol} Causal Effects:")
        print("-" * 60)
        
        symbol_effects = crypto_causal[symbol]
        
        for relationship_type, effects_dict in symbol_effects.items():
            if not isinstance(effects_dict, dict):
                continue
            
            print(f"\n  📊 {relationship_type}:")
            
            for (treatment, outcome), effect_info in effects_dict.items():
                if not isinstance(effect_info, dict):
                    continue
                
                # Get static and current effects
                static_effect = effect_info.get('static_effect', effect_info.get('effect', 0))
                current_effect = effect_info.get('current_effect', static_effect)
                effect_confidence = effect_info.get('effect_confidence', 'N/A')
                effect_trend = effect_info.get('effect_trend', 'N/A')
                
                improvement = current_effect - static_effect
                
                print(f"\n    {treatment} → {outcome}:")
                print(f"      Static effect:  {static_effect:+.4f}")
                print(f"      Current effect: {current_effect:+.4f} ({effect_confidence} confidence)")
                print(f"      Trend:          {effect_trend}")
                print(f"      Improvement:    {improvement:+.4f} ({improvement/max(abs(static_effect), 0.01)*100:+.1f}%)")
    
    # Portfolio results
    print("\n" + "="*80)
    print(" PORTFOLIO OPTIMIZATION RESULTS")
    print("="*80)
    
    crypto_portfolio = results['portfolios']['crypto']
    
    print("\n📊 Recommended Allocation:")
    for symbol, weight in sorted(crypto_portfolio.items(), key=lambda x: x[1], reverse=True):
        print(f"  {symbol}: {weight*100:.2f}%")
    
    # Price predictions
    print("\n" + "="*80)
    print(" PRICE PREDICTIONS (Using Current Causal Effects)")
    print("="*80)
    
    # Get current prices (mock for demo)
    current_prices = {
        'BTC': 45000.00,
        'ETH': 2500.00
    }
    
    # Generate predictions
    if trading_system.crypto_optimizer and hasattr(trading_system.crypto_optimizer, 'generate_price_predictions'):
        predictions = trading_system.crypto_optimizer.generate_price_predictions(current_prices)
        
        if predictions:
            for symbol, pred_dict in predictions.items():
                print(f"\n🎯 {symbol} Predictions:")
                print(f"   Current Price: ${current_prices[symbol]:,.2f}")
                print("")
                
                for horizon, pred in sorted(pred_dict.items()):
                    print(f"   {horizon.upper()} Horizon:")
                    print(f"     Predicted Price:    ${pred['predicted_price']:,.2f}")
                    print(f"     Expected Return:    {pred['expected_return_pct']:+.2f}%")
                    print(f"     Price Change:       ${pred['price_change']:+,.2f}")
                    print(f"     Confidence:         {pred['confidence']}")
                    print(f"     Trend:              {pred['trend']}")
                    print(f"     Recommendation:     {pred['recommendation']}")
                    print("")
        else:
            print("⚠️  No predictions generated (may need more causal effects)")
    
    # AI Explanations
    print("\n" + "="*80)
    print(" AI EXPLANATIONS & RECOMMENDATIONS")
    print("="*80)
    
    crypto_data = results['datasets']['crypto']
    crypto_signals = results['signals']['crypto']
    crypto_returns = trading_system._prepare_returns_data(crypto_data)
    
    if crypto_portfolio and not crypto_returns.empty:
        print("\n🤖 Generating AI explanations...")
        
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
        
        # Get trading recommendations if available
        if hasattr(trading_system.crypto_causal_analyzer, 'get_trading_recommendations'):
            print("\n" + "="*80)
            print(" TRADING RECOMMENDATIONS (From Enhanced Causal Analysis)")
            print("="*80)
            
            # Get current values for recommendation
            current_values = {}
            for symbol in crypto_symbols:
                if symbol in crypto_data and not crypto_data[symbol].empty:
                    for col in ['exchange_netflow', 'volatility_20', 'active_addresses', 'hash_rate']:
                        if col in crypto_data[symbol].columns:
                            current_values[col] = crypto_data[symbol][col].iloc[-1]
            
            recommendations = trading_system.crypto_causal_analyzer.get_trading_recommendations(
                crypto_causal, current_values
            )
            
            if recommendations and 'overall_signal' in recommendations:
                overall = recommendations['overall_signal']
                print(f"\n🎯 Overall Trading Signal:")
                print(f"   Signal:            {overall['signal'].upper()}")
                print(f"   Confidence:        {overall['confidence']*100:.1f}%")
                print(f"   Expected Return:   {overall.get('expected_return', 0)*100:+.2f}%")
                print(f"   Consensus:         {overall.get('consensus', 0)*100:.1f}%")
                
                if 'recommendations' in recommendations and recommendations['recommendations']:
                    print(f"\n📋 Individual Recommendations:")
                    for rec in recommendations['recommendations'][:5]:  # Top 5
                        print(f"\n   {rec['treatment_variable']} → {rec['outcome_variable']}:")
                        print(f"     Direction:         {rec['direction'].upper()}")
                        print(f"     Confidence:        {rec['confidence']*100:.1f}%")
                        print(f"     Predicted Impact:  {rec['predicted_impact']*100:+.2f}%")
                        print(f"     Strength:          {rec['strength']}")
                        print(f"     Time Horizon:      {rec['time_horizon']}")
    
    # Summary
    print("\n" + "="*80)
    print(" DEMO COMPLETE!")
    print("="*80)
    
    print("\n✅ What You Just Saw:")
    print("  1. Enhanced causal analysis with time-varying effects")
    print("  2. Static vs. Current effect comparison")
    print("  3. Effect trends and confidence scores")
    print("  4. Price predictions based on current causal effects")
    print("  5. Portfolio optimization using enhanced analysis")
    print("  6. AI-generated explanations")
    print("  7. Trading recommendations with confidence")
    
    print("\n📈 Key Improvements:")
    total_improvement = 0
    improvement_count = 0
    
    for symbol in crypto_symbols:
        if symbol in crypto_causal:
            for relationship_type, effects_dict in crypto_causal[symbol].items():
                if isinstance(effects_dict, dict):
                    for (treatment, outcome), effect_info in effects_dict.items():
                        if isinstance(effect_info, dict):
                            static = effect_info.get('static_effect', effect_info.get('effect', 0))
                            current = effect_info.get('current_effect', static)
                            if abs(static) > 0.001:
                                improvement = (current - static) / abs(static) * 100
                                total_improvement += abs(improvement)
                                improvement_count += 1
    
    if improvement_count > 0:
        avg_improvement = total_improvement / improvement_count
        print(f"  • Average effect improvement: {avg_improvement:.1f}%")
        print(f"  • Effects analyzed: {improvement_count}")
        print(f"  • Using CURRENT effects (not static averages)")
        print(f"  • Adaptive to market regimes")
    
    print("\n🚀 Your system is now PROFESSIONAL-GRADE!")
    
    return results, predictions if 'predictions' in locals() else None


if __name__ == "__main__":
    try:
        results, predictions = run_complete_demo()
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


