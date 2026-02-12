"""
Trading Execution Demo
Shows how to use the trading executor with the main system
"""

from trading_executor import TradingExecutor, InteractiveTradingInterface
from trading_system import UnifiedCryptoStablecoinTradingSystem
from config import CryptoMarketConfig, CryptoCausalConfig, PortfolioStrategyConfig, get_api_config
import logging

logging.basicConfig(level=logging.INFO)

def demo_basic_trading():
    """Demo: Basic trading operations"""
    
    print("\n" + "="*70)
    print("DEMO 1: BASIC TRADING OPERATIONS")
    print("="*70)
    
    # Get user inputs
    try:
        capital = float(input("\n💰 Enter your initial capital (default $100,000): $") or 100000)
    except:
        capital = 100000
    
    # Initialize trading executor
    executor = TradingExecutor(initial_capital=capital, max_position_size=0.15)
    
    # Get coin choice
    print("\nAvailable coins: BTC, ETH, SOL, ADA, DOT")
    coin = input("Enter coin to trade (default BTC): ").strip().upper() or 'BTC'
    
    # Mock current prices
    current_prices = {
        'BTC': 45000.00,
        'ETH': 2500.00,
        'SOL': 100.00,
        'ADA': 0.50,
        'DOT': 8.00
    }
    
    if coin not in current_prices:
        print(f"⚠️  Price not available for {coin}, using BTC")
        coin = 'BTC'
    
    # Get risk level
    print("\nRisk levels: 1=Low (5%), 2=Medium (15%), 3=High (25%)")
    risk_choice = input("Choose risk level (1-3, default 2): ").strip() or '2'
    risk_map = {'1': 'low', '2': 'medium', '3': 'high'}
    risk_level = risk_map.get(risk_choice, 'medium')
    
    # 1. Calculate maximum trade amount
    print(f"\n1️⃣ Calculating Maximum Trade Amount for {coin}:")
    max_trade = executor.calculate_max_trade_amount(coin, current_prices[coin], risk_level=risk_level)
    print(f"   Max USD: ${max_trade['max_usd_amount']:,.2f}")
    print(f"   Max {coin}: {max_trade['max_coins']:.6f}")
    print(f"   Recommended: ${max_trade['recommended_usd']:,.2f}")
    
    # 2. Execute a buy trade
    print(f"\n2️⃣ Executing BUY trade:")
    try:
        trade_amount = float(input(f"   Enter USD amount to buy (max ${max_trade['max_usd_amount']:,.0f}): $") or max_trade['recommended_usd'])
    except:
        trade_amount = max_trade['recommended_usd']
    
    result = executor.execute_trade(coin, trade_amount, current_prices[coin], 'buy')
    
    if result['success']:
        print(f"   ✅ Bought {result['amount_coins']:.6f} {coin} at ${result['price']:,.2f}")
        print(f"   Total cost: ${result['total_cost']:,.2f}")
    else:
        print(f"   ❌ Trade failed: {result['error']}")
        return
    
    # 3. View portfolio
    print("\n3️⃣ Portfolio Summary:")
    summary = executor.get_portfolio_summary(current_prices)
    print(f"   Total Value: ${summary['total_portfolio_value']:,.2f}")
    print(f"   Positions: {summary['num_positions']}")
    for pos in summary['positions']:
        print(f"   - {pos['coin']}: {pos['amount']:.6f} (${pos['current_value']:,.2f})")
    
    # 4. Simulate price change and calculate profit
    print(f"\n4️⃣ Simulating Price Increase:")
    try:
        price_change_pct = float(input(f"   Enter price change % (default +10%): ") or 10)
    except:
        price_change_pct = 10
    
    new_prices = current_prices.copy()
    new_prices[coin] = current_prices[coin] * (1 + price_change_pct / 100)
    
    summary = executor.get_portfolio_summary(new_prices)
    print(f"   New {coin} Price: ${new_prices[coin]:,.2f} ({price_change_pct:+.1f}%)")
    print(f"   New Total Value: ${summary['total_portfolio_value']:,.2f}")
    print(f"   Profit: ${summary['total_profit']:,.2f} ({summary['total_profit_pct']:+.2f}%)")
    
    # 5. Sell some position
    print(f"\n5️⃣ Executing SELL trade:")
    try:
        sell_amount = float(input(f"   Enter USD amount to sell (default $5,000): $") or 5000)
    except:
        sell_amount = 5000
    
    sell_result = executor.execute_trade(coin, sell_amount, new_prices[coin], 'sell')
    
    if sell_result['success']:
        print(f"   ✅ Sold {sell_result['amount_coins']:.6f} {coin} at ${sell_result['price']:,.2f}")
        print(f"   Profit: ${sell_result['profit']:,.2f} ({sell_result['profit_pct']:+.2f}%)")
    else:
        print(f"   ❌ Sell failed: {sell_result['error']}")


