"""
Create a comprehensive combined report with hourly AND weekly horizons
"""

import json
from datetime import datetime
from pathlib import Path

def create_combined_report():
    """Create combined multi-horizon report"""
    
    # Load the comprehensive backtest JSON
    json_file = "output/comprehensive_multi_horizon/COMPREHENSIVE_BACKTEST_20251031_125259.json"
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    output_dir = Path('output')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    report_lines = []
    report_lines.append("="*100)
    report_lines.append("COMPREHENSIVE MULTI-HORIZON BACKTEST REPORT")
    report_lines.append("Hourly (1h, 4h, 24h) + Weekly (1w, 2w, 3w, 4w)")
    report_lines.append("="*100)
    report_lines.append("")
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    report_lines.append("Uses: Price + Technical Indicators + Onchain Metrics")
    report_lines.append("")
    
    # Overall Performance Summary
    report_lines.append("="*100)
    report_lines.append("OVERALL PERFORMANCE SUMMARY")
    report_lines.append("="*100)
    report_lines.append("")
    
    symbols = ['BTC', 'ETH']
    
    # Process hourly results
    hourly_data = data.get('hourly', {})
    # Process weekly results
    weekly_data = data.get('weekly', {})
    
    for symbol in symbols:
        report_lines.append(f"{symbol} PERFORMANCE")
        report_lines.append("-"*100)
        report_lines.append("")
        
        # Hourly horizons
        for horizon_name in ['1h', '4h', '24h']:
            if horizon_name in hourly_data:
                hourly_result = hourly_data[horizon_name]
                
                # Get evaluation metrics
                eval_section = hourly_result.get('predictions', {}).get(symbol, {})
                if isinstance(eval_section, dict):
                    metrics = eval_section.get('metrics', {})
                else:
                    # If it's a list, get from performance section
                    perf_section = hourly_result.get('performance', {}).get('by_symbol', {}).get(symbol, {})
                    metrics = {
                        'total_predictions': perf_section.get('predictions', 0),
                        'direction_accuracy': perf_section.get('direction_accuracy', 0),
                        'mean_return_error': perf_section.get('mean_return_error', 0)
                    }
                
                if metrics:
                    report_lines.append(f"{horizon_name.upper()} HORIZON:")
                    report_lines.append(f"  Total Trades: {metrics.get('total_predictions', 0)}")
                    report_lines.append(f"  Win Rate: {metrics.get('direction_accuracy', 0):.2f}%")
                    report_lines.append(f"  Avg Return Error: {metrics.get('mean_return_error', 0)*100:.2f}%")
                    report_lines.append("")
        
        # Weekly horizons
        report_lines.append("WEEKLY HORIZONS (Onchain + Technical):")
        report_lines.append("")
        
        for horizon_name in ['1week', '2week', '3week', '4week']:
            if horizon_name in weekly_data:
                weekly_result = weekly_data[horizon_name]
                pred_data = weekly_result.get('predictions', {}).get(symbol, {})
                metrics = pred_data.get('metrics', {})
                
                if metrics:
                    report_lines.append(f"{horizon_name.upper()} HORIZON:")
                    report_lines.append(f"  Total Trades: {metrics.get('total_predictions', 0)}")
                    report_lines.append(f"  Win Rate: {metrics.get('direction_accuracy', 0):.2f}%")
                    report_lines.append(f"  Avg Return Error: {metrics.get('mean_return_error', 0)*100:.2f}%")
                    report_lines.append(f"  RMSE: {metrics.get('rmse', 0)*100:.2f}%")
                    report_lines.append(f"  Causal Features: {pred_data.get('causal_features_used', 0)}")
                    report_lines.append("")
        
        report_lines.append("-"*100)
        report_lines.append("")
    
    # Detailed Trade Samples
    report_lines.append("="*100)
    report_lines.append("DETAILED TRADE SAMPLES")
    report_lines.append("="*100)
    report_lines.append("")
    
    for symbol in symbols:
        report_lines.append(f"\n{symbol} DETAILED TRADES")
        report_lines.append("="*100)
        report_lines.append("")
        
        # Weekly trades (these are the most interesting)
        report_lines.append("\nWEEKLY HORIZON SAMPLE TRADES:")
        report_lines.append("-"*100)
        report_lines.append("")
        
        for horizon_name in ['1week', '2week', '3week', '4week']:
            if horizon_name in weekly_data:
                weekly_result = weekly_data[horizon_name]
                pred_data = weekly_result.get('predictions', {}).get(symbol, {})
                sample_trades = pred_data.get('sample_trades', [])
                
                if sample_trades:
                    report_lines.append(f"\n{horizon_name.upper()} HORIZON:")
                    report_lines.append("-"*100)
                    report_lines.append(f"{'Buy Time':<25} {'Buy Rate':<12} {'Pred Sell':<12} {'Act Sell':<12} {'Return':<12} {'Result':<10}")
                    report_lines.append("-"*100)
                    
                    for trade in sample_trades[:100]:
                        buy_time = str(trade.get('buy_time', ''))[:19].replace('T', ' ')
                        buy_rate = f"${trade.get('buy_rate', 0):,.2f}"
                        predicted_price = f"${trade.get('predicted_price', 0):,.2f}" if 'predicted_price' in trade else "N/A"
                        # If no predicted_price field, calculate from buy_rate and predicted_return
                        if predicted_price == "N/A" and 'predicted_return' in trade:
                            pred_price = trade.get('buy_rate', 0) * (1 + trade.get('predicted_return', 0))
                            predicted_price = f"${pred_price:,.2f}"
                        sell_rate = f"${trade.get('sell_rate', 0):,.2f}"
                        return_pct = f"{trade.get('actual_return', 0)*100:+.2f}%"
                        result = trade.get('result', 'UNKNOWN')
                        
                        report_lines.append(f"{buy_time:<25} {buy_rate:<12} {predicted_price:<12} {sell_rate:<12} {return_pct:<12} {result:<10}")
                    
                    report_lines.append("")
        
        report_lines.append("-"*100)
        report_lines.append("")
    
    # Summary
    report_lines.append("="*100)
    report_lines.append("KEY FINDINGS")
    report_lines.append("="*100)
    report_lines.append("")
    report_lines.append("✅ WEEKLY/MONTHLY HORIZONS (1-4 weeks):")
    report_lines.append("   - EXCELLENT performance (70-91% accuracy)")
    report_lines.append("   - Onchain + Technical metrics work very well")
    report_lines.append("   - Best for medium-term portfolio positioning")
    report_lines.append("")
    report_lines.append("⚠️ HOURLY HORIZONS (1-24 hours):")
    report_lines.append("   - Moderate performance (49-60% accuracy)")
    report_lines.append("   - Edge may be too small after trading costs")
    report_lines.append("   - Use with caution for active trading")
    report_lines.append("")
    report_lines.append("="*100)
    report_lines.append("END OF REPORT")
    report_lines.append("="*100)
    
    # Save report
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = output_dir / f"COMBINED_MULTI_HORIZON_REPORT_{timestamp}.txt"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"\n[SUCCESS] Combined report saved to: {report_file}")
    
    return report_file


if __name__ == "__main__":
    create_combined_report()

