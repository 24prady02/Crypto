"""
Hedge Fund Manager-Style Explanation Examples
Shows how the system generates sophisticated explanations like elite fund managers
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from causal_explanation_engine import CausalExplanationEngine, CausalExplanation
from causal_dag_system import CausalDAGSystem

def create_hedge_fund_scenario_data():
    """Create realistic data for hedge fund scenarios"""
    np.random.seed(42)
    
    # Create date range
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), 
                         end=datetime.now(), freq='H')
    
    # Scenario: Fed rate cut + institutional accumulation
    fed_rate = 0.05 - 0.002 * np.arange(len(dates)) / len(dates)  # Gradual rate cut
    vix = 25 - 0.1 * np.arange(len(dates))  # Declining volatility
    dxy = 102 - 0.05 * np.arange(len(dates))  # Weakening dollar
    
    # Bitcoin price with causal relationships
    btc_returns = 0.001 * (0.05 - fed_rate) - 0.0005 * (vix - 20) - 0.0002 * (dxy - 100)
    btc_returns += np.random.normal(0, 0.015, len(dates))
    btc_price = 50000 * np.exp(np.cumsum(btc_returns))
    
    # Exchange flows showing accumulation
    exchange_inflows = 800 + 50 * np.sin(np.arange(len(dates)) * 2 * np.pi / 24)
    exchange_outflows = 1200 + 100 * np.sin(np.arange(len(dates)) * 2 * np.pi / 24)
    
    # Sentiment improving
    fear_greed = 30 + 0.5 * np.arange(len(dates)) + np.random.normal(0, 5, len(dates))
    fear_greed = np.clip(fear_greed, 0, 100)
    
    data = pd.DataFrame({
        'timestamp': dates,
        'close': btc_price,
        'fed_funds_rate': fed_rate,
        'vix': vix,
        'dxy': dxy,
        'exchange_inflows': exchange_inflows,
        'exchange_outflows': exchange_outflows,
        'fear_greed_index': fear_greed,
        'volume': np.random.exponential(1000000, len(dates))
    })
    
    return data

def demonstrate_hedge_fund_explanations():
    """Demonstrate hedge fund manager-style explanations"""
    
    print("🏦 HEDGE FUND MANAGER-STYLE EXPLANATIONS")
    print("=" * 80)
    print("These examples show how the system generates explanations that")
    print("sound like they come from elite hedge fund managers.")
    print()
    
    # Create scenario data
    data = create_hedge_fund_scenario_data()
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    causal_graph = causal_system.discover_causal_graph(data)
    explanation_engine = CausalExplanationEngine(causal_system)
    
    # Scenario 1: Fed Rate Cut Impact
    print("📊 SCENARIO 1: FEDERAL RESERVE RATE CUT")
    print("-" * 50)
    
    # Simulate Fed rate cut
    fed_rate_change = -0.002  # 20 basis point cut
    price_change = 0.08  # 8% Bitcoin increase
    
    explanation = explanation_engine.explain_market_movement(data, price_change)
    
    print(f"Title: {explanation.title}")
    print(f"Confidence: {explanation.confidence_score:.1%}")
    print()
    print("HEDGE FUND MANAGER EXPLANATION:")
    print("=" * 40)
    print(explanation.detailed_explanation)
    print()
    print("KEY DRIVERS:")
    for driver in explanation.key_drivers:
        print(f"• {driver}")
    print()
    print("MARKET IMPLICATIONS:")
    for implication in explanation.market_implications:
        print(f"• {implication}")
    print()
    
    # Scenario 2: Institutional Accumulation
    print("📊 SCENARIO 2: INSTITUTIONAL ACCUMULATION")
    print("-" * 50)
    
    # Simulate institutional accumulation signal
    signal_data = {
        'direction': 'long',
        'confidence': 0.88,
        'causal_strength': 0.82,
        'symbol': 'BTC',
        'time_horizon': 'medium',
        'quantitative_evidence': {
            'entry_price': 52000,
            'position_size': 10000,
            'stop_loss': 50000,
            'take_profit': 58000
        }
    }
    
    causal_features = causal_system.get_causal_features('close')
    signal_explanation = explanation_engine.explain_trading_signal(signal_data, causal_features)
    
    print(f"Title: {signal_explanation.title}")
    print(f"Confidence: {signal_explanation.confidence_score:.1%}")
    print()
    print("HEDGE FUND MANAGER EXPLANATION:")
    print("=" * 40)
    print(signal_explanation.detailed_explanation)
    print()
    print("TRADING RATIONALE:")
    print(signal_explanation.summary)
    print()
    
    # Scenario 3: Portfolio Allocation Decision
    print("📊 SCENARIO 3: PORTFOLIO ALLOCATION DECISION")
    print("-" * 50)
    
    allocation_data = {
        'bitcoin': 0.45,
        'ethereum': 0.25,
        'altcoins': 0.20,
        'stablecoins': 0.10
    }
    
    views = [
        {
            'asset': 'bitcoin',
            'expected_return': 0.18,
            'confidence': 0.85,
            'source': 'causal'
        },
        {
            'asset': 'ethereum',
            'expected_return': 0.15,
            'confidence': 0.75,
            'source': 'lstm'
        },
        {
            'asset': 'altcoins',
            'expected_return': 0.25,
            'confidence': 0.65,
            'source': 'fundamental'
        }
    ]
    
    portfolio_explanation = explanation_engine.explain_portfolio_decision(allocation_data, views)
    
    print(f"Title: {portfolio_explanation.title}")
    print(f"Confidence: {portfolio_explanation.confidence_score:.1%}")
    print()
    print("HEDGE FUND MANAGER EXPLANATION:")
    print("=" * 40)
    print(portfolio_explanation.detailed_explanation)
    print()
    print("ALLOCATION RATIONALE:")
    print(portfolio_explanation.summary)
    print()
    
    # Scenario 4: Risk Event Explanation
    print("📊 SCENARIO 4: RISK EVENT EXPLANATION")
    print("-" * 50)
    
    # Simulate a risk event (regulatory uncertainty)
    risk_data = data.copy()
    risk_data['regulatory_uncertainty'] = np.random.uniform(0.7, 0.9, len(risk_data))
    risk_data['close'] = risk_data['close'] * (1 - 0.05 * risk_data['regulatory_uncertainty'])
    
    price_drop = -0.12  # 12% drop
    risk_explanation = explanation_engine.explain_market_movement(risk_data, price_drop)
    
    print(f"Title: {risk_explanation.title}")
    print(f"Confidence: {risk_explanation.confidence_score:.1%}")
    print()
    print("HEDGE FUND MANAGER EXPLANATION:")
    print("=" * 40)
    print(risk_explanation.detailed_explanation)
    print()
    print("RISK FACTORS:")
    for risk in risk_explanation.risk_factors:
        print(f"• {risk}")
    print()
    
    # Scenario 5: Regime Change Explanation
    print("📊 SCENARIO 5: REGIME CHANGE EXPLANATION")
    print("-" * 50)
    
    # Simulate regime change (bull to bear)
    regime_data = data.copy()
    regime_data['vix'] = regime_data['vix'] + 15  # Volatility spike
    regime_data['fed_funds_rate'] = regime_data['fed_funds_rate'] + 0.005  # Rate hike
    regime_data['close'] = regime_data['close'] * 0.85  # Price drop
    
    regime_change = -0.15  # 15% drop
    regime_explanation = explanation_engine.explain_market_movement(regime_data, regime_change)
    
    print(f"Title: {regime_explanation.title}")
    print(f"Confidence: {regime_explanation.confidence_score:.1%}")
    print()
    print("HEDGE FUND MANAGER EXPLANATION:")
    print("=" * 40)
    print(regime_explanation.detailed_explanation)
    print()
    print("MARKET IMPLICATIONS:")
    for implication in regime_explanation.market_implications:
        print(f"• {implication}")
    print()

def demonstrate_explanation_sophistication():
    """Demonstrate the sophistication of explanations"""
    
    print("🧠 EXPLANATION SOPHISTICATION FEATURES")
    print("=" * 80)
    print("The system generates explanations with the following hedge fund manager characteristics:")
    print()
    
    features = [
        "🎯 **Causal Reasoning**: Every explanation is backed by causal analysis, not just correlation",
        "📊 **Quantitative Evidence**: Includes specific metrics, correlations, and statistical measures",
        "⏰ **Time Horizon Awareness**: Clearly states whether effects are short, medium, or long-term",
        "🎲 **Confidence Scoring**: Provides confidence levels for each explanation component",
        "🔗 **Causal Chain Analysis**: Shows how factors influence each other in sequence",
        "⚠️ **Risk Factor Identification**: Highlights potential risks and uncertainties",
        "📈 **Market Implications**: Explains what the analysis means for future market behavior",
        "🏦 **Institutional Perspective**: Uses language and concepts familiar to fund managers",
        "🔄 **Dynamic Updates**: Explanations evolve as new data becomes available",
        "🎯 **Actionable Insights**: Provides specific recommendations and next steps"
    ]
    
    for feature in features:
        print(feature)
    
    print()
    print("EXAMPLE SOPHISTICATED EXPLANATION:")
    print("=" * 50)
    print("""
    "The Federal Reserve's 25 basis point rate cut has created a dovish environment 
    for risk assets, directly impacting Bitcoin through reduced opportunity cost of 
    holding non-yielding assets. This macro-driven move is further amplified by 
    institutional capital flows showing net accumulation of 1,200 BTC over the past 
    24 hours, indicating strong buying pressure from large players.
    
    Our causal analysis shows a 0.82 strength relationship between Fed rate changes 
    and crypto demand, with a 4-hour lag. The VIX decline of 3.2 points suggests 
    risk-on sentiment is building, which historically correlates with 15-20% crypto 
    appreciation over the following 2-3 weeks.
    
    However, we're monitoring regulatory developments in the EU that could create 
    headwinds. Our models suggest a 65% probability of continued upward movement 
    over the next 48 hours, with key resistance at $58,000.
    
    Recommendation: Increase Bitcoin allocation to 45% of crypto portfolio, with 
    stop-loss at $50,000 and profit-taking at $58,000."
    """)

def demonstrate_explanation_templates():
    """Demonstrate different explanation templates"""
    
    print("📝 EXPLANATION TEMPLATES")
    print("=" * 80)
    print("The system uses sophisticated templates for different scenarios:")
    print()
    
    templates = {
        "Fed Rate Impact": """
        "The Federal Reserve's {action} of interest rates by {amount}bps has created a {sentiment} 
        environment for risk assets. This directly impacts Bitcoin through {mechanism}, as 
        {explanation}. The {impact} impact on Bitcoin is further amplified by the broader 
        risk-on sentiment, with traditional safe-haven assets becoming less attractive 
        relative to growth-oriented investments."
        """,
        
        "Institutional Flow": """
        "Institutional capital flows are showing {direction} momentum, with {metric} indicating 
        {interpretation}. This suggests {market_implication} as {causal_reasoning}. The 
        {impact} sentiment suggests that crypto markets are increasingly integrated with 
        traditional financial markets, making them more susceptible to macro-driven volatility."
        """,
        
        "Regulatory Impact": """
        "Regulatory developments in {jurisdiction} are creating {sentiment} for crypto markets. 
        The {specific_news} is expected to {impact} as {causal_chain}. This regulatory 
        uncertainty typically leads to {market_behavior} as institutional investors 
        reassess their risk exposure to digital assets."
        """,
        
        "Technical Breakout": """
        "Technical analysis shows {pattern} formation, with price breaking through {level}. 
        This is significant because {causal_technical} and suggests {implication}. The 
        breakout is supported by {fundamental_factors}, indicating this move has both 
        technical and fundamental backing."
        """,
        
        "Sentiment Shift": """
        "Market sentiment has shifted from {old_sentiment} to {new_sentiment}, driven by 
        {catalyst}. This change is meaningful because {sentiment_causality}. The {impact} 
        sentiment suggests that market participants are becoming more comfortable with 
        crypto investments, potentially leading to increased adoption and price appreciation."
        """
    }
    
    for template_name, template in templates.items():
        print(f"📋 {template_name.upper()}:")
        print(template.strip())
        print()

if __name__ == "__main__":
    print("🏦 HEDGE FUND MANAGER-STYLE EXPLANATION SYSTEM")
    print("=" * 80)
    print("This system generates sophisticated explanations that sound like they come")
    print("from elite hedge fund managers, complete with causal reasoning, quantitative")
    print("evidence, and actionable insights.")
    print()
    
    try:
        demonstrate_hedge_fund_explanations()
        demonstrate_explanation_sophistication()
        demonstrate_explanation_templates()
        
        print("🎉 DEMONSTRATION COMPLETED SUCCESSFULLY")
        print("=" * 80)
        print("The system now provides hedge fund manager-quality explanations for:")
        print("• Market movements with causal backing")
        print("• Trading signals with confidence scoring")
        print("• Portfolio decisions with active views")
        print("• Risk events with mitigation strategies")
        print("• Regime changes with adaptation plans")
        print()
        print("This represents a significant advancement in AI-driven market analysis!")
        
    except Exception as e:
        print(f"Demo failed: {e}")
        import traceback
        traceback.print_exc()