def demo_portfolio_allocation():
    """Demo: Execute portfolio allocation based on recommendations"""
    
    print("\n" + "="*70)
    print("DEMO 2: AUTOMATED PORTFOLIO ALLOCATION")
    print("="*70)
    
    # Get user inputs
    try:
        capital = float(input("\n💰 Enter your initial capital (default $100,000): $") or 100000)
    except:
        capital = 100000
    
    # Initialize
    executor = TradingExecutor(initial_capital=capital)
    
    current_prices = {
        'BTC': 45000.00,
        'ETH': 2500.00,
        'SOL': 100.00,
        'ADA': 0.50
    }
    
    # Let user choose allocation or use default
    print("\nChoose allocation mode:")
    print("1. Use AI recommended allocation (BTC 40%, ETH 35%, SOL 15%, ADA 10%)")
    print("2. Enter custom allocation")
    
    allocation_choice = input("Choose (1-2, default 1): ").strip() or '1'
    
    if allocation_choice == '2':
        # Custom allocation
        print("\nEnter allocation percentages (must sum to 100%):")
        target_allocation = {}
        
        for coin in ['BTC', 'ETH', 'SOL', 'ADA']:
            try:
                pct = float(input(f"  {coin} allocation % (0-100): ") or 0)
                if pct > 0:
                    target_allocation[coin] = pct / 100
            except:
                continue
        
        # Normalize to sum to 1.0
        total = sum(target_allocation.values())
        if total > 0:
            target_allocation = {k: v/total for k, v in target_allocation.items()}
        else:
            print("⚠️  No allocation entered, using default")
            target_allocation = {
                'BTC': 0.40,
                'ETH': 0.35,
                'SOL': 0.15,
                'ADA': 0.10
            }
    else:
        # AI recommended allocation
        target_allocation = {
            'BTC': 0.40,   # 40%
            'ETH': 0.35,   # 35%
            'SOL': 0.15,   # 15%
            'ADA': 0.10    # 10%
        }
    
    
    print("\n📊 Target Allocation:")
    for coin, weight in target_allocation.items():
        usd_amount = executor.current_capital * weight
        print(f"   {coin}: {weight*100:.0f}% (${usd_amount:,.2f})")
    
    # Confirm execution
    confirm = input("\nExecute these trades? (y/n, default y): ").strip().lower() or 'y'
    
    if confirm != 'y':
        print("❌ Cancelled")
        return
    
    # Execute all trades at once
    print("\n⚡ Executing Portfolio Allocation...")
    results = executor.execute_portfolio_allocation(target_allocation, current_prices)
    
    print("\n✅ Execution Results:")
    for result in results:
        if result['success']:
            print(f"   {result['coin']}: Bought {result['amount_coins']:.6f} for ${result['total_cost']:,.2f}")
        else:
            print(f"   {result['coin']}: ❌ {result.get('error', 'Failed')}")
    
    # Show final portfolio
    print("\n📊 Final Portfolio:")
    summary = executor.get_portfolio_summary(current_prices)
    for pos in summary['positions']:
        print(f"   {pos['coin']}: {pos['allocation_pct']:.1f}% (${pos['current_value']:,.2f})")


