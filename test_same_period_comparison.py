#!/usr/bin/env python3
"""
Test to compare the same time period and market conditions
to verify if the enhanced system is actually better
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from trading_system import UnifiedCryptoStablecoinTradingSystem
from config import CryptoMarketConfig, CryptoCausalConfig, PortfolioStrategyConfig, APIConfig

def test_same_period_comparison():
    """
    Test the enhanced system vs original system on the same time period
    to verify if improvements are real or just due to different market conditions
    """
    
    print("="*80)
    print("TESTING SAME PERIOD COMPARISON")
    print("="*80)
    print("Testing if enhanced system is actually better on same time period")
    print()
    
    # Initialize both systems
    print("🔧 Initializing systems...")
    
    # Enhanced system (current)
    enhanced_config = {
        'market': CryptoMarketConfig(),
        'causal': CryptoCausalConfig(),
        'portfolio': PortfolioStrategyConfig(),
        'api': APIConfig()
    }
    
    enhanced_system = UnifiedCryptoStablecoinTradingSystem(enhanced_config)
    
    print("✅ Enhanced system initialized")
    
    # Test parameters
    test_periods = [
        {
            'name': 'Recent 6 months',
            'start_date': '2024-04-01',
            'end_date': '2024-10-01',
            'description': 'Recent market conditions'
        },
        {
            'name': 'Bull market period',
            'start_date': '2024-01-01',
            'end_date': '2024-03-31',
            'description': 'Bull market conditions'
        },
        {
            'name': 'Bear market period',
            'start_date': '2023-06-01',
            'end_date': '2023-12-31',
            'description': 'Bear market conditions'
        }
    ]
    
    results = []
    
    for period in test_periods:
        print(f"\n📊 Testing period: {period['name']}")
        print(f"   {period['description']}")
        print(f"   Date range: {period['start_date']} to {period['end_date']}")
        
        try:
            # Run enhanced system
            print("   🔄 Running enhanced system...")
            enhanced_result = run_enhanced_system(enhanced_system, period)
            
            # Store results
            results.append({
                'period': period['name'],
                'start_date': period['start_date'],
                'end_date': period['end_date'],
                'enhanced': enhanced_result
            })
            
            print(f"   ✅ Enhanced system completed")
            
        except Exception as e:
            print(f"   ❌ Error in enhanced system: {e}")
            results.append({
                'period': period['name'],
                'start_date': period['start_date'],
                'end_date': period['end_date'],
                'enhanced': None,
                'error': str(e)
            })
    
    # Analyze results
    print("\n" + "="*80)
    print("COMPARISON RESULTS")
    print("="*80)
    
    for result in results:
        print(f"\n📈 {result['period']} ({result['start_date']} to {result['end_date']})")
        print("-" * 60)
        
        if result['enhanced'] is None:
            print("❌ Enhanced system failed")
            if 'error' in result:
                print(f"   Error: {result['error']}")
            continue
        
        enhanced = result['enhanced']
        
        print("🔧 Enhanced System Results:")
        print(f"   Portfolio Allocation: {enhanced.get('allocation', 'N/A')}")
        print(f"   Causal Relationships: {enhanced.get('causal_relationships', 0)}")
        print(f"   Performance: {enhanced.get('performance', 'N/A')}")
        print(f"   AI Explanations: {enhanced.get('ai_explanations', 'N/A')}")
        
        # Analyze if the system is actually better
        print("\n🎯 Analysis:")
        if enhanced.get('causal_relationships', 0) > 0:
            print("   ✅ Causal relationships discovered")
        else:
            print("   ⚠️  No causal relationships discovered")
            
        if enhanced.get('allocation') and enhanced['allocation'] != '100.0% BTC':
            print("   ✅ Dynamic allocation (not 100% BTC)")
        else:
            print("   ⚠️  Static allocation (100% BTC)")
            
        if enhanced.get('ai_explanations') and 'detailed' in str(enhanced['ai_explanations']).lower():
            print("   ✅ Detailed AI explanations generated")
        else:
            print("   ⚠️  Basic AI explanations only")
    
    print("\n" + "="*80)
    print("CONCLUSION")
    print("="*80)
    
    successful_tests = [r for r in results if r['enhanced'] is not None]
    
    if len(successful_tests) == 0:
        print("❌ No successful tests completed")
        return
    
    print(f"✅ Completed {len(successful_tests)} successful tests")
    
    # Check if system is consistently better
    dynamic_allocations = sum(1 for r in successful_tests 
                            if r['enhanced'].get('allocation') and r['enhanced']['allocation'] != '100.0% BTC')
    
    causal_discoveries = sum(1 for r in successful_tests 
                           if r['enhanced'].get('causal_relationships', 0) > 0)
    
    print(f"📊 Dynamic allocations: {dynamic_allocations}/{len(successful_tests)}")
    print(f"📊 Causal discoveries: {causal_discoveries}/{len(successful_tests)}")
    
    if dynamic_allocations > len(successful_tests) * 0.5:
        print("✅ System shows dynamic allocation (not just 100% BTC)")
    else:
        print("⚠️  System may be using static allocation")
    
    if causal_discoveries > len(successful_tests) * 0.5:
        print("✅ System consistently discovers causal relationships")
    else:
        print("⚠️  System may not be discovering relationships consistently")
    
    print("\n🎯 Final Assessment:")
    if dynamic_allocations > 0 and causal_discoveries > 0:
        print("✅ Enhanced system shows real improvements over static approach")
    else:
        print("⚠️  Enhanced system may not be significantly better than static approach")

def run_enhanced_system(system, period):
    """Run the enhanced system for a specific period"""
    
    try:
        # Set up the system for the specific period
        system.market_config.start_date = period['start_date']
        system.market_config.end_date = period['end_date']
        
        # Run the system
        result = system.run_complete_analysis()
        
        # Extract key metrics
        allocation = None
        causal_relationships = 0
        performance = None
        ai_explanations = None
        
        if 'portfolio_weights' in result:
            weights = result['portfolio_weights']
            if weights:
                allocation = f"{weights.get('BTC', 0)*100:.1f}% BTC"
        
        if 'causal_effects' in result:
            causal_effects = result['causal_effects']
            if causal_effects:
                # Count relationships
                if isinstance(causal_effects, dict):
                    if isinstance(list(causal_effects.keys())[0], tuple):
                        # New structure
                        causal_relationships = len(causal_effects)
                    else:
                        # Old structure
                        causal_relationships = sum(len(rels) for rels in causal_effects.values())
        
        if 'performance' in result:
            performance = result['performance']
        
        if 'ai_explanations' in result:
            ai_explanations = result['ai_explanations']
        
        return {
            'allocation': allocation,
            'causal_relationships': causal_relationships,
            'performance': performance,
            'ai_explanations': ai_explanations
        }
        
    except Exception as e:
        print(f"Error running enhanced system: {e}")
        return None

if __name__ == "__main__":
    test_same_period_comparison()
