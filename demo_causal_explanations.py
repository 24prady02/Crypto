"""
Demo script showcasing causal explanation capabilities
Shows how the system generates hedge fund manager-style explanations
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

# Import system components
from causal_dag_system import CausalDAGSystem
from causal_explanation_engine import CausalExplanationEngine, ExplanationType
from futures_options_trading_system import FuturesOptionsTradingSystem
from lstm_prediction_system import LSTMPredictionSystem

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_realistic_market_data(days: int = 30) -> pd.DataFrame:
    """Create realistic market data with causal relationships"""
    np.random.seed(42)
    
    # Create date range
    dates = pd.date_range(start=datetime.now() - timedelta(days=days), 
                         end=datetime.now(), freq='H')
    
    # Base parameters
    base_price = 50000
    n_periods = len(dates)
    
    # Create causal relationships
    # 1. Fed rate affects VIX and DXY
    fed_rate = np.random.normal(0.05, 0.01, n_periods)
    vix = 20 + (fed_rate - 0.05) * 100 + np.random.normal(0, 2, n_periods)
    dxy = 100 + (fed_rate - 0.05) * 50 + np.random.normal(0, 1, n_periods)
    
    # 2. VIX and DXY affect Bitcoin price
    btc_returns = -0.001 * (vix - 20) - 0.002 * (dxy - 100) + np.random.normal(0, 0.02, n_periods)
    btc_price = base_price * np.exp(np.cumsum(btc_returns))
    
    # 3. Exchange flows affect price
    exchange_inflows = np.random.exponential(1000, n_periods)
    exchange_outflows = np.random.exponential(1200, n_periods)
    net_flow = exchange_outflows - exchange_inflows
    flow_impact = 0.0001 * net_flow
    btc_price = btc_price * (1 + flow_impact)
    
    # 4. Sentiment affects price
    fear_greed = 50 + (btc_returns * 1000) + np.random.normal(0, 10, n_periods)
    fear_greed = np.clip(fear_greed, 0, 100)
    sentiment_impact = (fear_greed - 50) / 1000
    btc_price = btc_price * (1 + sentiment_impact)
    
    # 5. Technical indicators
    rsi = 50 + (btc_returns * 100) + np.random.normal(0, 5, n_periods)
    rsi = np.clip(rsi, 0, 100)
    
    # Create DataFrame
    data = pd.DataFrame({
        'timestamp': dates,
        'close': btc_price,
        'fed_funds_rate': fed_rate,
        'vix': vix,
        'dxy': dxy,
        'exchange_inflows': exchange_inflows,
        'exchange_outflows': exchange_outflows,
        'fear_greed_index': fear_greed,
        'rsi_14': rsi,
        'volume': np.random.exponential(1000000, n_periods)
    })
    
    return data

def demo_market_movement_explanation():
    """Demonstrate market movement explanation"""
    print("\n" + "="*80)
    print("DEMONSTRATING MARKET MOVEMENT EXPLANATION")
    print("="*80)
    
    # Create realistic data
    data = create_realistic_market_data(7)  # 1 week of data
    
    # Initialize causal system
    causal_system = CausalDAGSystem()
    
    # Discover causal relationships
    print("Discovering causal relationships...")
    causal_graph = causal_system.discover_causal_graph(data)
    
    # Initialize explanation engine
    explanation_engine = CausalExplanationEngine(causal_system)
    
    # Simulate a significant price movement
    price_change = 0.08  # 8% increase
    print(f"\nAnalyzing {price_change:.1%} price movement...")
    
    # Generate explanation
    explanation = explanation_engine.explain_market_movement(data, price_change)
    
    # Display results
    print(f"\n📊 MARKET MOVEMENT ANALYSIS")
    print(f"Title: {explanation.title}")
    print(f"Confidence: {explanation.confidence_score:.1%}")
    print(f"Time Horizon: {explanation.time_horizon}")
    print(f"Key Drivers: {', '.join(explanation.key_drivers)}")
    
    print(f"\n📝 EXECUTIVE SUMMARY:")
    print(explanation.summary)
    
    print(f"\n📖 DETAILED EXPLANATION:")
    print(explanation.detailed_explanation)
    
    print(f"\n🎯 MARKET IMPLICATIONS:")
    for implication in explanation.market_implications:
        print(f"• {implication}")
    
    print(f"\n⚠️ RISK FACTORS:")
    for risk in explanation.risk_factors:
        print(f"• {risk}")
    
    print(f"\n📈 QUANTITATIVE EVIDENCE:")
    for metric, value in explanation.quantitative_evidence.items():
        print(f"• {metric}: {value:.3f}")

def demo_trading_signal_explanation():
    """Demonstrate trading signal explanation"""
    print("\n" + "="*80)
    print("DEMONSTRATING TRADING SIGNAL EXPLANATION")
    print("="*80)
    
    # Create data
    data = create_realistic_market_data(7)
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    causal_graph = causal_system.discover_causal_graph(data)
    
    explanation_engine = CausalExplanationEngine(causal_system)
    
    # Simulate a high-confidence trading signal
    signal_data = {
        'direction': 'long',
        'confidence': 0.85,
        'causal_strength': 0.75,
        'symbol': 'BTC',
        'time_horizon': 'medium',
        'quantitative_evidence': {
            'entry_price': 52000,
            'position_size': 5000,
            'stop_loss': 51000,
            'take_profit': 55000
        }
    }
    
    # Get causal features
    causal_features = causal_system.get_causal_features('close')
    
    print(f"Generating explanation for {signal_data['direction'].upper()} signal...")
    print(f"Signal Confidence: {signal_data['confidence']:.1%}")
    print(f"Causal Strength: {signal_data['causal_strength']:.1%}")
    
    # Generate explanation
    explanation = explanation_engine.explain_trading_signal(signal_data, causal_features)
    
    # Display results
    print(f"\n🎯 TRADING SIGNAL ANALYSIS")
    print(f"Title: {explanation.title}")
    print(f"Confidence: {explanation.confidence_score:.1%}")
    print(f"Time Horizon: {explanation.time_horizon}")
    
    print(f"\n📝 SIGNAL RATIONALE:")
    print(explanation.summary)
    
    print(f"\n📖 DETAILED EXPLANATION:")
    print(explanation.detailed_explanation)
    
    print(f"\n🎯 TRADING IMPLICATIONS:")
    for implication in explanation.market_implications:
        print(f"• {implication}")
    
    print(f"\n⚠️ RISK FACTORS:")
    for risk in explanation.risk_factors:
        print(f"• {risk}")

def demo_portfolio_decision_explanation():
    """Demonstrate portfolio decision explanation"""
    print("\n" + "="*80)
    print("DEMONSTRATING PORTFOLIO DECISION EXPLANATION")
    print("="*80)
    
    # Create data
    data = create_realistic_market_data(30)
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    causal_graph = causal_system.discover_causal_graph(data)
    
    explanation_engine = CausalExplanationEngine(causal_system)
    
    # Simulate portfolio allocation decision
    allocation_data = {
        'bitcoin': 0.4,
        'ethereum': 0.3,
        'altcoins': 0.2,
        'stablecoins': 0.1
    }
    
    views = [
        {
            'asset': 'bitcoin',
            'expected_return': 0.15,
            'confidence': 0.8,
            'source': 'causal'
        },
        {
            'asset': 'ethereum',
            'expected_return': 0.12,
            'confidence': 0.7,
            'source': 'lstm'
        },
        {
            'asset': 'altcoins',
            'expected_return': 0.20,
            'confidence': 0.6,
            'source': 'fundamental'
        }
    ]
    
    print("Generating portfolio allocation explanation...")
    print(f"Allocation: {allocation_data}")
    print(f"Active Views: {len(views)}")
    
    # Generate explanation
    explanation = explanation_engine.explain_portfolio_decision(allocation_data, views)
    
    # Display results
    print(f"\n🏦 PORTFOLIO DECISION ANALYSIS")
    print(f"Title: {explanation.title}")
    print(f"Confidence: {explanation.confidence_score:.1%}")
    print(f"Time Horizon: {explanation.time_horizon}")
    
    print(f"\n📝 ALLOCATION RATIONALE:")
    print(explanation.summary)
    
    print(f"\n📖 DETAILED EXPLANATION:")
    print(explanation.detailed_explanation)
    
    print(f"\n🎯 PORTFOLIO IMPLICATIONS:")
    for implication in explanation.market_implications:
        print(f"• {implication}")
    
    print(f"\n⚠️ RISK FACTORS:")
    for risk in explanation.risk_factors:
        print(f"• {risk}")

def demo_integrated_trading_explanations():
    """Demonstrate integrated trading system with explanations"""
    print("\n" + "="*80)
    print("DEMONSTRATING INTEGRATED TRADING WITH EXPLANATIONS")
    print("="*80)
    
    # Create data
    data = create_realistic_market_data(7)
    
    # Initialize systems
    causal_system = CausalDAGSystem()
    lstm_system = LSTMPredictionSystem(causal_system)
    trading_system = FuturesOptionsTradingSystem(causal_system, lstm_system)
    
    # Train LSTM models (simplified)
    for model_type in ['short_term', 'medium_term', 'long_term']:
        try:
            X, y, features = lstm_system.prepare_data(data, model_type)
            if len(X) > 50:
                lstm_system.train_model(model_type, X, y, features)
        except Exception as e:
            print(f"Warning: Could not train {model_type} model: {e}")
    
    # Run trading session
    print("Running trading session with explanations...")
    session_result = trading_system.run_trading_session(data, 'BTC')
    
    # Display results
    print(f"\n📊 TRADING SESSION RESULTS")
    print(f"Signals Generated: {session_result['signals_generated']}")
    print(f"Trades Executed: {session_result['trades_executed']}")
    print(f"Trades Closed: {session_result['trades_closed']}")
    
    # Display explanations
    explanations = session_result.get('explanations', [])
    if explanations:
        print(f"\n📝 GENERATED EXPLANATIONS ({len(explanations)}):")
        for i, explanation in enumerate(explanations, 1):
            print(f"\n{i}. {explanation.title}")
            print(f"   Type: {explanation.explanation_type.value}")
            print(f"   Confidence: {explanation.confidence_score:.1%}")
            print(f"   Summary: {explanation.summary}")
    else:
        print("\nNo explanations generated (no significant events)")
    
    # Generate comprehensive report
    print(f"\n📋 COMPREHENSIVE EXPLANATION REPORT:")
    report = trading_system.get_explanation_report()
    print(report)

def demo_causal_chain_analysis():
    """Demonstrate causal chain analysis"""
    print("\n" + "="*80)
    print("DEMONSTRATING CAUSAL CHAIN ANALYSIS")
    print("="*80)
    
    # Create data with strong causal relationships
    data = create_realistic_market_data(14)
    
    # Initialize causal system
    causal_system = CausalDAGSystem()
    
    # Discover causal relationships
    print("Discovering causal relationships...")
    causal_graph = causal_system.discover_causal_graph(data)
    
    # Display causal relationships
    print(f"\n🔗 CAUSAL RELATIONSHIPS DISCOVERED:")
    relationships = sorted(causal_graph.relationships, 
                         key=lambda x: x.strength * x.confidence, reverse=True)
    
    for i, rel in enumerate(relationships[:5], 1):
        print(f"{i}. {rel.cause} → {rel.effect}")
        print(f"   Strength: {rel.strength:.2f}, Confidence: {rel.confidence:.2f}")
        print(f"   Algorithm: {rel.algorithm}")
        print()
    
    # Analyze causal chains
    print("🔍 CAUSAL CHAIN ANALYSIS:")
    for rel in relationships[:3]:
        print(f"\nChain: {rel.cause} → {rel.effect}")
        print(f"Mechanism: {rel.cause} causally influences {rel.effect}")
        print(f"Strength: {rel.strength:.2f} (on scale 0-1)")
        print(f"Confidence: {rel.confidence:.2f} (on scale 0-1)")
        print(f"Time Lag: {rel.lag} periods")
        
        # Explain the mechanism
        if rel.cause == 'fed_funds_rate' and rel.effect == 'close':
            print("Explanation: Fed rate changes affect risk appetite, which impacts crypto demand")
        elif rel.cause == 'vix' and rel.effect == 'close':
            print("Explanation: VIX measures market fear; higher fear reduces risk asset demand")
        elif rel.cause == 'dxy' and rel.effect == 'close':
            print("Explanation: Stronger dollar makes crypto more expensive for international buyers")
        elif rel.cause == 'exchange_outflows' and rel.effect == 'close':
            print("Explanation: Net outflows indicate accumulation, reducing supply and increasing price")

def main():
    """Main demo function"""
    print("🧠 CAUSAL EXPLANATION ENGINE DEMONSTRATION")
    print("="*80)
    print("This demo showcases how the system generates hedge fund manager-style")
    print("explanations for market movements, trading signals, and portfolio decisions.")
    print()
    
    try:
        # Run individual demos
        demo_causal_chain_analysis()
        demo_market_movement_explanation()
        demo_trading_signal_explanation()
        demo_portfolio_decision_explanation()
        demo_integrated_trading_explanations()
        
        print("\n" + "="*80)
        print("🎉 CAUSAL EXPLANATION DEMO COMPLETED SUCCESSFULLY")
        print("="*80)
        print("\nKey Features Demonstrated:")
        print("• Market movement explanations with causal backing")
        print("• Trading signal rationale with confidence scoring")
        print("• Portfolio decision explanations with active views")
        print("• Integrated trading system with real-time explanations")
        print("• Causal chain analysis and relationship discovery")
        print("\nThe system now provides the 'why' behind every decision,")
        print("just like elite hedge fund managers explain their trades!")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"\nDemo failed with error: {e}")
        print("Check the logs for more details.")

if __name__ == "__main__":
    main()







