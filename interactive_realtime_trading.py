"""
Interactive Real-Time Trading Interface
Complete trading system with live prices, buy/sell functionality, and portfolio management
"""

import os
import sys
import time
import json
from datetime import datetime
from typing import Dict, List, Optional, Any

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from realtime_price_fetcher import RealTimePriceFetcher
from realtime_trading_executor import RealTimeTradingExecutor

class InteractiveRealTimeTrading:
    """Interactive command-line interface for real-time trading"""
    
    def __init__(self, coinmarketcap_api_key: str = None):
        self.executor = RealTimeTradingExecutor(
            initial_capital=100000,
            coinmarketcap_api_key=coinmarketcap_api_key
        )
        self.running = True
        
        # Load API key from environment if not provided
        if not coinmarketcap_api_key:
            self.coinmarketcap_api_key = os.getenv('COINMARKETCAP_API_KEY')
        else:
            self.coinmarketcap_api_key = coinmarketcap_api_key
        
        print("🚀 Interactive Real-Time Trading System")
        print("="*60)
        print("✅ Real-time price fetching enabled")
        print("✅ Buy/Sell functionality ready")
        print("✅ Portfolio management active")
        print("✅ Risk management enabled")
        print("="*60)
    
    def display_main_menu(self):
        """Display the main menu"""
        print("\n" + "="*60)
        print("📊 MAIN TRADING MENU")
        print("="*60)
        print("1. 📈 View Current Market Prices")
        print("2. 💼 View Portfolio Summary")
        print("3. 🧮 Calculate Maximum Trade Amount")
        print("4. 💸 Execute Buy Order")
        print("5. 💸 Execute Sell Order")
        print("6. 📊 View Trading Statistics")
        print("7. 🔄 Update All Prices")
        print("8. 💾 Save Portfolio State")
        print("9. 📁 Load Portfolio State")
        print("10. ⚙️  Settings & Configuration")
        print("11. ❓ Help & Information")
        print("0. 🚪 Exit")
        print("="*60)
    
    def view_market_prices(self):
        """View current market prices"""
        print("\n" + "="*80)
        print("📈 CURRENT MARKET PRICES")
        print("="*80)
        
        # Get user input for symbols
        print("Enter symbols to view (comma-separated, or press Enter for default):")
        print("Default: BTC, ETH, BNB, ADA, SOL, USDT, USDC, DAI, BUSD")
        
        user_input = input("Symbols: ").strip()
        
        if user_input:
            symbols = [s.strip().upper() for s in user_input.split(',')]
        else:
            symbols = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'USDT', 'USDC', 'DAI', 'BUSD']
        
        # Display prices
        self.executor.display_market_overview(symbols)
        
        input("\nPress Enter to continue...")
    
    def view_portfolio(self):
        """View portfolio summary"""
        print("\n" + "="*80)
        print("💼 PORTFOLIO SUMMARY")
        print("="*80)
        
        self.executor.display_portfolio()
        
        # Show additional portfolio details
        summary = self.executor.get_portfolio_summary()
        
        if summary['holdings']:
            print(f"\n📊 Portfolio Details:")
            print(f"Total Value: ${summary['total_value']:,.2f}")
            print(f"Cash Available: ${summary['cash']:,.2f}")
            print(f"Total Holdings: {summary['total_holdings']}")
            print(f"Total P&L: ${summary['total_pnl']:,.2f} ({summary['total_return_pct']:+.2f}%)")
        
        input("\nPress Enter to continue...")
    
    def calculate_max_trade(self):
        """Calculate maximum trade amount"""
        print("\n" + "="*60)
        print("🧮 CALCULATE MAXIMUM TRADE AMOUNT")
        print("="*60)
        
        # Get coin symbol
        coin = input("Enter coin symbol (e.g., BTC, ETH): ").strip().upper()
        if not coin:
            print("❌ Invalid coin symbol")
            return
        
        # Get risk level
        print("\nRisk Levels:")
        print("1. Low (5% max position)")
        print("2. Medium (15% max position)")
        print("3. High (25% max position)")
        
        risk_choice = input("Select risk level (1-3, default: 2): ").strip()
        risk_map = {'1': 'low', '2': 'medium', '3': 'high'}
        risk_level = risk_map.get(risk_choice, 'medium')
        
        # Calculate max trade
        try:
            result = self.executor.calculate_max_trade_amount(coin, risk_level=risk_level)
            
            if 'error' in result:
                print(f"❌ Error: {result['error']}")
                return
            
            print(f"\n📊 Maximum Trade Calculation for {coin}:")
            print(f"Current Price: ${result['current_price']:,.2f}")
            print(f"Risk Level: {result['risk_level'].title()} ({result['max_position_pct']*100:.0f}%)")
            print(f"Available Capital: ${result['available_capital']:,.2f}")
            print(f"Maximum USD Amount: ${result['max_usd_amount']:,.2f}")
            print(f"Recommended USD Amount: ${result['recommended_usd']:,.2f}")
            print(f"Maximum Quantity: {result['max_quantity']:.6f} {coin}")
            print(f"Recommended Quantity: {result['recommended_quantity']:.6f} {coin}")
            print(f"Existing Position: {result['existing_position']:.6f} {coin}")
            print(f"Can Trade: {'✅ Yes' if result['can_trade'] else '❌ No'}")
            
        except Exception as e:
            print(f"❌ Error calculating max trade: {e}")
        
        input("\nPress Enter to continue...")
    
    def execute_buy_order(self):
        """Execute buy order"""
        print("\n" + "="*60)
        print("💸 EXECUTE BUY ORDER")
        print("="*60)
        
        # Get coin symbol
        coin = input("Enter coin symbol (e.g., BTC, ETH): ").strip().upper()
        if not coin:
            print("❌ Invalid coin symbol")
            return
        
        # Get amount
        try:
            amount = float(input("Enter USD amount to buy: $"))
            if amount <= 0:
                print("❌ Amount must be positive")
                return
        except ValueError:
            print("❌ Invalid amount")
            return
        
        # Get confirmation
        print(f"\n📊 Trade Summary:")
        print(f"Action: BUY")
        print(f"Coin: {coin}")
        print(f"Amount: ${amount:,.2f}")
        
        confirm = input("\nConfirm trade? (y/n): ").strip().lower()
        if confirm != 'y':
            print("❌ Trade cancelled")
            return
        
        # Execute trade
        print(f"\n🔄 Executing buy order...")
        result = self.executor.execute_trade(coin, amount, 'buy')
        
        if result['success']:
            print(f"✅ {result['message']}")
            if 'new_position' in result:
                pos = result['new_position']
                print(f"New Position: {pos['amount']:.6f} {coin} at ${pos['entry_price']:,.2f}")
        else:
            print(f"❌ Trade failed: {result['error']}")
            if 'recommendation' in result:
                print(f"💡 Recommendation: {result['recommendation']}")
        
        input("\nPress Enter to continue...")
    
    def execute_sell_order(self):
        """Execute sell order"""
        print("\n" + "="*60)
        print("💸 EXECUTE SELL ORDER")
        print("="*60)
        
        # Get coin symbol
        coin = input("Enter coin symbol (e.g., BTC, ETH): ").strip().upper()
        if not coin:
            print("❌ Invalid coin symbol")
            return
        
        # Check if we have this coin
        if coin not in self.executor.positions:
            print(f"❌ You don't have any {coin} in your portfolio")
            return
        
        current_quantity = self.executor.positions[coin]['amount']
        print(f"Available {coin}: {current_quantity:.6f}")
        
        # Get quantity to sell
        try:
            quantity = float(input(f"Enter quantity of {coin} to sell: "))
            if quantity <= 0:
                print("❌ Quantity must be positive")
                return
            if quantity > current_quantity:
                print(f"❌ Quantity exceeds available balance")
                return
        except ValueError:
            print("❌ Invalid quantity")
            return
        
        # Get confirmation
        print(f"\n📊 Trade Summary:")
        print(f"Action: SELL")
        print(f"Coin: {coin}")
        print(f"Quantity: {quantity:.6f} {coin}")
        
        confirm = input("\nConfirm trade? (y/n): ").strip().lower()
        if confirm != 'y':
            print("❌ Trade cancelled")
            return
        
        # Execute trade
        print(f"\n🔄 Executing sell order...")
        result = self.executor.execute_trade(coin, quantity, 'sell')
        
        if result['success']:
            print(f"✅ {result['message']}")
            if 'profit' in result:
                print(f"Profit/Loss: ${result['profit']:,.2f}")
            if 'remaining_position' in result and result['remaining_position']:
                pos = result['remaining_position']
                print(f"Remaining Position: {pos['amount']:.6f} {coin}")
        else:
            print(f"❌ Trade failed: {result['error']}")
        
        input("\nPress Enter to continue...")
    
    def view_trading_statistics(self):
        """View trading statistics"""
        print("\n" + "="*80)
        print("📊 TRADING STATISTICS")
        print("="*80)
        
        stats = self.executor.get_trading_statistics()
        
        if 'message' in stats:
            print(stats['message'])
        else:
            print(f"Total Trades: {stats['total_trades']}")
            print(f"Buy Trades: {stats['buy_trades']}")
            print(f"Sell Trades: {stats['sell_trades']}")
            print(f"Profitable Trades: {stats['profitable_trades']}")
            print(f"Win Rate: {stats['win_rate']:.1f}%")
            print(f"Total Volume: ${stats['total_volume']:,.2f}")
            print(f"Average Trade Size: ${stats['avg_trade_size']:,.2f}")
            print(f"Total Profit: ${stats['total_profit']:,.2f}")
            print(f"Best Day P&L: ${stats['best_day_pnl']:,.2f}")
            print(f"Worst Day P&L: ${stats['worst_day_pnl']:,.2f}")
            
            if stats['daily_pnl']:
                print(f"\n📅 Daily P&L (Last 10 days):")
                sorted_days = sorted(stats['daily_pnl'].items(), reverse=True)[:10]
                for date, pnl in sorted_days:
                    pnl_color = "🟢" if pnl >= 0 else "🔴"
                    print(f"{date}: {pnl_color}${pnl:,.2f}")
        
        input("\nPress Enter to continue...")
    
    def update_all_prices(self):
        """Update all prices"""
        print("\n🔄 Updating all prices...")
        
        # Get current prices for major symbols
        symbols = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'USDT', 'USDC', 'DAI', 'BUSD']
        prices = self.executor.get_current_prices(symbols)
        
        print(f"✅ Updated prices for {len(prices)} symbols")
        print("Current prices:")
        for symbol, price in prices.items():
            print(f"{symbol}: ${price:,.2f}")
        
        input("\nPress Enter to continue...")
    
    def save_portfolio_state(self):
        """Save portfolio state"""
        print("\n" + "="*60)
        print("💾 SAVE PORTFOLIO STATE")
        print("="*60)
        
        filename = input("Enter filename (or press Enter for auto-generated): ").strip()
        if not filename:
            filename = f"portfolio_state_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        result = self.executor.save_portfolio_state(filename)
        
        if result['success']:
            print(f"✅ Portfolio state saved to {result['filename']}")
        else:
            print(f"❌ Error saving portfolio: {result['error']}")
        
        input("\nPress Enter to continue...")
    
    def load_portfolio_state(self):
        """Load portfolio state"""
        print("\n" + "="*60)
        print("📁 LOAD PORTFOLIO STATE")
        print("="*60)
        
        # List available portfolio files
        portfolio_files = [f for f in os.listdir('.') if f.startswith('portfolio_state_') and f.endswith('.json')]
        
        if portfolio_files:
            print("Available portfolio files:")
            for i, file in enumerate(portfolio_files, 1):
                print(f"{i}. {file}")
            
            try:
                choice = int(input("Select file number: ")) - 1
                if 0 <= choice < len(portfolio_files):
                    filename = portfolio_files[choice]
                else:
                    print("❌ Invalid selection")
                    return
            except ValueError:
                print("❌ Invalid input")
                return
        else:
            filename = input("Enter filename: ").strip()
            if not filename:
                print("❌ No filename provided")
                return
        
        result = self.executor.load_portfolio_state(filename)
        
        if result['success']:
            print(f"✅ Portfolio state loaded from {result['filename']}")
        else:
            print(f"❌ Error loading portfolio: {result['error']}")
        
        input("\nPress Enter to continue...")
    
    def show_settings(self):
        """Show settings and configuration"""
        print("\n" + "="*60)
        print("⚙️  SETTINGS & CONFIGURATION")
        print("="*60)
        
        print(f"Initial Capital: ${self.executor.initial_capital:,.2f}")
        print(f"Current Capital: ${self.executor.current_capital:,.2f}")
        print(f"Max Position Size: {self.executor.max_position_size*100:.0f}%")
        print(f"Paper Trading: {'Yes' if self.executor.paper_trading else 'No'}")
        print(f"CoinMarketCap API: {'Configured' if self.coinmarketcap_api_key else 'Not configured'}")
        
        # Show supported symbols
        symbols = self.executor.get_supported_symbols()
        print(f"\nSupported Symbols:")
        print(f"Cryptocurrencies: {len(symbols['cryptocurrencies'])}")
        print(f"Stablecoins: {len(symbols['stablecoin_symbols'])}")
        
        input("\nPress Enter to continue...")
    
    def show_help(self):
        """Show help and information"""
        print("\n" + "="*80)
        print("❓ HELP & INFORMATION")
        print("="*80)
        
        print("🚀 REAL-TIME TRADING SYSTEM")
        print("This system provides real-time cryptocurrency trading with live price updates.")
        print()
        print("📊 FEATURES:")
        print("• Real-time price fetching from CoinMarketCap and Yahoo Finance")
        print("• Buy/Sell orders with live pricing")
        print("• Portfolio management and tracking")
        print("• Risk management and position sizing")
        print("• Trading statistics and performance tracking")
        print("• Paper trading mode (safe practice)")
        print()
        print("💰 SUPPORTED ASSETS:")
        print("• 50+ Major Cryptocurrencies (BTC, ETH, BNB, ADA, SOL, etc.)")
        print("• 20+ Stablecoins (USDT, USDC, DAI, BUSD, etc.)")
        print()
        print("🔧 API CONFIGURATION:")
        print("• CoinMarketCap API (optional, for premium data)")
        print("• Yahoo Finance (free, automatic fallback)")
        print()
        print("⚠️  IMPORTANT NOTES:")
        print("• This is a PAPER TRADING system - no real money is used")
        print("• All trades are simulated for learning purposes")
        print("• Always do your own research before real trading")
        print("• Past performance does not guarantee future results")
        
        input("\nPress Enter to continue...")
    
    def run(self):
        """Run the interactive trading interface"""
        while self.running:
            try:
                self.display_main_menu()
                choice = input("Select option (0-11): ").strip()
                
                if choice == '0':
                    print("\n👋 Goodbye! Happy trading!")
                    self.running = False
                elif choice == '1':
                    self.view_market_prices()
                elif choice == '2':
                    self.view_portfolio()
                elif choice == '3':
                    self.calculate_max_trade()
                elif choice == '4':
                    self.execute_buy_order()
                elif choice == '5':
                    self.execute_sell_order()
                elif choice == '6':
                    self.view_trading_statistics()
                elif choice == '7':
                    self.update_all_prices()
                elif choice == '8':
                    self.save_portfolio_state()
                elif choice == '9':
                    self.load_portfolio_state()
                elif choice == '10':
                    self.show_settings()
                elif choice == '11':
                    self.show_help()
                else:
                    print("❌ Invalid option. Please select 0-11.")
                    time.sleep(1)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Happy trading!")
                self.running = False
            except Exception as e:
                print(f"\n❌ An error occurred: {e}")
                input("Press Enter to continue...")


def main():
    """Main function to start the interactive trading system"""
    print("🚀 Starting Interactive Real-Time Trading System...")
    
    # Check for CoinMarketCap API key
    coinmarketcap_api_key = os.getenv('COINMARKETCAP_API_KEY')
    
    if coinmarketcap_api_key:
        print("✅ CoinMarketCap API key found - premium data enabled")
    else:
        print("ℹ️  CoinMarketCap API key not found - using free data sources")
        print("   To enable premium data, set COINMARKETCAP_API_KEY environment variable")
    
    # Start the interactive interface
    trading_interface = InteractiveRealTimeTrading(coinmarketcap_api_key)
    trading_interface.run()


if __name__ == "__main__":
    main()