def demo_risk_management():
    """Demo: Risk management and position sizing"""
    
    print("\n" + "="*70)
    print("DEMO 3: RISK MANAGEMENT")
    print("="*70)
    
    executor = TradingExecutor(initial_capital=50000)
    
    print("\n💰 Starting Capital: $50,000")
    print("\n🎯 Testing Different Risk Levels for BTC at $45,000:")
    
    for risk_level in ['low', 'medium', 'high']:
        max_trade = executor.calculate_max_trade_amount('BTC', 45000, risk_level=risk_level)
        print(f"\n   {risk_level.upper()} Risk:")
        print(f"      Max Position: {max_trade['max_position_pct']:.0f}%")
        print(f"      Max USD: ${max_trade['max_usd_amount']:,.2f}")
        print(f"      Recommended: ${max_trade['recommended_usd']:,.2f}")
    
    # Try to exceed max position
    print("\n⚠️  Testing Safety Checks:")
    print("   Attempting to buy $20,000 worth of BTC (40% of capital)...")
    
    result = executor.execute_trade('BTC', 20000, 45000, 'buy')
    
    if not result['success']:
        print(f"   ❌ Trade blocked: {result['error']}")
        print(f"   💡 {result['recommendation']}")
    
    # Trade within limits
    print("\n✅ Trading within safe limits ($7,500 = 15%)...")
    result = executor.execute_trade('BTC', 7500, 45000, 'buy')
    
    if result['success']:
        print(f"   ✅ Trade successful!")


def demo_save_load_state():
    """Demo: Saving and loading trading state"""
    
    print("\n" + "="*70)
    print("DEMO 4: SAVE/LOAD TRADING STATE")
    print("="*70)
    
    # Create and execute trades
    executor = TradingExecutor(initial_capital=100000)
    
    print("\n1️⃣ Creating some trades...")
    executor.execute_trade('BTC', 10000, 45000, 'buy')
    executor.execute_trade('ETH', 5000, 2500, 'buy')
    
    summary = executor.get_portfolio_summary({'BTC': 45000, 'ETH': 2500})
    print(f"   Portfolio value: ${summary['total_portfolio_value']:,.2f}")
    print(f"   Positions: {summary['num_positions']}")
    
    # Save state
    print("\n2️⃣ Saving state to file...")
    executor.save_state('demo_state.json')
    print("   ✅ State saved!")
    
    # Create new executor
    print("\n3️⃣ Creating new executor (empty)...")
    new_executor = TradingExecutor(initial_capital=100000)
    summary = new_executor.get_portfolio_summary({'BTC': 45000, 'ETH': 2500})
    print(f"   Portfolio value: ${summary['total_portfolio_value']:,.2f}")
    print(f"   Positions: {summary['num_positions']}")
    
    # Load state
    print("\n4️⃣ Loading saved state...")
    new_executor.load_state('demo_state.json')
    summary = new_executor.get_portfolio_summary({'BTC': 45000, 'ETH': 2500})
    print(f"   ✅ State loaded!")
    print(f"   Portfolio value: ${summary['total_portfolio_value']:,.2f}")
    print(f"   Positions: {summary['num_positions']}")


