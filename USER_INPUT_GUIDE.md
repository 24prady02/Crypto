# 🎮 User Input Guide - trading_demo.py

## ✅ YES - You Can Input Your Own Options!

Your `trading_demo.py` now accepts **full user input** in all demos!

---

## 🚀 What You Can Customize

### **Demo 1: Basic Trading Operations**
**User Inputs:**
- ✅ Initial capital amount (e.g., $50,000, $100,000, $1M)
- ✅ Coin to trade (BTC, ETH, SOL, ADA, DOT, LINK)
- ✅ Risk level (Low 5%, Medium 15%, High 25%)
- ✅ Trade amount (any USD amount)
- ✅ Price change simulation (%, e.g., +10%, -5%)
- ✅ Sell amount (any USD amount)

**Example Session:**
```
💰 Enter capital: $50000
Enter coin: ETH
Risk level: 2 (Medium)
Enter trade amount: $7500
Price change %: +15
Sell amount: $3000
```

---

### **Demo 2: Portfolio Allocation**
**User Inputs:**
- ✅ Initial capital
- ✅ Choose AI allocation OR custom allocation
- ✅ Custom allocation percentages for each coin
- ✅ Confirm/cancel before execution

**Example Session:**
```
💰 Enter capital: $100000
Allocation mode: 2 (Custom)
BTC allocation %: 50
ETH allocation %: 30
SOL allocation %: 20
Execute? y
```

---

### **Demo 5: Custom Trading Session** (NEW!)
**Fully Interactive Loop:**

Users can:
1. ✅ Set initial capital
2. ✅ Calculate max trades for any coin
3. ✅ Execute BUY trades (any coin, any amount)
4. ✅ Execute SELL trades (any coin, any amount)
5. ✅ View portfolio anytime
6. ✅ Execute custom allocations
7. ✅ Repeat actions in a loop
8. ✅ Finish when done

**Example Session:**
```
💰 Enter capital: $75000

Action: 1 (Calculate max)
Coin: BTC
Risk level: 2
→ Shows max: $11,250

Action: 2 (Buy)
Coin: BTC
Amount: $10000
→ Buys 0.222 BTC

Action: 4 (View portfolio)
→ Shows holdings and P&L

Action: 2 (Buy another)
Coin: ETH
Amount: $5000
→ Buys 2.0 ETH

Action: 4 (View portfolio)
→ Shows updated portfolio

Action: 6 (Finish)
→ Shows final summary
```

---

### **Demo 6: Interactive Mode**
**Full Menu Interface:**
- ✅ Customize initial capital
- ✅ All menu options accept user input
- ✅ Calculate max trades
- ✅ Execute manual trades
- ✅ View recommendations
- ✅ Execute allocations
- ✅ View history

---

## 🎯 Quick Comparison

| Demo | User Input Level | Best For |
|------|------------------|----------|
| Demo 1 | Medium | Learning basics with custom values |
| Demo 2 | Medium | Testing portfolio allocations |
| Demo 3 | Low | Understanding risk management |
| Demo 4 | Low | Learning save/load |
| **Demo 5** | **FULL** | **Complete custom trading** ⭐ |
| **Demo 6** | **FULL** | **Interactive menu system** ⭐ |

---

## 🚀 Recommended Start

### **For Beginners:**
```bash
python trading_demo.py
# Choose Demo 1: Basic Operations
# Just press Enter for defaults to see how it works
```

### **For Custom Trading:**
```bash
python trading_demo.py
# Choose Demo 5: Custom Trading Session
# Input all your own values!
```

### **For Full Control:**
```bash
python trading_demo.py  
# Choose Demo 6: Interactive Mode
# Full menu with all features
```

---

## 📋 All User Inputs Available

### **Capital:**
```
Enter initial capital: $[YOUR_AMOUNT]
Examples: 50000, 100000, 250000
```

### **Coin Selection:**
```
Enter coin: [SYMBOL]
Available: BTC, ETH, SOL, ADA, DOT, LINK
Examples: BTC, ETH, SOL
```

### **Trade Amount:**
```
Enter USD amount: $[AMOUNT]
Examples: 1000, 5000, 10000
System shows max allowed before you trade
```

### **Risk Level:**
```
Choose risk level (1-3):
1 = Low (5% max position)
2 = Medium (15% max position)
3 = High (25% max position)
```

### **Portfolio Allocation:**
```
BTC allocation %: [0-100]
ETH allocation %: [0-100]
SOL allocation %: [0-100]
...
System auto-normalizes to 100%
```

---

## 💡 Examples of What You Can Do

### **Example 1: Conservative Trading**
```
Capital: $50,000
Coin: BTC
Risk: 1 (Low)
Max trade: $2,500 (5%)
Trade amount: $2,000
```

### **Example 2: Aggressive Portfolio**
```
Capital: $100,000
Custom allocation:
  BTC: 60%
  ETH: 40%
Risk: 3 (High)
```

### **Example 3: Multi-Coin Trading**
```
Capital: $200,000

Trade 1: Buy BTC $30,000
Trade 2: Buy ETH $25,000
Trade 3: Buy SOL $15,000
Trade 4: Buy ADA $10,000

Final portfolio: 4 positions, $80k invested
```

---

## 🎮 Interactive Demo 5 - Full Loop

**What happens:**

1. You set initial capital
2. **Loop starts:**
   - Choose what to do (6 options)
   - Input coin, amount, allocation, etc.
   - See results immediately
   - Go back to menu
   - Repeat as many times as you want
3. **Exit when done**
4. See final summary with all P&L

**You control everything!**

---

## ✅ Summary

**Your Question:** "Can it input its own option and get everything?"

**Answer:** **YES! ✅**

### **What You Can Input:**

✅ Initial capital (any amount)  
✅ Coin to trade (BTC, ETH, SOL, ADA, DOT, LINK)  
✅ Trade amount (any USD value)  
✅ Risk level (Low/Medium/High)  
✅ Portfolio allocation (custom percentages)  
✅ Price changes (simulation)  
✅ Sell amounts (any value)  
✅ **Loop as many times as you want** (Demo 5)

### **What You Get:**

✅ Max trade calculations  
✅ Trade execution results  
✅ Portfolio summaries  
✅ P&L tracking  
✅ Safety warnings  
✅ Recommendations  

---

## 🚀 Try It Now!

```bash
python trading_demo.py
```

**Choose Demo 5 for FULL CUSTOMIZATION!**

You can:
- Input any capital amount
- Trade any coins
- Any amounts
- Loop multiple times
- See results after each action
- Finish when you want

**Everything is customizable!** 🎊

