"""
Comprehensive Multi-Horizon Analysis System
Runs both historical backtest and current predictions for 1h, 4h, and 24h horizons
Ensures onchain metrics are included in causal prediction
"""

import os
import sys
import logging
import json
from datetime import datetime
from pathlib import Path

# Import systems
from backtest_historical_causal import HistoricalCausalBacktester
from causal_realtime_predictor import RealTimeCausalPredictor

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ComprehensiveMultiHorizonAnalysis:
    """Run comprehensive multi-horizon analysis for historical and current predictions"""
    
    def __init__(self, symbols=None, historical_days=60):
        if symbols is None:
            symbols = ['BTC', 'ETH']  # Only BTC and ETH
        
        self.symbols = symbols
        self.historical_days = historical_days
        
        # Create organized output directories
        self.output_dir = Path('output')
        self.historical_dir = self.output_dir / 'multi_horizon_backtest'
        self.current_dir = self.output_dir / 'current_predictions'
        
        # Create directories
        self.historical_dir.mkdir(parents=True, exist_ok=True)
        self.current_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Output directories created:")
        logger.info(f"  - Historical Backtest: {self.historical_dir}")
        logger.info(f"  - Current Predictions: {self.current_dir}")
    
    def run_historical_backtest(self):
        """Run historical backtest for multiple horizons"""
        logger.info("\n" + "="*80)
        logger.info("RUNNING HISTORICAL MULTI-HORIZON BACKTEST")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Period: Last {self.historical_days} days")
        logger.info(f"Horizons: 1h, 4h, 24h")
        logger.info("="*80)
        
        # Run backtest for each horizon
        all_results = {}
        
        for horizon in [1, 4, 24]:
            logger.info(f"\n--- Running backtest for {horizon}h horizon ---")
            
            backtester = HistoricalCausalBacktester(symbols=self.symbols)
            results = backtester.backtest(days=self.historical_days, prediction_horizon=horizon)
            
            if results:
                all_results[f"{horizon}h"] = results
        
        # Save combined results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.historical_dir / f"MULTI_HORIZON_BACKTEST_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, default=str)
        
        logger.info(f"\n[SUCCESS] Historical backtest results saved to: {output_file}")
        
        # Generate report
        self._generate_historical_report(all_results, timestamp)
        
        return all_results
    
    def run_current_predictions(self):
        """Run current predictions for multiple horizons"""
        logger.info("\n" + "="*80)
        logger.info("RUNNING CURRENT MULTI-HORIZON PREDICTIONS")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Horizons: 1h, 4h, 24h")
        logger.info("="*80)
        
        # Initialize predictor with fast_mode=False to get all horizons
        predictor = RealTimeCausalPredictor(symbols=self.symbols, fast_mode=False)
        
        # Run full analysis (includes 1h, 4h, 24h predictions)
        logger.info("\nFetching data and building causal DAGs...")
        results = predictor.run_full_analysis()
        
        if not results or not results.get('predictions'):
            logger.error("Failed to generate current predictions")
            return None
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.current_dir / f"CURRENT_PREDICTIONS_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"\n[SUCCESS] Current predictions saved to: {output_file}")
        
        # Generate report
        self._generate_current_report(results, timestamp)
        
        return results
    
    def _generate_historical_report(self, results, timestamp):
        """Generate human-readable report for historical backtest"""
        report_lines = []
        report_lines.append("="*100)
        report_lines.append("MULTI-HORIZON HISTORICAL BACKTEST REPORT")
        report_lines.append("="*100)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Overall summary
        report_lines.append("OVERALL SUMMARY")
        report_lines.append("-"*100)
        
        for horizon_key, data in results.items():
            summary = data.get('summary', {})
            performance = data.get('performance', {})
            
            report_lines.append("")
            report_lines.append(f"{horizon_key.upper()} HORIZON:")
            report_lines.append(f"  Total Predictions: {summary.get('total_predictions', 0)}")
            report_lines.append(f"  Direction Accuracy: {summary.get('direction_accuracy_percent', 0):.2f}%")
            report_lines.append(f"  Mean Return Error: {summary.get('mean_return_error_percent', 0):.4f}%")
            report_lines.append(f"  RMSE: {summary.get('rmse', 0):.4f}%")
            report_lines.append(f"  Performance Rating: {summary.get('performance_rating', 'UNKNOWN')}")
        
        # Per-symbol breakdown
        report_lines.append("")
        report_lines.append("PER-SYMBOL PERFORMANCE")
        report_lines.append("-"*100)
        
        for symbol in self.symbols:
            report_lines.append("")
            report_lines.append(f"{symbol}:")
            
            for horizon_key, data in results.items():
                performance = data.get('performance', {})
                by_symbol = performance.get('by_symbol', {}).get(symbol, {})
                
                if by_symbol:
                    report_lines.append(f"  {horizon_key.upper()}:")
                    report_lines.append(f"    Predictions: {by_symbol.get('predictions', 0)}")
                    report_lines.append(f"    Direction Accuracy: {by_symbol.get('direction_accuracy', 0):.2f}%")
                    report_lines.append(f"    Mean Error: {by_symbol.get('mean_return_error', 0):.6f}")
        
        report_lines.append("")
        report_lines.append("="*100)
        report_lines.append("END OF REPORT")
        report_lines.append("="*100)
        
        # Save report
        report_file = self.historical_dir / f"MULTI_HORIZON_BACKTEST_REPORT_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"[SUCCESS] Historical report saved to: {report_file}")
    
    def _generate_current_report(self, results, timestamp):
        """Generate human-readable report for current predictions"""
        report_lines = []
        report_lines.append("="*100)
        report_lines.append("CURRENT MULTI-HORIZON PREDICTIONS")
        report_lines.append("="*100)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        predictions = results.get('predictions', {})
        
        for symbol in self.symbols:
            if symbol not in predictions:
                continue
            
            symbol_predictions = predictions[symbol]
            
            report_lines.append(f"{symbol} PREDICTIONS")
            report_lines.append("-"*100)
            report_lines.append("")
            
            for horizon_key in ['1h', '4h', '24h']:
                if horizon_key not in symbol_predictions:
                    continue
                
                pred = symbol_predictions[horizon_key]
                report_lines.append(f"{horizon_key.upper()} HORIZON:")
                report_lines.append(f"  Current Price: ${pred.get('current_price', 0):,.2f}")
                report_lines.append(f"  Predicted Price: ${pred.get('predicted_price', 0):,.2f}")
                report_lines.append(f"  Expected Return: {pred.get('predicted_return', 0)*100:+.2f}%")
                report_lines.append(f"  Confidence: {pred.get('confidence', 0):.2%}")
                report_lines.append(f"  Causal Features Used: {pred.get('causal_features_used', 0)}")
                
                # Top causal factors
                causal_contribs = pred.get('causal_contributions', [])
                if causal_contribs:
                    report_lines.append("  Top Causal Factors:")
                    for contrib in causal_contribs[:5]:
                        report_lines.append(f"    - {contrib.get('feature', 'unknown')}: {contrib.get('effect', 0)*100:+.2f}%")
                
                report_lines.append("")
            
            report_lines.append("-"*100)
            report_lines.append("")
        
        report_lines.append("="*100)
        report_lines.append("END OF REPORT")
        report_lines.append("="*100)
        
        # Save report
        report_file = self.current_dir / f"CURRENT_PREDICTIONS_REPORT_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"[SUCCESS] Current predictions report saved to: {report_file}")
    
    def run_complete_analysis(self):
        """Run both historical backtest and current predictions"""
        logger.info("\n" + "="*100)
        logger.info("COMPREHENSIVE MULTI-HORIZON ANALYSIS")
        logger.info("="*100)
        logger.info("This will:")
        logger.info("1. Run historical backtest for 1h, 4h, and 24h horizons")
        logger.info("2. Generate current predictions for 1h, 4h, and 24h horizons")
        logger.info("3. Create organized reports in separate directories")
        logger.info("="*100)
        
        # Run historical backtest
        historical_results = self.run_historical_backtest()
        
        # Run current predictions
        current_results = self.run_current_predictions()
        
        logger.info("\n" + "="*100)
        logger.info("ANALYSIS COMPLETE")
        logger.info("="*100)
        logger.info(f"\nAll results saved in organized directories:")
        logger.info(f"  Historical Backtest: {self.historical_dir}")
        logger.info(f"  Current Predictions: {self.current_dir}")
        logger.info("="*100)
        
        return {
            'historical': historical_results,
            'current': current_results
        }


def main():
    """Main function"""
    print("="*100)
    print("COMPREHENSIVE MULTI-HORIZON ANALYSIS SYSTEM")
    print("="*100)
    print("\nThis system will:")
    print("1. Run historical backtest for BTC and ETH across 1h, 4h, and 24h horizons")
    print("2. Generate current price predictions for BTC and ETH across 1h, 4h, and 24h horizons")
    print("3. Ensure onchain metrics are included in all causal predictions")
    print("4. Create organized reports in separate output directories")
    print("\nStarting analysis...\n")
    
    # Create analyzer
    analyzer = ComprehensiveMultiHorizonAnalysis(symbols=['BTC', 'ETH'], historical_days=60)
    
    # Run complete analysis
    results = analyzer.run_complete_analysis()
    
    if results:
        print("\n" + "="*100)
        print("SUCCESS: Analysis complete!")
        print("="*100)
        print("\nCheck the following directories for results:")
        print(f"  - {analyzer.historical_dir}")
        print(f"  - {analyzer.current_dir}")
        print("="*100)
    else:
        print("\nAnalysis failed. Check logs for details.")


if __name__ == "__main__":
    main()

