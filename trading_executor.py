"""
Trading Execution Module
Allows users to execute trades, calculate position sizes, and manage portfolios
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import json
import os

class TradingExecutor:
    """Handles trade execution, position sizing, and portfolio management"""
    
    def __init__(self, initial_capital: float = 100000, max_position_size: float = 0.15):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.max_position_size = max_position_size
        self.positions = {}  # {coin: {amount, value, entry_price}}
        self.trade_history = []
        self.paper_trading = True  # Safe mode by default
        
    def calculate_max_trade_amount(self, 
                                   coin: str,
                                   current_price: float,
                                   risk_level: str = 'medium') -> Dict[str, Any]:
        """
        Calculate maximum safe trade amount for a coin
        
        Args:
            coin: Cryptocurrency symbol (e.g., 'BTC', 'ETH')
            current_price: Current price of the coin
            risk_level: 'low' (5%), 'medium' (15%), 'high' (25%)
        
        Returns:
            Dictionary with max amounts and recommendations
        """
        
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
        max_usd_amount = self.current_capital * max_position_pct
        
        # Maximum coins that can be bought
        max_coins = max_usd_amount / current_price
        
        # Conservative recommendation (75% of max)
        recommended_usd = max_usd_amount * 0.75
        recommended_coins = recommended_usd / current_price
        
        return {
            'coin': coin,
            'current_price': current_price,
            'risk_level': risk_level,
            'max_position_pct': max_position_pct * 100,
            'available_capital': available_capital,
            'max_usd_amount': max_usd_amount,
            'max_coins': max_coins,
            'recommended_usd': recommended_usd,
            'recommended_coins': recommended_coins,
            'existing_position': self.positions.get(coin, {}).get('amount', 0)
        }
    
    def execute_trade(self,
                     coin: str,
                     amount_usd: float,
                     current_price: float,
                     action: str = 'buy',
                     force: bool = False) -> Dict[str, Any]:
        """
        Execute a trade (buy or sell)
        
        Args:
            coin: Cryptocurrency symbol
            amount_usd: USD amount to trade
            current_price: Current price per coin
            action: 'buy' or 'sell'
            force: Override safety checks
        
        Returns:
            Trade execution result
        """
        
        # Validate inputs
        if action not in ['buy', 'sell']:
            return {'success': False, 'error': 'Action must be "buy" or "sell"'}
        
        if amount_usd <= 0:
            return {'success': False, 'error': 'Amount must be positive'}
        
        # Safety checks (unless forced)
        if not force:
            max_trade = self.calculate_max_trade_amount(coin, current_price)
            
            if action == 'buy' and amount_usd > max_trade['max_usd_amount']:
                return {
                    'success': False,
                    'error': f"Trade amount ${amount_usd:,.2f} exceeds maximum ${max_trade['max_usd_amount']:,.2f}",
                    'recommendation': f"Consider trading up to ${max_trade['recommended_usd']:,.2f} instead",
                    'max_allowed': max_trade['max_usd_amount']
                }
        
        # Calculate coins
        num_coins = amount_usd / current_price
        commission = amount_usd * 0.001  # 0.1% commission
        
        # Execute trade
        if action == 'buy':
            result = self._execute_buy(coin, num_coins, current_price, amount_usd, commission)
        else:
            result = self._execute_sell(coin, num_coins, current_price, amount_usd, commission)
        
        # Record trade
        if result['success']:
            self._record_trade({
                'timestamp': datetime.now(),
                'coin': coin,
                'action': action,
                'amount_coins': num_coins,
                'price': current_price,
                'usd_value': amount_usd,
                'commission': commission,
                'paper_trading': self.paper_trading
            })
        
        return result
    
    def _execute_buy(self, coin: str, num_coins: float, price: float, 
                    usd_amount: float, commission: float) -> Dict[str, Any]:
        """Execute a buy order"""
        
        total_cost = usd_amount + commission
        
        # Check if enough capital
        available = self.current_capital - sum(pos['value'] for pos in self.positions.values())
        if total_cost > available:
            return {
                'success': False,
                'error': f'Insufficient funds. Need ${total_cost:,.2f}, have ${available:,.2f}'
            }
        
        # Update or create position
        if coin in self.positions:
            # Add to existing position (average price)
            existing = self.positions[coin]
            total_coins = existing['amount'] + num_coins
            total_value = existing['value'] + usd_amount
            avg_price = total_value / total_coins
            
            self.positions[coin] = {
                'amount': total_coins,
                'value': total_value,
                'entry_price': avg_price,
                'last_update': datetime.now()
            }
        else:
            # New position
            self.positions[coin] = {
                'amount': num_coins,
                'value': usd_amount,
                'entry_price': price,
                'last_update': datetime.now()
            }
        
        return {
            'success': True,
            'action': 'BUY',
            'coin': coin,
            'amount_coins': num_coins,
            'price': price,
            'total_cost': total_cost,
            'commission': commission,
            'position': self.positions[coin],
            'paper_trading': self.paper_trading
        }
    
    def _execute_sell(self, coin: str, num_coins: float, price: float,
                     usd_amount: float, commission: float) -> Dict[str, Any]:
        """Execute a sell order"""
        
        # Check if position exists
        if coin not in self.positions:
            return {
                'success': False,
                'error': f'No position in {coin} to sell'
            }
        
        # Check if enough coins
        if num_coins > self.positions[coin]['amount']:
            return {
                'success': False,
                'error': f'Insufficient {coin}. Have {self.positions[coin]["amount"]:.4f}, trying to sell {num_coins:.4f}'
            }
        
        # Calculate P&L
        entry_price = self.positions[coin]['entry_price']
        profit_per_coin = price - entry_price
        total_profit = profit_per_coin * num_coins
        profit_pct = (profit_per_coin / entry_price) * 100
        
        # Update position
        remaining_coins = self.positions[coin]['amount'] - num_coins
        
        if remaining_coins < 0.0001:  # Close position if negligible amount left
            del self.positions[coin]
        else:
            self.positions[coin]['amount'] = remaining_coins
            self.positions[coin]['value'] = remaining_coins * entry_price
            self.positions[coin]['last_update'] = datetime.now()
        
        # Update capital
        net_proceeds = usd_amount - commission
        self.current_capital += net_proceeds - (num_coins * entry_price)
        
        return {
            'success': True,
            'action': 'SELL',
            'coin': coin,
            'amount_coins': num_coins,
            'price': price,
            'entry_price': entry_price,
            'total_proceeds': usd_amount,
            'commission': commission,
            'net_proceeds': net_proceeds,
            'profit': total_profit,
            'profit_pct': profit_pct,
            'remaining_position': self.positions.get(coin, {}).get('amount', 0),
            'paper_trading': self.paper_trading
        }
    
    def _record_trade(self, trade_data: Dict):
        """Record trade in history"""
        self.trade_history.append(trade_data)
    
    def get_portfolio_summary(self, current_prices: Dict[str, float]) -> Dict[str, Any]:
        """Get current portfolio summary with P&L"""
        
        total_value = 0
        positions_summary = []
        
        for coin, position in self.positions.items():
            current_price = current_prices.get(coin, position['entry_price'])
            current_value = position['amount'] * current_price
            profit = current_value - position['value']
            profit_pct = (profit / position['value']) * 100 if position['value'] > 0 else 0
            
            positions_summary.append({
                'coin': coin,
                'amount': position['amount'],
                'entry_price': position['entry_price'],
                'current_price': current_price,
                'entry_value': position['value'],
                'current_value': current_value,
                'profit': profit,
                'profit_pct': profit_pct,
                'allocation_pct': 0  # Will calculate after total
            })
            
            total_value += current_value
        
        # Calculate allocations
        for pos in positions_summary:
            pos['allocation_pct'] = (pos['current_value'] / total_value * 100) if total_value > 0 else 0
        
        # Cash position
        cash = self.current_capital - sum(pos['value'] for pos in self.positions.values())
        
        # Total portfolio value
        total_portfolio_value = total_value + cash
        total_profit = total_portfolio_value - self.initial_capital
        total_profit_pct = (total_profit / self.initial_capital) * 100
        
        return {
            'positions': positions_summary,
            'cash': cash,
            'invested_value': total_value,
            'total_portfolio_value': total_portfolio_value,
            'initial_capital': self.initial_capital,
            'total_profit': total_profit,
            'total_profit_pct': total_profit_pct,
            'num_positions': len(self.positions),
            'paper_trading': self.paper_trading
        }
    
    def execute_portfolio_allocation(self,
                                    target_weights: Dict[str, float],
                                    current_prices: Dict[str, float],
                                    rebalance: bool = False) -> List[Dict[str, Any]]:
        """
        Execute trades to match target portfolio allocation
        
        Args:
            target_weights: Dict of {coin: weight} where weights sum to 1.0
            current_prices: Dict of {coin: price}
            rebalance: If True, will sell existing positions to rebalance
        
        Returns:
            List of trade results
        """
        
        results = []
        
        # Calculate target amounts
        available_capital = self.current_capital
        if not rebalance:
            # Only use unallocated capital
            available_capital -= sum(pos['value'] for pos in self.positions.values())
        
        # Execute trades for each allocation
        for coin, weight in target_weights.items():
            if coin not in current_prices:
                results.append({
                    'success': False,
                    'coin': coin,
                    'error': 'Price not available'
                })
                continue
            
            target_usd = available_capital * weight
            current_position_value = self.positions.get(coin, {}).get('value', 0)
            
            if rebalance:
                # Rebalance: sell if over-allocated, buy if under-allocated
                difference = target_usd - current_position_value
                
                if abs(difference) > 10:  # Only rebalance if significant difference
                    if difference > 0:
                        # Need to buy more
                        result = self.execute_trade(coin, difference, current_prices[coin], 'buy')
                        results.append(result)
                    else:
                        # Need to sell some
                        sell_coins = abs(difference) / current_prices[coin]
                        result = self.execute_trade(coin, abs(difference), current_prices[coin], 'sell')
                        results.append(result)
            else:
                # Just buy with available capital
                if target_usd > 10:  # Minimum $10 trade
                    result = self.execute_trade(coin, target_usd, current_prices[coin], 'buy')
                    results.append(result)
        
        return results
    
    def save_state(self, filename: str = 'trading_state.json'):
        """Save current trading state to file"""
        
        state = {
            'timestamp': datetime.now().isoformat(),
            'initial_capital': self.initial_capital,
            'current_capital': self.current_capital,
            'positions': {
                coin: {
                    'amount': pos['amount'],
                    'value': pos['value'],
                    'entry_price': pos['entry_price'],
                    'last_update': pos['last_update'].isoformat()
                }
                for coin, pos in self.positions.items()
            },
            'trade_history': [
                {
                    **trade,
                    'timestamp': trade['timestamp'].isoformat()
                }
                for trade in self.trade_history
            ],
            'paper_trading': self.paper_trading
        }
        
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2)
        
        logging.info(f"Trading state saved to {filename}")
    
    def load_state(self, filename: str = 'trading_state.json'):
        """Load trading state from file"""
        
        if not os.path.exists(filename):
            logging.warning(f"State file {filename} not found")
            return False
        
        with open(filename, 'r') as f:
            state = json.load(f)
        
        self.initial_capital = state['initial_capital']
        self.current_capital = state['current_capital']
        self.paper_trading = state.get('paper_trading', True)
        
        # Load positions
        self.positions = {
            coin: {
                'amount': pos['amount'],
                'value': pos['value'],
                'entry_price': pos['entry_price'],
                'last_update': datetime.fromisoformat(pos['last_update'])
            }
            for coin, pos in state['positions'].items()
        }
        
        # Load trade history
        self.trade_history = [
            {
                **trade,
                'timestamp': datetime.fromisoformat(trade['timestamp'])
            }
            for trade in state['trade_history']
        ]
        
        logging.info(f"Trading state loaded from {filename}")
        return True


class InteractiveTradingInterface:
    """Interactive command-line interface for trading"""
    
    def __init__(self, trading_system, initial_capital: float = 100000):
        self.executor = TradingExecutor(initial_capital=initial_capital)
        self.trading_system = trading_system
        self.mock_prices = {
            'BTC': 45000.00,
            'ETH': 2500.00,
            'SOL': 100.00,
            'ADA': 0.50,
            'DOT': 8.00,
            'USDT': 1.00,
            'USDC': 1.00,
            'DAI': 1.00
        }
    
    def run(self):
        """Run the interactive trading interface"""
        
        print("\n" + "="*70)
        print("🚀 CRYPTO TRADING EXECUTOR - INTERACTIVE MODE")
        print("="*70)
        print(f"💰 Starting Capital: ${self.executor.initial_capital:,.2f}")
        print(f"📊 Mode: {'PAPER TRADING (SIMULATED)' if self.executor.paper_trading else 'LIVE TRADING'}")
        print("="*70)
        
        while True:
            self._display_menu()
            choice = input("\nEnter your choice (1-9): ").strip()
            
            if choice == '1':
                self._show_portfolio()
            elif choice == '2':
                self._calculate_max_trade()
            elif choice == '3':
                self._execute_manual_trade()
            elif choice == '4':
                self._show_recommendations()
            elif choice == '5':
                self._execute_recommended_trades()
            elif choice == '6':
                self._show_trade_history()
            elif choice == '7':
                self._update_prices()
            elif choice == '8':
                self._save_load_state()
            elif choice == '9':
                print("\n👋 Exiting trading interface...")
                break
            else:
                print("❌ Invalid choice. Please try again.")
            
            input("\nPress Enter to continue...")
    
    def _display_menu(self):
        """Display main menu"""
        print("\n" + "="*70)
        print("MAIN MENU")
        print("="*70)
        print("1. 📊 View Portfolio Summary")
        print("2. 🧮 Calculate Maximum Trade Amount")
        print("3. 💸 Execute Manual Trade")
        print("4. 🎯 View Trading Recommendations")
        print("5. ⚡ Execute Recommended Trades")
        print("6. 📜 View Trade History")
        print("7. 💹 Update Current Prices")
        print("8. 💾 Save/Load Trading State")
        print("9. 🚪 Exit")
    
    def _show_portfolio(self):
        """Display current portfolio"""
        summary = self.executor.get_portfolio_summary(self.mock_prices)
        
        print("\n" + "="*70)
        print("📊 PORTFOLIO SUMMARY")
        print("="*70)
        print(f"Total Portfolio Value: ${summary['total_portfolio_value']:,.2f}")
        print(f"Cash Available: ${summary['cash']:,.2f}")
        print(f"Invested Value: ${summary['invested_value']:,.2f}")
        print(f"Total Profit: ${summary['total_profit']:,.2f} ({summary['total_profit_pct']:+.2f}%)")
        print(f"Number of Positions: {summary['num_positions']}")
        
        if summary['positions']:
            print("\nCurrent Positions:")
            print("-" * 70)
            print(f"{'Coin':<8} {'Amount':<12} {'Entry $':<12} {'Current $':<12} {'P&L':<12} {'%':<10}")
            print("-" * 70)
            for pos in summary['positions']:
                print(f"{pos['coin']:<8} {pos['amount']:>11.4f} "
                      f"${pos['entry_price']:>10.2f} ${pos['current_price']:>10.2f} "
                      f"${pos['profit']:>10.2f} {pos['profit_pct']:>8.2f}%")
        else:
            print("\nNo positions currently held.")
    
    def _calculate_max_trade(self):
        """Calculate maximum safe trade amount"""
        print("\n" + "="*70)
        print("🧮 MAXIMUM TRADE CALCULATOR")
        print("="*70)
        
        coin = input("Enter coin symbol (e.g., BTC, ETH): ").strip().upper()
        
        if coin not in self.mock_prices:
            print(f"❌ Price not available for {coin}")
            return
        
        print("\nRisk Levels:")
        print("1. Low (5% max position)")
        print("2. Medium (15% max position)")
        print("3. High (25% max position)")
        
        risk_choice = input("Choose risk level (1-3): ").strip()
        risk_map = {'1': 'low', '2': 'medium', '3': 'high'}
        risk_level = risk_map.get(risk_choice, 'medium')
        
        result = self.executor.calculate_max_trade_amount(
            coin, self.mock_prices[coin], risk_level
        )
        
        print(f"\n{'='*70}")
        print(f"Maximum Trade Calculation for {coin}")
        print(f"{'='*70}")
        print(f"Current Price: ${result['current_price']:,.2f}")
        print(f"Risk Level: {result['risk_level'].upper()} ({result['max_position_pct']:.0f}% max position)")
        print(f"Available Capital: ${result['available_capital']:,.2f}")
        print(f"\nMaximum Trade:")
        print(f"  USD Amount: ${result['max_usd_amount']:,.2f}")
        print(f"  Coins: {result['max_coins']:.6f} {coin}")
        print(f"\nRecommended Trade (75% of max):")
        print(f"  USD Amount: ${result['recommended_usd']:,.2f}")
        print(f"  Coins: {result['recommended_coins']:.6f} {coin}")
        
        if result['existing_position'] > 0:
            print(f"\n⚠️  You already hold {result['existing_position']:.6f} {coin}")
    
    def _execute_manual_trade(self):
        """Execute a manual trade"""
        print("\n" + "="*70)
        print("💸 MANUAL TRADE EXECUTION")
        print("="*70)
        
        action = input("Buy or Sell? (b/s): ").strip().lower()
        if action not in ['b', 's', 'buy', 'sell']:
            print("❌ Invalid action")
            return
        
        action = 'buy' if action in ['b', 'buy'] else 'sell'
        
        coin = input("Enter coin symbol (e.g., BTC, ETH): ").strip().upper()
        
        if coin not in self.mock_prices:
            print(f"❌ Price not available for {coin}")
            return
        
        try:
            amount_usd = float(input(f"Enter USD amount to {action}: $"))
        except ValueError:
            print("❌ Invalid amount")
            return
        
        print(f"\n{'='*70}")
        print(f"Trade Summary:")
        print(f"  Action: {action.upper()}")
        print(f"  Coin: {coin}")
        print(f"  Amount: ${amount_usd:,.2f}")
        print(f"  Price: ${self.mock_prices[coin]:,.2f}")
        print(f"  Coins: {amount_usd / self.mock_prices[coin]:.6f}")
        print(f"{'='*70}")
        
        confirm = input("\nConfirm trade? (y/n): ").strip().lower()
        
        if confirm != 'y':
            print("❌ Trade cancelled")
            return
        
        result = self.executor.execute_trade(
            coin, amount_usd, self.mock_prices[coin], action
        )
        
        if result['success']:
            print(f"\n✅ Trade Executed Successfully!")
            print(f"  {result['action']} {result['amount_coins']:.6f} {result['coin']}")
            print(f"  Price: ${result['price']:,.2f}")
            print(f"  Total Cost: ${result.get('total_cost', result.get('total_proceeds', 0)):,.2f}")
            print(f"  Commission: ${result['commission']:.2f}")
            
            if 'profit' in result:
                print(f"  Profit: ${result['profit']:,.2f} ({result['profit_pct']:+.2f}%)")
        else:
            print(f"\n❌ Trade Failed: {result.get('error', 'Unknown error')}")
            if 'recommendation' in result:
                print(f"💡 Recommendation: {result['recommendation']}")
    
    def _show_recommendations(self):
        """Show AI trading recommendations"""
        print("\n" + "="*70)
        print("🎯 AI TRADING RECOMMENDATIONS")
        print("="*70)
        print("(Based on your trading system analysis)")
        
        # Mock recommendations - in real system, get from trading_system
        recommendations = {
            'BTC': 0.40,
            'ETH': 0.35,
            'SOL': 0.25
        }
        
        available_capital = self.executor.current_capital - sum(
            pos['value'] for pos in self.executor.positions.values()
        )
        
        print(f"\nAvailable Capital: ${available_capital:,.2f}")
        print(f"\n{'Coin':<8} {'Allocation':<12} {'USD Amount':<15} {'Coins':<12}")
        print("-" * 70)
        
        for coin, weight in recommendations.items():
            usd_amount = available_capital * weight
            coins = usd_amount / self.mock_prices[coin]
            print(f"{coin:<8} {weight*100:>10.1f}% ${usd_amount:>13,.2f} {coins:>11.6f}")
    
    def _execute_recommended_trades(self):
        """Execute all recommended trades"""
        print("\n" + "="*70)
        print("⚡ EXECUTE RECOMMENDED TRADES")
        print("="*70)
        
        recommendations = {
            'BTC': 0.40,
            'ETH': 0.35,
            'SOL': 0.25
        }
        
        print("\nThis will execute trades to match the recommended allocation.")
        confirm = input("Continue? (y/n): ").strip().lower()
        
        if confirm != 'y':
            print("❌ Cancelled")
            return
        
        results = self.executor.execute_portfolio_allocation(
            recommendations, self.mock_prices, rebalance=False
        )
        
        print(f"\n{'='*70}")
        print(f"Execution Results:")
        print(f"{'='*70}")
        
        for result in results:
            if result['success']:
                print(f"✅ {result['coin']}: {result['action']} ${result.get('total_cost', 0):,.2f}")
            else:
                print(f"❌ {result['coin']}: {result.get('error', 'Failed')}")
    
    def _show_trade_history(self):
        """Display trade history"""
        print("\n" + "="*70)
        print("📜 TRADE HISTORY")
        print("="*70)
        
        if not self.executor.trade_history:
            print("No trades executed yet.")
            return
        
        print(f"\n{'Date':<20} {'Action':<6} {'Coin':<8} {'Amount':<12} {'Price':<12} {'Value':<12}")
        print("-" * 80)
        
        for trade in self.executor.trade_history[-20:]:  # Last 20 trades
            print(f"{trade['timestamp'].strftime('%Y-%m-%d %H:%M'):<20} "
                  f"{trade['action']:<6} {trade['coin']:<8} "
                  f"{trade['amount_coins']:>11.6f} ${trade['price']:>10.2f} "
                  f"${trade['usd_value']:>10,.2f}")
    
    def _update_prices(self):
        """Update mock prices"""
        print("\n" + "="*70)
        print("💹 UPDATE PRICES")
        print("="*70)
        
        print("\nCurrent Prices:")
        for coin, price in self.mock_prices.items():
            print(f"  {coin}: ${price:,.2f}")
        
        print("\nNote: In real trading, prices would be fetched from exchange APIs")
    
    def _save_load_state(self):
        """Save or load trading state"""
        print("\n" + "="*70)
        print("💾 SAVE/LOAD STATE")
        print("="*70)
        print("1. Save current state")
        print("2. Load saved state")
        
        choice = input("Choose (1-2): ").strip()
        
        if choice == '1':
            self.executor.save_state()
            print("✅ State saved successfully!")
        elif choice == '2':
            if self.executor.load_state():
                print("✅ State loaded successfully!")
            else:
                print("❌ Failed to load state")

