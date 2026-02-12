"""
Real-Time Order Book Analysis
FREE alternative to expensive market depth data

Uses CCXT library to fetch order books from exchanges
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Tuple
from datetime import datetime

try:
    import ccxt
    CCXT_AVAILABLE = True
except ImportError:
    CCXT_AVAILABLE = False
    logging.warning("CCXT not available. Install with: pip install ccxt")


class OrderBookAnalyzer:
    """
    Analyze order book for trading signals
    
    FREE alternative to Kaiko ($2,000/month)!
    
    Provides:
    - Buy/Sell pressure imbalance
    - Depth analysis
    - Support/resistance levels
    - Liquidity scoring
    """
    
    def __init__(self, exchange_name: str = 'binance'):
        """
        Args:
            exchange_name: 'binance', 'coinbase', 'kraken', etc.
        """
        self.exchange_name = exchange_name
        self.exchange = None
        
        if CCXT_AVAILABLE:
            try:
                exchange_class = getattr(ccxt, exchange_name)
                self.exchange = exchange_class()
                logging.info(f"✅ Connected to {exchange_name} for order book data")
            except Exception as e:
                logging.error(f"Failed to connect to {exchange_name}: {e}")
        else:
            logging.warning("CCXT not installed - order book analysis unavailable")
    
    def fetch_order_book(self, symbol: str, limit: int = 100) -> Dict:
        """
        Fetch current order book
        
        Args:
            symbol: 'BTC/USDT', 'ETH/USDT', etc.
            limit: Number of price levels (default 100)
        
        Returns:
            {'bids': [...], 'asks': [...], 'timestamp': ...}
        """
        
        if not CCXT_AVAILABLE or self.exchange is None:
            return {}
        
        try:
            orderbook = self.exchange.fetch_order_book(symbol, limit=limit)
            return orderbook
        except Exception as e:
            logging.error(f"Error fetching order book for {symbol}: {e}")
            return {}
    
    def calculate_imbalance(self, orderbook: Dict, depth_levels: int = 10) -> float:
        """
        Calculate buy/sell pressure imbalance
        
        Imbalance > 0 → More buy pressure (bullish)
        Imbalance < 0 → More sell pressure (bearish)
        
        Returns:
            Imbalance score (-1 to +1)
        """
        
        if not orderbook or 'bids' not in orderbook or 'asks' not in orderbook:
            return 0.0
        
        bids = orderbook['bids'][:depth_levels]
        asks = orderbook['asks'][:depth_levels]
        
        # Calculate total volume on each side
        bid_volume = sum([price * amount for price, amount in bids])
        ask_volume = sum([price * amount for price, amount in asks])
        
        total_volume = bid_volume + ask_volume
        
        if total_volume == 0:
            return 0.0
        
        # Imbalance: (buy - sell) / total
        imbalance = (bid_volume - ask_volume) / total_volume
        
        return imbalance
    
    def calculate_spread(self, orderbook: Dict) -> Dict:
        """
        Calculate bid-ask spread
        
        Tight spread = High liquidity (good)
        Wide spread = Low liquidity (risky)
        """
        
        if not orderbook or 'bids' not in orderbook or 'asks' not in orderbook:
            return {}
        
        if len(orderbook['bids']) == 0 or len(orderbook['asks']) == 0:
            return {}
        
        best_bid = orderbook['bids'][0][0]
        best_ask = orderbook['asks'][0][0]
        
        spread = best_ask - best_bid
        spread_pct = (spread / best_bid) * 100
        
        mid_price = (best_bid + best_ask) / 2
        
        return {
            'best_bid': best_bid,
            'best_ask': best_ask,
            'spread': spread,
            'spread_pct': spread_pct,
            'mid_price': mid_price,
            'liquidity': 'high' if spread_pct < 0.1 else 'medium' if spread_pct < 0.5 else 'low'
        }
    
    def find_support_resistance(self, orderbook: Dict, threshold: float = 1000000) -> Dict:
        """
        Find major support/resistance levels
        
        Large order walls indicate strong levels
        """
        
        if not orderbook or 'bids' not in orderbook or 'asks' not in orderbook:
            return {}
        
        # Find large bid walls (support)
        bids = orderbook['bids']
        support_levels = []
        
        for price, amount in bids:
            volume_usd = price * amount
            if volume_usd > threshold:
                support_levels.append({
                    'price': price,
                    'volume_usd': volume_usd,
                    'type': 'support'
                })
        
        # Find large ask walls (resistance)
        asks = orderbook['asks']
        resistance_levels = []
        
        for price, amount in asks:
            volume_usd = price * amount
            if volume_usd > threshold:
                resistance_levels.append({
                    'price': price,
                    'volume_usd': volume_usd,
                    'type': 'resistance'
                })
        
        return {
            'support_levels': support_levels[:5],  # Top 5
            'resistance_levels': resistance_levels[:5]
        }
    
    def get_trading_signal(self, symbol: str) -> Dict:
        """
        Get comprehensive order book trading signal
        
        Returns:
            {
                'signal': 'BUY'/'SELL'/'NEUTRAL',
                'confidence': 0-100,
                'imbalance': -1 to +1,
                'spread': {...},
                'explanation': 'Why...'
            }
        """
        
        if not CCXT_AVAILABLE or self.exchange is None:
            return {'available': False, 'reason': 'CCXT not installed'}
        
        try:
            # Fetch order book
            orderbook = self.fetch_order_book(symbol)
            
            if not orderbook:
                return {'available': False, 'reason': 'Failed to fetch order book'}
            
            # Calculate metrics
            imbalance = self.calculate_imbalance(orderbook, depth_levels=20)
            spread_info = self.calculate_spread(orderbook)
            support_resistance = self.find_support_resistance(orderbook)
            
            # Generate signal
            signal = 'NEUTRAL'
            confidence = 50
            reasons = []
            
            # Imbalance signal
            if imbalance > 0.2:
                signal = 'BUY'
                confidence = min(50 + abs(imbalance) * 100, 95)
                reasons.append(f"Strong buy pressure (imbalance: +{imbalance:.2f})")
            elif imbalance < -0.2:
                signal = 'SELL'
                confidence = min(50 + abs(imbalance) * 100, 95)
                reasons.append(f"Strong sell pressure (imbalance: {imbalance:.2f})")
            else:
                reasons.append(f"Balanced order book (imbalance: {imbalance:+.2f})")
            
            # Spread analysis
            if spread_info and spread_info.get('spread_pct', 1) < 0.1:
                reasons.append("High liquidity (tight spread)")
                confidence += 10
            elif spread_info and spread_info.get('spread_pct', 0) > 0.5:
                reasons.append("⚠️ Low liquidity (wide spread)")
                confidence -= 15
            
            # Support/resistance
            if support_resistance:
                n_support = len(support_resistance.get('support_levels', []))
                n_resistance = len(support_resistance.get('resistance_levels', []))
                
                if n_support > n_resistance:
                    reasons.append(f"Strong support detected ({n_support} levels)")
                elif n_resistance > n_support:
                    reasons.append(f"Strong resistance detected ({n_resistance} levels)")
            
            explanation = "; ".join(reasons)
            
            return {
                'available': True,
                'signal': signal,
                'confidence': min(max(confidence, 0), 100),
                'imbalance': imbalance,
                'spread': spread_info,
                'support_resistance': support_resistance,
                'explanation': explanation,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logging.error(f"Error getting order book signal: {e}")
            return {'available': False, 'reason': str(e)}


# Example usage
if __name__ == "__main__":
    print("Order Book Analyzer - FREE Alternative to Kaiko")
    print("="*70)
    
    if not CCXT_AVAILABLE:
        print("❌ CCXT not installed!")
        print("Install with: pip install ccxt")
    else:
        print("✅ CCXT available!")
        
        analyzer = OrderBookAnalyzer('binance')
        
        print("\nFetching BTC/USDT order book...")
        signal = analyzer.get_trading_signal('BTC/USDT')
        
        if signal.get('available'):
            print(f"\nSignal: {signal['signal']}")
            print(f"Confidence: {signal['confidence']:.0f}%")
            print(f"Imbalance: {signal['imbalance']:+.2f}")
            print(f"Explanation: {signal['explanation']}")
        else:
            print(f"❌ {signal.get('reason')}")


