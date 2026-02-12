"""
Comprehensive Trading Report Generator
Generates detailed reports with onchain metrics, predictions, and trading signals
"""

import json
import pandas as pd
import os
from datetime import datetime
from typing import Dict, Any


def load_results(filename: str = None) -> Dict[str, Any]:
    """Load the prediction results"""
    if filename is None:
        # Try output directory first, then root
        if os.path.exists('output/causal_predictions_results.json'):
            filename = 'output/causal_predictions_results.json'
        else:
            filename = 'causal_predictions_results.json'
    
    with open(filename, 'r') as f:
        return json.load(f)


def format_timestamp(ts: str) -> str:
    """Format timestamp to readable format"""
    try:
        dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    except:
        return ts


def format_currency(amount: float) -> str:
    """Format currency values"""
    if amount >= 1000:
        return f"${amount:,.2f}"
    else:
        return f"${amount:.2f}"


def format_percentage(val: float) -> str:
    """Format percentage values"""
    return f"{val:.2%}"


def generate_metrics_description(symbol: str) -> str:
    """Generate description of metrics available for each symbol"""
    
    metrics = {
        'BTC': {
            'onchain': [
                'hash_rate (TH/s) - Network hash rate from Blockchain.com',
                'difficulty - Mining difficulty from Blockchain.com',
                'miner_revenue (USD) - Daily miner revenue from Blockchain.com',
                'active_addresses - Daily active addresses count',
                'transaction_count - Daily transaction count',
                'market_cap (USD) - Market capitalization',
                'price_usd (USD) - Price in USD',
                'block_count - Number of blocks created',
                'hash_rate_cm - Hash rate from CoinMetrics'
            ],
            'technical': [
                'MA_20 - 20-period Moving Average',
                'MA_50 - 50-period Moving Average',
                'RSI_14 - 14-period Relative Strength Index',
                'MACD - Moving Average Convergence Divergence',
                'MACD Signal - MACD signal line',
                'MACD Histogram - MACD histogram',
                'BB_Middle - Bollinger Band middle line',
                'BB_Upper - Bollinger Band upper boundary',
                'BB_Lower - Bollinger Band lower boundary',
                'BB_Position - Position within Bollinger Bands',
                'Volume_Ratio - Volume relative to average',
                'Price_Change - Hourly price change'
            ]
        },
        'ETH': {
            'onchain': [
                'active_addresses - Daily active addresses count',
                'transaction_count - Daily transaction count',
                'market_cap (USD) - Market capitalization',
                'price_usd (USD) - Price in USD',
                'block_count - Number of blocks created',
                'hash_rate_cm - Hash rate from CoinMetrics'
            ],
            'technical': [
                'MA_20 - 20-period Moving Average',
                'MA_50 - 50-period Moving Average',
                'RSI_14 - 14-period Relative Strength Index',
                'MACD - Moving Average Convergence Divergence',
                'MACD Signal - MACD signal line',
                'MACD Histogram - MACD histogram',
                'BB_Middle - Bollinger Band middle line',
                'BB_Upper - Bollinger Band upper boundary',
                'BB_Lower - Bollinger Band lower boundary',
                'BB_Position - Position within Bollinger Bands',
                'Volume_Ratio - Volume relative to average',
                'Price_Change - Hourly price change'
            ]
        },
        'BNB': {
            'onchain': [
                'active_addresses - Daily active addresses count',
                'transaction_count - Daily transaction count',
                'market_cap (USD) - Market capitalization',
                'price_usd (USD) - Price in USD',
                'block_count - Number of blocks created',
                'hash_rate_cm - Hash rate from CoinMetrics'
            ],
            'technical': [
                'MA_20 - 20-period Moving Average',
                'MA_50 - 50-period Moving Average',
                'RSI_14 - 14-period Relative Strength Index',
                'MACD - Moving Average Convergence Divergence',
                'MACD Signal - MACD signal line',
                'MACD Histogram - MACD histogram',
                'BB_Middle - Bollinger Band middle line',
                'BB_Upper - Bollinger Band upper boundary',
                'BB_Lower - Bollinger Band lower boundary',
                'BB_Position - Position within Bollinger Bands',
                'Volume_Ratio - Volume relative to average',
                'Price_Change - Hourly price change'
            ]
        },
        'ADA': {
            'onchain': [
                'active_addresses - Daily active addresses count',
                'transaction_count - Daily transaction count',
                'market_cap (USD) - Market capitalization',
                'price_usd (USD) - Price in USD',
                'block_count - Number of blocks created',
                'hash_rate_cm - Hash rate from CoinMetrics'
            ],
            'technical': [
                'MA_20 - 20-period Moving Average',
                'MA_50 - 50-period Moving Average',
                'RSI_14 - 14-period Relative Strength Index',
                'MACD - Moving Average Convergence Divergence',
                'MACD Signal - MACD signal line',
                'MACD Histogram - MACD histogram',
                'BB_Middle - Bollinger Band middle line',
                'BB_Upper - Bollinger Band upper boundary',
                'BB_Lower - Bollinger Band lower boundary',
                'BB_Position - Position within Bollinger Bands',
                'Volume_Ratio - Volume relative to average',
                'Price_Change - Hourly price change'
            ]
        }
    }
    
    if symbol in metrics:
        desc = f"\n### {symbol} Metrics Used in Analysis\n\n"
        
        desc += "**Onchain Metrics (Free Tier):**\n"
        for i, metric in enumerate(metrics[symbol]['onchain'], 1):
            desc += f"{i}. {metric}\n"
        
        desc += "\n**Technical Indicators:**\n"
        for i, metric in enumerate(metrics[symbol]['technical'], 1):
            desc += f"{i}. {metric}\n"
        
        return desc
    return ""


