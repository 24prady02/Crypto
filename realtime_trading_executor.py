"""
Real-Time Trading Executor with CoinMarketCap Integration
Enhanced trading system with live price updates and comprehensive buy/sell functionality
"""

import pandas as pd
import numpy as np
import logging
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from realtime_price_fetcher import RealTimePriceFetcher, RealTimeTradingInterface

logger = logging.getLogger(__name__)

class RealTimeTradingExecutor:
    """Enhanced trading executor with real-time price integration"""
    
    def __init__(self, 
                 initial_capital: float = 100000, 
                 max_position_size: float = 0.15,
                 coinmarketcap_api_key: str = None):
        
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.max_position_size = max_position_size
        self.positions = {}  # {coin: {amount, value, entry_price, entry_time}}
        self.trade_history = []
        self.paper_trading = True  # Safe mode by default
        
        # Initialize real-time price fetcher
        self.price_fetcher = RealTimePriceFetcher(coinmarketcap_api_key)
        self.trading_interface = RealTimeTradingInterface(self.price_fetcher)
        
        # Trading statistics
        self.total_trades = 0
        self.successful_trades = 0
        self.total_profit = 0.0
        self.max_drawdown = 0.0
        self.current_drawdown = 0.0
        
        logger.info(f"Real-Time Trading Executor initialized with ${initial_capital:,.2f}")
    
    def get_supported_symbols(self) -> Dict[str, List[str]]:
        """Get all supported trading symbols"""
        return self.price_fetcher.get_all_supported_symbols()
    
    def get_current_prices(self, symbols: List[str] = None) -> Dict[str, float]:
        """Get current prices for symbols"""
        if symbols is None:
            # Default to major cryptocurrencies and stablecoins
            symbols = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'DOT', 'DOGE', 'AVAX', 'LINK', 'MATIC',
                      'USDT', 'USDC', 'DAI', 'BUSD', 'TUSD', 'FRAX', 'LUSD']
        
        return self.price_fetcher.get_simple_prices(symbols)
    
    def display_market_overview(self, symbols: List[str] = None):
        """Display comprehensive market overview"""
        if symbols is None:
            symbols = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'USDT', 'USDC', 'DAI', 'BUSD']
        
        self.trading_interface.display_current_prices(symbols)
    
    def calculate_max_trade_amount(self, 
                                 coin: str,
                                 current_price: float = None,
                                 risk_level: str = 'medium') -> Dict[str, Any]:
        """
        Calculate maximum safe trade amount for a coin with real-time pricing
        
        Args:
            coin: Cryptocurrency symbol (e.g., 'BTC', 'ETH')
            current_price: Current price of the coin (if None, will fetch real-time)
            risk_level: 'low' (5%), 'medium' (15%), 'high' (25%)
        
        Returns:
            Dictionary with max amounts and recommendations
        """
        
        # Get current price if not provided
        if current_price is None:
            price_data = self.price_fetcher.get_current_prices([coin])
            if coin not in price_data:
                return {'error': f'Price not available for {coin}'}
            current_price = price_data[coin]['price']
        
        # Risk level to position size mapping
        risk_map = {
            'low': 0.05,      # 5% max position
            'medium': 0.15,   # 15% max position
            'high': 0.25      # 25% max position
        }
        
        max_position_pct = risk_map.get(risk_level, self.max_position_size)
        
        # Calculate available capital (excluding current positions)
        available_capital = self.current_capital
        for pos_coin, pos_data in self.positions.items():
            available_capital -= pos_data['value']
        
        # Maximum USD amount based on risk level
        max_usd_amount = available_capital * max_position_pct
        
        # Recommended amount (80% of max for safety)
        recommended_usd = max_usd_amount * 0.8
        
        # Calculate quantities
        max_quantity = max_usd_amount / current_price
        recommended_quantity = recommended_usd / current_price
        
        # Check existing position
        existing_position = self.positions.get(coin, {}).get('amount', 0)
        
        return {
            'coin': coin,
            'current_price': current_price,
            'risk_level': risk_level,
            'max_position_pct': max_position_pct,
            'available_capital': available_capital,
            'max_usd_amount': max_usd_amount,
            'recommended_usd': recommended_usd,
            'max_quantity': max_quantity,
            'recommended_quantity': recommended_quantity,
            'existing_position': existing_position,
            'can_trade': max_usd_amount > 0
        }
    
    def execute_trade(self,
                     coin: str,
                     amount: float,
                     action: str = 'buy',
                     force: bool = False,
                     use_real_time_price: bool = True) -> Dict[str, Any]:
        """
        Execute a trade (buy or sell) with real-time pricing
        
        Args:
            coin: Cryptocurrency symbol
            amount: USD amount to trade (for buy) or quantity to sell (for sell)
            action: 'buy' or 'sell'
            force: Override safety checks
            use_real_time_price: Use real-time price instead of cached
        
        Returns:
            Trade execution result
        """
        
        # Validate inputs
        if action not in ['buy', 'sell']:
            return {'success': False, 'error': 'Action must be "buy" or "sell"'}
        
        if amount <= 0:
            return {'success': False, 'error': 'Amount must be positive'}
        
        # Get real-time price
        price_data = self.price_fetcher.get_current_prices([coin], use_cache=not use_real_time_price)
        if coin not in price_data:
            return {'success': False, 'error': f'Price not available for {coin}'}
        
        current_price = price_data[coin]['price']
        
        # Calculate trade details
        if action == 'buy':
            quantity = amount / current_price
            total_cost = amount
        else:  # sell
            quantity = amount
            total_cost = amount * current_price
        
        # Safety checks (unless forced)
        if not force:
            max_trade = self.calculate_max_trade_amount(coin, current_price)
            
            if action == 'buy' and total_cost > max_trade['max_usd_amount']:
                return {
                    'success': False,
                    'error': f"Trade amount ${total_cost:,.2f} exceeds maximum ${max_trade['max_usd_amount']:,.2f}",
                    'recommendation': f"Consider trading up to ${max_trade['recommended_usd']:,.2f} instead",
                    'max_allowed': max_trade['max_usd_amount']
                }
            
            if action == 'sell' and quantity > self.positions.get(coin, {}).get('amount', 0):
                return {
                    'success': False,
                    'error': f"Insufficient {coin} balance. You have {self.positions.get(coin, {}).get('amount', 0):.6f} {coin}",
                    'available': self.positions.get(coin, {}).get('amount', 0)
                }
        
        # Calculate commission (0.1%)
        commission = total_cost * 0.001
        
        # Execute trade
        if action == 'buy':
            result = self._execute_buy(coin, quantity, current_price, total_cost, commission)
        else:
            result = self._execute_sell(coin, quantity, current_price, total_cost, commission)
        
        # Record trade
        if result['success']:
            self.trade_history.append(result['trade_record'])
            self.total_trades += 1
            if result['profit'] > 0:
                self.successful_trades += 1
                self.total_profit += result['profit']
        
        return result
    
    def _execute_buy(self, coin: str, quantity: float, price: float, 
                    total_cost: float, commission: float) -> Dict[str, Any]:
        """Execute buy order"""
        try:
            # Check if we have enough capital
            total_required = total_cost + commission
            if total_required > self.current_capital:
                return {
                    'success': False,
                    'error': f'Insufficient capital. Required: ${total_required:,.2f}, Available: ${self.current_capital:,.2f}'
                }
            
            # Update capital
            self.current_capital -= total_required
            
            # Update position
            if coin in self.positions:
                # Average down/up
                old_amount = self.positions[coin]['amount']
                old_value = self.positions[coin]['value']
                old_price = self.positions[coin]['entry_price']
                
                new_amount = old_amount + quantity
                new_value = old_value + total_cost
                new_price = new_value / new_amount  # Volume-weighted average price
                
                self.positions[coin] = {
                    'amount': new_amount,
                    'value': new_value,
                    'entry_price': new_price,
                    'entry_time': self.positions[coin]['entry_time']  # Keep original entry time
                }
            else:
                # New position
                self.positions[coin] = {
                    'amount': quantity,
                    'value': total_cost,
                    'entry_price': price,
                    'entry_time': datetime.now().isoformat()
                }
            
            # Create trade record
            trade_record = {
                'trade_id': f"buy_{len(self.trade_history) + 1}_{int(time.time())}",
                'coin': coin,
                'action': 'buy',
                'quantity': quantity,
                'price': price,
                'total_cost': total_cost,
                'commission': commission,
                'timestamp': datetime.now().isoformat(),
                'status': 'executed'
            }
            
            return {
                'success': True,
                'trade_record': trade_record,
                'message': f"Successfully bought {quantity:.6f} {coin} at ${price:,.2f}",
                'profit': 0,  # No profit on buy
                'new_position': self.positions[coin]
            }
            
        except Exception as e:
            logger.error(f"Error executing buy order: {e}")
            return {'success': False, 'error': str(e)}
    
    def _execute_sell(self, coin: str, quantity: float, price: float, 
                     total_value: float, commission: float) -> Dict[str, Any]:
        """Execute sell order"""
        try:
            # Check if we have enough coins
            if coin not in self.positions or self.positions[coin]['amount'] < quantity:
                return {
                    'success': False,
                    'error': f'Insufficient {coin} balance'
                }
            
            # Calculate profit/loss
            entry_price = self.positions[coin]['entry_price']
            profit_per_coin = price - entry_price
            total_profit = profit_per_coin * quantity
            net_profit = total_profit - commission
            
            # Update capital
            self.current_capital += total_value - commission
            
            # Update position
            self.positions[coin]['amount'] -= quantity
            self.positions[coin]['value'] -= quantity * entry_price
            
            # Remove position if fully sold
            if self.positions[coin]['amount'] <= 0.000001:  # Account for floating point precision
                del self.positions[coin]
            
            # Create trade record
            trade_record = {
                'trade_id': f"sell_{len(self.trade_history) + 1}_{int(time.time())}",
                'coin': coin,
                'action': 'sell',
                'quantity': quantity,
                'price': price,
                'total_value': total_value,
                'commission': commission,
                'profit': net_profit,
                'profit_pct': (net_profit / (quantity * entry_price)) * 100 if quantity * entry_price > 0 else 0,
                'timestamp': datetime.now().isoformat(),
                'status': 'executed'
            }
            
            return {
                'success': True,
                'trade_record': trade_record,
                'message': f"Successfully sold {quantity:.6f} {coin} at ${price:,.2f}",
                'profit': net_profit,
                'remaining_position': self.positions.get(coin, {})
            }
            
        except Exception as e:
            logger.error(f"Error executing sell order: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get comprehensive portfolio summary with real-time values"""
        if not self.positions:
            return {
                'total_value': self.current_capital,
                'cash': self.current_capital,
                'holdings': {},
                'total_holdings': 0,
                'message': 'No active positions'
            }
        
        total_value = self.current_capital
        holdings = {}
        
        # Get current prices for all positions
        symbols = list(self.positions.keys())
        current_prices = self.price_fetcher.get_current_prices(symbols)
        
        for coin, position in self.positions.items():
            if coin in current_prices:
                current_price = current_prices[coin]['price']
                current_value = position['amount'] * current_price
                total_value += current_value
                
                # Calculate unrealized P&L
                entry_value = position['value']
                unrealized_pnl = current_value - entry_value
                unrealized_pnl_pct = (unrealized_pnl / entry_value) * 100 if entry_value > 0 else 0
                
                holdings[coin] = {
                    'quantity': position['amount'],
                    'entry_price': position['entry_price'],
                    'current_price': current_price,
                    'entry_value': entry_value,
                    'current_value': current_value,
                    'unrealized_pnl': unrealized_pnl,
                    'unrealized_pnl_pct': unrealized_pnl_pct,
                    'entry_time': position['entry_time']
                }
        
        # Calculate total P&L
        total_realized_pnl = self.total_profit
        total_unrealized_pnl = sum(h['unrealized_pnl'] for h in holdings.values())
        total_pnl = total_realized_pnl + total_unrealized_pnl
        
        # Calculate returns
        total_return_pct = (total_pnl / self.initial_capital) * 100 if self.initial_capital > 0 else 0
        
        return {
            'total_value': total_value,
            'cash': self.current_capital,
            'holdings': holdings,
            'total_holdings': len(holdings),
            'total_realized_pnl': total_realized_pnl,
            'total_unrealized_pnl': total_unrealized_pnl,
            'total_pnl': total_pnl,
            'total_return_pct': total_return_pct,
            'initial_capital': self.initial_capital,
            'timestamp': datetime.now().isoformat()
        }
    
    def display_portfolio(self):
        """Display portfolio with real-time values"""
        summary = self.get_portfolio_summary()
        
        print("\n" + "="*100)
        print("💼 PORTFOLIO SUMMARY")
        print("="*100)
        print(f"Total Portfolio Value: ${summary['total_value']:,.2f}")
        print(f"Cash Available: ${summary['cash']:,.2f}")
        print(f"Total Holdings: {summary['total_holdings']}")
        print(f"Total P&L: ${summary['total_pnl']:,.2f} ({summary['total_return_pct']:+.2f}%)")
        print(f"Realized P&L: ${summary['total_realized_pnl']:,.2f}")
        print(f"Unrealized P&L: ${summary['total_unrealized_pnl']:,.2f}")
        print("-"*100)
        
        if summary['holdings']:
            print(f"{'Symbol':<8} {'Quantity':<15} {'Entry Price':<12} {'Current Price':<12} {'Value':<12} {'P&L':<12} {'P&L %':<8}")
            print("-"*100)
            
            for coin, data in summary['holdings'].items():
                pnl_color = "🟢" if data['unrealized_pnl'] >= 0 else "🔴"
                print(f"{coin:<8} {data['quantity']:<15.6f} ${data['entry_price']:<11.2f} ${data['current_price']:<11.2f} "
                      f"${data['current_value']:<11.2f} {pnl_color}${data['unrealized_pnl']:<11.2f} {data['unrealized_pnl_pct']:+.2f}%")
        
        print("="*100)
    
    def get_trading_statistics(self) -> Dict[str, Any]:
        """Get comprehensive trading statistics"""
        if not self.trade_history:
            return {'message': 'No trades executed yet'}
        
        # Calculate statistics
        total_trades = len(self.trade_history)
        buy_trades = len([t for t in self.trade_history if t['action'] == 'buy'])
        sell_trades = len([t for t in self.trade_history if t['action'] == 'sell'])
        
        profitable_trades = len([t for t in self.trade_history if t.get('profit', 0) > 0])
        win_rate = (profitable_trades / sell_trades * 100) if sell_trades > 0 else 0
        
        total_volume = sum(t.get('total_cost', t.get('total_value', 0)) for t in self.trade_history)
        avg_trade_size = total_volume / total_trades if total_trades > 0 else 0
        
        # Calculate daily P&L
        daily_pnl = {}
        for trade in self.trade_history:
            if trade['action'] == 'sell' and 'profit' in trade:
                date = trade['timestamp'][:10]  # YYYY-MM-DD
                if date not in daily_pnl:
                    daily_pnl[date] = 0
                daily_pnl[date] += trade['profit']
        
        best_day = max(daily_pnl.values()) if daily_pnl else 0
        worst_day = min(daily_pnl.values()) if daily_pnl else 0
        
        return {
            'total_trades': total_trades,
            'buy_trades': buy_trades,
            'sell_trades': sell_trades,
            'profitable_trades': profitable_trades,
            'win_rate': win_rate,
            'total_volume': total_volume,
            'avg_trade_size': avg_trade_size,
            'total_profit': self.total_profit,
            'best_day_pnl': best_day,
            'worst_day_pnl': worst_day,
            'daily_pnl': daily_pnl
        }
    
    def save_portfolio_state(self, filename: str = None):
        """Save current portfolio state to file"""
        if filename is None:
            filename = f"portfolio_state_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        state = {
            'initial_capital': self.initial_capital,
            'current_capital': self.current_capital,
            'positions': self.positions,
            'trade_history': self.trade_history,
            'total_trades': self.total_trades,
            'successful_trades': self.successful_trades,
            'total_profit': self.total_profit,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            with open(filename, 'w') as f:
                json.dump(state, f, indent=2, default=str)
            logger.info(f"Portfolio state saved to {filename}")
            return {'success': True, 'filename': filename}
        except Exception as e:
            logger.error(f"Error saving portfolio state: {e}")
            return {'success': False, 'error': str(e)}
    
    def load_portfolio_state(self, filename: str):
        """Load portfolio state from file"""
        try:
            with open(filename, 'r') as f:
                state = json.load(f)
            
            self.initial_capital = state.get('initial_capital', self.initial_capital)
            self.current_capital = state.get('current_capital', self.current_capital)
            self.positions = state.get('positions', {})
            self.trade_history = state.get('trade_history', [])
            self.total_trades = state.get('total_trades', 0)
            self.successful_trades = state.get('successful_trades', 0)
            self.total_profit = state.get('total_profit', 0.0)
            
            logger.info(f"Portfolio state loaded from {filename}")
            return {'success': True, 'filename': filename}
        except Exception as e:
            logger.error(f"Error loading portfolio state: {e}")
            return {'success': False, 'error': str(e)}


def main():
    """Demo function to test the real-time trading executor"""
    print("🚀 Real-Time Trading Executor Demo")
    print("="*50)
    
    # Initialize trading executor
    executor = RealTimeTradingExecutor(initial_capital=100000)
    
    # Display supported symbols
    symbols = executor.get_supported_symbols()
    print(f"\n📋 Supported Symbols:")
    print(f"Cryptocurrencies: {len(symbols['cryptocurrencies'])}")
    print(f"Stablecoins: {len(symbols['stablecoin_symbols'])}")
    
    # Display current market prices
    print("\n💰 Current Market Prices:")
    executor.display_market_overview(['BTC', 'ETH', 'USDT', 'USDC', 'ADA', 'SOL'])
    
    # Test trade calculations
    print("\n🧮 Testing Trade Calculations:")
    btc_calc = executor.calculate_max_trade_amount('BTC', risk_level='medium')
    print(f"Max BTC trade: ${btc_calc['max_usd_amount']:,.2f} ({btc_calc['max_quantity']:.6f} BTC)")
    
    # Test portfolio display
    print("\n💼 Initial Portfolio:")
    executor.display_portfolio()
    
    # Test a buy trade
    print("\n💸 Testing Buy Trade:")
    buy_result = executor.execute_trade('BTC', 1000, 'buy')
    if buy_result['success']:
        print(f"✅ {buy_result['message']}")
    else:
        print(f"❌ {buy_result['error']}")
    
    # Test a sell trade
    print("\n💸 Testing Sell Trade:")
    sell_result = executor.execute_trade('BTC', 0.01, 'sell')
    if sell_result['success']:
        print(f"✅ {sell_result['message']}")
    else:
        print(f"❌ {sell_result['error']}")
    
    # Display updated portfolio
    print("\n💼 Updated Portfolio:")
    executor.display_portfolio()
    
    # Display trading statistics
    stats = executor.get_trading_statistics()
    print(f"\n📊 Trading Statistics:")
    print(f"Total Trades: {stats.get('total_trades', 0)}")
    print(f"Win Rate: {stats.get('win_rate', 0):.1f}%")
    print(f"Total Profit: ${stats.get('total_profit', 0):,.2f}")
    
    print("\n✅ Demo completed successfully!")


if __name__ == "__main__":
    main()




