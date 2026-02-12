"""
Derivatives Market Analysis - Funding Rates & Open Interest
FREE data from Binance, Bybit, and other exchanges

This gives you insights professionals use!
"""

import pandas as pd
import numpy as np
import logging
import requests
from typing import Dict, List
from datetime import datetime, timedelta

try:
    import ccxt
    CCXT_AVAILABLE = True
except ImportError:
    CCXT_AVAILABLE = False
    logging.warning("CCXT not available. Install with: pip install ccxt")


class DerivativesAnalyzer:
    """
    Analyze derivatives market for trading edge
    
    FREE alternatives to professional data:
    - Funding rates (Binance API - FREE)
    - Open interest (Binance API - FREE)
    - Liquidation data (Coinglass - FREE tier)
    
    These metrics predict:
    - Market sentiment (funding rate)
    - Leverage levels (open interest)
    - Potential squeezes (liquidations)
    """
    
    def __init__(self):
        self.exchanges = {}
        
        if CCXT_AVAILABLE:
            try:
                self.exchanges['binance'] = ccxt.binance()
                self.exchanges['bybit'] = ccxt.bybit()
                logging.info("✅ Connected to derivatives exchanges")
            except Exception as e:
                logging.warning(f"Failed to connect to exchanges: {e}")
    
    def get_funding_rate(self, symbol: str = 'BTC/USDT') -> Dict:
        """
        Get current funding rate
        
        Funding Rate Interpretation:
        > +0.01% (0.0001): Longs paying shorts → Bullish sentiment → Potential reversal DOWN
        < -0.01%: Shorts paying longs → Bearish sentiment → Potential reversal UP
        ~ 0%: Neutral
        
        This is a CONTRARIAN indicator!
        """
        
        if not CCXT_AVAILABLE or 'binance' not in self.exchanges:
            return {'available': False}
        
        try:
            exchange = self.exchanges['binance']
            
            # Fetch funding rate
            funding = exchange.fetch_funding_rate(symbol)
            
            funding_rate = funding['fundingRate']
            funding_rate_pct = funding_rate * 100
            
            # Interpret
            if funding_rate > 0.0001:  # Positive funding
                sentiment = 'Overly Bullish'
                signal = 'SELL'  # Contrarian
                explanation = f"High funding rate ({funding_rate_pct:.3f}%) - longs overcrowded, potential reversal"
            elif funding_rate < -0.0001:  # Negative funding
                sentiment = 'Overly Bearish'
                signal = 'BUY'  # Contrarian
                explanation = f"Negative funding rate ({funding_rate_pct:.3f}%) - shorts overcrowded, potential reversal"
            else:
                sentiment = 'Neutral'
                signal = 'NEUTRAL'
                explanation = f"Balanced funding rate ({funding_rate_pct:.3f}%)"
            
            return {
                'available': True,
                'funding_rate': funding_rate,
                'funding_rate_pct': funding_rate_pct,
                'sentiment': sentiment,
                'signal': signal,
                'explanation': explanation,
                'next_funding_time': funding.get('fundingTimestamp')
            }
            
        except Exception as e:
            logging.error(f"Error fetching funding rate: {e}")
            return {'available': False, 'error': str(e)}
    
    def get_open_interest(self, symbol: str = 'BTCUSDT') -> Dict:
        """
        Get open interest from Binance
        
        Rising OI + Rising Price = Strong uptrend (more longs opening)
        Rising OI + Falling Price = Strong downtrend (more shorts opening)
        Falling OI = Positions closing (trend weakening)
        """
        
        try:
            url = "https://fapi.binance.com/fapi/v1/openInterest"
            params = {'symbol': symbol}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                open_interest = float(data['openInterest'])
                
                return {
                    'available': True,
                    'open_interest': open_interest,
                    'open_interest_usd': open_interest,  # Approximate
                    'symbol': symbol,
                    'timestamp': datetime.now().isoformat()
                }
            else:
                return {'available': False, 'error': f"API returned {response.status_code}"}
                
        except Exception as e:
            logging.error(f"Error fetching open interest: {e}")
            return {'available': False, 'error': str(e)}
    
    def get_liquidation_data(self) -> Dict:
        """
        Get recent liquidations from Coinglass (FREE tier)
        
        High liquidations = Volatility incoming
        """
        
        try:
            # Coinglass has free tier
            url = "https://open-api.coinglass.com/public/v2/liquidation_history"
            
            headers = {
                'accept': 'application/json'
            }
            
            params = {
                'symbol': 'BTC',
                'time_type': '1h'  # Last hour
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('success') and 'data' in data:
                    liq_data = data['data']
                    
                    return {
                        'available': True,
                        'total_liquidations_usd': liq_data.get('totalLiquidation', 0),
                        'long_liquidations': liq_data.get('longLiquidation', 0),
                        'short_liquidations': liq_data.get('shortLiquidation', 0)
                    }
            
            return {'available': False, 'error': 'No data'}
            
        except Exception as e:
            logging.error(f"Error fetching liquidation data: {e}")
            return {'available': False, 'error': str(e)}
    
    def get_comprehensive_signal(self, symbol: str = 'BTC/USDT') -> Dict:
        """
        Combine all derivatives signals
        
        Returns comprehensive trading signal from derivatives market
        """
        
        funding = self.get_funding_rate(symbol)
        oi = self.get_open_interest(symbol.replace('/', ''))
        liquidations = self.get_liquidation_data()
        
        signals = []
        confidence_scores = []
        explanations = []
        
        # Funding rate signal
        if funding.get('available'):
            if funding['signal'] != 'NEUTRAL':
                signals.append(1 if funding['signal'] == 'BUY' else -1)
                confidence_scores.append(abs(funding['funding_rate_pct']) * 1000)  # Scale up
                explanations.append(funding['explanation'])
        
        # Open interest signal (if we had historical OI)
        if oi.get('available'):
            explanations.append(f"Open interest: ${oi['open_interest_usd']:,.0f}")
        
        # Liquidation signal
        if liquidations.get('available'):
            long_liq = liquidations.get('long_liquidations', 0)
            short_liq = liquidations.get('short_liquidations', 0)
            
            if long_liq > short_liq * 1.5:
                signals.append(-1)  # Many longs liquidated → bearish
                explanations.append(f"Long liquidations dominant ({long_liq/1e6:.1f}M)")
            elif short_liq > long_liq * 1.5:
                signals.append(1)  # Many shorts liquidated → bullish  
                explanations.append(f"Short liquidations dominant ({short_liq/1e6:.1f}M)")
        
        # Aggregate signal
        if signals:
            final_signal = 'BUY' if np.mean(signals) > 0.3 else 'SELL' if np.mean(signals) < -0.3 else 'NEUTRAL'
            final_confidence = np.mean(confidence_scores) if confidence_scores else 50
        else:
            final_signal = 'NEUTRAL'
            final_confidence = 0
        
        return {
            'available': True,
            'signal': final_signal,
            'confidence': min(final_confidence, 95),
            'funding_rate': funding,
            'open_interest': oi,
            'liquidations': liquidations,
            'explanation': "; ".join(explanations) if explanations else "Neutral derivatives market"
        }


# Example usage
if __name__ == "__main__":
    print("Derivatives Analyzer - FREE Funding Rates & Open Interest")
    print("="*70)
    
    if not CCXT_AVAILABLE:
        print("❌ CCXT not installed!")
        print("Install with: pip install ccxt")
    else:
        print("✅ CCXT available!")
        
        analyzer = DerivativesAnalyzer()
        
        print("\nFetching BTC derivatives data...")
        signal = analyzer.get_comprehensive_signal('BTC/USDT')
        
        if signal.get('available'):
            print(f"\nSignal: {signal['signal']}")
            print(f"Confidence: {signal['confidence']:.0f}%")
            print(f"Explanation: {signal['explanation']}")
            
            if signal['funding_rate'].get('available'):
                fr = signal['funding_rate']
                print(f"\nFunding Rate: {fr['funding_rate_pct']:.4f}%")
                print(f"Sentiment: {fr['sentiment']}")
        else:
            print(f"❌ Not available")