def generate_report(results: Dict[str, Any]) -> str:
    """Generate comprehensive trading report"""
    
    report = []
    
    # Header
    report.append("=" * 100)
    report.append("COMPREHENSIVE CRYPTOCURRENCY TRADING REPORT")
    report.append("=" * 100)
    report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
    report.append(f"Analysis Timestamp: {format_timestamp(results.get('timestamp', ''))}")
    report.append("\n")
    
    # Executive Summary
    report.append("-" * 100)
    report.append("EXECUTIVE SUMMARY")
    report.append("-" * 100)
    
    symbols = results.get('symbols', [])
    data_status = results.get('data_status', {})
    causal_dags = results.get('causal_dags', {})
    predictions = results.get('predictions', {})
    signals = results.get('trading_signals', {})
    
    report.append(f"\nSymbols Analyzed: {', '.join(symbols)}")
    report.append(f"Data Sources: Yahoo Finance (price), Blockchain.com + CoinMetrics (onchain)")
    report.append(f"Prediction Method: Causal Bayesian Ridge Regression")
    report.append(f"Time Horizons: 1 hour, 4 hours, 24 hours")
    
    # Count total signals
    total_signals = sum(len(signals.get(symbol, [])) for symbol in symbols)
    report.append(f"Total Trading Signals: {total_signals}")
    
    # Data Quality Summary
    report.append("\n\n**Data Quality:**")
    for symbol in symbols:
        status = data_status.get(symbol, {})
        if status.get('success'):
            report.append(f"  {symbol}: {status.get('rows', 0)} data points, "
                         f"{status.get('columns', 0)} features, "
                         f"Onchain: {'Yes' if status.get('has_onchain') else 'No'}")
    
    # Causal DAG Summary
    report.append("\n**Causal Graph Quality:**")
    for symbol in symbols:
        dag_info = causal_dags.get(symbol, {})
        if dag_info.get('success'):
            report.append(f"  {symbol}: {dag_info.get('variables', 0)} variables, "
                         f"{dag_info.get('relationships', 0)} causal relationships")
    
    # Detailed Analysis by Symbol
    for symbol in symbols:
        report.append("\n\n")
        report.append("=" * 100)
        report.append(f"DETAILED ANALYSIS: {symbol}")
        report.append("=" * 100)
        
        # Add metrics description
        report.append(generate_metrics_description(symbol))
        
        # Predictions
        report.append("\n---")
        report.append(f"PRICE PREDICTIONS FOR {symbol}")
        report.append("---")
        
        symbol_preds = predictions.get(symbol, {})
        if symbol_preds:
            # Get current price
            current_price = None
            for horizon in ['1h', '4h', '24h']:
                if horizon in symbol_preds:
                    current_price = symbol_preds[horizon].get('current_price')
                    break
            
            if current_price:
                report.append(f"\nCurrent Market Price: {format_currency(current_price)}")
                report.append("\n")
                
                for horizon in ['1h', '4h', '24h']:
                    pred = symbol_preds.get(horizon)
                    if pred:
                        report.append(f"\n**{horizon.upper()} Prediction:**")
                        report.append(f"  Predicted Price: {format_currency(pred.get('predicted_price', 0))}")
                        report.append(f"  Expected Return: {format_percentage(abs(pred.get('predicted_return', 0)))}")
                        report.append(f"  Direction: {'UP' if pred.get('predicted_return', 0) > 0 else 'DOWN'}")
                        report.append(f"  Confidence: {format_percentage(pred.get('confidence', 0))}")
                        report.append(f"  Causal Features Used: {pred.get('causal_features_used', 0)}")
                        
                        # All causal factors
                        contributions = pred.get('causal_contributions', [])
                        if contributions:
                            report.append(f"  Causal Factors:")
                            for i, factor in enumerate(contributions, 1):
                                feature = factor.get('feature', 'Unknown')
                                effect_pct = factor.get('effect', 0) * 100
                                direction = '+' if effect_pct > 0 else ''
                                report.append(f"    {i}. {feature}: {direction}{effect_pct:.2f}%")
        else:
            report.append("\n⚠️ No predictions available for this symbol")
        
        # Trading Signals
        report.append("\n---")
        report.append(f"TRADING SIGNALS FOR {symbol}")
        report.append("---")
        
        symbol_signals = signals.get(symbol, [])
        if symbol_signals:
            report.append(f"\nTotal Signals: {len(symbol_signals)}")
            
            for i, signal in enumerate(symbol_signals, 1):
                report.append(f"\n**Signal #{i} - {signal.get('time_horizon', 'Unknown').upper()}:**")
                report.append(f"  Action: {signal.get('action', 'UNKNOWN')}")
                report.append(f"  Entry (Buy): {format_currency(signal.get('buy_rate', 0))}")
                report.append(f"  Entry Time: {format_timestamp(signal.get('buy_time', ''))}")
                report.append(f"  Exit (Sell): {format_currency(signal.get('sell_rate', 0))}")
                report.append(f"  Exit Time: {format_timestamp(signal.get('sell_time', ''))}")
                report.append(f"  Stop Loss: {format_currency(signal.get('stop_loss', 0))}")
                report.append(f"  Expected Profit: {format_percentage(signal.get('expected_return_pct', 0))}")
                report.append(f"  Risk/Reward Ratio: {signal.get('risk_reward_ratio', 0):.2f}")
                report.append(f"  Position Size: {format_percentage(signal.get('position_size', 0))}")
                report.append(f"  Model Confidence: {format_percentage(signal.get('confidence', 0))}")
                
                # Causal factors
                factors = signal.get('causal_factors', [])
                if factors:
                    report.append(f"  Driving Factors:")
                    for j, factor in enumerate(factors, 1):
                        feature = factor.get('feature', 'Unknown')
                        effect_pct = factor.get('effect', 0) * 100
                        direction = '+' if effect_pct > 0 else ''
                        report.append(f"    {j}. {feature}: {direction}{effect_pct:.2f}% impact")
        else:
            report.append("\n⚠️ No trading signals generated for this symbol")
            report.append("   (Return threshold not met or insufficient causal features)")
    
    # Footer
    report.append("\n\n")
    report.append("=" * 100)
    report.append("END OF REPORT")
    report.append("=" * 100)
    report.append("\n")
    report.append("**Important Disclaimers:**")
    report.append("- This report is for informational purposes only")
    report.append("- Past performance does not guarantee future results")
    report.append("- Cryptocurrency trading involves substantial risk")
    report.append("- Always conduct your own research before making investment decisions")
    report.append("- These predictions are based on statistical models and causal inference")
    report.append("- Market conditions can change rapidly")
    report.append("\n")
    
    return "\n".join(report)


def main():
    """Main function to generate and save report"""
    print("Generating comprehensive trading report...")
    
    # Load results
    try:
        results = load_results()
    except FileNotFoundError:
        print("ERROR: causal_predictions_results.json not found!")
        print("Please run causal_realtime_predictor.py first to generate predictions.")
        return
    except Exception as e:
        print(f"ERROR loading results: {e}")
        return
    
    # Generate report
    report = generate_report(results)
    
    # Create output directory if it doesn't exist
    output_dir = 'output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Save report
    filename = f"COMPREHENSIVE_TRADING_REPORT_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"[SUCCESS] Report saved to: {filepath}")
    print("Report contains comprehensive analysis of all symbols and trading signals.")


if __name__ == "__main__":
    main()