def demo_custom_trading_session():
    """Demo: Fully customizable trading session"""
    
    print("\n" + "="*70)
    print("DEMO 5: CUSTOM TRADING SESSION (USER INPUT)")
    print("="*70)
    
    # User inputs everything
    print("\n🔧 SETUP YOUR TRADING SESSION")
    print("="*60)
    
    # 1. Initial capital
    try:
        capital = float(input("💰 Enter initial capital: $") or 100000)
    except:
        capital = 100000
        print(f"   Using default: ${capital:,.2f}")
    
    executor = TradingExecutor(initial_capital=capital)
    
    # 2. Available prices
    current_prices = {
        'BTC': 45000.00,
        'ETH': 2500.00,
        'SOL': 100.00,
        'ADA': 0.50,
        'DOT': 8.00,
        'LINK': 15.00
    }
    
    print(f"\n💹 Current Prices:")
    for coin, price in current_prices.items():
        print(f"   {coin}: ${price:,.2f}")
    
    # 3. User trading loop
    while True:
        print("\n" + "="*60)
        print("WHAT WOULD YOU LIKE TO DO?")
        print("="*60)
        print("1. Calculate maximum trade amount for a coin")
        print("2. Execute a BUY trade")
        print("3. Execute a SELL trade")
        print("4. View portfolio summary")
        print("5. Execute full portfolio allocation")
        print("6. Finish and see final results")
        
        action = input("\nChoose action (1-6): ").strip()
        
        if action == '1':
            # Calculate max trade
            coin = input("  Enter coin (BTC, ETH, SOL, etc.): ").strip().upper()
            if coin not in current_prices:
                print(f"  ❌ Unknown coin")
                continue
            
            print("  Risk levels: 1=Low (5%), 2=Medium (15%), 3=High (25%)")
            risk_choice = input("  Choose risk level (1-3): ").strip() or '2'
            risk_map = {'1': 'low', '2': 'medium', '3': 'high'}
            risk_level = risk_map.get(risk_choice, 'medium')
            
            max_trade = executor.calculate_max_trade_amount(coin, current_prices[coin], risk_level)
            
            print(f"\n  📊 Maximum Trade for {coin}:")
            print(f"     Max USD: ${max_trade['max_usd_amount']:,.2f}")
            print(f"     Max Coins: {max_trade['max_coins']:.6f}")
            print(f"     Recommended: ${max_trade['recommended_usd']:,.2f}")
        
        elif action == '2':
            # Execute BUY
            coin = input("  Enter coin to BUY: ").strip().upper()
            if coin not in current_prices:
                print(f"  ❌ Unknown coin")
                continue
            
            try:
                amount = float(input(f"  Enter USD amount: $"))
            except:
                print("  ❌ Invalid amount")
                continue
            
            result = executor.execute_trade(coin, amount, current_prices[coin], 'buy')
            
            if result['success']:
                print(f"  ✅ Bought {result['amount_coins']:.6f} {coin}")
                print(f"     Total cost: ${result['total_cost']:,.2f}")
            else:
                print(f"  ❌ Failed: {result['error']}")
                if 'recommendation' in result:
                    print(f"     💡 {result['recommendation']}")
        
        elif action == '3':
            # Execute SELL
            coin = input("  Enter coin to SELL: ").strip().upper()
            if coin not in current_prices:
                print(f"  ❌ Unknown coin")
                continue
            
            if coin not in executor.positions:
                print(f"  ❌ You don't own any {coin}")
                continue
            
            print(f"  You own: {executor.positions[coin]['amount']:.6f} {coin}")
            
            try:
                amount = float(input(f"  Enter USD amount to sell: $"))
            except:
                print("  ❌ Invalid amount")
                continue
            
            result = executor.execute_trade(coin, amount, current_prices[coin], 'sell')
            
            if result['success']:
                print(f"  ✅ Sold {result['amount_coins']:.6f} {coin}")
                print(f"     Profit: ${result['profit']:,.2f} ({result['profit_pct']:+.2f}%)")
            else:
                print(f"  ❌ Failed: {result['error']}")
        
        elif action == '4':
            # View portfolio
            summary = executor.get_portfolio_summary(current_prices)
            
            print(f"\n  📊 PORTFOLIO SUMMARY")
            print(f"  {'='*58}")
            print(f"  Total Value: ${summary['total_portfolio_value']:,.2f}")
            print(f"  Cash: ${summary['cash']:,.2f}")
            print(f"  Invested: ${summary['invested_value']:,.2f}")
            print(f"  Profit: ${summary['total_profit']:,.2f} ({summary['total_profit_pct']:+.2f}%)")
            
            if summary['positions']:
                print(f"\n  Positions:")
                for pos in summary['positions']:
                    print(f"    {pos['coin']}: {pos['amount']:.6f} @ ${pos['current_price']:,.2f}")
                    print(f"       Value: ${pos['current_value']:,.2f} | P&L: ${pos['profit']:,.2f} ({pos['profit_pct']:+.1f}%)")
        
        elif action == '5':
            # Execute portfolio allocation
            print(f"\n  Enter target allocation (percentages must sum to 100%):")
            allocation = {}
            
            for coin in current_prices.keys():
                try:
                    pct = float(input(f"    {coin} %: ") or 0)
                    if pct > 0:
                        allocation[coin] = pct / 100
                except:
                    continue
            
            if not allocation:
                print("  ❌ No allocation entered")
                continue
            
            # Normalize
            total = sum(allocation.values())
            allocation = {k: v/total for k, v in allocation.items()}
            
            print(f"\n  Normalized Allocation:")
            for coin, weight in allocation.items():
                print(f"    {coin}: {weight*100:.1f}%")
            
            confirm = input("\n  Execute? (y/n): ").strip().lower()
            if confirm == 'y':
                results = executor.execute_portfolio_allocation(allocation, current_prices)
                print(f"\n  ✅ Executed {len([r for r in results if r['success']])} trades")
        
        elif action == '6':
            # Finish
            break
        
        else:
            print("  ❌ Invalid choice")
    
    # Final summary
    print("\n" + "="*70)
    print("📊 FINAL PORTFOLIO SUMMARY")
    print("="*70)
    
    summary = executor.get_portfolio_summary(current_prices)
    print(f"Total Value: ${summary['total_portfolio_value']:,.2f}")
    print(f"Total Profit: ${summary['total_profit']:,.2f} ({summary['total_profit_pct']:+.2f}%)")
    print(f"Positions: {summary['num_positions']}")
    
    if summary['positions']:
        print(f"\nDetailed Positions:")
        for pos in summary['positions']:
            print(f"  {pos['coin']}: {pos['amount']:.6f} coins")
            print(f"     Allocation: {pos['allocation_pct']:.1f}%")
            print(f"     P&L: ${pos['profit']:,.2f} ({pos['profit_pct']:+.2f}%)")


