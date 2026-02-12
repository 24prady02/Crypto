"""
Live Minute-by-Minute Trading System
Fetches live data, generates predictions for 1h/4h/24h, and selects the most profitable trade
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import os
import yfinance as yf
from typing import Dict, List, Any, Optional
import json

from causal_realtime_predictor import RealTimeCausalPredictor
from hedge_fund_causal_explanation import HedgeFundCausalExplanation

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LiveMinuteTradingSystem:
    """
    Live trading system that:
    1. Fetches live market data
    2. Creates causal predictions for 1h, 4h, 24h
    3. Selects the most profitable trade across all horizons
    4. Saves results to output folder
    """
    
    def __init__(self, symbols: List[str] = None):
        if symbols is None:
            symbols = ['BTC', 'ETH', 'ADA']
        self.symbols = symbols
        
    def run_analysis(self) -> Dict[str, Any]:
        """Run complete analysis and generate best trades"""
        
        logger.info("="*80)
        logger.info("LIVE MINUTE-BY-MINUTE TRADING ANALYSIS")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("="*80)
        
        # Initialize predictor with live data
        logger.info("\nStep 1: Initializing predictor and fetching live data...")
        predictor = RealTimeCausalPredictor(symbols=self.symbols, fast_mode=False)
        
        # Run full analysis to get predictions
        results = predictor.run_full_analysis()
        
        # Extract predictions and signals
        predictions = results.get('predictions', {})
        signals = results.get('trading_signals', {})
        
        logger.info("\n" + "="*80)
        logger.info("Step 2: Analyzing Most Profitable Trades")
        logger.info("="*80)
        
        best_trades = {}
        
        # Find best trade per symbol
        for symbol in self.symbols:
            symbol_signals = signals.get(symbol, [])
            if not symbol_signals:
                logger.info(f"\n{symbol}: No trading signals generated")
                continue
            
            # Sort by expected return
            sorted_signals = sorted(symbol_signals, key=lambda x: x.get('expected_return_pct', 0), reverse=True)
            best_signal = sorted_signals[0]
            
            # Calculate all horizons available
            horizon_returns = {}
            for signal in sorted_signals:
                horizon = signal.get('time_horizon', 'Unknown')
                returns = signal.get('expected_return_pct', 0)
                horizon_returns[horizon] = returns
            
            # Get causal factors from the best signal (usually top 3 only)
            causal_factors = best_signal.get('causal_factors', [])
            
            # Always try to get more from predictions to include onchain data
            if symbol in predictions:
                symbol_preds = predictions[symbol]
                # Find matching prediction for best horizon
                best_horizon = best_signal.get('time_horizon', '1h')
                if best_horizon in symbol_preds:
                    best_pred = symbol_preds[best_horizon]
                    # Get all causal contributions (can be up to 20)
                    all_contributions = best_pred.get('causal_contributions', [])
                    # Replace limited factors with comprehensive ones
                    if all_contributions:
                        causal_factors = all_contributions
            
            best_trades[symbol] = {
                'symbol': symbol,
                'horizon': best_signal.get('time_horizon'),
                'action': best_signal.get('action'),
                'entry_price': best_signal.get('buy_rate'),
                'entry_time': best_signal.get('buy_time'),
                'exit_price': best_signal.get('sell_rate'),
                'exit_time': best_signal.get('sell_time'),
                'stop_loss': best_signal.get('stop_loss'),
                'expected_return': best_signal.get('expected_return_pct'),
                'confidence': best_signal.get('confidence'),
                'risk_reward': best_signal.get('risk_reward_ratio'),
                'position_size': best_signal.get('position_size'),
                'horizon_returns': horizon_returns,
                'all_signals_count': len(symbol_signals),
                'causal_factors': causal_factors
            }
            
            logger.info(f"\n{symbol} - Best Trade Selected:")
            logger.info(f"  Action: {best_signal['action']}")
            logger.info(f"  Horizon: {best_signal['time_horizon']}")
            logger.info(f"  Entry: ${best_signal['buy_rate']:.2f} at {best_signal['buy_time']}")
            logger.info(f"  Exit: ${best_signal['sell_rate']:.2f} at {best_signal['sell_time']}")
            logger.info(f"  Expected Return: {best_signal['expected_return_pct']:.2%}")
            logger.info(f"  Confidence: {best_signal['confidence']:.2%}")
            logger.info(f"  Position Size: {best_signal['position_size']:.2%}")
        
        # Package final results
        final_results = {
            'timestamp': datetime.now().isoformat(),
            'symbols': self.symbols,
            'best_trades': best_trades,
            'raw_predictions': predictions,
            'raw_signals': signals
        }
        
        # Save results
        output_dir = 'output'
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        filename = f"LIVE_TRADING_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(final_results, f, indent=2, default=str)
        
        logger.info(f"\n[SUCCESS] Results saved to: {filepath}")
        
        # Generate text report
        report = self.generate_report(final_results)
        report_filename = f"LIVE_TRADING_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        report_filepath = os.path.join(output_dir, report_filename)
        
        with open(report_filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        logger.info(f"[SUCCESS] Report saved to: {report_filepath}")
        
        return final_results
    
    def generate_report(self, results: Dict[str, Any]) -> str:
        """Generate formatted text report"""
        
        report = []
        report.append("="*80)
        report.append("LIVE MINUTE-BY-MINUTE TRADING - BEST OPPORTUNITIES")
        report.append("="*80)
        report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("\n")
        
        best_trades = results.get('best_trades', {})
        
        if not best_trades:
            report.append("No profitable trades found at this time.")
            report.append("\nMarket conditions may not be favorable. Try again later.")
        else:
            # Sort by expected return
            sorted_trades = sorted(best_trades.values(), 
                                  key=lambda x: x.get('expected_return', 0), 
                                  reverse=True)
            
            report.append(f"TOP {len(sorted_trades)} PROFITABLE TRADES:\n")
            
            for i, trade in enumerate(sorted_trades, 1):
                report.append("-"*80)
                report.append(f"#{i} {trade['symbol']} - {trade['action']} Signal")
                report.append("-"*80)
                
                # Time horizon comparison
                report.append(f"\nSelected Horizon: {trade['horizon']}")
                report.append("Available Horizons:")
                for horizon, returns in trade['horizon_returns'].items():
                    marker = " <- SELECTED" if horizon == trade['horizon'] else ""
                    report.append(f"  - {horizon}: {returns:.2%}{marker}")
                
                # Entry and exit
                report.append("\n" + "="*50)
                report.append("TRADE DETAILS")
                report.append("="*50)
                report.append(f"Action: {trade['action']}")
                report.append(f"Entry Price: ${trade['entry_price']:,.2f}")
                report.append(f"Entry Time: {trade['entry_time']}")
                report.append(f"\nExit Price: ${trade['exit_price']:,.2f}")
                report.append(f"Exit Time: {trade['exit_time']}")
                
                # Risk management
                report.append("\n" + "="*50)
                report.append("RISK MANAGEMENT")
                report.append("="*50)
                report.append(f"Stop Loss: ${trade['stop_loss']:,.2f}")
                report.append(f"Risk/Reward Ratio: {trade['risk_reward']:.2f}")
                
                # Performance
                report.append("\n" + "="*50)
                report.append("EXPECTED PERFORMANCE")
                report.append("="*50)
                report.append(f"Expected Return: {trade['expected_return']:.2%}")
                report.append(f"Model Confidence: {trade['confidence']:.2%}")
                report.append(f"Position Size: {trade['position_size']:.2%}")
                report.append(f"\nTotal Signals Analyzed: {trade['all_signals_count']}")
                
                # Hedge Fund Style Causal Explanation
                causal_factors = trade.get('causal_factors', [])
                if causal_factors:
                    hedge_fund_explanation = HedgeFundCausalExplanation.generate_hedge_fund_explanation(
                        symbol=trade['symbol'],
                        action=trade['action'],
                        horizon=trade['horizon'],
                        causal_factors=causal_factors,
                        expected_return=trade['expected_return'],
                        confidence=trade['confidence']
                    )
                    report.append("\n")
                    report.append(hedge_fund_explanation)
                
                report.append("")
        
        report.append("="*80)
        report.append("END OF REPORT")
        report.append("="*80)
        
        return "\n".join(report)


def main():
    """Main function"""
    
    print("="*80)
    print("LIVE MINUTE-BY-MINUTE TRADING SYSTEM")
    print("="*80)
    print("\nThis system:")
    print("1. Fetches live market data")
    print("2. Creates causal predictions for 1h, 4h, and 24h")
    print("3. Selects the MOST PROFITABLE trade per symbol")
    print("4. Saves detailed reports to output folder")
    print("\nStarting analysis...\n")
    
    # Create system
    system = LiveMinuteTradingSystem(symbols=['BTC', 'ETH', 'ADA'])
    
    # Run analysis
    results = system.run_analysis()
    
    # Print summary
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)
    
    best_trades = results.get('best_trades', {})
    print(f"\nTotal Symbols Analyzed: {len(results.get('symbols', []))}")
    print(f"Profitable Trades Found: {len(best_trades)}")
    
    if best_trades:
        print("\nQuick Summary (sorted by expected return):")
        sorted_trades = sorted(best_trades.values(), 
                              key=lambda x: x.get('expected_return', 0), 
                              reverse=True)
        for i, trade in enumerate(sorted_trades, 1):
            print(f"\n{i}. {trade['symbol']}: {trade['action']} - {trade['expected_return']:.2%}")
            print(f"   Horizon: {trade['horizon']}, Position: {trade['position_size']:.2%}")


if __name__ == "__main__":
    main()

