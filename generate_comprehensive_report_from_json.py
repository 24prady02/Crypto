"""
Generate comprehensive multi-horizon backtest report from existing JSON files
"""

import os
import json
import glob
from datetime import datetime
from pathlib import Path

def generate_comprehensive_report():
    """Generate comprehensive report from existing JSON files"""
    
    output_dir = Path('output') / 'comprehensive_multi_horizon'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find all historical backtest JSON files
    json_files = sorted(glob.glob("output/HISTORICAL_CAUSAL_BACKTEST_*.json"), key=os.path.getmtime, reverse=True)
    
    # Also look for weekly backtest JSON files
    weekly_json_files = sorted(glob.glob("output/weekly_onchain_analysis/WEEKLY_ONCHAIN_BACKTEST_*.json"), 
                               key=os.path.getmtime, reverse=True)
    
    report_lines = []
    report_lines.append("="*100)
    report_lines.append("COMPREHENSIVE MULTI-HORIZON TRADE EXECUTION BACKTEST")
    report_lines.append("="*100)
    report_lines.append("")
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    
    # Process hourly results
    hourly_results = {}
    
    for json_file in json_files[:3]:  # Get most recent 3 files (for 1h, 4h, 24h)
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                horizon_hours = data.get('backtest_info', {}).get('prediction_horizon_hours', 0)
                
                if horizon_hours == 1:
                    hourly_results['1h'] = data
                elif horizon_hours == 4:
                    hourly_results['4h'] = data
                elif horizon_hours == 24:
                    hourly_results['24h'] = data
        except:
            continue
    
    # Process weekly results
    weekly_results = {}
    
    for json_file in weekly_json_files[:1]:  # Get most recent weekly file
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                weekly_results = data
        except:
            continue
    
    # Overall Summary
    report_lines.append("OVERALL PERFORMANCE SUMMARY")
    report_lines.append("-"*100)
    report_lines.append("")
    
    symbols = ['BTC', 'ETH']
    
    for symbol in symbols:
        report_lines.append(f"{symbol} PERFORMANCE:")
        report_lines.append("-"*100)
        report_lines.append("")
        
        # Hourly results
        for horizon_name in ['1h', '4h', '24h']:
            if horizon_name in hourly_results:
                causal_data = hourly_results[horizon_name].get('causal_analysis', {}).get(symbol, {})
                eval_data = hourly_results[horizon_name].get('predictions', {}).get(symbol, {})
                
                metrics = eval_data.get('metrics', {})
                
                if metrics:
                    report_lines.append(f"{horizon_name.upper()} Horizon:")
                    report_lines.append(f"  Total Trades: {metrics.get('total_predictions', 0)}")
                    report_lines.append(f"  Win Rate: {metrics.get('direction_accuracy', 0):.2f}%")
                    report_lines.append(f"  Avg Return Error: {metrics.get('mean_return_error', 0)*100:.2f}%")
                    report_lines.append(f"  RMSE: {metrics.get('rmse', 0)*100:.2f}%")
                    report_lines.append("")
        
        # Weekly results
        for horizon_name in ['1week', '2week', '3week', '4week']:
            if horizon_name in weekly_results:
                pred_data = weekly_results[horizon_name].get('predictions', {}).get(symbol, {})
                metrics = pred_data.get('metrics', {})
                
                if metrics:
                    report_lines.append(f"{horizon_name.upper()} Horizon:")
                    report_lines.append(f"  Total Trades: {metrics.get('total_predictions', 0)}")
                    report_lines.append(f"  Win Rate: {metrics.get('direction_accuracy', 0):.2f}%")
                    report_lines.append(f"  Avg Return Error: {metrics.get('mean_return_error', 0)*100:.2f}%")
                    report_lines.append(f"  RMSE: {metrics.get('rmse', 0)*100:.2f}%")
                    report_lines.append("")
    
    # Detailed trade samples
    report_lines.append("="*100)
    report_lines.append("DETAILED TRADE SAMPLES")
    report_lines.append("="*100)
    report_lines.append("")
    
    for symbol in symbols:
        report_lines.append(f"\n{symbol} DETAILED TRADES:")
        report_lines.append("="*100)
        report_lines.append("")
        
        # Hourly trades from predictions
        for horizon_name in ['1h', '4h', '24h']:
            if horizon_name in hourly_results:
                eval_data = hourly_results[horizon_name].get('predictions', {}).get(symbol, {})
                sample_trades = eval_data.get('sample_predictions', [])[:100]
                
                if sample_trades:
                    report_lines.append(f"\n{horizon_name.upper()} Horizon Sample Trades:")
                    report_lines.append("-"*100)
                    report_lines.append(f"{'Time':<25} {'Buy Price':<15} {'Pred Sell':<15} {'Actual Sell':<15} {'Return':<15} {'Result':<10}")
                    report_lines.append("-"*100)
                    
                    for trade in sample_trades[:100]:
                        buy_time = str(trade.get('timestamp', ''))[:19]
                        buy_rate = f"${trade.get('current_price', 0):,.2f}"
                        pred_sell = f"${trade.get('predicted_price', 0):,.2f}"
                        actual_sell = f"${trade.get('actual_price', 0):,.2f}"
                        return_pct = f"{trade.get('actual_return', 0)*100:+.2f}%"
                        correct = trade.get('correct_direction', False)
                        result = 'WIN' if correct else 'LOSS'
                        
                        report_lines.append(f"{buy_time:<25} {buy_rate:<15} {pred_sell:<15} {actual_sell:<15} {return_pct:<15} {result:<10}")
        
        # Weekly trades
        for horizon_name in ['1week', '2week', '3week', '4week']:
            if horizon_name in weekly_results:
                pred_data = weekly_results[horizon_name].get('predictions', {}).get(symbol, {})
                sample_trades = pred_data.get('sample_trades', [])[:100]
                
                if sample_trades:
                    report_lines.append(f"\n{horizon_name.upper()} Horizon Sample Trades:")
                    report_lines.append("-"*100)
                    report_lines.append(f"{'Time':<25} {'Buy Price':<15} {'Sell Price':<15} {'Return':<15} {'Result':<10}")
                    report_lines.append("-"*100)
                    
                    for trade in sample_trades[:100]:
                        buy_time = str(trade.get('buy_time', ''))[:19]
                        buy_rate = f"${trade.get('buy_rate', 0):,.2f}"
                        sell_rate = f"${trade.get('sell_rate', 0):,.2f}"
                        return_pct = f"{trade.get('actual_return', 0)*100:+.2f}%"
                        result = trade.get('result', 'UNKNOWN')
                        
                        report_lines.append(f"{buy_time:<25} {buy_rate:<15} {sell_rate:<15} {return_pct:<15} {result:<10}")
    
    report_lines.append("")
    report_lines.append("="*100)
    report_lines.append("END OF REPORT")
    report_lines.append("="*100)
    
    # Save report
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = output_dir / f"COMPREHENSIVE_BACKTEST_REPORT_{timestamp}.txt"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"\n[SUCCESS] Comprehensive report saved to: {report_file}")
    
    return report_file


if __name__ == "__main__":
    generate_comprehensive_report()