def run_interactive_mode():
    """Launch interactive trading interface"""
    
    print("\n" + "="*70)
    print("LAUNCHING INTERACTIVE TRADING MODE")
    print("="*70)
    
    # Get user initial capital
    try:
        capital = float(input("\n💰 Enter your initial capital (default $100,000): $") or 100000)
    except:
        capital = 100000
    
    # You can integrate with your main trading system here
    # For demo, we'll use None
    interface = InteractiveTradingInterface(trading_system=None, initial_capital=capital)
    interface.run()


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 CRYPTO TRADING EXECUTOR - DEMO SUITE")
    print("="*70)
    print("\nChoose a demo to run:")
    print("1. Basic Trading Operations (with USER INPUT)")
    print("2. Automated Portfolio Allocation (with USER INPUT)")
    print("3. Risk Management Demo")
    print("4. Save/Load State Demo")
    print("5. Custom Trading Session (FULLY CUSTOMIZABLE)")
    print("6. Interactive Trading Mode (Full Menu Interface)")
    print("7. Run All Demos")
    
    choice = input("\nEnter choice (1-7): ").strip()
    
    if choice == '1':
        demo_basic_trading()
    elif choice == '2':
        demo_portfolio_allocation()
    elif choice == '3':
        demo_risk_management()
    elif choice == '4':
        demo_save_load_state()
    elif choice == '5':
        demo_custom_trading_session()
    elif choice == '6':
        run_interactive_mode()
    elif choice == '7':
        demo_basic_trading()
        demo_portfolio_allocation()
        demo_risk_management()
        demo_save_load_state()
    else:
        print("Invalid choice!")
    
    print("\n" + "="*70)
    print("✅ DEMO COMPLETE")
    print("="*70)

